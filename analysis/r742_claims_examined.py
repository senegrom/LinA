"""
R742 -- R712'S CLAIMS EXAMINED: THE OPEN-AND-OPAQUE CORE, THE SIGN TALLY, THE CONSTANTS, R552'S ORDER (POST HOC)
================================================================================================================

Why. R741's second review found that R712's C13 ("the open-and-opaque residue is 210 tokens, 3.99% of the corpus")
reads a line of R572 built on the baseline's core: R572 prints 'shrinks 228 -> N' with N = 228 - oo_moved, the 228
hard-coded, while its own reproduction gate prints the core of the corpus it reads. It also found that R552's printed
comparison of the archives' sizes under its survivorship correction changes side with the layer, and that no claim of
R712 carries it. This round examines both with the legacy code itself, and the other claim quantities of R712 that are
not computed on the corpus read. POST HOC throughout: nothing here was registered before it was seen, and nothing here
changes a claim, a status or a verdict of R712 (R712's D6, D7 and D8 diagnostics, added in this round, read the same
run texts).

Method. (a) R572 and R559 run through R712's own sandbox (r712._sandbox_cli: reads of the frozen baseline redirected
to the corpus under test, writes inside the repository redirected to the run folder) in a fresh interpreter under
PYTHONHASHSEED 0, with a trace hook that reads the locals of the script's main() when it returns, and (R572) the locals
of sign_tally() at each return. The core is the script's own `oo` vector and the sign universe its own sign tally; the
only code of this round is a walk that gives each lexical slot its place in the record, built from the script's own
predicates and asserted slot by slot against the script's own lists, and a per-sign tier asserted against the script's
own totals. Hard checks: the gate sizes (R572's gate 'r559 OO' prints the captured core), R572's core equals R559's
core token for token, and each captured results file is byte-identical to R712's cached run of the same key where that
run exists (R712's run cache, env LINA_R712_RUNS).
(b) The two cores are compared token by token (per record, difflib over transliteratedWords), each difference with a
cause read from the captured flags (F1 repeated n-gram, F2 type occurring three times or more, F3 known structure,
tier) and the steps of data/corpus_current/changelog.tsv that touch it.
THE NOTATION RULE. A core token is in the core only because the legacy reader takes the layer's lost-sign notation for
a sign of a new word type when (i) its text contains '[?]', (ii) it contains no '+', and (iii) R547's damage test
(dmg_cats_tw, copied verbatim from R572, which removes '+[?]', '[?]' and '[ ]' before it looks for '[' and ']') finds no
damage in it. R490.norm keeps the '[?]', so such a word is a type of its own. In the baseline '[?]' occurs only after
'+', as part of a complex logogram's name, which R490 classes LOGOGRAM and never OPAQUE.
(c) R572's recipe on each corpus's own core (residue = core - oo_moved, over 'everything written' = R572's lexical
slots plus its undamaged numerals), and the same with the words of the notation rule set aside (from the numerator
only, and from numerator and denominator), with C13's criterion (residue_pct < 5) under each.
(d) Why oo_moved falls: R572's family lists FAM309 / FAM815 name baseline word forms.
(e) R712's claim quantities that are not computed on the corpus read, each with the source line, checked against the
script file at every run.
(f) R552's order of archive sizes on the baseline and on the current layer, and its recorded history across the
committed layers, recomputed where a run cache holds the run, with the full corrected order of each layer that is
recomputed (r552_ends(): which archives stand first and last on every one of them, the observed order, and the
layers on which R552 prints a leading commodity as moved); R552's closing statement that the leading commodities are
correction-stable is checked as a literal of its script (R552_LITERALS).
(g) R572's sign tally (the universe and the stream of signs behind C12) on the baseline and on the current layer: new
and gone sign names, occurrences per tier, what the legacy sign walk does with the layer's notations, and the share of
sign occurrences that READ signs carry, as computed and with the sign names that are new by notation alone set aside
(a new name written with '+' that stands where the baseline had another name written with '+' is a complex sign read
anew, not a name new by notation: read_anew(); whether a part of a name that is set aside is read anew as well is
not looked for).
(h) R712's C16 (R458's early-against-late commodity mix on tablets, label FLAT/null / weak / DRIFT by its permutation
p): on the baseline, on R741's layer (R710's build(with_r742=False), sha256 asserted) and on the current layer, R458
runs through R712's sandbox on test layers: each of R458's early tablets left out in turn, each early site left out,
and on R741's layer the supports of R742-05 and R742-06 one at a time (from the errata module's rows). Controls: the
early tablets by R458's own predicates are R458's count, the base run is byte-identical to R712's run of the same key
where it exists, a record of no stratum moves nothing, and every early tablet left out empties the stratum. R458's
strata, label rule and the literal reading printed under its table are checked against its script (R458_FACTS,
R458_READING). R458's p is an estimate from 10,000 random permutations at one seed (its lines 88-89): the part gives
its standard error at the line 0.05, the rows whose p lies within two standard errors of the line, and the same test
with MC_N permutations at this round's seed for each corpus's own row, the two supports alone and every row near the
line (precision(): R458 through R712's sandbox with the return of its perm_test traced, and R458's own loop,
perm_count(), repeated on R458's own pool and statistic; the loop at R458's seed must give R458's p, and a test
holds perm_count() against R458's own perm_test on planted pools). Checked against the script too are
three more literals of the table itself (R458_TABLE_LITERALS: the words NO and PARTLY of its
two rows 'survives place test?' and the detail of its row on the KU-RO presence rate, which gives the baseline's rates
on every corpus). The other rows of the table are read from the three base runs (r458_other_rows(): each label, which
R458 computes, with the numbers beside it, and the KU-RO presence that R458 computes above the table).

Outputs: reports/r742/claims_examined.json, analysis/r742_claims_examined_results.txt. Run cache: env LINA_R742_RUNS
(default data/intake/local/r742_runs, gitignored).
Claim ceiling. Re-runs and re-reading of the programme's own code and outputs; no reading, value, name or affiliation.
Standard library only; deterministic.
Since R743 (step G12) the current corpus is no longer the layer examined here. The examination describes R742's layer,
which rebuilds byte for byte (R710 with with_r743=False); its committed outputs stand, and main() stops with a message.
R712's post-hoc D6, D7 and D8 follow the same quantities on every later layer.
"""
from __future__ import annotations

import ast
import concurrent.futures
import csv
import difflib
import hashlib
import importlib.util
import inspect
import io
import json
import math
import os
import random
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
# R742's layer (f6ee3ad): the layer examined
POST_R742_SHA = "dbfa13cdd7c0d3227fe3c1e96cc01c22856b9a75ae1e04edcc76bb8255f3727e"
CHANGELOG = ROOT / "data" / "corpus_current" / "changelog.tsv"
OUT_DIR = ROOT / "reports" / "r742"
OUT_JSON = OUT_DIR / "claims_examined.json"
OUT_RESULTS = ROOT / "analysis" / "r742_claims_examined_results.txt"
RUNS_DIR = Path(os.environ.get("LINA_R742_RUNS", ROOT / "data" / "intake" / "local" / "r742_runs"))
S572, S559, S552 = "r572_coverage_v3", "r559_formulaicity_index", "r552_survivorship_corrected_economy"
DAMAGE = "\U0001076b"
_REAL_OPEN = io.open


