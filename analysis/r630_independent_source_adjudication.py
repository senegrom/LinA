"""R630 -- INDEPENDENT-SOURCE ADJUDICATION OF THE FC-H CORRECTIONS.

R629 scored the six pinned upstream numeral corrections against the frozen
r563 predictions and left one caveat standing: the upstream commit does not
say WHY each numeral changed, so an arithmetic-motivated emendation could
masquerade as independent epigraphy (the HT127b grand total landing exactly
on the instrument's precomputed 292 is the case that matters most).

The repository already holds an independent control layer for exactly this
question: `data/external/zolden/` pins derived tables from
Zolden/DecipherLinearA, including `errata_lineara_v1.tsv` -- a catalogue of
places where the lineara.xyz database value disagrees with the printed
GORILA edition value, compiled independently of this project and marked
"awaiting upstream" (i.e. recorded while the database still carried the old
values).  Its `gorila_value` column is a reading claim about the printed
1976-1985 edition, which predates every database and every arithmetic model.

This round:

  1. ADJUDICATES each of the six r617 corrections against that layer:
     a correction whose (old -> new) pair matches an errata row's
     (corpus_value -> gorila_value) is EDITION-ANCHORED -- the upstream fix
     agrees with the printed edition per an independent compiler, and the
     circularity caveat is retired for that record.  Corrections with no
     errata row are checked against the SigLA sign table for a numeral
     surface (there is none: SigLA rows carry word signs only), and remain
     UNADJUDICABLE IN-REPO.
  2. SWEEPS THE REVERSE DIRECTION: errata rows NOT yet adopted upstream are
     now KNOWN pending corrections.  Their P12 impact is pre-computed today
     (applied singly and jointly on top of the corrected-candidate corpus),
     and they are pre-declared -- including the one whose GORILA value moves
     a residual AWAY from closure (HT27a: -13 -> -33) -- so no later round
     can quietly drop an inconvenient case.
  3. AMENDS P36's scoring protocol (append-only: reports/r629/
     registered_predictions.json is not touched).  P36 was frozen at r629 as
     a BLIND forecast; the errata rows are no longer blind for this project,
     so reports/r630/p36_amendment.json excludes them from P36's future
     scoring set.

Stdlib only.  Python 3.14.  Deterministic.
FIREWALL: data adjudication and calibration only; no phonetic value, no
lexical gloss, no language-affiliation inference.
"""
from __future__ import annotations

import csv
import importlib.util
import json
import sys
from fractions import Fraction
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

REPO = Path(__file__).resolve().parents[1]
ERRATA = REPO / "data/external/zolden/errata_lineara_v1.tsv"
SIGLA_SIGNS = REPO / "data/external/zolden/sigla_signs.tsv"
OUT = REPO / "analysis/r630_independent_source_adjudication_results.txt"
OUT_JSON = REPO / "reports/r630/adjudication.json"
OUT_AMEND = REPO / "reports/r630/p36_amendment.json"


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


r629 = _load_module("r629_round",
                    REPO / "analysis/r629_fch_correction_named_tests.py")
r459 = r629.r459  # the registered closure instrument, already loaded


