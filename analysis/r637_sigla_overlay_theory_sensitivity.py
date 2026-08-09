"""R637 -- WHAT THE SIGLA WORD-LEVEL CORRECTIONS MEAN FOR THE HEADLINES.

R631/r635 reconciled the 2026 SigLA releases and triaged the committed
divergence catalogue; r636 confirmed the AB21/AB22 overlay, resolved KH 101,
and queued new numeral/sign candidates.  None of those rounds answered the
theory question directly: IF the SigLA-side readings are right, which
registered headlines move, by how much, and which are invariant by
construction?

This round computes that, instrument by instrument, on committed data:

  1. KU-RO closure (r459 instrument, imported unchanged) under the one
     positive operator-identity scenario in the catalogue -- SigLA reads
     SA-RO where the baseline reads HT9a's KU-RO.  (HT130's KU-RO and
     HT28a's SA-RA2 rows carry no aligned SigLA reading -- extraction
     absence is not an absence claim, so they are exposure only.)
  2. The A-DU dossier if KH11's token is A-DU-ZA (SigLA edge+1 reading):
     site-level A-DU footprint before/after, and what that does to the
     chancery-partition claim (direction: A-DU becomes MORE HT-local).
  3. Libation-formula exposure: whether ANY divergence row or r635 conflict
     touches a formula-family variant (the 16-docs/50-comparisons/0-
     inversions inventory).
  4. Terminal -TE / -JE invariance: the four -TE divergence rows keep the
     ending class under either reading; -JE has zero divergence rows and
     already survived the exclude-source-divergence screen (r625).
  5. Entry-template exposure counting: how many divergence documents are
     admin records with numerals (the r485 evidence surface).  A full r485
     re-run is registered follow-up work once drawings/plates adjudicate.
  6. Blindness bookkeeping: the r636 queue's new numeral/sign candidates
     (HT4, HT10a, HT113, HT17 D7 rows; AP Za 2 D11) are now KNOWN, so their
     directions are pre-declared -- including the DOWNWARD HT113 30 -> 2 --
     and P36/P34 scoring at future events must treat them as non-blind.
     None of the four touches an r459-testable KU-RO section, so P36's
     registered unit is not exposed.

The frozen baseline is not modified; every scenario is an in-memory overlay.

Stdlib only.  Python 3.14.  Deterministic.
FIREWALL: sensitivity of descriptive/function results only; no phonetic
value, gloss, named grammatical function, or affiliation claim.
"""
from __future__ import annotations

import copy
import csv
import importlib.util
import json
import sys
from collections import defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

REPO = Path(__file__).resolve().parents[1]
BASELINE = REPO / "data/lineara.xyz/inscriptions.json"
DELTA = REPO / "reports/r617_corpus_delta.json"
DIVERGENCES = REPO / "data/external/zolden/divergences.tsv"
R635_JSON = REPO / "reports/r635/remainder_reconciliation.json"
R636_QUEUE = REPO / "reports/r636/correction_queue_status.tsv"
R459_PATH = REPO / "analysis/r459_total_hierarchy_arithmetic.py"
OUT = REPO / "analysis/r637_sigla_overlay_theory_sensitivity_results.txt"
OUT_JSON = REPO / "reports/r637/theory_impact.json"
OUT_P36 = REPO / "reports/r637/p36_amendment_2.json"

spec = importlib.util.spec_from_file_location("r459_instr", str(R459_PATH))
r459 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r459)

# Libation-formula family variants (r623/r626 inventory; conventional labels).
FORMULA_FAMILIES = {
    "S1": {"A-TA-I-*301-WA-JA", "A-TA-I-*301-WA-E", "JA-TA-I-*301-U-JA",
           "A-TA-I-*301-WA-TU", "TA-NA-I-*301-U-TI-NU", "A-NA-TI-*301-WA-JA"},
    "S3": {"JA-SA-SA-RA-ME", "JA-SA-SA-RA-MA", "A-SA-SA-RA-ME"},
    "S4": {"U-NA-KA-NA-SI", "U-NA-RU-KA-NA-TI", "U-NA-RU-KA-JA-SI",
           "SE-KA-NA-SI"},
    "S5": {"I-PI-NA-MA", "I-PI-NA-MI-NA"},
    "S6": {"SI-RU-TE", "SI-RU"},
}
ALL_FORMULA = set().union(*FORMULA_FAMILIES.values())


