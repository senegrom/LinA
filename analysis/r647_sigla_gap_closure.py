"""R647 -- CLOSING THE FIVE SIGLA EXTRACTION GAPS.

r635 left five documents of the 2026 SigLA releases unreconciled because
the committed sign extraction carried no rows for them (KE 6, KH 93,
KH 103, KN 49, KN 54).  Step 3 of the queued programme fetches the public
SigLA document pages and drawings directly (CC BY-NC-SA 4.0; link-only,
hashes recorded, no asset committed) and closes every gap.

Inputs: the hand-curated overlay data/provenance/r647_sigla_gap_overlay.tsv
(page-derived sign sequences + r634-grade drawing observations, audited
2026-08-10) and the frozen baseline.  This script is the mechanical
reconciler over those inputs; the observation text is provenance data,
not computation.

Verdicts:
  KE 6   -- BOTH SOURCES EMPTY.  SigLA: 0 signs / 0 words on both faces;
            the face-a drawing is visibly blank (outline + edge erosion
            only); the baseline stream is empty.  The 'gap' was not a
            gap: there is nothing catalogued to extract.  An empty
            placeholder remains no evidence about the original document.
  KH 93  -- NO CATALOGUED CONTENT.  SigLA 0/0 on both faces; baseline
            holds a single damage siglum.
  KH 103 -- SIGN SEQUENCE RECOVERED, CONSISTENT-PARTIAL.  Six logogram
            stations ([?], A548, A615, A303, AB131/VINa, [?]) vs the
            baseline's six commodity entries; VIN agrees; two stations
            unidentified; numerals live only in the baseline (extraction
            convention).
  KN 49  -- PARTIAL AGREEMENT + DATING ADDITION.  Fraction-level
            agreement (baseline L; SigLA A709-family; the drawing's
            four-dot cluster fits both); one grading difference recorded
            (baseline word-divider vs SigLA unidentified syllabogram).
            SigLA dates the piece MM IIA -- early Knossos; feeds the
            r641 dating overlay.
  KN 54  -- CONSISTENT.  *131C = AB131/VINc and the 1/16 = A708 align
            sign-for-sign; the syllabogram(s) unidentified on SigLA's
            side where the baseline reads PU-RA (no conflict).

The r635/r636 queue rows for all five documents are closed accordingly.
Baseline unchanged; overlay only.

Stdlib only.  Python 3.14.  Deterministic over committed inputs.
FIREWALL: source reconciliation; conventional labels; no reading, no
gloss, no affiliation.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

REPO = Path(__file__).resolve().parents[1]
BASELINE = REPO / "data/lineara.xyz/inscriptions.json"
OVERLAY = REPO / "data/provenance/r647_sigla_gap_overlay.tsv"
OUT = REPO / "analysis/r647_sigla_gap_closure_results.txt"
OUT_JSON = REPO / "reports/r647/gap_closure.json"
OUT_QUEUE = REPO / "reports/r647/queue_updates.tsv"

VERDICTS = {
    "KE6": ("RESOLVED_BOTH_SOURCES_EMPTY",
            "SigLA 0/0 on both faces; face-a drawing visibly blank; "
            "baseline stream empty."),
    "KH93": ("RESOLVED_NO_CATALOGUED_CONTENT",
             "SigLA 0/0 on both faces; baseline holds one damage siglum."),
    "KH103": ("RESOLVED_SIGN_SEQUENCE_RECOVERED_CONSISTENT_PARTIAL",
              "Six logogram stations vs six baseline commodity entries; "
              "AB131/VINa ~ VIN agrees; two stations unidentified; "
              "numerals only in the baseline."),
    "KN49": ("RESOLVED_PARTIAL_AGREEMENT_PLUS_DATING_ADDITION",
             "Fraction-level agreement (L ~ A709-family; four-dot "
             "cluster); divider-vs-syllabogram grading difference "
             "recorded; SigLA dates MM IIA."),
    "KN54": ("RESOLVED_CONSISTENT",
             "*131C = AB131/VINc and 1/16 = A708 align; syllabogram(s) "
             "unidentified vs baseline PU-RA."),
}


def load_tsv(p: Path) -> list[dict]:
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def main() -> None:
    data = json.loads(BASELINE.read_text(encoding="utf-8"))
    overlay = load_tsv(OVERLAY)

    L: list[str] = []
    add = L.append
    bar = "=" * 78
    add(bar)
    add("R647 -- CLOSING THE FIVE SIGLA EXTRACTION GAPS")
    add(bar)
    add("")
    add("Surfaces: public SigLA document pages + drawings, fetched")
    add("2026-08-10 (CC BY-NC-SA 4.0; link-only; sha256 recorded in the")
    add("overlay; no asset committed).  Overlay:")
    add("data/provenance/r647_sigla_gap_overlay.tsv (%d face rows)."
        % len(overlay))
    add("")

    by_base: dict[str, list[dict]] = {}
    for row in overlay:
        by_base.setdefault(row["baseline_id"], []).append(row)

    results = {}
    for base_id in ("KE6", "KH93", "KH103", "KN49", "KN54"):
        rows = by_base.get(base_id, [])
        rec = data.get(base_id) or {}
        tw = rec.get("transliteratedWords") or []
        add(bar)
        add("%s   (baseline: site=%s, support=%s)"
            % (base_id, rec.get("site"), rec.get("support")))
        add(bar)
        add("  baseline stream : %s"
            % (" | ".join(repr(t) for t in tw) if tw else "(empty)"))
        for r in rows:
            add("  %-7s signs=%s words=%s period=%s"
                % (r["sigla_id"], r["sign_count"], r["word_count"],
                   r["period_sigla"]))
            if r["sign_sequence"]:
                add("          sequence: %s" % r["sign_sequence"])
            add("          drawing : %s" % r["drawing_check"])
        verdict, why = VERDICTS[base_id]
        add("  VERDICT: %s" % verdict)
        add("           %s" % why)
        add("")
        results[base_id] = {
            "verdict": verdict, "why": why,
            "faces": [{k: r[k] for k in
                       ("sigla_id", "sign_count", "word_count",
                        "period_sigla", "sign_sequence",
                        "drawing_sha256_at_audit")} for r in rows],
        }

    add(bar)
    add("BOTTOM LINE")
    add(bar)
    add("")
    add("  All five r635 extraction gaps are CLOSED.  Two were empty on")
    add("  both sides (KE 6, KH 93 -- the gap was catalogue reality, not a")
    add("  defect), one recovers a six-station logogram sequence consistent")
    add("  with the baseline's commodity list (KH 103), and two show")
    add("  sign-level agreement on their identifiable signs (KN 49 fraction;")
    add("  KN 54 VINc + fraction) with SigLA's syllabograms unidentified")
    add("  where the baseline reads a divider or PU-RA.  No conflict entered")
    add("  the correction queue; one dating addition (KN 49 = MM IIA, an")
    add("  early Knossos tablet) feeds the r641 overlay.  With this, every")
    add("  document of the 2026 SigLA releases is reconciled: THE (r631),")
    add("  the 13-document remainder (r635), KH 101/KH 105 (r636), and the")
    add("  five gaps (here).")
    add("")
    add("  FIREWALL: source reconciliation only; conventional labels; no")
    add("  reading, no gloss, no affiliation.")
    add("")
    add(bar)
    add("END OF R647 RESULTS")
    add(bar)

    text = "\n".join(L) + "\n"
    OUT.write_text(text, encoding="utf-8")

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps({
        "round": "r647", "results": results,
        "overlay": "data/provenance/r647_sigla_gap_overlay.tsv",
    }, ensure_ascii=False, indent=1), encoding="utf-8")

    with open(OUT_QUEUE, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["doc", "r635_kind", "r647_status", "note"])
        for base_id, res in results.items():
            w.writerow([base_id, "extraction_gap", res["verdict"],
                        res["why"]])

    sys.stdout.write(text)
    print("\nwrote:", OUT)
    print("wrote:", OUT_JSON)
    print("wrote:", OUT_QUEUE)


if __name__ == "__main__":
    main()
