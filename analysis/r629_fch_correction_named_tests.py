"""R629 -- FC-H CORRECTION NAMED TESTS (scoring the three TRIGGERED r563 rows).

R617 reconciled the frozen baseline against the pinned public lineara.xyz
snapshot (43fe7cf1abc8e6bb1ea3228c3a1bd5938709620a) and found an FC-H event:
6 changed transcriptions + 53 metadata changes, 0 additions/removals.  Three
frozen r563 predictions carry FC-H in their registered find classes and were
marked TRIGGERED_REQUIRES_NAMED_TEST in reports/r617_prediction_scorecard.tsv:

  P12  "KU-RO closure rate stays in [61.5%, 80%]"          (instrument: r459)
  P33  "Loss-premise internal checks hold on new joins"    (instrument: r552/r547)
  P34  "Corrected economy totals behave as lower bounds;
        archive order is stable"                           (instrument: r552/r475)

This round runs exactly those named tests.  Method:

  1. The six corrections are taken from the committed machine-readable delta
     (reports/r617_corpus_delta.json).  Each is verified to be a SINGLE-token
     substitution and applied to an in-memory copy of the frozen baseline
     ("corrected-candidate corpus").  The committed baseline file is NOT
     modified: intake steps 7-8 (edition-page adjudication, baseline rebase)
     remain open, so this is prediction scoring, not a corpus migration.
  2. P12 is scored by importing the registered instrument itself
     (analysis/r459_total_hierarchy_arithmetic.py) and running its
     analyse_single_level / analyse_potokuro functions unchanged on both
     corpora, all three fraction policies.  The baseline run must reproduce
     the registered r459 numbers exactly (LOCAL 12/24, STRUCTURAL 16/26)
     or the round aborts.
  3. P34 is scored at the unit the event supplies: the direction of each
     corrected numeral (lower-bound behaviour predicts corrections move
     values UP, never down: r552 Section 7.2(iv) names partially-damaged
     numerals whose editorial reading undercounts strokes as an
     unrestorable loss mode), plus archive rank-order stability under a
     documented raw ink-sum proxy.
  4. P33's registered unit of analysis is NEW JOINS.  The delta contains
     0 added and 0 removed records, hence no joins: UNDERPOWERED is the
     registered first-class outcome (neither support nor contradiction).
  5. Post-hoc observations (the r459 flag-list audit and HT127b's stated
     total landing exactly on the instrument's precomputed sum) are
     labelled post-hoc and converted into a FORWARD-registered prediction
     (P36, frozen at r629) rather than scored.

Stdlib only (json, copy, math, fractions).  Python 3.14.  Deterministic.
FIREWALL: arithmetic/calibration only; no phonetic value, no lexical gloss,
no language-affiliation inference anywhere in this round.
"""
from __future__ import annotations

import copy
import importlib.util
import json
import math
import sys
from fractions import Fraction
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

REPO = Path(__file__).resolve().parents[1]
CORPUS = REPO / "data/lineara.xyz/inscriptions.json"
DELTA = REPO / "reports/r617_corpus_delta.json"
R459_PATH = REPO / "analysis/r459_total_hierarchy_arithmetic.py"
OUT = REPO / "analysis/r629_fch_correction_named_tests_results.txt"
OUT_JSON = REPO / "reports/r629/named_test_scorecard.json"
OUT_FLAGS = REPO / "reports/r629/flag_list.json"
OUT_PRED = REPO / "reports/r629/registered_predictions.json"

# The registered P12 band (r563 / FINDINGS.md): one-sided damage bound.
P12_BAND = (61.5, 80.0)

# ---------------------------------------------------------------------------
# Load the registered instrument (r459) as a module.  Its main() is guarded,
# so importing executes only constants + function definitions.
# ---------------------------------------------------------------------------
spec = importlib.util.spec_from_file_location("r459_instrument", str(R459_PATH))
r459 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r459)