def _load_r712():
    spec = importlib.util.spec_from_file_location("r712_for_r742", ROOT / "analysis" / "r712_synopsis_recheck.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["r712_for_r742"] = mod
    spec.loader.exec_module(mod)
    return mod


r712 = _load_r712()


def text_sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def rel(p) -> str:
    try:
        return Path(p).resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return Path(p).name


# ----------------------------------------------------------------------------- R547's damage rule (verbatim from r572)

def _strip_uncert(t: str) -> str:
    return t.replace("+[?]", "").replace("[?]", "").replace("[ ]", "")


def dmg_cats_tw(t: str) -> set:
    cats = set()
    if DAMAGE in t:
        cats.add("LACUNA")
    if "[ ]" in t:
        cats.add("LIG-LOST")
    s = _strip_uncert(t)
    if "[" in s or "]" in s:
        cats.add("EDGE-BRACKET")
    return cats


def is_notation_word(raw: str) -> bool:
    """The notation rule (see the docstring): '[?]' in the token, no '+', no damage by R547's rule."""
    return "[?]" in raw and "+" not in raw and not dmg_cats_tw(raw)


def notation_sign(name: str) -> str | None:
    """Why a sign name of R572's tally can be one by notation alone: the legacy walk splits a token on '-' only, so a
    token whose signs the layer joins with '+' is one LOGOGRAM sign, and a '[?]' after '+' is part of that name."""
    if "[?]" in name:
        return "sign name with [?]"
    if "+" in name:
        return "complex sign written with '+'"
    return None


# ----------------------------------------------------------------------------- (a) the capture (subprocess entry)

NAMES = {
    S572: dict(TY="TY", RID="RIDs", oo="oo", res="res", f1="f1s", f2="f2s", f3="f3s", tier="tier_v29",
               reason="reason9", occ="type_occ9", pn="pn_of9", regslot="regslot", P="P", NSLOT="NSLOT", numN="numN",
               allN="allN", sup="sup_ng", occs="occs_ng", clslot="clslot9", VAL="VAL", SEGS2="SEGS2"),
    S559: dict(TY="TY", RID="RID", oo="oo", res="res", f1="f1", f2="f2", f3="f3", tier="tier_v2", reason="reason_of",
               occ="type_occ", pn="pn_of", regslot="regslot", P="P", NSLOT="NSLOT", numN="numN", allN="allN",
               sup="sup_obs", occs="occs_obs", clslot="clslot", VAL="VAL", SEGS2="SEGS2"),
}


def _harvest(stem: str, frame, calls: list) -> dict:
    L, G = frame.f_locals, frame.f_globals
    n = {k: L[v] for k, v in NAMES[stem].items()}
    DATA, R490 = G["DATA"], G["R490"]
    TY, RID = n["TY"], n["RID"]
    pos = []
    for rid, rec in DATA.items():
        for k, t in enumerate(rec.get("transliteratedWords") or []):
            if not isinstance(t, str) or R490.is_structural(t) or G["dmg_cats_tw"](t) or R490.is_numeral(t):
                continue
            pos.append((rid, k, t))
    assert len(pos) == len(TY) == n["NSLOT"], (len(pos), len(TY))
    for i, (rid, k, t) in enumerate(pos):
        assert RID[i] == rid and R490.norm(t) == TY[i], (i, rid, t)
    big_cl = defaultdict(set)
    for ng, lo, hi in n["occs"]:
        if hi - lo == 2:
            big_cl[ng].add(n["clslot"][lo])
    seg_of = {}
    for lo, hi, _cl, _rg in n["SEGS2"]:
        for j in range(lo, hi):
            seg_of[j] = (lo, hi)

    def bigram(i, j):
        if i not in seg_of or j not in seg_of or seg_of[i] != seg_of[j]:
            return None
        ng = (n["VAL"][i], n["VAL"][j])
        return {"types": [TY[i], TY[j]], "clusters": len(big_cl.get(ng, ())), "multi": n["sup"].get(ng) == G["MULTI"]}

    slots = []
    for i, (rid, k, t) in enumerate(pos):
        lb, rb = bigram(i - 1, i), bigram(i, i + 1)
        assert bool(n["f1"][i]) == bool((lb and lb["multi"]) or (rb and rb["multi"])), (i, rid, t)
        ty = TY[i]
        slots.append({"rid": rid, "pos": k, "raw": t, "type": ty, "register": G["REGS"][n["regslot"][i]],
                      "occ": n["occ"][ty], "tier": n["tier"][ty], "reason": n["reason"][ty], "pn": bool(n["pn"][ty]),
                      "f1": int(n["f1"][i]), "f2": int(n["f2"][i]), "f3": int(n["f3"][i]), "res": int(n["res"][i]),
                      "oo": int(n["oo"][i]), "left": lb, "right": rb})
    out = {"stem": stem, "NSLOT": n["NSLOT"], "numN": n["numN"], "allN": n["allN"], "drop_lex": n["P"]["drop_lex"],
           "slots": slots, "checks": [[a, bool(b), c] for a, b, c in L["CHECKS"]]}
    if stem == S572:
        out.update(moved_type_set=sorted(L["moved_type_set"]), oo_moved=L["oo_moved"],
                   oo_remaining=L["oo_remaining"], n_oo=L["n_oo"], fam309=list(G["FAM309"]), fam815=list(G["FAM815"]))
        out["signs"] = _harvest_signs(L, G, calls)
    return out


def _harvest_signs(L, G, calls: list) -> dict:
    """R572's v3 sign tally: the call of sign_tally whose return is main's sgV3, its per-sign Counters, a tier per sign
    by sign_tally's own rules (asserted against its totals), and the tokens of the stream that carry each sign (the
    walk over REC with R572's keep(), asserted against sign_tally's own Counter)."""
    R490 = G["R490"]
    want = sorted(set(G["STAR_MOVES"]) | set(G["NEW_STAR_SIGNS"]))
    call = [c for c in calls if c["damage"] == "tw" and c["star_moves"] == want and c["ret"] == L["sgV3"]]
    assert len(call) >= 1, "sgV3's call of sign_tally not captured"
    c = call[-1]
    sm = set(c["star_moves"])
    signs = {}
    for v, k in c["syll"].items():
        signs[v] = {"class": "SYLLABOGRAM", "tier": "READ", "occ": k}
    for s, k in c["logo"].items():
        head = re.split(r"[\-\+]", R490.norm(s))[0]
        signs[s] = {"class": "LOGOGRAM", "tier": "READ" if head in R490.READ_LOGOGRAM_HEADS else "FUNCTION", "occ": k}
    for s, k in c["star"].items():
        ns = R490.norm(s)
        head = re.split(r"[\-]", ns)[0]
        func = head in R490.FUNCTION_STAR or ns in R490.FUNCTION_STAR or ns in sm
        signs[s] = {"class": "STAR", "tier": "FUNCTION" if func else "OPAQUE", "occ": k}
    ret = c["ret"]
    tiers = Counter(v["tier"] for v in signs.values())
    occ = Counter()
    for v in signs.values():
        occ[v["tier"]] += v["occ"]
    assert (len(signs), tiers["READ"], tiers["FUNCTION"], tiers["OPAQUE"]) == \
        (ret["n_all"], ret["read"], ret["func"], ret["opaque"]), "per-sign tiers do not give sign_tally's totals"
    assert (sum(occ.values()), occ["READ"], occ["FUNCTION"], occ["OPAQUE"]) == \
        (ret["occ_all"], ret["occ_read"], ret["occ_func"], ret["occ_op"])
    walk, carriers = Counter(), defaultdict(Counter)
    dropped = Counter()
    for rid, R in G["REC"].items():
        for tr in R["toks"]:
            if not G["keep"](tr, "tw"):
                dropped[tuple(sorted(dmg_cats_tw(tr[0]))) or ("glyph",)] += 1
                continue
            for sg in tr[0].split("-"):
                walk[sg] += 1
                if R490.classify_sign(sg) != "SYLLABOGRAM" or "[" in tr[0]:
                    carriers[sg][f"{rid} {tr[0]}"] += 1
    assert walk == Counter(c["sign_occ"]), "the walk does not give sign_tally's Counter"
    pieces = Counter()
    piece_class = {}
    for sg, k in c["sign_occ"].items():
        cl = R490.classify_sign(sg)
        piece_class[sg] = cl
        pieces[cl] += k
    return {"signs": signs, "ret": ret, "pieces_by_class": dict(pieces),
            "lost_sign_piece": {"[?]": {"occ": c["sign_occ"].get("[?]", 0), "class": piece_class.get("[?]")}},
            "pieces_not_counted": {sg: [k, piece_class[sg]] for sg, k in c["sign_occ"].items()
                                   if piece_class[sg] not in ("SYLLABOGRAM", "LOGOGRAM", "STAR")
                                   and ("[" in sg or "]" in sg or "+" in sg)},
            "tokens_dropped_by_damage": {"+".join(k): v for k, v in dropped.items()},
            "carriers": {sg: dict(v) for sg, v in carriers.items()}}


def _capture_cli(stem: str, corpus: str, outdir: str, dump: str) -> None:
    target = os.path.normcase(os.path.realpath(ROOT / "analysis" / f"{stem}.py"))
    calls, captured = [], {}

    def local(frame, event, arg):
        if event == "return":
            try:
                if frame.f_code.co_name == "sign_tally":
                    L = frame.f_locals
                    calls.append({"damage": L["damage"], "star_moves": sorted(L["star_moves"]),
                                  "sign_occ": dict(L["sign_occ"]), "syll": dict(L["syll_by_val"]),
                                  "logo": dict(L["logo"]), "star": dict(L["star"]), "ret": arg})
                elif frame.f_code.co_name == "main":
                    captured["out"] = _harvest(stem, frame, calls)
            except BaseException:  # noqa: BLE001 -- recorded in the dump
                import traceback
                captured["error"] = traceback.format_exc()
        return local

    def glob(frame, event, arg):
        if frame.f_code.co_name in ("main", "sign_tally") and \
                os.path.normcase(os.path.realpath(frame.f_code.co_filename)) == target:
            frame.f_trace_lines = False
            return local
        return None

    sys.settrace(glob)
    r712._sandbox_cli(str(ROOT / "analysis" / f"{stem}.py"), corpus, outdir, None)
    sys.settrace(None)
    res = captured.get("out") or {}
    res["error"] = captured.get("error") or (None if res else "main did not return")
    with _REAL_OPEN(dump, "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False)


def capture(stem: str, corpus: Path, tag: str) -> dict:
    """The captured run of `stem` on `corpus` (cached in RUNS_DIR by R712's run key and this file's text)."""
    key = hashlib.sha256((r712.run_key(stem, corpus, {}) + "|" + text_sha(Path(__file__))).encode()).hexdigest()[:20]
    d = RUNS_DIR / f"capture_{stem}__{tag}__{key}"
    dump = d / "capture.json"
    if not dump.exists():
        d.mkdir(parents=True, exist_ok=True)
        env = dict(os.environ, PYTHONHASHSEED=r712.HASH_SEED)
        p = subprocess.run([sys.executable, "-X", "utf8", str(Path(__file__).resolve()), "--capture", stem,
                            str(corpus), str(d), str(dump)], cwd=str(ROOT), env=env, capture_output=True)
        if not dump.exists():
            raise RuntimeError(f"capture of {stem} on {tag} failed: {p.stderr.decode('utf-8', 'replace')[-2000:]}")
    out = json.loads(dump.read_text(encoding="utf-8"))
    if out.get("error"):
        raise RuntimeError(f"capture of {stem} on {tag}: {out['error'][-2000:]}")
    out["dir"] = str(d)
    out["results"] = d / "files" / "analysis" / f"{stem}_results.txt"
    r712_run = r712.RUNS_DIR / f"{stem}__{tag}__{r712.run_key(stem, corpus, {})}" / "files" / "analysis" / \
        f"{stem}_results.txt"
    out["identical_to_r712_run"] = (out["results"].read_bytes() == r712_run.read_bytes()) if r712_run.exists() else None
    return out


# ----------------------------------------------------------------------------- (b) the difference of the two cores

def _changelog() -> dict:
    rows = defaultdict(list)
    with CHANGELOG.open(encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if r["kind"] != "support_metadata":
                rows[r["record"]].append(r)
    return rows


def _records(path: Path) -> dict:
    return {r: v for r, v in json.loads(path.read_text(encoding="utf-8")).items() if isinstance(v, dict)}


def _align(a: list, b: list):
    a = [t if isinstance(t, str) else repr(t) for t in a]
    b = [t if isinstance(t, str) else repr(t) for t in b]
    fw, bw = {}, {}
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        for i in range(i1, i2):
            fw[i] = (op, [j1 + (i - i1)] if op == "equal" else list(range(j1, j2)))
        for j in range(j1, j2):
            bw[j] = (op, [i1 + (j - j1)] if op == "equal" else list(range(i1, i2)))
    return a, b, fw, bw


def _flags(s) -> str:
    if s is None:
        return "-"
    f = [k for k in ("f1", "f2", "f3") if s[k]]
    if s["tier"] != "OPAQUE":
        f.append(f"tier={s['tier']}")
    return ",".join(f) or "none"


def compare_cores(capA: dict, capB: dict, recA: dict, recB: dict, log: dict) -> list:
    """One row per token in A's core and not in B's ('-') and in B's core and not in A's ('+'), with its cause."""
    ia = {(s["rid"], s["pos"]): s for s in capA["slots"]}
    ib = {(s["rid"], s["pos"]): s for s in capB["slots"]}
    cache = {}

    def al(rid):
        if rid not in cache:
            cache[rid] = _align(recA.get(rid, {}).get("transliteratedWords") or [],
                                recB.get(rid, {}).get("transliteratedWords") or [])
        return cache[rid]

    def steps(rid, before=(), after=()):
        got = sorted({f"{r['correction']}:{r['kind']}" for r in log.get(rid, [])
                      if any(t and t in r["before"] for t in before) or any(t and t in r["after"] for t in after)})
        return got or sorted({f"{r['correction']}:{r['kind']}" for r in log.get(rid, [])})

    def occurrences(cap, ty):
        return [(s["rid"], s["pos"]) for s in cap["slots"] if s["type"] == ty]

    rows = []
    for s in capA["slots"]:
        if not s["oo"]:
            continue
        rid, p = s["rid"], s["pos"]
        a, b, fw, _bw = al(rid)
        op, js = fw.get(p, ("delete", []))
        row = {"side": "-", "rid": rid, "pos_a": p, "raw_a": s["raw"], "register": s["register"], "flags_a": _flags(s)}
        if op == "equal":
            t = ib[(rid, js[0])]
            if t["oo"]:
                continue
            if t["f2"] and not s["f2"]:
                cause = "type_now_repeats"
                kept = set()
                for r, pp in occurrences(capA, s["type"]):
                    o2, j2 = al(r)[2].get(pp, ("delete", []))
                    if o2 == "equal":
                        kept.add((r, j2[0]))
                st = [f"{r}@{pp}: " + ";".join(steps(r, (), (s["raw"],)))
                      for r, pp in occurrences(capB, s["type"]) if (r, pp) not in kept]
            elif t["f1"] and not s["f1"]:
                cause, st = "now_in_repeated_ngram", []
                for bg in (t["left"], t["right"]):
                    if bg and bg["multi"]:
                        st += [f"{x['rid']}@{x['pos']}: " + ";".join(steps(x["rid"], (), (x["raw"],)))
                               for x in capB["slots"] if x["rid"] != rid and x["right"]
                               and x["right"]["types"] == bg["types"]]
            else:
                cause, st = "tier_or_structure_changed", steps(rid)
            row.update(pos_b=js[0], raw_b=t["raw"], cause=cause, flags_b=_flags(t),
                       detail=f"occ {s['occ']} -> {t['occ']}", steps=" | ".join(st))
            rows.append(row)
            continue
        new = [b[j] for j in js]
        lex = [ib[(rid, j)] for j in js if (rid, j) in ib]
        if not (recB.get(rid, {}).get("transliteratedWords") or []):
            dup = any(r["kind"] == "duplicate_record_emptied" for r in log.get(rid, []))
            cause = "record_emptied_as_duplicate" if dup else "record_emptied"
        elif lex:
            cause = "reread_replacement_in_core" if any(x["oo"] for x in lex) else "reread_or_resegmented"
        elif any(isinstance(t, str) and dmg_cats_tw(t) for t in new):
            cause = "left_universe_damage_mark"
        elif new:
            cause = "now_not_lexical"
        else:
            cause = "token_removed"
        row.update(pos_b=",".join(map(str, js)), raw_b=" ".join(new), cause=cause,
                   flags_b=",".join(_flags(x) for x in lex) or "-",
                   detail=f"in the new core: {[x['raw'] for x in lex if x['oo']]}" if lex else "",
                   steps=";".join(steps(rid, (s["raw"],), tuple(new))))
        rows.append(row)
    for t in capB["slots"]:
        if not t["oo"]:
            continue
        rid, q = t["rid"], t["pos"]
        a, b, fw, bw = al(rid)
        op, ps = bw.get(q, ("insert", []))
        row = {"side": "+", "rid": rid, "pos_b": q, "raw_b": t["raw"], "register": t["register"], "flags_b": _flags(t)}
        if op == "equal":
            s = ia[(rid, ps[0])]
            if s["oo"]:
                continue
            if s["f2"] and not t["f2"]:
                cause = "type_no_longer_repeats"
                now = set(occurrences(capB, t["type"]))
                st = []
                for r, pp in occurrences(capA, s["type"]):
                    _a, _b, fw2, _ = al(r)
                    o2, j2 = fw2.get(pp, ("delete", []))
                    if not (o2 == "equal" and (r, j2[0]) in now):
                        nt = [_b[j] for j in j2]
                        st.append(f"{r}@{pp} -> {nt}: " + ";".join(steps(r, (s["raw"],), tuple(nt))))
            elif s["f1"] and not t["f1"]:
                cause, st = "ngram_no_longer_repeated", steps(rid)
            elif s["f3"] and not t["f3"]:
                cause, st = "structure_lost", steps(rid)
            else:
                cause, st = "tier_now_opaque", steps(rid)
            row.update(pos_a=ps[0], raw_a=s["raw"], cause=cause, flags_a=_flags(s),
                       detail=f"occ {s['occ']} -> {t['occ']}", steps=" | ".join(st))
            rows.append(row)
            continue
        old = [a[i] for i in ps]
        lex = [ia[(rid, i)] for i in ps if (rid, i) in ia]
        cause = ("notation_word" if is_notation_word(t["raw"]) else
                 "new_token" if not old else "reread_or_resegmented")
        row.update(pos_a=",".join(map(str, ps)), raw_a=" ".join(old), cause=cause,
                   flags_a=",".join(_flags(x) for x in lex) or "-",
                   detail=("baseline core there: " + str([x["raw"] for x in lex if x["oo"]])) if lex else
                   "no lexical token there on the baseline",
                   steps=";".join(steps(rid, tuple(old), (t["raw"],))))
        rows.append(row)
    return rows


# ----------------------------------------------------------------------------- (c) the recipe, (d) the moved tokens

def recipe(cap: dict) -> dict:
    core = [s for s in cap["slots"] if s["oo"]]
    moved_set = set(cap["moved_type_set"])
    moved = [s for s in core if s["type"] in moved_set]
    notation = [s for s in core if is_notation_word(s["raw"])]
    allw = cap["allN"]
    res = len(core) - len(moved)
    res_x = res - sum(1 for s in notation if s["type"] not in moved_set)
    allw_x = allw - len(notation)
    return {"core_tokens": len(core), "core_types": len({s["type"] for s in core}),
            "core_by_register": dict(sorted(Counter(s["register"] for s in core).items())),
            "lexical_tokens": cap["NSLOT"], "numerals": cap["numN"], "everything_written": allw,
            "oo_moved": len(moved), "oo_moved_by_type": dict(sorted(Counter(s["type"] for s in moved).items())),
            "residue": res, "residue_pct": round(100.0 * res / allw, 2), "criterion_met": 100.0 * res / allw < 5,
            "printed_residue": cap["oo_remaining"], "printed_pct": round(100.0 * cap["oo_remaining"] / allw, 2),
            "notation_words": len(notation),
            "without_notation_numerator": {"residue": res_x, "residue_pct": round(100.0 * res_x / allw, 2),
                                           "criterion_met": 100.0 * res_x / allw < 5},
            "without_notation_both": {"residue": res_x, "everything_written": allw_x,
                                      "residue_pct": round(100.0 * res_x / allw_x, 2),
                                      "criterion_met": 100.0 * res_x / allw_x < 5}}


def moved_fate(capA: dict, capB: dict, recA: dict, recB: dict) -> dict:
    """The core tokens that R572 moves (oo_moved) on A, and where each stands on B."""
    ib = {(s["rid"], s["pos"]): s for s in capB["slots"]}
    msa, msb = set(capA["moved_type_set"]), set(capB["moved_type_set"])
    rows, reached = [], set()
    for s in capA["slots"]:
        if not (s["oo"] and s["type"] in msa):
            continue
        a, b, fw, _ = _align(recA[s["rid"]].get("transliteratedWords") or [],
                             recB[s["rid"]].get("transliteratedWords") or [])
        op, js = fw.get(s["pos"], ("delete", []))
        there = [ib.get((s["rid"], j)) for j in js]
        reached.update((s["rid"], j) for j, x in zip(js, there) if x and x["oo"] and x["type"] in msb)
        rows.append({"rid": s["rid"], "type": s["type"], "family": ("FAM309" if s["type"] in capA["fam309"] else
                                                                    "FAM815" if s["type"] in capA["fam815"] else
                                                                    "other move"),
                     "now": [b[j] for j in js],
                     "in_current_core": [x["raw"] for x in there if x and x["oo"]],
                     "moved_on_current": [x["raw"] for x in there if x and x["oo"] and x["type"] in msb],
                     "type_named_on_current": s["type"] in {x["type"] for x in capB["slots"]}})
    lost = [r for r in rows if not r["moved_on_current"]]
    new_b = [{"rid": x["rid"], "type": x["type"], "raw": x["raw"]} for x in capB["slots"]
             if x["oo"] and x["type"] in msb and (x["rid"], x["pos"]) not in reached]
    return {"moved_a": len(rows), "moved_b": capB["oo_moved"], "not_moved_on_current": len(lost), "tokens": rows,
            "moved_on_current_and_no_moved_token_of_the_baseline": new_b,
            "balances": capB["oo_moved"] == len(rows) - len(lost) + len(new_b)}


# ----------------------------------------------------------------------------- (e) the claim quantities not computed

CONSTANTS = [
    {"claims": ["C13"], "quantities": ["residue", "residue_pct"], "kind": "baseline constant",
     "file": "analysis/r572_coverage_v3.py",
     "lines": {1957: "oo_remaining = 228 - oo_moved",
               1976: "(oo_remaining, 100.0 * 228 / allN, 100.0 * oo_remaining / allN))"},
     "note": "the baseline's core of 228, hard-coded; oo_moved and allN are counted on the corpus read"},
    {"claims": ["C10"], "quantities": ["types", "read", "func", "opaque"], "kind": "baseline constant",
     "file": "analysis/r572_coverage_v3.py", "lines": {1726: "n = 1237",
                                                       1736: '("TYPE", n, tcv3["READ"], pct(tcv3["READ"], n),'},
     "note": "the printed N and the denominator of the three shares (R712 D1 recomputes them)"},
    {"claims": ["C11"], "quantities": ["tokens", "read", "func", "opaque"], "kind": "baseline constant",
     "file": "analysis/r572_coverage_v3.py", "lines": {1727: "k = 3591",
                                                       1742: '("TOKEN(lex)", k, kcv3["READ"], pct(kcv3["READ"], k),'},
     "note": "the printed N and the denominator of the three shares (R712 D1)"},
    {"claims": ["C14"], "quantities": ["ceiling_types_pct", "ceiling_tokens_pct"], "kind": "baseline constant",
     "file": "analysis/r572_coverage_v3.py", "lines": {2016: "(1237 - f1_3 - f2_3, pct(1237 - f1_3 - f2_3, 1237),",
                                                       2017: "pct(3591 - floor_tok3, 3591)))"},
     "note": "counts of the corpus read against the baseline's universe (R712 D2 for the type count)"},
    {"claims": ["C12"], "quantities": ["share", "read_signs_pct"], "kind": "literal line",
     "file": "analysis/r572_coverage_v3.py",
     "lines": {1076: 'w("    SIGNS  291 = 120 READ (41.2%) / 86 FUNC / 85 OPAQUE; READ signs carry 85.8% of occ")'},
     "note": "the header's restated v2 line, matched by both of C12's patterns before the computed lines (R712 D8)"},
    {"claims": ["C05"], "quantities": ["label"], "kind": "literal label", "file": "analysis/r489_robustness_audit.py",
     "lines": {1685: '"FRAGILE / SMALL-N"))'}, "note": "summary table"},
    {"claims": ["C06"], "quantities": ["C", "label"], "kind": "literal value and label",
     "file": "analysis/r489_robustness_audit.py",
     "lines": {1687: '% ("Libation order C", "1.000 [no inversions]", "ROBUST-VALUE / SMALL-N"))'},
     "note": "the point is the literal 1.000, not target 2's computed C"},
    {"claims": ["C07"], "quantities": ["label"], "kind": "literal label", "file": "analysis/r489_robustness_audit.py",
     "lines": {1690: '"ROBUST"))'}, "note": "summary table"},
    {"claims": ["C08"], "quantities": ["label"], "kind": "literal label", "file": "analysis/r489_robustness_audit.py",
     "lines": {1700: '"ROBUST"))'}, "note": "summary table"},
    {"claims": ["C09"], "quantities": ["label"], "kind": "literal label", "file": "analysis/r489_robustness_audit.py",
     "lines": {1703: '"FRAGILE / WIDE"))'}, "note": "summary table"},
    {"claims": ["C20"], "quantities": ["label"], "kind": "literal label",
     "file": "analysis/r522_calendar_temporal_test.py",
     "lines": {567: 'emit("VERDICT: NULL.  No calendar, no month-list, no year/dating formula, no")'},
     "note": "unconditional"},
    {"claims": ["C24"], "quantities": ["label"], "kind": "literal label",
     "file": "analysis/r558_kiro_debtor_prosopography.py",
     "lines": {1635: 'wpar("VERDICT (e): NO cross-document individual tracking.  The strict "'},
     "note": "unconditional (the count inside the paragraph is computed)"},
]
CLAIMS_COMPUTED = ["C01", "C02", "C03", "C04", "C15", "C16", "C18", "C22", "C23", "C25", "C26", "C28", "C29", "C30"]
CLAIMS_NOT_READ = ["C17", "C19", "C21", "C27"]     # their printing lines were read, not their computation


def check_constants() -> list:
    """Each listed source line as the script file has it now (stripped), and whether it is the recorded text."""
    out = []
    for c in CONSTANTS:
        lines = (ROOT / c["file"]).read_text(encoding="utf-8").splitlines()
        for n, want in c["lines"].items():
            got = lines[n - 1].strip() if n <= len(lines) else None
            out.append({"claims": c["claims"], "file": c["file"], "line": n, "text": want, "matches": got == want})
    return out


# ----------------------------------------------------------------------------- (f) R552

R552_HISTORY = [   # recorded by R742 from R712's run cache: layer, commit, label, KH and REST corrected, REST - KH
    ("baseline", "", "UNCHANGED", 3936.5, 4044.1, 107.6), ("R710", "9e5748d", "ORDER MOVES", 4847.4, 4270.6, -576.8),
    ("R716", "c2917e3", "ORDER MOVES", 4853.3, 4270.6, -582.7),
    ("R717", "9e5e1dd", "ORDER MOVES", 4853.3, 4272.9, -580.4),
    ("R728", "d403e43", "ORDER MOVES", 4853.3, 4301.9, -551.4),
    ("R729", "0cfb0d2", "ORDER MOVES", 4866.1, 4301.9, -564.2),
    ("R730", "b5a7447", "ORDER MOVES", 4847.5, 4301.2, -546.3), ("R731", "6503f70", "UNCHANGED", 4682.1, 5021.3, 339.2),
    ("R732", "394ce85", "ORDER MOVES", 4695.1, 4622.4, -72.7), ("R734", "fc75ce4", "UNCHANGED", 4672.0, 4743.3, 71.3),
    ("R735", "ed63cae", "UNCHANGED", 4672.0, 4712.6, 40.6), ("R737", "c34e41e", "UNCHANGED", 4672.0, 4712.6, 40.6),
    ("R738", "9f71f1f", "UNCHANGED", 4688.1, 4712.6, 24.5), ("R740", "8effb49", "UNCHANGED", 4688.1, 4712.6, 24.5),
    ("R741", "8202301", "ORDER MOVES", 4688.1, 4609.0, -79.1),
]
R552_CHANGES = [   # recorded: what moves the label at each change of side, and how it was established
    {"change": "baseline -> R710", "moved_by": "Khania's records as a group (74 records); no single record",
     "how": "group split (Khania's changed records onto the baseline: margin -803.3) and 74 single-record splits "
            "(largest -29.9 each: KH 47, KH 79+89, KH 85, KH 99; sum of singles -661.3 against the group's -910.9)"},
    {"change": "R730 -> R731", "moved_by": "TY 2 alone: R731's revised step H withholds three edge marks",
     "how": "group split (REST's 44 records, +720.1) and single-record splits (TY 2 +690.3, it alone moves the label)"},
    {"change": "R731 -> R732", "moved_by": "TY 2 alone: R732's step G4 sets the *309-family logograms apart",
     "how": "group split (REST's 31 records, -398.9) and single-record splits (TY 2 -400.1)"},
    {"change": "R732 -> R734", "moved_by": "PE Wy 5 alone: R734's step G5 empties it as PE Zg 5's duplicate",
     "how": "group split (REST's 9 records, +120.9) and single-record splits (PE Wy 5 +120.9)"},
    {"change": "R740 -> R741", "moved_by": "the Petras pair PE Wy 5 / PE Zg 5 (R741's step G10)",
     "how": "R741's split of step G10 (the Petras pair alone: REST 4609.0, ORDER MOVES; the six other records: "
            "4712.6, UNCHANGED)"},
]
R552_SPLITS_METHOD = ("test layers that take the named records from the later layer onto the earlier one (every field "
                      "but 'r710'), R552 run on each through R712's sandbox; R742's work runs, not committed")


def r552_values(text: str | None) -> dict | None:
    if not text or "(i) ARCHIVE SIZE ORDER" not in text:
        return None
    sec = text.split("(i) ARCHIVE SIZE ORDER", 1)[1].split("(ii)", 1)[0]
    obs = re.search(r712.D7_OBSERVED, sec, re.M)
    cor = re.search(r712.D7_CORRECTED, sec)
    m = {a: re.search(r712.D7_ROW.format(a=a), sec, re.M) for a in ("KH", "REST")}
    close = re.search(r712.D7_CLOSING, text)
    kh, rest = float(m["KH"].group(2)), float(m["REST"].group(2))
    return {"observed_order": obs.group(1), "corrected_order": cor.group(1), "label": cor.group(2),
            "closing": close.group(1) if close else None, "KH": kh, "REST": rest, "margin": round(rest - kh, 1),
            "leader_moves": [f"{a}: {b}" for a, b in re.findall(r712.D7_LEADER, text, re.M)]}


def _cached(stem: str, corpus: Path, tag: str) -> Path | None:
    key = r712.run_key(stem, corpus, {})
    for base in (r712.RUNS_DIR, RUNS_DIR):
        d = base / f"{stem}__{tag}__{key}"
        if (d / "manifest.json").exists():
            return d
    return None


def r552_run(corpus: Path, tag: str) -> Path:
    d = _cached(S552, corpus, tag)
    if d:
        return d
    real = r712.RUNS_DIR
    r712.RUNS_DIR = RUNS_DIR                          # a new run goes into this round's cache, not R712's
    try:
        got = r712.run_batch([(S552, tag, corpus, {})])
    finally:
        r712.RUNS_DIR = real
    return Path(got[(S552, tag)]["dir"])


def _results(d: Path | None, stem: str) -> str | None:
    p = d / "files" / "analysis" / f"{stem}_results.txt" if d else None
    return p.read_text(encoding="utf-8", errors="replace") if p and p.exists() else None


def r552_history() -> list:
    """The recorded history, each row recomputed from a cached run where R712's or this round's cache holds the run of
    that commit's layer (git show of the committed layer, R712's run key), else 'recorded, not recomputed'."""
    out = []
    for layer, commit, label, kh, rest, margin in R552_HISTORY:
        row = {"layer": layer, "commit": commit, "label": label, "KH": kh, "REST": rest, "margin": margin}
        vals = None
        try:
            if layer == "baseline":
                vals = r552_values(_results(_cached(S552, BASELINE, "baseline"), S552))
            else:
                blob = subprocess.run(["git", "show", f"{commit}:data/corpus_current/linear_a_current.json"],
                                      capture_output=True, cwd=str(ROOT), check=True).stdout
                tmp = RUNS_DIR / "layers" / f"{commit}.json"
                tmp.parent.mkdir(parents=True, exist_ok=True)
                if not tmp.exists():
                    tmp.write_bytes(blob)
                vals = r552_values(_results(_cached(S552, tmp, "current"), S552))
        except (OSError, subprocess.CalledProcessError):
            vals = None
        if vals is None:
            row["status"] = "recorded, not recomputed"
        else:
            same = (vals["label"], vals["KH"], vals["REST"], vals["margin"]) == (label, kh, rest, margin)
            row["status"] = "recomputed, agrees" if same else "recomputed, DIFFERS"
            row["recomputed"] = {k: vals[k] for k in ("label", "KH", "REST", "margin", "corrected_order",
                                                      "observed_order", "leader_moves")}
        out.append(row)
    return out


def r552_ends(hist: list) -> dict:
    """Over the rows of the history that a cached run recomputes: the corrected orders found, whether Haghia Triada
    and Malia stand first and second and Zakros and Phaistos last on each of them, the observed orders found, and
    the layers on which R552 prints a leading commodity as moved (its lines '[LEADER MOVES: ...]')."""
    rec = [h for h in hist if "recomputed" in h]
    orders = [h["recomputed"]["corrected_order"] for h in rec]
    return {"recomputed_layers": len(orders), "of": len(hist), "orders": dict(sorted(Counter(orders).items())),
            "ht_ma_first_za_ph_last_on_each": bool(orders) and all(
                o.split(" > ")[:2] == ["HT", "MA"] and o.split(" > ")[-2:] == ["ZA", "PH"] for o in orders),
            "observed_orders": dict(sorted(Counter(h["recomputed"].get("observed_order") for h in rec).items(),
                                           key=lambda kv: str(kv[0]))),
            "leader_moves_on": {h["layer"]: h["recomputed"]["leader_moves"] for h in rec
                                if h["recomputed"].get("leader_moves")}}


# R552's closing statement 3, printed on every corpus whatever its own Section 6(ii) finds (its lines '[LEADER MOVES]')
R552_LITERALS = {"file": "analysis/r552_survivorship_corrected_economy.py", "lines": {
    1763: 'w("  3. COMPARATIVE STATEMENTS.  Leading commodity per archive, the KH")',
    1764: 'w("     VIR+CYP signature, the ZA wine-over-grain lead, and the r529")',
    1765: 'w("     ladder ends are all correction-stable; the only ladder movements")'}}


# ----------------------------------------------------------------------------- (g) the sign tally

def read_anew(new: list, gone: list, carriers_b: dict, carriers_c: dict) -> dict:
    """The new sign names written with '+' that are a complex sign read anew, not a name new by notation alone
    ({new name: the baseline's name}): a baseline name written with '+' that is gone stood in one of the name's
    records, has as many parts, and shares a part in the same place (*307+*307 for *307+*387 in the same three
    records). A carrier is 'record token'."""
    def records(carriers, name):
        return {c.split(" ")[0] for c in carriers.get(name, {})}
    old = [(g, records(carriers_b, g)) for g in gone if "+" in g and "[?]" not in g]
    out = {}
    for n in new:
        if "+" not in n or "[?]" in n:
            continue
        parts, recs = n.split("+"), records(carriers_c, n)
        hit = sorted(g for g, gr in old if gr & recs and len(g.split("+")) == len(parts)
                     and any(a == b for a, b in zip(g.split("+"), parts)))
        if hit:
            out[n] = hit[0]
    return out


def sign_examination(sb: dict, sc: dict) -> dict:
    ub, uc = sb["signs"], sc["signs"]

    def share(u, skip=()):
        occ = Counter()
        for name, v in u.items():
            if name not in skip:
                occ[v["tier"]] += v["occ"]
        tot = sum(occ.values())
        return {"signs": sum(1 for n in u if n not in skip), "occurrences": tot, "by_tier": dict(sorted(occ.items())),
                "read_share_pct": round(100.0 * occ["READ"] / tot, 1) if tot else None,
                "read_share_unrounded": 100.0 * occ["READ"] / tot if tot else None}

    new = sorted(set(uc) - set(ub))
    gone = sorted(set(ub) - set(uc))
    new_rows = [{"sign": n, **uc[n], "notation": notation_sign(n),
                 "carriers": sorted(sc["carriers"].get(n, {}))[:6]} for n in new]
    gone_rows = [{"sign": n, **ub[n], "carriers": sorted(sb["carriers"].get(n, {}))[:6]} for n in gone]
    anew = read_anew(new, gone, sb["carriers"], sc["carriers"])
    aside = [r["sign"] for r in new_rows if r["notation"] and r["sign"] not in anew]
    tiers = {k: dict(sorted(Counter(v["tier"] for v in u.values()).items()))
             for k, u in (("baseline", ub), ("current", uc))}
    return {"baseline": share(ub), "current": share(uc), "signs_by_tier": tiers,
            "current_without_notation_signs": share(uc, set(aside)), "set_aside": aside,
            "written_with_plus_or_lost_sign": [r["sign"] for r in new_rows if r["notation"]], "read_anew": anew,
            "new_signs": new_rows, "gone_signs": gone_rows,
            "walk": {w: {"pieces_by_class": s["pieces_by_class"], "lost_sign_piece": s["lost_sign_piece"],
                         "pieces_not_counted_with_notation": s["pieces_not_counted"],
                         "tokens_dropped_by_damage": s["tokens_dropped_by_damage"]}
                     for w, s in (("baseline", sb), ("current", sc))}}


# ----------------------------------------------------------------------------- (h) on how many documents C16 hangs

S458 = "r458_diachronic_axis"
R741_SHA = "c0fa041d"
# R458's register rule and strata (verbatim from r458_diachronic_axis.py, lines 198-218 and 413-414; a test compares)
ADMIN_KEYS = ('tablet', 'roundel', 'lames', 'sided bar', 'label', 'inked')
SEAL_KEYS = ('nodule', 'noduli', 'nodulus', 'sealing')
CULT_KEYS = ('libation', 'stone vessel', 'stone vase', 'pithos', 'altar',
             'stone table', 'libation table', 'ladle', 'plaster',
             'stone object', 'clay vessel', 'metal object', 'architecture',
             'graffito', 'ivory', 'loom weight', 'triton')


def register_of(rec: dict) -> str:
    sup = (rec.get('support') or '').strip().lower()
    if not sup:
        return 'OTHER'
    if any(k in sup for k in SEAL_KEYS):
        return 'SEAL'
    if any(k in sup for k in ADMIN_KEYS):
        return 'ADMIN'
    if any(k in sup for k in CULT_KEYS):
        return 'CULT'
    return 'OTHER'


EARLY_SITES = {'Phaistos', 'Petras'}
LATE_SITES = {'Haghia Triada', 'Zakros', 'Khania'}

# the facts of R458 that the results cite and no run gives, each checked against the script file (as CONSTANTS)
R458_FACTS = {"file": "analysis/r458_diachronic_axis.py", "lines": {
    88: "SEED = 458",
    89: "N_PERM = 10000",
    413: "EARLY_SITES = {'Phaistos', 'Petras'}",
    414: "LATE_SITES = {'Haghia Triada', 'Zakros', 'Khania'}",
    418: "LATE_CTX = {'LMIB'}        # LMIA is transitional & tiny; treat separately",
    1019: 'return "DRIFT" if p < 0.01 else ("weak" if p < 0.05 else "FLAT/null")'}}
# the literal sentences of R458's reading that speak of this p: printed under any label, 'weak' included
R458_READING = {"file": "analysis/r458_diachronic_axis.py", "lines": {
    1035: 'A("   * COMMODITY mix:  the asymptotic chi2 \'DRIFT\' is a STATISTICAL ARTIFACT")',
    1037: 'A("     The honest permutation null is NON-significant; and two contemporary")',
    1038: 'A("     late sites differ MORE than early-vs-late. Commodity \'drift\' = PLACE +")',
    1039: 'A("     small-sample noise, NOT a diachronic trend.  ==> NULL (corpus too thin).")'}}
H_EARLY = r"TABLET-only ADMIN subset:\s+EARLY=(\d+)\s+LATE=(\d+)"
H_MIX = r"EARLY\(PH\+PE\)\s+\(n_comm=\s*(\d+)\):"
# three more literals, in R458's table itself (the labels and the numbers beside them are computed): the words NO and
# PARTLY of its two rows 'survives place test?', and the detail of its row on the KU-RO presence rate, which is the
# baseline's (1 of 49 early tablets, 32 of 311 late) and is printed on every corpus
R458_TABLE_LITERALS = {"file": "analysis/r458_diachronic_axis.py", "lines": {
    1027: 'A(f"     -> survives place test?    | NO            | HT-vs-KH chi2={chi_htkh:.0f} >> EARLY-vs-LATE '
          'chi2={chi_el:.0f}")',
    1030: 'A(f"  B. KU-RO presence rate (tab)  | {verdict(kp):<13} | rate 2.0% E vs 10.3% L, perm p~0.10 (NS)")',
    1032: 'A(f"     -> survives place test?    | PARTLY        | HT-vs-KH KS D={dd:.3f} p={fmt_p(pp_)} (late sites '
          'also differ)")'}}
# the other rows of R458's table and the KU-RO presence that it computes above the table (its section B1)
H_ROWS = {"opener": r"B\. opener vocab \(tablet\)\s+\|\s*(\S+)\s*\|\s*chi2=\S+ dof=\d+ p=(\S+)",
          "closer": r"B\. closer vocab \(tablet\)\s+\|\s*(\S+)\s*\|\s*chi2=\S+ dof=\d+ p=(\S+)",
          "kuro_presence": r"B\. KU-RO presence rate \(tab\)\s+\|\s*(\S+)\s*\|",
          "divider": r"B\. divider density \(tablet\)\s+\|\s*(\S+)\s*\|\s*KS D=(\S+) p=(\S+)"}
H_KURO = (r"EARLY-tablet\s+tablets=\s*(\d+)\s+with-KU-RO=\s*(\d+)[^\n]*\n\s*LATE-tablet\s+tablets=\s*(\d+)\s+"
          r"with-KU-RO=\s*(\d+)[^\n]*\n\s*EARLY-LATE KU-RO-presence rate diff = \S+ pp\s+z=\S+\s+p=(\S+)")
H_DIVIDER_PLACE = r"\|\s*PARTLY\s*\|\s*HT-vs-KH KS D=(\S+) p=(\S+)"


R458_SEED, R458_N_PERM, MC_LINE = 458, 10000, 0.05      # R458's lines 88-89 (R458_FACTS); the line of its label 'weak'
MC_N, MC_SEED = 400000, 742                              # this round's repetition of R458's commodity test (post hoc)


def mc_standard_error(p: float = MC_LINE, n: int = R458_N_PERM) -> float:
    """The standard error of a permutation p that is estimated from n random permutations, where the true p is `p`."""
    return math.sqrt(p * (1.0 - p) / n)


def perm_count(labelled: list, stat, obs: float, n_perm: int, seed: int) -> int:
    """R458's permutation loop (its perm_test, lines 495-516), counting only: the labels of `labelled` ((label,
    record) pairs) are shuffled in place n_perm times from one random.Random(seed); the count is of the shuffles
    whose statistic reaches the observed one in absolute value, less 1e-12. R458's p is (count + 1) / (n_perm + 1)."""
    labels = [lab for lab, _ in labelled]
    recs = [r for _, r in labelled]
    rng = random.Random(seed)
    ge = 0
    for _ in range(n_perm):
        rng.shuffle(labels)
        if abs(stat(list(zip(labels, recs)))) >= abs(obs) - 1e-12:
            ge += 1
    return ge


def _precision_cli(corpus: str, outdir: str, dump: str) -> None:
    """Subprocess entry: R458 through R712's sandbox with the return of its perm_test traced. Where the statistic is
    the commodity chi2 of its table (comm_chi2_stat), R458's own loop (perm_count()) is repeated on R458's own pool
    and statistic: once with R458's seed and number of permutations (a control: it must give R458's p), once with
    MC_N permutations at MC_SEED."""
    target = os.path.normcase(os.path.realpath(ROOT / "analysis" / f"{S458}.py"))
    got = {}

    def count(L, n_perm, seed):
        return perm_count(L["labelled"], L["stat_fn"], L["obs"], n_perm, seed)

    def local(frame, event, arg):
        if event == "return" and arg is not None and "p" not in got and "error" not in got:
            L = frame.f_locals
            if getattr(L.get("stat_fn"), "__name__", "") == "comm_chi2_stat":
                sys.settrace(None)
                try:
                    same = (count(L, L["n_perm"], L["seed"]) + 1) / (L["n_perm"] + 1)
                    ge = count(L, MC_N, MC_SEED)
                    got.update(pool=len(L["labelled"]), early=sum(1 for lab, _ in L["labelled"] if lab == "EARLY"),
                               p_r458=arg[3], n_perm_r458=L["n_perm"], seed_r458=L["seed"],
                               loop_gives_r458s_p=same == arg[3], n_perm=MC_N, seed=MC_SEED, exceed=ge,
                               p=(ge + 1) / (MC_N + 1))
                except BaseException:  # noqa: BLE001 -- recorded in the dump
                    import traceback
                    got["error"] = traceback.format_exc()
                sys.settrace(glob)
        return local

    def glob(frame, event, arg):
        if frame.f_code.co_name == "perm_test" and \
                os.path.normcase(os.path.realpath(frame.f_code.co_filename)) == target:
            frame.f_trace_lines = False
            return local
        return None

    sys.settrace(glob)
    r712._sandbox_cli(str(ROOT / "analysis" / f"{S458}.py"), corpus, outdir, None)
    sys.settrace(None)
    if "p" not in got and "error" not in got:
        got["error"] = "the return of the commodity test was not seen"
    with _REAL_OPEN(dump, "w", encoding="utf-8") as fh:
        json.dump(got, fh)


def precision(corpus: Path, tag: str) -> dict:
    """R458's commodity test on `corpus` with MC_N permutations (_precision_cli; cached in RUNS_DIR by R712's run key,
    the two numbers and the text of the entry)."""
    src = inspect.getsource(_precision_cli) + inspect.getsource(perm_count)
    key = hashlib.sha256(f"{r712.run_key(S458, corpus, {})}|{MC_N}|{MC_SEED}|{src}".encode("utf-8")).hexdigest()[:20]
    d = RUNS_DIR / f"precision_{S458}__{tag}__{key}"
    dump = d / "precision.json"
    if not dump.exists():
        d.mkdir(parents=True, exist_ok=True)
        env = dict(os.environ, PYTHONHASHSEED=r712.HASH_SEED)
        p = subprocess.run([sys.executable, "-X", "utf8", str(Path(__file__).resolve()), "--precision", str(corpus),
                            str(d), str(dump)], cwd=str(ROOT), env=env, capture_output=True)
        if not dump.exists():
            raise RuntimeError(f"precision run on {tag} failed: {p.stderr.decode('utf-8', 'replace')[-2000:]}")
    out = json.loads(dump.read_text(encoding="utf-8"))
    if out.get("error"):
        raise RuntimeError(f"precision run on {tag}: {out['error'][-2000:]}")
    return out


def r458_label(p: float) -> str:
    """R458's rule (its line 1019)."""
    return "DRIFT" if p < 0.01 else ("weak" if p < 0.05 else "FLAT/null")


def early_tablet(rec: dict) -> bool:
    """R458's EARLY tablet: site in EARLY_SITES (stripped), register ADMIN, 'tablet' in the support (its lines 413,
    440-442, 599)."""
    return ((rec.get("site") or "").strip() in EARLY_SITES and register_of(rec) == "ADMIN"
            and "tablet" in ((rec.get("support") or "").strip() or "(none)").lower())


def check_lines(table: dict) -> list:
    lines = (ROOT / table["file"]).read_text(encoding="utf-8").splitlines()
    return [{"file": table["file"], "line": n, "text": t, "matches": n <= len(lines) and lines[n - 1].strip() == t}
            for n, t in table["lines"].items()]


def r458_values(text: str | None) -> dict:
    c16 = next(c for c in r712.CLAIMS if c["id"] == "C16")
    v = r712.values(c16, text)
    m, x = re.search(H_EARLY, text or ""), re.search(H_MIX, text or "")
    v.update(early_tablets=int(m.group(1)) if m else None, late_tablets=int(m.group(2)) if m else None,
             early_commodity_signs=int(x.group(1)) if x else None)
    return v


def r458_other_rows(text: str) -> dict:
    """The rows of R458's table other than the commodity mix, as a run prints them: each label (R458's rule, its line
    1019, on a p that it computes) with the numbers beside it; the KU-RO presence that R458 computes above the table
    ([with KU-RO, tablets] early and late, and the p of their difference: the detail that the table prints for that
    row is a literal, R458_TABLE_LITERALS); and the divider density of HT against Khania. None where a line is not
    found."""
    out = {}
    for name, rx in H_ROWS.items():
        m = re.search(rx, text)
        out[name] = list(m.groups()) if m else None
    m = re.search(H_KURO, text)
    out["kuro_presence_computed"] = {"early": [int(m.group(2)), int(m.group(1))],
                                     "late": [int(m.group(4)), int(m.group(3))], "p": float(m.group(5))} if m else None
    m = re.search(H_DIVIDER_PLACE, text)
    out["divider_ht_vs_kh"] = {"ks_d": float(m.group(1)), "p": float(m.group(2))} if m else None
    return out


def r741_layer() -> Path:
    """R741's layer: R710's build(with_r742=False), serialised as R710 writes it, sha256 asserted (cached)."""
    p = RUNS_DIR / "layers_h" / "r741.json"
    if not (p.exists() and hashlib.sha256(p.read_bytes()).hexdigest().startswith(R741_SHA)):
        spec = importlib.util.spec_from_file_location("r710_for_r742", ROOT / "analysis" / "r710_current_corpus.py")
        r710 = importlib.util.module_from_spec(spec)
        sys.modules["r710_for_r742"] = r710
        spec.loader.exec_module(r710)
        text = json.dumps(r710.build(with_r742=False)[1], ensure_ascii=False, indent=0) + "\n"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(text.encode("utf-8"))
    assert hashlib.sha256(p.read_bytes()).hexdigest().startswith(R741_SHA), "R741's layer is not c0fa041d..."
    return p


_ERRATA = {}


def _errata():
    """R742's errata module (step G11), imported once."""
    if "mod" not in _ERRATA:
        spec = importlib.util.spec_from_file_location("r742m_for_r742", ROOT / "analysis" / "r742_metadata_errata.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules["r742m_for_r742"] = mod
        spec.loader.exec_module(mod)
        _ERRATA["mod"] = mod
    return _ERRATA["mod"]


def petras_dates() -> list:
    """What the first edition of the Petras inscriptions says of their date, from the errata module's PETRAS_DATES
    (source, page, quotation); a statement of the sources, cited beside R458's design and concluding nothing."""
    return [{"source": s, "page": p, "quotation": q} for s, p, q in getattr(_errata(), "PETRAS_DATES", ())]


def g11_supports() -> dict:
    """R742-05 and R742-06 from the errata module's own rows: record -> [(field, old, new)]."""
    mod = _errata()
    return {rid: [(f, old, new) for _k, f, old, new, _ref in row["metadata"]]
            for rid, row in mod.TEXT.items() if {"R742-05", "R742-06"} & set(row["changes"])}


def c16_examination() -> dict:
    """Part (h): R458 through R712's sandbox on test layers of three corpora (cached in RUNS_DIR)."""
    corpora = {"baseline": BASELINE, "r741": r741_layer(), "current": CURRENT}
    jobs, plan, paths = [], {}, {}
    work = RUNS_DIR / "layers_h"

    def layer(cname: str, variant: str, data: dict) -> None:
        p = work / cname / f"{re.sub(r'[^A-Za-z0-9_+-]', '_', variant)}.json"
        p.parent.mkdir(parents=True, exist_ok=True)
        text = json.dumps(data, ensure_ascii=False, indent=0) + "\n"
        if not (p.exists() and p.read_text(encoding="utf-8") == text):
            p.write_text(text, encoding="utf-8", newline="\n")
        tag = f"h_{cname}_{p.stem}"
        jobs.append((S458, tag, p, {}))
        plan[(cname, variant)] = tag
        paths[(cname, variant)] = p

    facts = {}
    for cname, path in corpora.items():
        raw = json.loads(path.read_text(encoding="utf-8"))
        recs = {r: v for r, v in raw.items() if isinstance(v, dict)}
        early = [r for r, v in recs.items() if early_tablet(v)]
        neutral = next(r for r, v in recs.items() if register_of(v) == "CULT"
                       and (v.get("site") or "").strip() not in EARLY_SITES | LATE_SITES)
        facts[cname] = {"early_tablets": early, "neutral_record": neutral}
        jobs.append((S458, f"h_{cname}_base", path, {}))
        plan[(cname, "base")] = f"h_{cname}_base"
        paths[(cname, "base")] = path
        for rid in early:
            layer(cname, f"without {rid}", {k: v for k, v in raw.items() if k != rid})
        for site in sorted(EARLY_SITES):
            layer(cname, f"without site {site}",
                  {k: v for k, v in raw.items() if not (isinstance(v, dict) and (v.get("site") or "").strip() == site)})
        layer(cname, f"control without {neutral}", {k: v for k, v in raw.items() if k != neutral})
        layer(cname, "control without every early tablet", {k: v for k, v in raw.items() if k not in set(early)})
        if cname == "r741":
            for rid, changes in g11_supports().items():
                data = json.loads(json.dumps(raw))
                for field, old, new in changes:
                    assert data[rid][field] == old, (rid, field, data[rid][field], old)
                    data[rid][field] = new
                layer(cname, f"only {rid} {'/'.join(f'{f} {n}' for f, _o, n in changes)}", data)
    real, par = r712.RUNS_DIR, r712.PARALLEL
    r712.RUNS_DIR, r712.PARALLEL = RUNS_DIR, 4             # these runs go into this round's cache, not R712's
    try:
        got = r712.run_batch(jobs)
    finally:
        r712.RUNS_DIR, r712.PARALLEL = real, par
    out = {}
    for cname, path in corpora.items():
        rows = {v: {**r458_values(r712.results_text(got[(S458, tag)], S458)),
                    "error": (got[(S458, tag)].get("error") or "")[-300:] or None}
                for (c, v), tag in plan.items() if c == cname}
        base = rows["base"]
        q = ("place_chi2", "time_chi2", "time_perm_p", "label")
        left = {v[len("without "):]: r for v, r in rows.items() if v.startswith("without ") and "site" not in v}
        r712_run = r712.RUNS_DIR / f"{S458}__{'baseline' if cname == 'baseline' else 'current'}__" \
            f"{r712.run_key(S458, path, {})}" / "files" / "analysis" / f"{S458}_results.txt"
        mine = Path(got[(S458, plan[(cname, 'base')])]["dir"]) / "files" / "analysis" / f"{S458}_results.txt"
        neutral = rows[f"control without {facts[cname]['neutral_record']}"]
        out[cname] = {
            "corpus": rel(path) if cname != "r741" else "R710 build(with_r742=False)",
            "sha256": r712.sha256(path), "base": base, "rows": rows,
            "other_rows": r458_other_rows(mine.read_text(encoding="utf-8", errors="replace")),
            "early_tablets_by_r458s_predicates": len(facts[cname]["early_tablets"]),
            "label_changes_without": sorted(r for r, x in left.items() if x["label"] != base["label"]),
            "p_moves_label_stays_without": sorted(r for r, x in left.items() if x["label"] == base["label"]
                                                  and x["time_perm_p"] != base["time_perm_p"]),
            "nothing_moves_without": sum(1 for x in left.values() if all(x[k] == base[k] for k in q)),
            "within_two_standard_errors_of_the_line": sorted(
                v for v, r in rows.items() if r["time_perm_p"] is not None and not v.startswith("control ")
                and abs(r["time_perm_p"] - MC_LINE) < 2 * mc_standard_error()),
            "controls": {
                "early_count_is_r458s": len(facts[cname]["early_tablets"]) == base["early_tablets"],
                "base_identical_to_r712_run": (mine.read_bytes() == r712_run.read_bytes())
                if r712_run.exists() else None,
                "neutral_record": facts[cname]["neutral_record"],
                "neutral_record_moves_nothing": all(neutral[k] == base[k] for k in q),
                "every_early_tablet_out_empties_the_stratum": (
                    rows["control without every early tablet"]["early_tablets"] == 0
                    or rows["control without every early tablet"]["early_commodity_signs"] in (0, None)
                    or rows["control without every early tablet"]["error"] is not None),
                "every_early_tablet_out": {k: rows["control without every early tablet"][k]
                                           for k in ("early_tablets", "early_commodity_signs", "time_perm_p",
                                                     "label", "error")}}}
    # the precision of R458's p: each corpus's own row, R742's two supports alone, every row near the line
    want = [(c, v) for c in out for v in out[c]["rows"]
            if v == "base" or v.startswith("only ") or v in out[c]["within_two_standard_errors_of_the_line"]]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        runs = list(pool.map(lambda cv: precision(paths[cv], plan[cv]), want))
    for c in out:
        out[c]["precision"] = {}
    for (c, v), g in zip(want, runs):
        se = mc_standard_error(g["p"], g["n_perm"])
        out[c]["precision"][v] = {**g, "standard_error": round(se, 5), "label": r458_label(g["p"]),
                                  "on_the_line": abs(g["p"] - MC_LINE) < 2 * se,
                                  "agrees_with_the_row": round(g["p_r458"], 4) == out[c]["rows"][v]["time_perm_p"]}
    return out


# ----------------------------------------------------------------------------- main

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line, flush=True)


def main() -> dict:
    if r712.sha256(CURRENT) != POST_R742_SHA:        # before anything is written or run
        raise SystemExit("the current corpus has moved on since R742 (R743 added step G12): the examination describes "
                         "R742's layer, which rebuilds with R710's build(with_r743=False), and its committed outputs "
                         "stand")
    w("=" * 78)
    w("R742 -- R712'S CLAIMS EXAMINED (POST HOC)")
    w("=" * 78)
    w("CLAIM CEILING: re-runs and re-reading of the programme's own code; no reading, value, name or affiliation.")
    w()
    caps = {(s, t): capture(s, p, t) for s in (S572, S559) for t, p in (("baseline", BASELINE), ("current", CURRENT))}
    controls = {}
    for t in ("baseline", "current"):
        c572, c559 = caps[(S572, t)], caps[(S559, t)]
        core = [s for s in c572["slots"] if s["oo"]]
        gate = next(x for x in c572["checks"] if x[0].startswith("r559 OO"))
        regs = Counter(s["register"] for s in core)
        if gate[1]:
            gate_ok = (len(core), len({s["type"] for s in core}), regs["ADMIN"], regs["SEALING"], regs["LIBATION"],
                       regs["OTHER"]) == (228, 204, 160, 32, 8, 28)
        else:
            m = re.search(r"got (\d+)/(\d+) (\{.*\})", gate[2])
            printed = (int(m.group(1)), int(m.group(2)), ast.literal_eval(m.group(3))) if m else None
            gate_ok = printed == (len(core), len({s["type"] for s in core}), dict(regs))
        controls[t] = {
            "gate_sizes": gate_ok and c572["n_oo"] == len(core),
            "r572_core_equals_r559_core": {(s["rid"], s["pos"], s["type"]) for s in core} ==
                                          {(s["rid"], s["pos"], s["type"]) for s in c559["slots"] if s["oo"]},
            "r572_identical_to_r712_run": c572["identical_to_r712_run"],
            "r559_identical_to_r712_run": c559["identical_to_r712_run"]}
    recB, recC = _records(BASELINE), _records(CURRENT)
    log = _changelog()
    rows = compare_cores(caps[(S572, "baseline")], caps[(S572, "current")], recB, recC, log)
    nb = sum(s["oo"] for s in caps[(S572, "baseline")]["slots"])
    nc = sum(s["oo"] for s in caps[(S572, "current")]["slots"])
    out_n, in_n = sum(r["side"] == "-" for r in rows), sum(r["side"] == "+" for r in rows)
    controls["difference_balances"] = nb - out_n + in_n == nc
    rec = {t: recipe(caps[(S572, t)]) for t in ("baseline", "current")}
    # R712's D6 / D7 / D8 on the captured runs and R552's runs
    d552 = {t: r552_run(p, t) for t, p in (("baseline", BASELINE), ("current", CURRENT))}
    meta = {S572: {f"{t}_dir": caps[(S572, t)]["dir"] for t in ("baseline", "current")},
            S559: {f"{t}_dir": caps[(S559, t)]["dir"] for t in ("baseline", "current")},
            S552: {f"{t}_dir": str(d552[t]) for t in ("baseline", "current")}}
    ph = r712.post_hoc(meta)
    d6 = ph["D6_residue_own_core"]
    controls["d6_equals_capture"] = all(
        d6[t] is not None and (d6[t]["core_tokens"], d6[t]["oo_moved"], d6[t]["everything_written"], d6[t]["residue"])
        == (rec[t]["core_tokens"], rec[t]["oo_moved"], rec[t]["everything_written"], rec[t]["residue"])
        for t in ("baseline", "current"))
    r552 = {t: r552_values(_results(d552[t], S552)) for t in ("baseline", "current")}
    controls["d7_equals_r552_runs"] = all(
        ph["D7_r552_archive_order"][t]["label"] == r552[t]["label"]
        and ph["D7_r552_archive_order"][t]["REST_minus_KH"] == r552[t]["margin"] for t in ("baseline", "current"))
    signs = sign_examination(caps[(S572, "baseline")]["signs"], caps[(S572, "current")]["signs"])
    d8 = ph["D8_c12_computed"]
    controls["d8_equals_capture"] = all(
        d8[t] is not None and d8[t]["share"] == signs[t]["read_share_pct"] and d8[t]["signs"] == signs[t]["signs"]
        for t in ("baseline", "current"))
    consts = check_constants()
    controls["constants_lines_match"] = all(c["matches"] for c in consts)
    hist = r552_history()
    ends = r552_ends(hist)
    fate = moved_fate(caps[(S572, "baseline")], caps[(S572, "current")], recB, recC)
    controls["oo_moved_balances"] = fate["balances"]
    notation = [{"rid": r["rid"], "pos": r["pos_b"], "token": r["raw_b"], "register": r["register"],
                 "baseline_there": r["raw_a"], "steps": r["steps"]} for r in rows if r["cause"] == "notation_word"]

    w("INPUTS")
    w(f"  baseline {rel(BASELINE)} sha256 {r712.sha256(BASELINE)[:16]}...")
    w(f"  current  {rel(CURRENT)} sha256 {r712.sha256(CURRENT)[:16]}...")
    w()
    w("(a) CONTROLS (hard checks; None = no cached R712 run of that key to compare with)")
    for k, v in controls.items():
        w(f"  {k}: {v}")
    w()
    w("(b) THE OPEN-AND-OPAQUE CORE, BASELINE -> CURRENT LAYER (R572's own `oo`; R559's is the same)")
    for t in ("baseline", "current"):
        r = rec[t]
        w(f"  {t:<8} {r['core_tokens']} tokens / {r['core_types']} types; by register {r['core_by_register']}")
    w(f"  kept {nb - out_n}, out {out_n}, in {in_n}")
    for (side, cause), k in sorted(Counter((r["side"], r["cause"]) for r in rows).items()):
        w(f"    {side} {cause:<30} {k}")
    w(f"  words in the core only by the lost-sign notation [?] (the notation rule): {len(notation)}")
    w("    " + "; ".join(f"{x['rid']} {x['token']}" for x in notation))
    w()
    w("(c) R572'S RECIPE ON EACH CORPUS'S OWN CORE (residue = core - oo_moved, over everything written)")
    w("  The first figure is the legacy reader's own count on the corpus read; the figures without the notation words")
    w("  are a post-hoc reading of this round. Which is 'the' residue is not decided here.")
    w(f"  {'corpus':<9}{'core':>5}{'moved':>6}{'residue':>8}{'written':>8}{'pct':>7}  C13  | printed | "
      "without notation words: numerator only / numerator and denominator")
    for t in ("baseline", "current"):
        r = rec[t]
        x1, x2 = r["without_notation_numerator"], r["without_notation_both"]
        w(f"  {t:<9}{r['core_tokens']:>5}{r['oo_moved']:>6}{r['residue']:>8}{r['everything_written']:>8}"
          f"{r['residue_pct']:>7}  {'met' if r['criterion_met'] else 'NOT':<4} | {r['printed_residue']} "
          f"{r['printed_pct']}% | {r['notation_words']} words: {x1['residue']} = {x1['residue_pct']}% "
          f"({'met' if x1['criterion_met'] else 'NOT met'}) / {x2['residue']} of {x2['everything_written']} = "
          f"{x2['residue_pct']}% ({'met' if x2['criterion_met'] else 'NOT met'})")
    w()
    new_b = fate["moved_on_current_and_no_moved_token_of_the_baseline"]
    w(f"(d) oo_moved: {fate['moved_a']} on the baseline, {fate['moved_b']} on the current layer; "
      f"{fate['not_moved_on_current']} baseline tokens are not moved there, and {len(new_b)} moved there was none of "
      f"the baseline's moved tokens ({', '.join(x['rid'] + ' ' + x['raw'] for x in new_b) or 'none'}):")
    for x in fate["tokens"]:
        if not x["moved_on_current"]:
            w(f"    {x['rid']} {x['type']} ({x['family']}) -> {' '.join(x['now']) or '(nothing)'}; "
              f"in the current core: {x['in_current_core'] or 'no'}")
    w()
    w("(e) R712 CLAIM QUANTITIES NOT COMPUTED ON THE CORPUS READ (source lines checked against the scripts)")
    for c in CONSTANTS:
        lines = "; ".join(f"{n}: {t}" for n, t in c["lines"].items())
        w(f"  {'/'.join(c['claims'])} {','.join(c['quantities'])} [{c['kind']}] {c['file']} {lines}")
    w(f"  computed on the corpus read (printing line and its arguments read): {', '.join(CLAIMS_COMPUTED)}")
    w(f"  printing line read, computation not read: {', '.join(CLAIMS_NOT_READ)}")
    w()
    w("(f) R552'S ORDER OF ARCHIVE SIZES UNDER ITS SURVIVORSHIP CORRECTION")
    for t in ("baseline", "current"):
        v = r552[t]
        w(f"  {t:<8} observed {v['observed_order']}; corrected {v['corrected_order']} [{v['label']}]; "
          f"KH {v['KH']} REST {v['REST']}, REST - KH {v['margin']:+.1f}; leader moves {v['leader_moves'] or 'none'}")
    w("  history across the committed layers (recorded; recomputed where a cache holds the run):")
    for h in hist:
        w(f"    {h['layer']:<9}{h['commit']:<9}{h['label']:<12} KH {h['KH']:>7} REST {h['REST']:>7} "
          f"{h['margin']:+7.1f}  {h['status']}")
    w(f"  the corrected order on the {ends['recomputed_layers']} of {ends['of']} layers of the history that a cached "
      "run recomputes: " + "; ".join(f"{o} on {n}" for o, n in ends["orders"].items())
      + f". HT and MA first and ZA and PH last on each: {ends['ht_ma_first_za_ph_last_on_each']}")
    w("  the observed order on those layers: " + "; ".join(f"{o} on {n}" for o, n in ends["observed_orders"].items())
      + ". R552 prints a leading commodity as moved on: "
      + ("; ".join(f"{k} ({', '.join(v)})" for k, v in ends["leader_moves_on"].items()) or "none"))
    lit552 = check_lines(R552_LITERALS)
    controls["r552_literal_lines_match"] = all(f["matches"] for f in lit552)
    w("  R552's closing statement 3 is a literal of its script and is printed on every corpus, whatever its own "
      "Section 6(ii) finds:")
    for n, text in R552_LITERALS["lines"].items():
        w(f"    {n}: {text}")
    for ch in R552_CHANGES:
        w(f"    {ch['change']}: {ch['moved_by']} -- {ch['how']}")
    w(f"    method: {R552_SPLITS_METHOD}")
    w()
    w("(g) R572'S SIGN TALLY (v3), THE TALLY BEHIND C12")
    for t in ("baseline", "current"):
        s = signs[t]
        w(f"  {t:<8} {s['signs']} signs {signs['signs_by_tier'][t]}; {s['occurrences']} occurrences {s['by_tier']}; "
          f"READ signs carry {s['read_share_pct']}%")
    x = signs["current_without_notation_signs"]
    w(f"  new sign names {len(signs['new_signs'])}, gone {len(signs['gone_signs'])}; new names written with '+' or "
      f"'[?]': {len(signs['written_with_plus_or_lost_sign'])}; of these, complex signs read anew where the baseline "
      f"had another name written with '+': {len(signs['read_anew'])} ("
      + "; ".join(f"{n} for {g}" for n, g in sorted(signs["read_anew"].items()))
      + f"); set aside as new by notation: {len(signs['set_aside'])} (whether a part of one of them is read anew as "
      "well is not looked for)")
    w("    " + "; ".join(f"{r['sign']} ({r['notation']}, {r['tier']}, {r['occ']})" for r in signs["new_signs"]
                         if r["notation"]))
    w("  other new names: " + ("; ".join(f"{r['sign']} ({r['tier']}, {r['occ']})" for r in signs["new_signs"]
                                         if not r["notation"]) or "none"))
    w("  gone names: " + ("; ".join(f"{r['sign']} ({r['tier']}, {r['occ']})" for r in signs["gone_signs"]) or "none"))
    w(f"  current, the set-aside names out of universe and stream: {x['signs']} signs, {x['occurrences']} occurrences, "
      f"READ signs carry {x['read_share_pct']}% (a post-hoc reading of this round; the computed share is R572's)")
    w("  The legacy walk (sign_tally) splits each kept token on '-' only: a token joined with '+' is one LOGOGRAM sign")
    w("  name ('+[?]' included); the piece '[?]' is classed OTHER, so it is neither a sign nor an occurrence of a")
    w("  tier; a token with a break mark, '[ ]' or the lacuna sign is dropped whole by R547's rule (keep).")
    for t in ("baseline", "current"):
        wk = signs["walk"][t]
        w(f"  the walk on the {t}: pieces by class {wk['pieces_by_class']}; the piece '[?]': "
          f"{wk['lost_sign_piece']['[?]']}; tokens dropped by damage {wk['tokens_dropped_by_damage']}")
    w()
    w("(h) R712'S C16: ON HOW MANY SINGLE DOCUMENTS R458'S LABEL TURNS (R458 through R712's sandbox, test layers)")
    c16 = c16_examination()
    runs16 = {"rows": sum(len(x["rows"]) for x in c16.values()), "on_the_corpora_themselves": len(c16),
              "repetitions": sum(len(x["precision"]) for x in c16.values())}
    w(f"  runs of R458: {runs16['rows']} ({runs16['rows'] - runs16['on_the_corpora_themselves']} on test layers, "
      f"{runs16['on_the_corpora_themselves']} on the corpora themselves), and {runs16['repetitions']} repetitions of "
      "its commodity test (below)")
    claim16 = next(c for c in r712.CLAIMS if c["id"] == "C16")
    committed16 = r712.values(claim16, (ROOT / "analysis" / f"{S458}_results.txt").read_text(encoding="utf-8"))
    vals = {k: {q: c16[k]["base"][q] for q in claim16["q"]} for k in c16}
    status16 = {k: r712.evaluate(claim16, committed16, vals["baseline"], vals[k], [])["status"] for k in c16}
    for k, name in (("r741", "R741's layer"), ("current", "the current corpus")):
        w(f"  C16 is {status16[k]} as registered on {name} (R712's rule, from these runs)")
    w("  The label is R458's permutation p across 0.05 (its line 1019) on the early commodity signs of R458's early")
    w("  tablets; R458 takes its strata by site (lines 413-414: EARLY Phaistos and Petras; LATE Haghia Triada, Zakros")
    w("  and Khania; line 418: its LATE context is LM IB).")
    dates = petras_dates()
    controls["petras_dates_table"] = sorted(d["page"] for d in dates) == ["42", "7"]
    w("  Beside that design, a statement of the sources (r742_metadata_errata.PETRAS_DATES; nothing is concluded from")
    w("  it here): " + "; ".join(f"{d['source']}, p. {d['page']}: '{d['quotation']}'" for d in dates))
    for k in ("baseline", "r741", "current"):
        x = c16[k]
        b = x["base"]
        n = x["early_tablets_by_r458s_predicates"]
        w(f"  {k:<8} label {b['label']}, p {b['time_perm_p']}, chi2 {b['time_chi2']}, place chi2 {b['place_chi2']}; "
          f"{b['early_tablets']} early / {b['late_tablets']} late tablets; {b['early_commodity_signs']} early "
          "commodity signs")
        w(f"           each early tablet left out in turn ({n}): the label changes without "
          f"{len(x['label_changes_without'])} ({', '.join(x['label_changes_without']) or 'none'}); p moves and the "
          f"label stays without {len(x['p_moves_label_stays_without'])} "
          f"({', '.join(x['p_moves_label_stays_without']) or 'none'}); nothing moves without "
          f"{x['nothing_moves_without']}")
        for v, r in x["rows"].items():
            if v.startswith("without site ") or v.startswith("only "):
                w(f"           {v}: label {r['label']}, p {r['time_perm_p']}, {r['early_tablets']} early tablets, "
                  f"{r['early_commodity_signs']} early commodity signs")
        o = x["other_rows"]
        ku = o["kuro_presence_computed"]
        w(f"           the other rows of R458's table: openers {o['opener'][0]} (p {o['opener'][1]}); closers "
          f"{o['closer'][0]} (p {o['closer'][1]}); KU-RO presence {o['kuro_presence'][0]} ({ku['early'][0]} of "
          f"{ku['early'][1]} early tablets, {ku['late'][0]} of {ku['late'][1]} late, p {ku['p']}); divider density "
          f"{o['divider'][0]} (KS D {o['divider'][1]}; HT against Khania KS D {o['divider_ht_vs_kh']['ks_d']}, p "
          f"{o['divider_ht_vs_kh']['p']})")
        cx = x["controls"]
        w(f"           controls: early tablets by R458's predicates = R458's count: {cx['early_count_is_r458s']}; base "
          f"run identical to R712's: {cx['base_identical_to_r712_run']}; without {cx['neutral_record']} (CULT, no "
          f"stratum) nothing moves: {cx['neutral_record_moves_nothing']}; without every early tablet: "
          f"{cx['every_early_tablet_out']}")
    w(f"  R458's p is an estimate from {R458_N_PERM} random permutations at one seed ({R458_SEED}; its lines 88-89): "
      f"at the line {MC_LINE} its standard")
    w(f"  error is {mc_standard_error():.4f}, so a row whose p lies within two of them of the line could take either "
      "label at another seed.")
    w(f"  The same test with {MC_N} permutations (this round's seed {MC_SEED}; R458's own pool, statistic and loop, "
      "taken at the return of")
    w(f"  its perm_test through R712's sandbox; standard error {mc_standard_error(MC_LINE, MC_N):.4f} at the line), "
      "for each corpus's own row, the two")
    w("  supports alone and every row within two standard errors of the line at R458's seed (post hoc; no status "
      "reads it):")
    for k in ("baseline", "r741", "current"):
        for v, g in c16[k]["precision"].items():
            w(f"    {k:<8} {v}: {c16[k]['rows'][v]['time_perm_p']} at R458's seed -> {g['p']:.4f} "
              + ("(on the line: within two standard errors of it)" if g["on_the_line"] else f"({g['label']})"))
    controls["c16_precision"] = all(g["loop_gives_r458s_p"] and g["agrees_with_the_row"]
                                    for k in c16 for g in c16[k]["precision"].values())
    w("  R458's reading under the table is literal and is printed under any label (checked against the script):")
    for n, t in R458_READING["lines"].items():
        w(f"    {n}: {t}")
    w("  Three more literals stand in the table itself (the labels and the numbers beside them are computed): the")
    w("  words NO and PARTLY of its two rows 'survives place test?', and the detail of its row on the KU-RO presence")
    w("  rate, which gives the baseline's rates on every corpus:")
    for n, t in R458_TABLE_LITERALS["lines"].items():
        w(f"    {n}: {t}")
    w("  POST HOC: nothing here was registered, nothing here changes a status, and this part decides neither for a")
    w("  flat corpus nor for a drift.")
    facts_h = check_lines(R458_FACTS) + check_lines(R458_READING) + check_lines(R458_TABLE_LITERALS)
    controls["r458_lines_match"] = all(f["matches"] for f in facts_h)
    controls["r458_other_rows_read"] = all(v is not None for k in c16 for v in c16[k]["other_rows"].values())
    for k in c16:
        cx = c16[k]["controls"]
        controls[f"c16_{k}"] = {"early_count_is_r458s": cx["early_count_is_r458s"],
                                "base_identical_to_r712_run": cx["base_identical_to_r712_run"],
                                "neutral_record_moves_nothing": cx["neutral_record_moves_nothing"],
                                "every_early_tablet_out_empties_the_stratum":
                                    cx["every_early_tablet_out_empties_the_stratum"]}
    w()
    w("Outputs:")
    w(f"  {rel(OUT_JSON)}")
    result = {"round": "r742", "post_hoc": True, "input_hashes": {rel(BASELINE): r712.sha256(BASELINE),
                                                                    rel(CURRENT): r712.sha256(CURRENT)},
              "controls": controls, "cores": rec, "difference": {
                  "kept": nb - out_n, "out": out_n, "in": in_n, "rows": rows,
                  "by_cause": {f"{a} {b}": k
                               for (a, b), k in sorted(Counter((r["side"], r["cause"]) for r in rows).items())}},
              "notation_words": notation, "oo_moved": fate, "post_hoc_r712": {k: ph[k] for k in (
                  "D6_residue_own_core", "D7_r552_archive_order", "D8_c12_computed")},
              "constants": {"table": CONSTANTS, "check": consts, "computed": CLAIMS_COMPUTED,
                            "not_read": CLAIMS_NOT_READ},
              "r552": {"runs": r552, "history": hist, "ends": ends, "changes": R552_CHANGES,
                       "method": R552_SPLITS_METHOD, "literals": R552_LITERALS, "literals_check": lit552},
              "signs": signs,
              "c16": {"status": status16, "corpora": c16, "runs": runs16, "r458_facts": R458_FACTS,
                      "r458_reading": R458_READING,
                      "monte_carlo": {"r458": {"n_perm": R458_N_PERM, "seed": R458_SEED}, "line": MC_LINE,
                                      "standard_error_at_the_line": round(mc_standard_error(), 5),
                                      "precision": {"n_perm": MC_N, "seed": MC_SEED,
                                                    "standard_error_at_the_line":
                                                        round(mc_standard_error(MC_LINE, MC_N), 5)}},
                      "r458_table_literals": R458_TABLE_LITERALS,
                      "petras_dates": dates,
                      "lines_check": facts_h}}
    if not all(v is not False for d in controls.values() for v in (d.values() if isinstance(d, dict) else [d])):
        raise AssertionError(f"a control fails: {controls}")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8",
                        newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) > 1 and sys.argv[1] == "--capture":
        _capture_cli(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])
    elif len(sys.argv) > 1 and sys.argv[1] == "--precision":
        _precision_cli(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        main()