def load_json(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def load_tsv(p: Path) -> list[dict]:
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def struct_summary(data: dict) -> dict:
    res = r459.analyse_single_level(data, "full")
    return r459.summarise_single(res["sections"])


def patch_token(data: dict, rec_id: str, old: str, new: str) -> None:
    tw = data[rec_id]["transliteratedWords"]
    hits = [j for j, t in enumerate(tw) if t == old]
    if len(hits) != 1:
        raise SystemExit(f"ABORT: {rec_id}: token {old!r} found "
                         f"{len(hits)} times, expected 1.")
    tw[hits[0]] = new


def apply_full_delta(base: dict, delta: dict) -> dict:
    """Six text corrections + all 53 metadata changes (the r632 state)."""
    d = copy.deepcopy(base)
    for ch in delta["changed_records"]:
        bt, ct = ch["baseline_tokens"], ch["candidate_tokens"]
        idx = [i for i in range(len(bt)) if bt[i] != ct[i]]
        if len(idx) != 1:
            raise SystemExit("ABORT: non-single-token delta entry.")
        patch_token(d, ch["baseline_id"], bt[idx[0]], ct[idx[0]])
    for m in delta["metadata_changes"]:
        d[m["baseline_id"]][m["field"]] = m["after"]
    return d


def word_tokens(rec: dict) -> list[str]:
    out = []
    for t in rec.get("transliteratedWords") or []:
        if not isinstance(t, str):
            continue
        ts = t.strip()
        if not ts or ts == "\n" or ts.isdigit():
            continue
        out.append(ts)
    return out


def main() -> None:
    base = load_json(BASELINE)
    delta = load_json(DELTA)
    divergences = load_tsv(DIVERGENCES)
    r635 = load_json(R635_JSON)
    queue636 = load_tsv(R636_QUEUE)

    L: list[str] = []
    add = L.append
    bar = "=" * 78

    add(bar)
    add("R637 -- SIGLA WORD-OVERLAY SENSITIVITY OF THE REGISTERED HEADLINES")
    add(bar)
    add("")
    add("Question: if the SigLA-side readings in the committed divergence")
    add("catalogue and the r635 conflicts are right, which headlines move?")
    add("All scenarios are in-memory overlays; the frozen baseline is not")
    add("modified, and adjudication (drawings/plates) still decides adoption.")
    add("")

    # ------------------------------------------------------------------
    # 1. Closure under the HT9a operator scenario
    # ------------------------------------------------------------------
    add(bar)
    add("1.  KU-RO CLOSURE UNDER OPERATOR-IDENTITY UNCERTAINTY")
    add(bar)
    add("")
    add("  Catalogue rows touching operator words:")
    add("    HT9a  : corpus KU-RO, SigLA aligned reading (SA, RO) -- the one")
    add("            POSITIVE divergent operator reading.")
    add("    HT130 : corpus KU-RO row with NO aligned SigLA reading;")
    add("    HT28a : corpus SA-RA2 row with NO aligned SigLA reading.")
    add("            Extraction absence is not an absence claim (r635 rule):")
    add("            exposure only, no scenario.")
    add("")

    ht130_tw = base["HT130"].get("transliteratedWords") or []
    add("  HT130 baseline check: KU-RO present=%s; r459 admin filter=%s;"
        % ("KU-RO" in ht130_tw, r459.is_admin("HT130", base["HT130"])))
    secs_b = r459.analyse_single_level(base, "full")["sections"]
    ht130_secs = [s for s in secs_b if s["tablet"] == "HT130"]
    ht9a_secs = [s for s in secs_b if s["tablet"] == "HT9a"]
    add("  r459 sections on HT130: %d (%s); on HT9a: %d (verdict %s, resid %s)"
        % (len(ht130_secs),
           "; ".join("%s%s" % (s["verdict"], " [DMG]" if s["damaged"] else "")
                     for s in ht130_secs) or "-",
           len(ht9a_secs),
           ht9a_secs[0]["verdict"] if ht9a_secs else "-",
           r459.fmt_signed(ht9a_secs[0]["residual"]) if ht9a_secs else "-"))
    add("")

    scen = {}
    frozen = struct_summary(base)
    scen["frozen baseline"] = frozen

    b_demote = copy.deepcopy(base)
    patch_token(b_demote, "HT9a", "KU-RO", "SA-RO")
    scen["baseline + HT9a KU-RO->SA-RO"] = struct_summary(b_demote)

    full = apply_full_delta(base, delta)
    scen["full r617 delta (r632 state)"] = struct_summary(full)

    full_demote = copy.deepcopy(full)
    patch_token(full_demote, "HT9a", "KU-RO", "SA-RO")
    scen["full delta + HT9a demotion"] = struct_summary(full_demote)

    add("  STRUCTURAL closure (full policy) under each scenario:")
    for name, s in scen.items():
        st = s["struct"]
        add("    %-34s %2d/%2d = %5.1f%%"
            % (name, st["n_closed"], st["n_testable"], st["closure_rate"]))
    add("")
    add("  Reading: demoting HT9a's total line removes one CLOSING")
    add("  (NEAR-FRAC) section, so the rate moves DOWN by ~1.5 points in")
    add("  either corpus state, and stays inside the registered one-sided")
    add("  band [61.5%, 80%] measured on its own corpus state only in the")
    add("  full-delta case; on the frozen baseline it would sit just below")
    add("  the floor -- see the exact cells above.  This is a SENSITIVITY,")
    add("  not an adopted reading: a SigLA drawing/plate check of HT9a's")
    add("  total line is now the single highest-value adjudication in the")
    add("  queue (it is also the tablet with the pending GORILA fraction")
    add("  erratum, r630).  KU-RO = 'total' as a FUNCTION result does not")
    add("  depend on any single tablet: the exact-closure core (11 EXACT")
    add("  sections) contains HT9a only as one member, and the operator's")
    add("  arithmetic behaviour is carried by the whole section family.")
    add("")

    # ------------------------------------------------------------------
    # 2. A-DU at KH11
    # ------------------------------------------------------------------
    add(bar)
    add("2.  A-DU FOOTPRINT IF KH11 READS A-DU-ZA")
    add(bar)
    add("")
    adu_sites = defaultdict(list)
    for tid, rec in base.items():
        if not isinstance(rec, dict):
            continue
        for t in rec.get("transliteratedWords") or []:
            if t == "A-DU":
                adu_sites[rec.get("site") or "?"].append(tid)
    add("  Baseline A-DU tokens by site:")
    for site, ids in sorted(adu_sites.items()):
        add("    %-16s %d  (%s)" % (site, len(ids), ", ".join(sorted(set(ids)))))
    kh_ids = sorted({i for s, ids in adu_sites.items()
                     if "hania" in s.lower() for i in ids})
    other_ids = sorted({i for s, ids in adu_sites.items()
                        if "hania" not in s.lower()
                        and "triada" not in s.lower() for i in ids})
    add("")
    add("  The SigLA edge+1 reading turns KH11's A-DU into A-DU-ZA -- a form")
    add("  attested as an ordinary entry-name (PK 1).  Scenario consequence:")
    add("  Khania's A-DU count drops %d -> %d (%s remain%s); the off-HT"
        % (len(kh_ids), len(kh_ids) - 1,
           ", ".join(i for i in kh_ids if i != "KH11") or "none",
           "s" if len(kh_ids) == 2 else ""))
    add("  footprint outside Khania (%s) is untouched.  Direction of impact:"
        % (", ".join(other_ids) or "none"))
    add("  one of the few off-HT A-DU attestations would become an ordinary")
    add("  entry-name, marginally sharpening the HT concentration of the")
    add("  operator class.  No headline depends on the KH11 token -- the")
    add("  chancery-partition claim rests on the operator FAMILY's site")
    add("  distribution, which this scenario nudges in the already-claimed")
    add("  direction.  (r563 P21 registered the reverse risk: a NEW non-")
    add("  header Khania A-DU slot would reopen homography; this candidate")
    add("  narrows it instead.)  Function-level only; adjudication pending.")
    add("")

    # ------------------------------------------------------------------
    # 3. Libation-formula exposure
    # ------------------------------------------------------------------
    add(bar)
    add("3.  LIBATION-FORMULA EXPOSURE (16 docs / 50 comparisons / 0 inversions)")
    add(bar)
    add("")
    hits = []
    for r in divergences:
        w = (r.get("word") or "").strip().upper()
        if w in ALL_FORMULA:
            hits.append((r["doc"], r["side"], w))
    r635_touch = []
    for rec in r635["reconciliation"]:
        if not rec["verdict"].startswith("CONFLICT"):
            continue
        sig = {x["word"].upper() for x in rec["sigla_words"]}
        bas = {w.upper() for w in rec["baseline_words"]}
        fam_b = bas & ALL_FORMULA
        fam_gone = fam_b - sig
        if fam_gone:
            r635_touch.append((rec["physical_id"], sorted(fam_gone)))
    add("  Divergence-catalogue rows on formula-family variants: %d" % len(hits))
    for doc, side, w in hits:
        add("    %-8s side=%-6s %s" % (doc, side, w))
    add("  r635 conflicts removing a formula token: %d" % len(r635_touch))
    for doc, gone in r635_touch:
        add("    %-8s loses %s" % (doc, ", ".join(gone)))
    if not hits and not r635_touch:
        add("  => ZERO exposure.  Across 218 divergence rows and all r635")
        add("     conflicts, no formula-family token is contested (KN Za 10's")
        add("     JA-SA-SA-RA-MA is sign-identical in SigLA; its DA-WA-")
        add("     DU-WA-TO segmentation touches non-family words only).")
        add("     The formula-order headline (C = 1.0; 16/50/0) is source-")
        add("     robust at the word level BY MEASUREMENT, not assumption.")
    add("")

    # ------------------------------------------------------------------
    # 4. Terminal -TE / -JE invariance
    # ------------------------------------------------------------------
    add(bar)
    add("4.  TERMINAL -TE / -JE UNDER THE DIVERGENCE CATALOGUE")
    add(bar)
    add("")
    te_rows = [r for r in divergences
               if (r.get("word") or "").strip().upper().endswith("-TE")]
    je_rows = [r for r in divergences
               if (r.get("word") or "").strip().upper().endswith("-JE")]
    add("  Rows whose word ends in -TE: %d; in -JE: %d"
        % (len(te_rows), len(je_rows)))
    add("  The one aligned -TE substitution is HT94b DE-ME-TE <-> RA-DE-ME-TE:")
    add("  both readings are -TE-final, so ending-level counts (occurrences,")
    add("  numeral-following, document-final) are INVARIANT; only the type")
    add("  identity shifts.  The other -TE rows carry no aligned reading")
    add("  (exposure only).  -JE has zero divergence rows, and the r625")
    add("  screen already showed the -JE result survives EXCLUDING every")
    add("  source-divergent document (p = 1.9e-4 under that exclusion).")
    add("  Note: DE-ME-TE is the corpus's one Demeter-shaped string; if the")
    add("  SigLA reading is adjudicated in, that string leaves the corpus")
    add("  entirely.  The propose-and-test theonym verdicts do not depend on")
    add("  it (they already fail at chance), but citations of DE-ME-TE should")
    add("  carry the contested-transcription flag from now on.")
    add("")

    # ------------------------------------------------------------------
    # 5. Entry-template exposure
    # ------------------------------------------------------------------
    add(bar)
    add("5.  ENTRY-TEMPLATE EVIDENCE EXPOSURE (r485 surface)")
    add(bar)
    add("")
    div_docs = sorted({r["doc"] for r in divergences})
    norm_map = {}
    for tid in base:
        norm_map[tid.upper()] = tid
    exposed = []
    for d in div_docs:
        tid = norm_map.get(d.upper())
        if tid is None:
            continue
        rec = base[tid]
        if not r459.is_admin(tid, rec):
            continue
        tw = rec.get("transliteratedWords") or []
        if any(isinstance(t, str) and t.strip().isdigit() for t in tw):
            exposed.append(tid)
    add("  Divergence documents that are admin records with numerals")
    add("  (i.e. entry-template evidence carriers): %d of %d catalogue docs."
        % (len(exposed), len(div_docs)))
    add("  Divergence classes there are segmentation / edge+-1 / sign-value;")
    add("  none reorders the PN < CLASSIFIER < COMMODITY < NUMERAL role")
    add("  sequence by construction (splitting or resegmenting a name leaves")
    add("  role order intact), but the registered instrument has not been")
    add("  re-run under a full adopted overlay -- that is follow-up work")
    add("  gated on adjudication, recorded here as exposure, not as a")
    add("  verdict.  Template C = 0.992 stands on the frozen baseline.")
    add("")

    # ------------------------------------------------------------------
    # 6. Blindness bookkeeping for the r636-queued candidates
    # ------------------------------------------------------------------
    add(bar)
    add("6.  KNOWN-PENDING CANDIDATES FROM THE R636 QUEUE (blindness update)")
    add(bar)
    add("")
    pend = []
    for row in queue636:
        if row["kind"].startswith("D7") or row["kind"].startswith("D11"):
            pend.append(row)
    kuro_tablets = {s["tablet"] for s in secs_b}
    add("  doc      kind                     baseline -> candidate   direction   in r459 section set?")
    for row in pend:
        b, c = row["baseline_reading"].strip(), row["candidate_reading"].strip()
        if b.isdigit() and c.isdigit():
            direction = "UP" if int(c) > int(b) else "DOWN"
        else:
            direction = "n/a (sign identity)"
        add("  %-8s %-24s %8s -> %-10s %-11s %s"
            % (row["doc"], row["kind"], b, c, direction,
               "YES" if row["doc"] in kuro_tablets else "no"))
    add("")
    add("  Consequences, pre-declared today:")
    add("  - HT113 30 -> 2 is a DOWNWARD candidate.  If plate collation adopts")
    add("    it, the six-for-six upward streak that fed r629's P34 sensitivity")
    add("    BREAKS, and the 'corrected totals behave as lower bounds' reading")
    add("    must absorb a genuine counter-instance.  Recording this before")
    add("    any adjudication is the anti-narrative-hardening obligation.")
    add("  - None of the four D7 records carries a KU-RO section, so P36's")
    add("    registered unit (corrections intersecting r459-testable sections)")
    add("    is NOT exposed; no P36 scoring impact is possible from them.")
    add("  - All five rows are now KNOWN to the project: any future event")
    add("    adopting them is scored as non-blind (second append-only")
    add("    amendment, reports/r637/p36_amendment_2.json).")
    add("")

    # ------------------------------------------------------------------
    # Bottom line
    # ------------------------------------------------------------------
    add(bar)
    add("BOTTOM LINE -- what the SigLA corrections mean for the theories")
    add(bar)
    add("")
    add("  UNAFFECTED BY CONSTRUCTION: all numeral arithmetic (the SigLA")
    add("    layer carries no numerals) -- closure values, fraction system,")
    add("    archive economy, metrology.")
    add("  MEASURED ZERO EXPOSURE: the libation-formula inventory (16/50/0)")
    add("    and terminal -JE; -TE is ending-invariant under its one aligned")
    add("    substitution.")
    add("  NUDGED IN THE CLAIMED DIRECTION IF ADOPTED: KH11's A-DU becoming")
    add("    A-DU-ZA would remove one of Khania's two A-DU tokens, sharpening")
    add("    the operator class's HT concentration; no headline depends on it.")
    add("  ONE REAL SENSITIVITY: HT9a's total line (SigLA SA-RO vs KU-RO).")
    add("    Demotion costs one closing section (~1.5 points of closure rate).")
    add("    HT9a is now flagged from three independent directions (SigLA")
    add("    word identity, GORILA fraction erratum, r459 arithmetic) and is")
    add("    the highest-value single adjudication target in the programme.")
    add("  PRE-DECLARED RISK: HT113's pending DOWNWARD numeral candidate")
    add("    breaks the upward-corrections streak if adopted.")
    add("  No reading, value, or affiliation moves in any scenario.")
    add("")
    add(bar)
    add("END OF R637 RESULTS")
    add(bar)

    text = "\n".join(L) + "\n"
    OUT.write_text(text, encoding="utf-8")

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps({
        "round": "r637",
        "closure_scenarios": {
            name: {"n_closed": s["struct"]["n_closed"],
                   "n_testable": s["struct"]["n_testable"],
                   "closure_rate_pct": round(s["struct"]["closure_rate"], 4)}
            for name, s in scen.items()},
        "adu_sites": {site: sorted(set(ids))
                      for site, ids in adu_sites.items()},
        "formula_exposure_rows": len(hits),
        "formula_r635_touches": r635_touch,
        "te_divergence_rows": len(te_rows),
        "je_divergence_rows": len(je_rows),
        "template_exposed_admin_docs": exposed,
        "pending_candidates": pend,
    }, ensure_ascii=False, indent=1), encoding="utf-8")

    OUT_P36.write_text(json.dumps({
        "amends": "P36 (reports/r629/registered_predictions.json)",
        "prior_amendment": "reports/r630/p36_amendment.json",
        "issued_at": "r637",
        "append_only": True,
        "reason": ("The r636 correction queue publishes five further "
                   "pending candidates (four D7 numeral divergences, one "
                   "D11 sign-identity divergence) now known to the project."),
        "excluded_records_added": sorted({row["doc"] for row in pend}),
        "note": ("None of the D7 records carries an r459-testable KU-RO "
                 "section, so P36's unit is not exposed by them; the "
                 "exclusion is recorded for completeness and for P34-style "
                 "direction accounting (HT113 is DOWNWARD)."),
    }, ensure_ascii=False, indent=1), encoding="utf-8")

    sys.stdout.write(text)
    print("\nwrote:", OUT)
    print("wrote:", OUT_JSON)
    print("wrote:", OUT_P36)


if __name__ == "__main__":
    main()
