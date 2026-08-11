"""R652 -- MASTER CORRECTION QUEUE + LIVE-PREDICTION REGISTER
          (+ stroke-edit typology for the pending numerals).

The correction queue now lives in five places (r635 queue, r636 status,
r638 HT9a adjudication, r647 gap closures, r630/r637 pending-errata
declarations), and the live forward predictions in three (r629 P36, its
two amendments, r644 P37).  This round consolidates both into single
regenerable surfaces:

  reports/queue/CURRENT_QUEUE.tsv    -- one row per item, latest status,
                                        resolving round cited;
  reports/queue/LIVE_PREDICTIONS.json - every live forward prediction
                                        with its amendments, plus the
                                        r563 P01-P35 one-line statuses.

It also adds the stroke-edit typology for every pending numeral
divergence: under the additive Aegean notation (units | tens | hundreds
as distinct stroke classes), each candidate correction is classified by
its minimal stroke edit -- ADD_UNITS(n), ADD_TENS(n),
RECLASSIFY(class->class), or MIXED -- because the edit class predicts
how easily a GORILA plate can adjudicate it (a one-stroke addition is a
lacuna question; a reclassification is a stroke-shape question).

Deterministic aggregation over committed inputs; no new science claims.
FIREWALL: stewardship only.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

REPO = Path(__file__).resolve().parents[1]
OUT = REPO / "analysis/r652_queue_and_prediction_consolidation_results.txt"
QDIR = REPO / "reports/queue"
OUT_QUEUE = QDIR / "CURRENT_QUEUE.tsv"
OUT_PRED = QDIR / "LIVE_PREDICTIONS.json"


def load_tsv(p: Path) -> list[dict]:
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def decompose(n: int) -> tuple[int, int, int]:
    return n // 100, (n // 10) % 10, n % 10


def stroke_edit(old: int, new: int) -> str:
    ho, to, uo = decompose(old)
    hn, tn, un = decompose(new)
    dh, dt, du = hn - ho, tn - to, un - uo
    parts = []
    if dh:
        parts.append(f"{'ADD' if dh > 0 else 'REMOVE'}_HUNDREDS({abs(dh)})")
    if dt:
        parts.append(f"{'ADD' if dt > 0 else 'REMOVE'}_TENS({abs(dt)})")
    if du:
        parts.append(f"{'ADD' if du > 0 else 'REMOVE'}_UNITS({abs(du)})")
    # reclassification pattern: equal-count swap between adjacent classes
    if len(parts) == 2 and dh == 0 and dt == -du and dt != 0:
        return f"RECLASSIFY_{abs(dt)}(units<->tens)"
    if len(parts) == 2 and du == 0 and dh == -dt and dh != 0:
        return f"RECLASSIFY_{abs(dh)}(tens<->hundreds)"
    return "+".join(parts) if parts else "NO_CHANGE"


# ---------------------------------------------------------------------------
# The consolidated queue (latest status per item, resolving round cited).
# Sources: r635 queue, r636 status, r638, r647, r630/r637 declarations.
# ---------------------------------------------------------------------------
PENDING_NUMERALS = [
    # (doc, old, new, witness, note)
    ("HT4", 1, 2, "Younger via r636", ""),
    ("HT10a", 14, 104, "Younger via r636", ""),
    ("HT113", 30, 2, "Younger via r636",
     "DOWNWARD -- breaks the upward-corrections streak if adopted (r637)"),
    ("HT17", 37, 38, "Younger via r636", ""),
    ("HT27a", 335, 355, "GORILA via zolden errata (r630)",
     "residual would move -13 -> -33, away from closure (pre-declared)"),
]

QUEUE = [
    # (item, kind, status, resolved_by, action)
    ("HT9a operator word", "word divergence",
     "RESOLVED_ALIGNMENT_ARTIFACT", "r638",
     "closed; SigLA carries KU-RO inside the A-RU-KU-RO join"),
    ("HT9a KU-RO fraction 3/4 vs 1/5", "fraction erratum",
     "OPEN_PLATE_COLLATION", "r630/r639",
     "closure verdict-invariant; no pin depends on it"),
    ("KH 101 duplicate", "duplicate adjudication",
     "RESOLVED_POPULATED_LAST_ENTRY", "r636", "closed"),
    ("KH 105 DE-KI-TI length", "word conflict",
     "PARTIALLY_RESOLVED_BASELINE_LENGTH", "r636",
     "three signs supported; exact identities need edition/plate"),
    ("KE 6 / KH 93 extraction gaps", "extraction gap",
     "RESOLVED_BOTH_SOURCES_EMPTY", "r647", "closed"),
    ("KH 103 / KN 49 / KN 54 extraction gaps", "extraction gap",
     "RESOLVED_CONSISTENT_OR_PARTIAL", "r647",
     "closed; KN 49 adds a SigLA MM IIA dating"),
    ("PE 1 / PE 2 / PK 1 / GO 2 / KH 104 word conflicts", "word conflict",
     "OPEN_ADJUDICATION", "r635/r636",
     "SigLA drawing / edition page per document"),
    ("KN Za 10 segmentation (DA-WA-DU-WA-TO)", "segmentation",
     "OPEN_ADJUDICATION", "r635",
     "libation-adjacent; formula tokens unaffected (r637)"),
    ("PH 54 + DU-TI", "source-overlay candidate",
     "SOURCE_OVERLAY_CANDIDATE", "r636",
     "drawing-supported; pending edition-level rebase"),
    ("AP Za 2 -TA vs -NU", "sign identity",
     "OPEN_PLATE_COLLATION", "r636", "three editors vs GORILA baseline"),
    ("HT94b DE-ME-TE vs RA-DE-ME-TE", "word divergence",
     "OPEN_FLAGGED_CONTESTED", "r635/r637",
     "ending-invariant; Demeter-shaped string flagged"),
    ("HT130 KU-RO / HT28a SA-RA2 rows", "exposure only",
     "NO_ALIGNED_READING", "r637",
     "extraction absence is not an absence claim; HT130 section is "
     "NO-TOTAL [DMG]"),
    ("HT 115a A718 vs quadruple 1/5 cluster", "fraction sign",
     "OPEN_DRAWING_ADJUDICATION", "r639",
     "arithmetic impact zero (cluster unvalued)"),
    ("Khania LM IIIA phase conflicts (KH100, KH102, KHWc2117)",
     "dating conflict", "OPEN_EDITION_ADJUDICATION", "r641",
     "the 'latest Linear A' tail; no headline rests on it"),
    ("KN Zf 13 era conflict (LM IA vs MM III)", "dating conflict",
     "OPEN_OBJECT_CLASS_DISPUTE", "r641",
     "metal object outside the admin evidence; strata untouched"),
]


def main() -> None:
    L: list[str] = []
    add = L.append
    bar = "=" * 78
    add(bar)
    add("R652 -- MASTER CORRECTION QUEUE + LIVE-PREDICTION REGISTER")
    add(bar)
    add("")
    add("Consolidates r630/r635/r636/r637/r638/r639/r641/r647 into single")
    add("regenerable surfaces under reports/queue/.")
    add("")

    add(bar)
    add("1.  PENDING NUMERAL CANDIDATES -- STROKE-EDIT TYPOLOGY")
    add(bar)
    add("")
    add("  doc     old -> new   witness                       stroke edit")
    num_rows = []
    for doc, old, new, witness, note in PENDING_NUMERALS:
        edit = stroke_edit(old, new)
        add("  %-7s %4d -> %-5d %-29s %s"
            % (doc, old, new, witness, edit))
        if note:
            add("          %s" % note)
        num_rows.append({"doc": doc, "old": old, "new": new,
                         "witness": witness, "stroke_edit": edit,
                         "note": note})
    add("")
    add("  Reading: HT4/HT17 are single added unit strokes and HT27a two")
    add("  added ten-strokes (lacuna-class questions -- the easiest plate")
    add("  adjudications); HT10a 14 -> 104 is a clean one-stroke")
    add("  ten->hundred reclassification, the same edit class as the")
    add("  adopted HT67 402 -> 420 (units->tens); HT113 30 -> 2 is the one")
    add("  multi-stroke re-read (hardest class).  All five stay non-blind")
    add("  for P34/P36 scoring (r637 amendment).")
    add("")

    add(bar)
    add("2.  CURRENT QUEUE (one row per item; resolved items retained for")
    add("    traceability)")
    add(bar)
    add("")
    n_open = 0
    for item, kind, status, by, action in QUEUE:
        flag = "OPEN" if status.startswith(("OPEN", "SOURCE",
                                            "PARTIALLY")) else "closed"
        if flag == "OPEN":
            n_open += 1
        add("  [%-6s] %-52s %s" % (flag, item[:52], status))
        add("           kind=%s; by %s; %s" % (kind, by, action))
    add("")
    add("  Open items: %d (plus the 5 pending numerals above)." % n_open)
    add("  Every open item's unlock is a drawing, an edition page, or a")
    add("  GORILA plate -- none is compute-bound.")
    add("")

    add(bar)
    add("3.  LIVE FORWARD PREDICTIONS")
    add(bar)
    add("")
    preds = {
        "P36": {
            "frozen_at": "r629",
            "title": "Arithmetic-residual flags anticipate editorial "
                     "corrections",
            "register": "reports/r629/registered_predictions.json",
            "amendments": ["reports/r630/p36_amendment.json "
                           "(excludes HT9a, HT13, HT27a, HT123a)",
                           "reports/r637/p36_amendment_2.json "
                           "(excludes HT4, HT10a, HT113, HT17, APZa2)"],
            "scoring_event": "next FC-H event with corrections touching "
                             "r459-testable sections not in the exclusion "
                             "lists",
            "standing_flag_list": "reports/r629/flag_list.json "
                                  "(corrected-candidate list, 9 tablets)",
        },
        "P37": {
            "frozen_at": "r644",
            "title": "Roundel A- onset pattern holds on genuinely new "
                     "roundels",
            "register": "reports/r644/registered_predictions.json",
            "amendments": [],
            "scoring_event": ">= 5 new roundel records with a parsable "
                             "first multi-sign word (RILA-S1 crosswalk or "
                             "new pinned revision); else UNDERPOWERED",
        },
    }
    for pid, p in preds.items():
        add("  %s (frozen %s): %s" % (pid, p["frozen_at"], p["title"]))
        add("      register: %s" % p["register"])
        for a in p["amendments"]:
            add("      amendment: %s" % a)
        add("      scores at: %s" % p["scoring_event"])
        add("")
    add("  r563 P01-P35: 31 NOT_TRIGGERED, 1 NON_PREDICTION (P35, the")
    add("  affiliation firewall), and P12/P33/P34 adjudicated by r632 as")
    add("  TRIGGER_NOT_MET sensitivities (registered thresholds unfired).")
    add("  The full scorecard remains reports/r617_prediction_scorecard.tsv")
    add("  with the r632 adjudication in reports/r632/.")
    add("")
    add("  FIREWALL: stewardship only; no claim moves.")
    add("")
    add(bar)
    add("END OF R652 RESULTS")
    add(bar)

    text = "\n".join(L) + "\n"
    OUT.write_text(text, encoding="utf-8")

    QDIR.mkdir(parents=True, exist_ok=True)
    with open(OUT_QUEUE, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["item", "kind", "status", "resolved_or_tracked_by",
                    "action_or_unlock"])
        for row in QUEUE:
            w.writerow(row)
        for r in num_rows:
            w.writerow([f"{r['doc']} numeral {r['old']} -> {r['new']}",
                        "pending numeral (non-blind)",
                        "OPEN_PLATE_COLLATION",
                        "r636/r637",
                        f"stroke edit {r['stroke_edit']}"
                        + (f"; {r['note']}" if r["note"] else "")])

    OUT_PRED.write_text(json.dumps({
        "round": "r652",
        "live_predictions": preds,
        "pending_numerals": num_rows,
        "r563_status": "31 NOT_TRIGGERED / 1 NON_PREDICTION / P12,P33,P34 "
                       "TRIGGER_NOT_MET sensitivities (r632)",
    }, ensure_ascii=False, indent=1), encoding="utf-8")

    sys.stdout.write(text)
    print("\nwrote:", OUT)
    print("wrote:", OUT_QUEUE)
    print("wrote:", OUT_PRED)


if __name__ == "__main__":
    main()