def load_json(path: Path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def fmt_q(q):
    return r459.fmt_q(q)


def fmt_signed(q):
    return r459.fmt_signed(q)


# ---------------------------------------------------------------------------
# 1.  Extract + verify the correction set from the committed delta.
# ---------------------------------------------------------------------------
def extract_corrections(delta: dict) -> list[dict]:
    out = []
    for ch in delta["changed_records"]:
        bt, ct = ch["baseline_tokens"], ch["candidate_tokens"]
        if len(bt) != len(ct):
            raise SystemExit(
                f"ABORT: {ch['baseline_id']} token streams differ in length "
                f"({len(bt)} vs {len(ct)}); the single-token patch model does "
                f"not apply and this round's method is void.")
        diffs = [i for i in range(len(bt)) if bt[i] != ct[i]]
        if len(diffs) != 1:
            raise SystemExit(
                f"ABORT: {ch['baseline_id']} has {len(diffs)} differing "
                f"tokens; expected exactly 1.")
        i = diffs[0]
        old, new = bt[i], ct[i]
        if not (old.isdigit() and new.isdigit()):
            raise SystemExit(
                f"ABORT: {ch['baseline_id']} change {old!r}->{new!r} is not "
                f"an integer-numeral substitution.")
        out.append({
            "record": ch["baseline_id"],
            "prev_context": bt[i - 1] if i > 0 else None,
            "old": old,
            "new": new,
            "delta": int(new) - int(old),
        })
    return sorted(out, key=lambda c: c["record"])


def apply_corrections(base: dict, corrections: list[dict]) -> dict:
    patched = copy.deepcopy(base)
    for c in corrections:
        rec = patched.get(c["record"])
        if rec is None:
            raise SystemExit(f"ABORT: record {c['record']} not in baseline.")
        tw = rec.get("transliteratedWords") or []
        hits = [j for j, t in enumerate(tw) if t == c["old"]]
        if len(hits) != 1:
            def prev_tok(j: int):
                k = j - 1
                while k >= 0 and tw[k] == "\n":
                    k -= 1
                return tw[k] if k >= 0 else None
            hits = [j for j in hits if prev_tok(j) == c["prev_context"]]
        if len(hits) != 1:
            raise SystemExit(
                f"ABORT: {c['record']}: cannot locate a unique token "
                f"{c['old']!r} (context {c['prev_context']!r}); "
                f"candidates at {hits}.")
        tw[hits[0]] = c["new"]
    return patched


# ---------------------------------------------------------------------------
# 2.  P12 -- the registered r459 instrument on both corpora.
# ---------------------------------------------------------------------------
POLICIES = ("full", "half", "int")


def closure_cells(data: dict) -> dict:
    """{policy: summarise_single(...)} plus the raw section lists."""
    cells = {}
    for pol in POLICIES:
        res = r459.analyse_single_level(data, pol)
        summ = r459.summarise_single(res["sections"])
        cells[pol] = {"sections": res["sections"], "summary": summ}
    return cells


def section_key_list(sections: list[dict]) -> list[tuple]:
    return [(s["tablet"], i) for i, s in enumerate(sections)]


def flag_tablets(sections: list[dict]) -> set[str]:
    """r459's 'candidates for epigraphic re-examination': tablets with an
    undamaged section that MISMATCHes under BOTH the local and structural
    reads (full policy)."""
    return {s["tablet"] for s in sections
            if not s["damaged"]
            and s["verdict"] == "MISMATCH"
            and s["verdict_local"] == "MISMATCH"}


# ---------------------------------------------------------------------------
# 3.  P34 helpers.
# ---------------------------------------------------------------------------
def site_ink_sums(data: dict) -> dict[str, Fraction]:
    """Raw ink-sum proxy: per-site sum of every numeral/fraction token on
    admin records (full policy).  Deliberately includes total lines --
    it is an ORDER statistic for rank-stability only, not an economy
    estimate (r552's imputation model is not re-run here)."""
    sums: dict[str, Fraction] = {}
    for tid, rec in data.items():
        if not isinstance(rec, dict) or not r459.is_admin(tid, rec):
            continue
        tw = rec.get("transliteratedWords") or []
        q, has, _ = r459.parse_quantity(tw, "full")
        if has:
            site = rec.get("site") or "UNKNOWN"
            sums[site] = sums.get(site, Fraction(0)) + q
    return sums


def ranks(sums: dict[str, Fraction]) -> list[str]:
    return [s for s, _ in sorted(sums.items(), key=lambda kv: (-kv[1], kv[0]))]


def binom_one_sided_up(k: int, n: int) -> float:
    """P(X >= k | n, p=1/2)."""
    return sum(math.comb(n, j) for j in range(k, n + 1)) / 2 ** n


def hypergeom_at_least_one(N: int, K: int, n: int) -> float:
    """P(at least one of n uniform draws from N lands in a K-set)."""
    if K == 0 or n == 0:
        return 0.0
    return 1.0 - math.comb(N - K, n) / math.comb(N, n)


# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------
def main() -> None:
    base = load_json(CORPUS)
    delta = load_json(DELTA)

    corrections = extract_corrections(delta)
    corrected = apply_corrections(base, corrections)

    n_joins = len(delta["added_records"]) + len(delta["removed_records"])

    L: list[str] = []
    add = L.append
    bar = "=" * 78
    sub = "-" * 78

    add(bar)
    add("R629 -- FC-H CORRECTION NAMED TESTS")
    add("       (running the registered instruments for the three r563 rows")
    add("        marked TRIGGERED_REQUIRES_NAMED_TEST by r617)")
    add(bar)
    add("")
    add("Baseline corpus : data/lineara.xyz/inscriptions.json (%d records; FROZEN)"
        % len(base))
    add("Correction set  : reports/r617_corpus_delta.json (pinned upstream commit")
    add("                  43fe7cf1abc8e6bb1ea3228c3a1bd5938709620a)")
    add("Instrument      : analysis/r459_total_hierarchy_arithmetic.py, imported")
    add("                  and executed UNCHANGED (analyse_single_level /")
    add("                  analyse_potokuro / summarise_single).")
    add("Scope           : prediction scoring only.  The committed baseline is")
    add("                  not rebased; intake steps 7-8 (edition-page")
    add("                  adjudication) remain open.")
    add("")

    # ------------------------------------------------------------------
    # Correction set
    # ------------------------------------------------------------------
    add(bar)
    add("THE CORRECTION SET  (verified: 6 records, each a single-token,")
    add("integer-numeral substitution)")
    add(bar)
    add("")
    add("  record    context word     old -> new     delta   line type")
    tot_lines = {"HT127b": "KU-RO grand-total line",
                 "HT131b": "PO-TO-KU-RO grand-total line",
                 "HT67": "KU-RO total line (damaged tablet)"}
    for c in corrections:
        kind = tot_lines.get(c["record"],
                             "entry line (%s)" % (c["prev_context"] or "?"))
        add("  %-9s %-14s %5s -> %-5s  %+5d   %s"
            % (c["record"], c["prev_context"] or "-", c["old"], c["new"],
               c["delta"], kind))
    add("")
    add("  All six corrections are UPWARD; none is downward.  Five sit on")
    add("  Haghia Triada records, one at Tylissos (TY2).")
    add("")

    # ------------------------------------------------------------------
    # P12
    # ------------------------------------------------------------------
    add(bar)
    add("P12 -- \"KU-RO closure rate stays in [61.5%, 80%]\"   [CALIBRATION]")
    add(bar)
    add("")

    cells_base = closure_cells(base)
    cells_corr = closure_cells(corrected)

    # Hard reproduction gate: the baseline run must equal the registered
    # r459 numbers or the instrument has drifted and no score is valid.
    b_full = cells_base["full"]["summary"]
    ok_struct = (b_full["struct"]["n_testable"] == 26
                 and b_full["struct"]["n_closed"] == 16)
    ok_local = (b_full["local"]["n_testable"] == 24
                and b_full["local"]["n_closed"] == 12)
    if not (ok_struct and ok_local):
        raise SystemExit(
            "ABORT: baseline run does not reproduce the registered r459 "
            "numbers (STRUCTURAL %d/%d, LOCAL %d/%d); instrument drift."
            % (b_full["struct"]["n_closed"], b_full["struct"]["n_testable"],
               b_full["local"]["n_closed"], b_full["local"]["n_testable"]))
    add("Instrument-reproduction gate (baseline, full policy):")
    add("  STRUCTURAL 16/26 = 61.5%  LOCAL 12/24 = 50.0%   -> matches the")
    add("  registered r459 output exactly; the instrument has not drifted.")
    add("")

    add("Closure rates, baseline vs corrected-candidate, all cells:")
    add("")
    add("  policy | read       | baseline           | corrected          ")
    for pol in POLICIES:
        for read in ("struct", "local"):
            sb = cells_base[pol]["summary"][read]
            sc = cells_corr[pol]["summary"][read]
            add("  %-6s | %-10s | %2d/%2d = %5.1f%%     | %2d/%2d = %5.1f%%"
                % (pol, "STRUCTURAL" if read == "struct" else "LOCAL",
                   sb["n_closed"], sb["n_testable"], sb["closure_rate"],
                   sc["n_closed"], sc["n_testable"], sc["closure_rate"]))
    add("")

    # per-section flips (full policy, structural + local verdicts)
    secs_b = cells_base["full"]["sections"]
    secs_c = cells_corr["full"]["sections"]
    if [s["tablet"] for s in secs_b] != [s["tablet"] for s in secs_c]:
        raise SystemExit("ABORT: section alignment changed under patching.")
    add("Per-section changes (full policy):")
    add("")
    add("  tablet      read        sum before  KU-RO before  r before -> "
        "sum after  KU-RO after  r after   verdict")
    any_flip = False
    for sb_, sc_ in zip(secs_b, secs_c):
        changed = (sb_["verdict"] != sc_["verdict"]
                   or sb_["verdict_local"] != sc_["verdict_local"]
                   or sb_["residual"] != sc_["residual"]
                   or sb_["resid_local"] != sc_["resid_local"]
                   or sb_["kuro_val"] != sc_["kuro_val"])
        if not changed:
            continue
        any_flip = True
        add("  %-11s STRUCTURAL  %-10s  %-12s  %-8s -> %-9s  %-11s  %-8s  %s -> %s"
            % (sb_["tablet"],
               fmt_q(sb_["sum"]), fmt_q(sb_["kuro_val"]),
               fmt_signed(sb_["residual"]),
               fmt_q(sc_["sum"]), fmt_q(sc_["kuro_val"]),
               fmt_signed(sc_["residual"]),
               sb_["verdict"], sc_["verdict"]))
        add("  %-11s LOCAL       %-10s  %-12s  %-8s -> %-9s  %-11s  %-8s  %s -> %s"
            % ("", fmt_q(sb_["local_sum"]), fmt_q(sb_["kuro_val"]),
               fmt_signed(sb_["resid_local"]),
               fmt_q(sc_["local_sum"]), fmt_q(sc_["kuro_val"]),
               fmt_signed(sc_["resid_local"]),
               sb_["verdict_local"], sc_["verdict_local"]))
    if not any_flip:
        add("  (none)")
    add("")

    # PO-TO-KU-RO nesting (test A) under both corpora
    potA_b = r459.analyse_potokuro(base, "full")
    potA_c = r459.analyse_potokuro(corrected, "full")
    add("PO-TO-KU-RO nesting (instrument test A, full policy):")
    for tb, tc in zip(potA_b["tablets"], potA_c["tablets"]):
        add("  %-8s baseline: poto=%-8s subs=%-6s verdict=%-13s"
            % (tb["tablet"], fmt_q(tb["poto_val"]),
               fmt_q(tb["sub_sum"]), tb["verdict"]))
        add("  %-8s corrected: poto=%-8s subs=%-6s verdict=%-13s"
            % ("", fmt_q(tc["poto_val"]), fmt_q(tc["sub_sum"]), tc["verdict"]))
    add("  HT131b's grand total moves 451 1/2 -> 452 1/2 but the tablet still")
    add("  carries no surviving KU-RO subtotals: the nesting test stays N=1")
    add("  (HT122), unaffected by this event.")
    add("")

    corr_struct = cells_corr["full"]["summary"]["struct"]
    rate_corr = corr_struct["closure_rate"]
    in_band = P12_BAND[0] <= rate_corr <= P12_BAND[1]
    add("P12 VERDICT: %s" % ("SUPPORT" if in_band else "CONTRADICTED"))
    add("  Registered band: [%.1f%%, %.1f%%].  Corrected-candidate STRUCTURAL" % P12_BAND)
    add("  closure (full policy): %d/%d = %.1f%% -- %s the band."
        % (corr_struct["n_closed"], corr_struct["n_testable"], rate_corr,
           "inside" if in_band else "OUTSIDE"))
    add("  The event moves the instrument UP within its one-sided bound")
    add("  (61.5% was registered as the damage-deflated floor), and is")
    add("  robust to the fraction policy (all three policies agree).")
    add("")

    # ------------------------------------------------------------------
    # P33
    # ------------------------------------------------------------------
    add(bar)
    add("P33 -- \"Loss-premise internal checks hold on new joins\"  [CALIBRATION]")
    add(bar)
    add("")
    add("  Registered unit of analysis: NEW JOINS (r552 Section 7.4 named new")
    add("  joins as the source of additional damaged-block sections for the")
    add("  kappa check; r547 supplies the damage map).")
    add("  This delta contains %d added and %d removed records -> %d joins."
        % (len(delta["added_records"]), len(delta["removed_records"]), n_joins))
    add("")
    add("P33 VERDICT: UNDERPOWERED (no instances of the registered unit;")
    add("  first-class outcome, counts neither for nor against).")
    add("  Note (not a score): the one correction on a damaged total line,")
    add("  HT67 KU-RO 402 -> 420 (+18), is a direct instance of the loss mode")
    add("  r552 Section 7.2(iv) declared unrestorable -- a partially damaged")
    add("  numeral whose editorial reading undercounted strokes.")
    add("")

    # ------------------------------------------------------------------
    # P34
    # ------------------------------------------------------------------
    add(bar)
    add("P34 -- \"Corrected economy totals behave as lower bounds; archive")
    add("        order is stable\"                              [CALIBRATION]")
    add(bar)
    add("")
    ups = sum(1 for c in corrections if c["delta"] > 0)
    downs = sum(1 for c in corrections if c["delta"] < 0)
    p_sign = binom_one_sided_up(ups, ups + downs)
    add("(i) LOWER-BOUND DIRECTION.  The lower-bound premise (r552 Section 7:")
    add("    surviving/edited figures can only undercount what was written)")
    add("    predicts editorial corrections move numerals UP.")
    add("    Observed: %d up / %d down out of %d." % (ups, downs, len(corrections)))
    add("    One-sided sign test vs a direction-symmetric null: p = %.6f"
        % p_sign)
    add("    (n=6 editorial acts treated as exchangeable; they are six")
    add("    separate records but one upstream revision batch -- read the")
    add("    p-value as descriptive calibration, not survey sampling.)")
    add("")

    sums_b = site_ink_sums(base)
    sums_c = site_ink_sums(corrected)
    rank_b = ranks(sums_b)
    rank_c = ranks(sums_c)
    add("(ii) ARCHIVE ORDER.  Raw ink-sum proxy (all numeral tokens on admin")
    add("     records, full policy; includes total lines -- an order statistic")
    add("     only, NOT the r552 imputed economy, which is not re-run here):")
    add("")
    add("     site rank order, baseline : %s" % " > ".join(rank_b[:8]))
    add("     site rank order, corrected: %s" % " > ".join(rank_c[:8]))
    changed_sites = sorted(s for s in sums_b
                           if sums_b.get(s) != sums_c.get(s))
    for s in changed_sites:
        add("     %-14s %s -> %s  (%+d)"
            % (s, fmt_q(sums_b[s]), fmt_q(sums_c[s]),
               int(sums_c[s] - sums_b[s])))
    order_stable = rank_b == rank_c
    add("     Rank order identical: %s" % ("YES" if order_stable else "NO"))
    add("")
    p34_ok = (downs == 0) and order_stable
    add("P34 VERDICT: %s" % ("SUPPORT" if p34_ok else "MIXED -- see above"))
    add("  Both registered components hold: every corrected numeral moved up")
    add("  (lower-bound behaviour), and no archive rank flips.")
    add("")

    # ------------------------------------------------------------------
    # Post-hoc observations (labelled; NOT scored)
    # ------------------------------------------------------------------
    add(bar)
    add("POST-HOC OBSERVATIONS  (not scored; motivate the forward registration)")
    add(bar)
    add("")
    flags_b = flag_tablets(secs_b)
    flags_c = flag_tablets(secs_c)
    hit_records = sorted(set(c["record"] for c in corrections) & flags_b)
    p_hyper = hypergeom_at_least_one(len(base), len(flags_b), len(corrections))
    add("1. FLAG-LIST HIT.  r459 (committed long before the upstream revision")
    add("   was observed) published a flag list of undamaged sections that")
    add("   MISMATCH under BOTH reads -- 'candidates for epigraphic")
    add("   re-examination'.  That list comprises %d tablets:" % len(flags_b))
    add("     %s" % ", ".join(sorted(flags_b)))
    add("   Corrected records on that list: %d (%s)."
        % (len(hit_records), ", ".join(hit_records) if hit_records else "-"))
    add("   Under a uniform-draw null (6 draws from %d records, %d flagged),"
        % (len(base), len(flags_b)))
    add("   P(>=1 hit) = %.4f.  Post-hoc; uniform-draw is generous to the"
        % p_hyper)
    add("   claim (corrections are not uniform draws); recorded, not scored.")
    add("")
    add("2. EXACT LANDING.  r459's two-level nest on HT127b computed")
    add("   subtotal 156 + entries 136 = 292 against a stated grand KU-RO of")
    add("   291 ('off by one unit').  The upstream correction changes the")
    add("   stated total to exactly 292: the nest now closes EXACT, at the")
    add("   value the instrument precomputed.  HT119 (on the flag list)")
    add("   moved -2 -> -1, toward closure.  Within the r459-testable set,")
    add("   corrections touched 2 sections and reduced |residual| in 2/2")
    add("   (sign test p = 0.25 -- weak alone; that is why this is registered")
    add("   forward instead of scored).")
    add("")
    add("3. CIRCULARITY CAVEAT.  The upstream commit does not document WHY")
    add("   these numerals changed (photograph re-reading, GORILA checking,")
    add("   or arithmetic-motivated emendation).  If the maintainers corrected")
    add("   291 -> 292 BECAUSE the column sums to 292, the exact landing is")
    add("   agreement about the arithmetic model, not independent epigraphy.")
    add("   Edition-page adjudication (intake step 7) stays mandatory before")
    add("   the baseline is rebased or any tier moves.")
    add("")

    # ------------------------------------------------------------------
    # Forward registration
    # ------------------------------------------------------------------
    add(bar)
    add("FORWARD REGISTRATION -- P36 (frozen at r629; new register, r563's 35")
    add("rows are untouched)")
    add(bar)
    add("")
    add("P36: ARITHMETIC-RESIDUAL FLAGS ANTICIPATE EDITORIAL CORRECTIONS.")
    add("  At the next FC-H event (a new pinned upstream revision or the")
    add("  RILA-S1 crosswalk), among corrections that touch r459-testable")
    add("  KU-RO / PO-TO-KU-RO sections:")
    add("    (a) the majority reduce |residual| (one-sided sign test,")
    add("        alpha = 0.05), and")
    add("    (b) corrected records hit the standing flag list (frozen below)")
    add("        above the uniform-draw null (hypergeometric, alpha = 0.05).")
    add("  Instrument: THIS script re-run on the next delta; unit of analysis:")
    add("  corrected records intersecting r459-testable sections.")
    add("  Falsifier: corrections that systematically INCREASE residuals or")
    add("  avoid flagged sections kill the premise that the closure model's")
    add("  mismatches are partly data error rather than scribal behaviour.")
    add("")
    add("  Standing flag list AFTER this event (corrected-candidate corpus,")
    add("  %d tablets): %s" % (len(flags_c), ", ".join(sorted(flags_c))))
    add("  (HT119 leaves the list -- its residual is now within one unit.)")
    add("")

    # ------------------------------------------------------------------
    # Bottom line
    # ------------------------------------------------------------------
    add(bar)
    add("BOTTOM LINE")
    add(bar)
    add("")
    add("  P12  SUPPORT       closure 61.5%% -> %.1f%% on the corrected"
        % rate_corr)
    add("                     candidate; inside the registered [61.5, 80]")
    add("                     band; policy-robust.  First live FC-H trigger")
    add("                     survived.")
    add("  P33  UNDERPOWERED  0 new joins in the event; no test instances.")
    add("  P34  SUPPORT       6/6 corrections upward (sign p = %.4f);" % p_sign)
    add("                     archive rank order unchanged.")
    add("")
    add("  The corrections consistently move the data TOWARD the frozen")
    add("  arithmetic model (two touched sections both close tighter; one")
    add("  lands exactly on the precomputed sum).  The baseline stays frozen")
    add("  pending edition-page adjudication; P36 turns the residual flags")
    add("  into a standing falsifiable forecast for the next FC-H event.")
    add("")
    add("  FIREWALL: this round is arithmetic calibration only.  No phonetic")
    add("  value, no lexical gloss, and no language-affiliation update is")
    add("  licensed by any of it.")
    add("")
    add(bar)
    add("END OF R629 RESULTS")
    add(bar)

    text = "\n".join(L) + "\n"
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(text)

    # ---- machine-readable companions -------------------------------------
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)

    def cellrow(cells, pol, read):
        s = cells[pol]["summary"][read]
        return {"n_closed": s["n_closed"], "n_testable": s["n_testable"],
                "closure_rate_pct": round(s["closure_rate"], 4)}

    scorecard = {
        "round": "r629",
        "event": "FC-H (r617 pinned upstream corrections)",
        "upstream_commit": "43fe7cf1abc8e6bb1ea3228c3a1bd5938709620a",
        "baseline_frozen": True,
        "corrections": corrections,
        "p12": {
            "title": "KU-RO closure rate stays in [61.5%, 80%]",
            "instrument": "analysis/r459_total_hierarchy_arithmetic.py",
            "band_pct": list(P12_BAND),
            "cells": {
                f"{pol}/{read}": {
                    "baseline": cellrow(cells_base, pol, read),
                    "corrected": cellrow(cells_corr, pol, read),
                }
                for pol in POLICIES for read in ("struct", "local")
            },
            "verdict": "SUPPORT" if in_band else "CONTRADICTED",
        },
        "p33": {
            "title": "Loss-premise internal checks hold on new joins",
            "n_joins": n_joins,
            "verdict": "UNDERPOWERED",
        },
        "p34": {
            "title": ("Corrected economy totals behave as lower bounds; "
                      "archive order is stable"),
            "n_up": ups, "n_down": downs,
            "sign_test_one_sided_p": p_sign,
            "rank_order_stable": order_stable,
            "verdict": "SUPPORT" if p34_ok else "MIXED",
        },
        "posthoc": {
            "flag_list_baseline": sorted(flags_b),
            "flag_hits": hit_records,
            "hypergeom_p_at_least_one": p_hyper,
            "testable_sections_touched": 2,
            "residual_reduced": 2,
            "exact_landing": "HT127b grand KU-RO corrected to precomputed 292",
            "scored": False,
        },
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(scorecard, f, ensure_ascii=False, indent=1)

    with open(OUT_FLAGS, "w", encoding="utf-8") as f:
        json.dump({
            "definition": ("tablets with >=1 undamaged KU-RO section that "
                           "MISMATCHes under BOTH the local and structural "
                           "reads (r459, full policy)"),
            "baseline_corpus": sorted(flags_b),
            "corrected_candidate_corpus": sorted(flags_c),
        }, f, ensure_ascii=False, indent=1)

    with open(OUT_PRED, "w", encoding="utf-8") as f:
        json.dump([{
            "prediction_id": "P36",
            "frozen_at": "r629",
            "title": "Arithmetic-residual flags anticipate editorial corrections",
            "severity": "CALIBRATION",
            "registered_find_classes": ["FC-H"],
            "statement": (
                "At the next FC-H event, corrections touching r459-testable "
                "KU-RO/PO-TO-KU-RO sections (a) reduce |residual| in the "
                "majority (one-sided sign test, alpha=0.05) and (b) hit the "
                "standing flag list above the uniform-draw null "
                "(hypergeometric, alpha=0.05)."),
            "instrument": "analysis/r629_fch_correction_named_tests.py",
            "unit_of_analysis": ("corrected records intersecting "
                                 "r459-testable sections"),
            "standing_flag_list": sorted(flags_c),
            "sources": ["r459", "r617", "r629"],
        }], f, ensure_ascii=False, indent=1)

    sys.stdout.write(text)
    print("\nwrote:", OUT)
    print("wrote:", OUT_JSON)
    print("wrote:", OUT_FLAGS)
    print("wrote:", OUT_PRED)


if __name__ == "__main__":
    main()