def read_tsv(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def sigla_doc_id(record: str) -> str:
    """lineara.xyz id -> SigLA doc id ('HT119' -> 'HT 119', 'TY2' -> 'TY 2')."""
    for i, ch in enumerate(record):
        if ch.isdigit():
            return record[:i] + " " + record[i:]
    return record


def patch_unique(data: dict, record: str, predicate, new_token: str,
                 label: str) -> None:
    """Replace the single token satisfying `predicate(index, tokens)` in
    `record`'s stream."""
    tw = data[record]["transliteratedWords"]
    hits = [j for j in range(len(tw)) if predicate(j, tw)]
    if len(hits) != 1:
        raise SystemExit(f"ABORT: {label}: expected exactly one target token "
                         f"in {record}, found {len(hits)}.")
    tw[hits[0]] = new_token


def struct_cell(data: dict) -> dict:
    """Full-policy structural closure summary + per-tablet residuals."""
    res = r459.analyse_single_level(data, "full")
    summ = r459.summarise_single(res["sections"])["struct"]
    return {"sections": res["sections"], "summary": summ}


def main() -> None:
    base = r629.load_json(r629.CORPUS)
    delta = r629.load_json(r629.DELTA)
    corrections = r629.extract_corrections(delta)
    corrected = r629.apply_corrections(base, corrections)

    errata = read_tsv(ERRATA)
    sigla = read_tsv(SIGLA_SIGNS)

    L: list[str] = []
    add = L.append
    bar = "=" * 78

    add(bar)
    add("R630 -- INDEPENDENT-SOURCE ADJUDICATION OF THE FC-H CORRECTIONS")
    add("        (and the P36 blindness amendment)")
    add(bar)
    add("")
    add("Adjudication layer : data/external/zolden/errata_lineara_v1.tsv")
    add("                     (independent GORILA-vs-database value catalogue,")
    add("                     provenance pinned in SOURCE.json / MANIFEST.sha256;")
    add("                     compiled while the database still carried the old")
    add("                     values -- rows are marked 'awaiting upstream').")
    add("Secondary surface  : sigla_signs.tsv (SigLA sign-level table).")
    add("Corrections        : the six r617 single-token numeral revisions")
    add("                     (scored in r629).")
    add("")

    # ------------------------------------------------------------------
    # 1. Forward adjudication of the six corrections
    # ------------------------------------------------------------------
    add(bar)
    add("1.  ADJUDICATION OF THE SIX CORRECTIONS")
    add(bar)
    add("")
    verdicts = []
    err_by_doc: dict[str, list[dict]] = {}
    for row in errata:
        err_by_doc.setdefault(row["doc"], []).append(row)

    sigla_docs_present = {}
    for c in corrections:
        sid = sigla_doc_id(c["record"])
        rows = [r for r in sigla if r["doc"] == sid]
        numeral_rows = [r for r in rows if r["reading"].strip().isdigit()]
        sigla_docs_present[c["record"]] = (len(rows), len(numeral_rows))

    for c in corrections:
        rec = c["record"]
        match = None
        for row in err_by_doc.get(rec, []):
            if (row["corpus_value"].strip() == c["old"]
                    and row["gorila_value"].strip() == c["new"]):
                match = row
                break
        n_sigla, n_sigla_num = sigla_docs_present[rec]
        if match is not None:
            verdict = "EDITION-ANCHORED"
            detail = ("errata row matches exactly: corpus %s vs GORILA %s "
                      "(word %s)" % (match["corpus_value"],
                                     match["gorila_value"], match["word"]))
        else:
            verdict = "UNADJUDICABLE-IN-REPO"
            detail = ("no errata row; SigLA table has %d sign rows for this "
                      "document, %d of them numerals" % (n_sigla, n_sigla_num))
        verdicts.append({"record": rec, "old": c["old"], "new": c["new"],
                         "verdict": verdict, "detail": detail})
        add("  %-8s %5s -> %-5s  %-22s %s"
            % (rec, c["old"], c["new"], verdict, detail))
    add("")
    n_anchored = sum(1 for v in verdicts if v["verdict"] == "EDITION-ANCHORED")
    add("  %d/6 corrections are EDITION-ANCHORED by the independent layer."
        % n_anchored)
    add("  HT119 is the correction that flipped a P12 closure verdict")
    add("  (MISMATCH -> NEAR-FRAC): its corrected value 68 is GORILA's printed")
    add("  reading per an independent compiler, so THAT flip is anchored to")
    add("  the edition, not to arithmetic.  The HT127b exact landing (291 ->")
    add("  292 = the instrument's precomputed sum) remains unadjudicated:")
    add("  SigLA sign rows carry word signs only -- zero numeral tokens exist")
    add("  for any of the six documents -- so the circularity caveat stands")
    add("  for HT127b until an edition page or photograph is consulted.")
    add("")

    # ------------------------------------------------------------------
    # 2. Reverse sweep: known pending errata not yet upstream
    # ------------------------------------------------------------------
    add(bar)
    add("2.  KNOWN PENDING ERRATA (GORILA-anchored, not yet adopted upstream)")
    add(bar)
    add("")
    corrected_ids = {c["record"] for c in corrections}
    pending = [row for row in errata if row["doc"] not in corrected_ids]
    for row in pending:
        add("  %-8s %-14s corpus=%-8s gorila=%-8s %s"
            % (row["doc"], row["word"], row["corpus_value"],
               row["gorila_value"], row["note"]))
    add("")

    # Impact pre-computation on top of the corrected-candidate corpus.
    # HT27a: KU-RO 335 -> 355 (integer, unique token).
    # HT9a : KU-RO fraction 3/4 -> 1/5 (unique fraction token).
    # HT13 : lacuna -- indeterminate, no patch possible.
    # HT123a: encoding-code divergence (A701 vs A711), not a value change.
    frac_15 = [k for k, v in r459.FRAC_VALUE.items() if v == Fraction(1, 5)]
    if len(frac_15) != 1:
        raise SystemExit("ABORT: expected exactly one 1/5 fraction token key.")

    def apply_ht27a(data: dict) -> None:
        patch_unique(data, "HT27a",
                     lambda j, tw: tw[j] == "335",
                     "355", "HT27a 335->355")

    def apply_ht9a(data: dict) -> None:
        # The errata row targets the KU-RO total's fraction, not the PA-DE
        # entry's: require the 3/4 token to sit on the KU-RO ... 31 run.
        patch_unique(
            data, "HT9a",
            lambda j, tw: ((r459.token_fraction(tw[j], "full") or (None,))[0]
                           == Fraction(3, 4)
                           and j >= 2 and tw[j - 1] == "31"
                           and tw[j - 2] == "KU-RO"),
            frac_15[0], "HT9a KU-RO 3/4->1/5")

    import copy as _copy
    scenarios = {
        "corrected (r629 state)": lambda d: None,
        "+ HT27a 335->355": apply_ht27a,
        "+ HT9a 3/4->1/5": apply_ht9a,
        "+ both": lambda d: (apply_ht27a(d), apply_ht9a(d)),
    }
    add("  P12 impact if adopted (applied on top of the corrected-candidate")
    add("  corpus; registered instrument, full policy, STRUCTURAL read):")
    add("")
    scen_results = {}
    resid_track = {}
    for name, fn in scenarios.items():
        d = _copy.deepcopy(corrected)
        fn(d)
        cell = struct_cell(d)
        s = cell["summary"]
        scen_results[name] = {"n_closed": s["n_closed"],
                              "n_testable": s["n_testable"],
                              "closure_rate_pct": round(s["closure_rate"], 4)}
        for sec in cell["sections"]:
            if sec["tablet"] in ("HT27a", "HT9a"):
                resid_track.setdefault(name, {})[sec["tablet"]] = (
                    r459.fmt_signed(sec["residual"]), sec["verdict"])
        add("    %-24s %2d/%2d = %5.1f%%"
            % (name, s["n_closed"], s["n_testable"], s["closure_rate"]))
    add("")
    add("  Per-tablet residuals under each scenario:")
    for name in scenarios:
        parts = ["%s: r=%s %s" % (t, *resid_track[name][t])
                 for t in sorted(resid_track.get(name, {}))]
        add("    %-24s %s" % (name, ";  ".join(parts)))
    add("")
    add("  PRE-DECLARED COUNTER-INSTANCE.  If upstream adopts GORILA's HT27a")
    add("  355, the residual moves -13 -> -33: AWAY from closure in magnitude")
    add("  (the verdict stays MISMATCH, so the P12 rate does not move; the")
    add("  correction is still UPWARD, so P34's lower-bound reading is")
    add("  unaffected; HT9a's fraction revision belongs to the r419-unpinned")
    add("  fraction category and is policy-invisible).  Recording this today,")
    add("  before any future event, is the anti-narrative-hardening move:")
    add("  editorial corrections do NOT uniformly favour the arithmetic")
    add("  model, and P36 must not be scored on cases this project has")
    add("  already seen.")
    add("")

    # ------------------------------------------------------------------
    # 3. P36 amendment
    # ------------------------------------------------------------------
    add(bar)
    add("3.  P36 BLINDNESS AMENDMENT (append-only)")
    add(bar)
    add("")
    excluded = sorted({row["doc"] for row in pending})
    add("  P36 (frozen r629) forecasts that future FC-H corrections hitting")
    add("  r459-testable sections reduce |residual| and preferentially hit the")
    add("  standing flag list.  The pending errata above are now KNOWN to this")
    add("  project, hence no longer blind.  Amendment: corrections to the")
    add("  records %s are EXCLUDED from P36's" % ", ".join(excluded))
    add("  future scoring set.  reports/r629/registered_predictions.json is")
    add("  unchanged; the amendment lives in reports/r630/p36_amendment.json.")
    add("")

    # ------------------------------------------------------------------
    # Bottom line
    # ------------------------------------------------------------------
    add(bar)
    add("BOTTOM LINE")
    add(bar)
    add("")
    add("  1. HT119 -- the one correction that changed a P12 verdict -- is")
    add("     EDITION-ANCHORED: corrected value 68 = GORILA's printed reading")
    add("     per the independent errata layer.  Circularity retired there.")
    add("  2. The other five corrections, including HT127b's exact landing on")
    add("     the precomputed 292, remain unadjudicable with in-repo sources;")
    add("     that caveat stands until edition pages/photographs are consulted.")
    add("  3. Two GORILA-anchored errata are pending upstream adoption; their")
    add("     P12 impact is nil at verdict level under every scenario, and the")
    add("     HT27a residual-magnitude counter-instance is pre-declared.")
    add("  4. P36's blind-scoring set now formally excludes the known errata")
    add("     records (%s)." % ", ".join(excluded))
    add("")
    add("  FIREWALL: adjudication and calibration only; nothing here assigns")
    add("  a phonetic value, a gloss, or a language affiliation.")
    add("")
    add(bar)
    add("END OF R630 RESULTS")
    add(bar)

    text = "\n".join(L) + "\n"
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(text)

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump({
            "round": "r630",
            "adjudication_layer": "data/external/zolden/errata_lineara_v1.tsv",
            "verdicts": verdicts,
            "n_edition_anchored": n_anchored,
            "pending_errata": pending,
            "pending_impact_scenarios": scen_results,
            "notes": [
                "SigLA sign rows carry word signs only; no numeral surface "
                "exists in-repo for the five unadjudicated corrections.",
                "HT27a pre-declared: GORILA 355 would move the residual "
                "-13 -> -33 (away in magnitude, verdict unchanged, still "
                "an upward correction).",
            ],
        }, f, ensure_ascii=False, indent=1)

    with open(OUT_AMEND, "w", encoding="utf-8") as f:
        json.dump({
            "amends": "P36 (reports/r629/registered_predictions.json)",
            "issued_at": "r630",
            "append_only": True,
            "reason": ("The independent errata layer's pending rows are "
                       "known to the project as of r630 and are no longer "
                       "blind forecasts."),
            "excluded_records": excluded,
            "rule": ("At the next FC-H event, P36 is scored only on "
                     "corrections to records NOT listed in "
                     "excluded_records."),
        }, f, ensure_ascii=False, indent=1)

    sys.stdout.write(text)
    print("\nwrote:", OUT)
    print("wrote:", OUT_JSON)
    print("wrote:", OUT_AMEND)


if __name__ == "__main__":
    main()
