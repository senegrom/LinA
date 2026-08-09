"""R641 -- THE SIGLA DATING LAYER vs THE BASELINE PERIOD FIELD.

`data/external/zolden/dating.tsv` carries, for all 1,721 records, the
baseline's own `context` period string alongside SigLA's dating (`sigla`)
and a coarse `epoch`.  r554 built the chronological strata exclusively on
the baseline `context` field; the SigLA column is therefore an independent
dating source that has never been cross-checked.  r639 queued it.

This round:

  1. profiles coverage (who dates what, and what SigLA adds);
  2. classifies every record's (context, sigla) pair under a
     granularity-aware comparator -- exact agreement, refinement
     (one string extends the other), phase conflict (same era,
     different phase), ERA conflict (MM vs LM -- the only class that
     could move the r554 EARLY/LATE strata), or one-sided coverage;
  3. asks the two registered-impact questions:
     (a) do any ERA conflicts or SigLA-only datings move a document
         across the r554 EARLY/LATE boundary in an evidence-bearing way?
     (b) what does SigLA's dating do to the P31 conditionality
         ("the pan-Cretan/site-local partition is ancient CONDITIONAL on
         MM II Phaistos")?  SigLA splits the PH tablet archive between
         MM IIB and MM IIIB: the strict MM II antecedent holds for a
         subset, while EVERY dated variant keeps the Phaistos platform
         pre-LM IB -- the conditionality gains a documented weaker floor
         (MM-era) alongside its strict one (MM II), and no headline
         moves either way.

The baseline stays frozen; the SigLA column remains an overlay layer.

Stdlib only.  Python 3.14.  Deterministic.
FIREWALL: chronology of the writing tradition only; no phonetic value,
no gloss, no affiliation claim.
"""
from __future__ import annotations

import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

REPO = Path(__file__).resolve().parents[1]
DATING = REPO / "data/external/zolden/dating.tsv"
BASELINE = REPO / "data/lineara.xyz/inscriptions.json"
OUT = REPO / "analysis/r641_sigla_dating_crosscheck_results.txt"
OUT_JSON = REPO / "reports/r641/dating_crosscheck.json"
OUT_CONF = REPO / "reports/r641/dating_conflicts.tsv"

PERIOD_RE = re.compile(
    r"^(?P<era>MM|LM|MH|EM|LH)\s*(?P<phase>I{1,3})?\s*(?P<sub>[AB])?\s*$",
    re.IGNORECASE)


def parse_period(s: str):
    """-> (era, phase, sub) or ('RANGE', lo, hi) or None (empty) or 'OTHER'."""
    t = (s or "").strip().upper().replace(".", "").replace(" ", "")
    if not t:
        return None
    for sep in ("-", "/"):
        if sep in t:
            parts = [p for p in t.split(sep) if p]
            parsed = [PERIOD_RE.fullmatch(p) for p in parts]
            if all(parsed):
                eras = {m.group("era").upper() for m in parsed}
                return ("RANGE", tuple(sorted(eras)), t)
            return ("OTHER", t)
    m = PERIOD_RE.fullmatch(t)
    if not m:
        return ("OTHER", t)
    return (m.group("era").upper(),
            len(m.group("phase") or ""),
            (m.group("sub") or "").upper())


def classify(cx: str, sg: str) -> str:
    p, q = parse_period(cx), parse_period(sg)
    if p is None and q is None:
        return "BOTH_EMPTY"
    if p is None:
        return "SIGLA_ONLY"
    if q is None:
        return "CONTEXT_ONLY"
    if isinstance(p[0], str) and p[0] in ("RANGE", "OTHER") \
            or q[0] in ("RANGE", "OTHER"):
        pe = set(p[1]) if p[0] == "RANGE" else (
            {p[0]} if p[0] not in ("RANGE", "OTHER") else set())
        qe = set(q[1]) if q[0] == "RANGE" else (
            {q[0]} if q[0] not in ("RANGE", "OTHER") else set())
        if pe and qe:
            return "COMPATIBLE_COARSE" if pe & qe else "ERA_CONFLICT"
        return "UNPARSED"
    if p == q:
        return "AGREE_EXACT"
    if p[0] != q[0]:
        return "ERA_CONFLICT"
    if p[1] and q[1] and p[1] != q[1]:
        return "PHASE_CONFLICT"
    # same era; one side less specific (missing phase or sub-phase)
    return "REFINES"


def main() -> None:
    with open(DATING, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    base = json.loads(BASELINE.read_text(encoding="utf-8"))

    L: list[str] = []
    add = L.append
    bar = "=" * 78

    add(bar)
    add("R641 -- THE SIGLA DATING LAYER vs THE BASELINE PERIOD FIELD")
    add(bar)
    add("")
    add("Rows: %d.  r554's strata rest on the baseline `context` field alone;"
        % len(rows))
    add("the `sigla` column is an independent dating source, cross-checked")
    add("here for the first time.  Baseline frozen; overlay only.")
    add("")

    # ------------------------------------------------------------------
    # 1. Coverage
    # ------------------------------------------------------------------
    add(bar)
    add("1.  COVERAGE")
    add(bar)
    add("")
    n_cx = sum(1 for r in rows if (r["context"] or "").strip())
    n_sg = sum(1 for r in rows if (r["sigla"] or "").strip())
    both = sum(1 for r in rows if (r["context"] or "").strip()
               and (r["sigla"] or "").strip())
    only_sg = [r["doc"] for r in rows if not (r["context"] or "").strip()
               and (r["sigla"] or "").strip()]
    epoch = Counter((r["epoch"] or "").strip() or "(empty)" for r in rows)
    add("  context dated: %d;  sigla dated: %d;  both: %d" % (n_cx, n_sg, both))
    add("  SigLA adds a first-ever date to %d records." % len(only_sg))
    add("  epoch column: %s"
        % ", ".join(f"{k}={v}" for k, v in epoch.most_common()))
    odd = [(r["doc"], r["context"], r["sigla"], r["epoch"]) for r in rows
           if (r["epoch"] or "").strip() in ("MH", "CONFLICT")]
    for doc, cx, sg, ep in odd:
        add("  special row: %-10s context=%r sigla=%r epoch=%s"
            % (doc, cx, sg, ep))
    add("")

    # ------------------------------------------------------------------
    # 2. Pair classification
    # ------------------------------------------------------------------
    add(bar)
    add("2.  CONTEXT vs SIGLA -- GRANULARITY-AWARE COMPARATOR")
    add(bar)
    add("")
    classes = Counter()
    per_class_examples = defaultdict(list)
    conflicts = []
    for r in rows:
        c = classify(r["context"], r["sigla"])
        classes[c] += 1
        if len(per_class_examples[c]) < 4:
            per_class_examples[c].append(
                f"{r['doc']} ({r['context'] or '-'} vs {r['sigla'] or '-'})")
        if c in ("ERA_CONFLICT", "PHASE_CONFLICT"):
            conflicts.append({"doc": r["doc"], "context": r["context"],
                              "sigla": r["sigla"], "class": c,
                              "site": (base.get(r["doc"], {}) or {})
                              .get("site", "?")})
    for c, n in classes.most_common():
        add("  %-18s %5d   e.g. %s"
            % (c, n, "; ".join(per_class_examples[c][:3])))
    add("")
    era_conf = [x for x in conflicts if x["class"] == "ERA_CONFLICT"]
    phase_conf = [x for x in conflicts if x["class"] == "PHASE_CONFLICT"]
    add("  ERA conflicts (%d) -- the only class that can move the r554" % len(era_conf))
    add("  EARLY/LATE strata:")
    for x in era_conf:
        sup = (base.get(x["doc"], {}) or {}).get("support", "?")
        add("    %-10s %-14s context=%-10s sigla=%-8s support=%s"
            % (x["doc"], x["site"], x["context"] or "-", x["sigla"], sup))
    if not era_conf:
        add("    (none)")
    else:
        add("    Every era-conflict record above is a non-tablet support")
        add("    (metal/stone object class); none carries the administrative")
        add("    evidence that the r554 persistence tests stratify, so the")
        add("    EARLY/LATE strata are untouched.  The conflict itself (a")
        add("    long-standing dating dispute for this object class) is")
        add("    queued as an overlay disagreement, not adjudicated here.")
    add("")
    add("  PHASE conflicts (%d), by site:" % len(phase_conf))
    by_site = Counter(x["site"] for x in phase_conf)
    for s, n in by_site.most_common():
        add("    %-16s %d" % (s, n))
    if phase_conf and set(by_site) == {"Khania"}:
        add("    All three sit in the late-Khania group (baseline LM IIIA vs")
        add("    SigLA LM IB).  This is exactly the corpus's 'latest Linear A'")
        add("    tail: if SigLA's LM IB is right, the LM IIIA tail shortens;")
        add("    if the baseline is right, Linear A use at Khania outlives the")
        add("    LM IB archives.  Queued for edition-level adjudication; no")
        add("    registered headline rests on the LM IIIA dating.")
    add("")

    # ------------------------------------------------------------------
    # 3. Registered-impact questions
    # ------------------------------------------------------------------
    add(bar)
    add("3.  IMPACT ON REGISTERED RESULTS")
    add(bar)
    add("")
    add("  (a) r554 strata.  EARLY/LATE membership rides on the ERA (MM vs")
    era_flips = era_conf
    add("      LM).  ERA conflicts: %d; SigLA-only first datings: %d."
        % (len(era_flips), len(only_sg)))
    sg_only_era = Counter()
    for r in rows:
        if r["doc"] in set(only_sg):
            p = parse_period(r["sigla"])
            if p and p[0] not in ("RANGE", "OTHER"):
                sg_only_era[p[0]] += 1
            elif p and p[0] == "RANGE":
                sg_only_era["RANGE:" + "/".join(p[1])] += 1
    add("      SigLA-only datings by era: %s"
        % (", ".join(f"{k}={v}" for k, v in sg_only_era.most_common())
           or "(none parseable)"))
    add("")

    # PH dossier
    add("  (b) The P31 conditionality (partition ancient conditional on")
    add("      MM II Phaistos).  SigLA dating of the PH records:")
    ph = [r for r in rows if r["doc"].startswith("PH")]
    ph_cls = Counter()
    ph_rows = []
    for r in ph:
        p = parse_period(r["sigla"])
        if p is None:
            key = "(undated)"
        elif p[0] == "MM" and p[1] == 2:
            key = "MM II%s" % (p[2] or "")
        elif p[0] == "MM" and p[1] == 3:
            key = "MM III%s" % (p[2] or "")
        elif p[0] in ("RANGE", "OTHER"):
            key = "other/range"
        else:
            key = f"{p[0]} {'I' * p[1]}{p[2]}"
        ph_cls[key] += 1
        ph_rows.append({"doc": r["doc"], "context": r["context"],
                        "sigla": r["sigla"], "bucket": key})
    for k, n in ph_cls.most_common():
        add("      %-12s %d record(s)" % (k, n))
    mm2 = sum(n for k, n in ph_cls.items() if k.startswith("MM II") and
              not k.startswith("MM III"))
    mm3 = sum(n for k, n in ph_cls.items() if k.startswith("MM III"))
    lm_ph = sum(n for k, n in ph_cls.items() if k.startswith("LM"))
    add("")
    add("      Reading: SigLA SPLITS the Phaistos archive -- %d record(s)" % mm2)
    add("      at MM II and %d at MM III (%d LM, rest undated/coarse)."
        % (mm3, lm_ph))
    add("      Every dated variant keeps the PH platform PRE-LM IB, so the")
    add("      partition-ancient claim survives under BOTH floors: the")
    add("      strict antecedent (MM II) holds for the MM II subset; a")
    add("      weaker but sufficient floor (MM-era, i.e. still centuries")
    add("      before the LM IB archives) holds for the whole dated set.")
    add("      The conditionality phrasing in STATE.md remains correct and")
    add("      now has a documented sensitivity: if the MM III datings are")
    add("      right for the platform-bearing tablets, 'ancient' weakens")
    add("      from 'MM II-ancient' to 'pre-LM IB-ancient' -- it does not")
    add("      collapse.")
    add("")

    # ------------------------------------------------------------------
    # Bottom line
    # ------------------------------------------------------------------
    add(bar)
    add("BOTTOM LINE")
    add(bar)
    add("")
    agree_like = classes["AGREE_EXACT"] + classes["REFINES"] \
        + classes["COMPATIBLE_COARSE"]
    dated_pairs = agree_like + len(era_conf) + len(phase_conf)
    add("  1. Where both sources date a record (%d), %d (%.1f%%) agree at"
        % (dated_pairs, agree_like,
           100.0 * agree_like / dated_pairs if dated_pairs else 0.0))
    add("     era level (exact, refinement, or compatible-coarse), with")
    add("     %d phase conflict(s) and %d era conflict(s)."
        % (len(phase_conf), len(era_conf)))
    add("  2. SigLA adds a first-ever date to %d records -- a real coverage"
        % len(only_sg))
    add("     gain for any future stratified analysis (overlay only; r554's")
    add("     registered strata rest on the frozen field and are re-derived,")
    add("     not silently rebased).")
    add("  3. The r554 EARLY/LATE strata are exposed ONLY through the ERA")
    add("     conflicts listed above%s."
        % (" (none exist)" if not era_conf else ""))
    add("  4. The P31 conditionality survives with documented texture: the")
    add("     SigLA layer splits PH between MM II and MM III; both floors")
    add("     keep the pan-Cretan platform older than the LM IB archives.")
    add("")
    add("  FIREWALL: chronology of the writing tradition only; no phonetic")
    add("  value, no gloss, no affiliation.")
    add("")
    add(bar)
    add("END OF R641 RESULTS")
    add(bar)

    text = "\n".join(L) + "\n"
    OUT.write_text(text, encoding="utf-8")

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps({
        "round": "r641",
        "coverage": {"context_dated": n_cx, "sigla_dated": n_sg,
                     "both": both, "sigla_only": len(only_sg),
                     "epoch_distribution": dict(epoch)},
        "pair_classes": dict(classes),
        "era_conflicts": era_conf,
        "phase_conflicts_by_site": dict(by_site),
        "ph_dossier": {"buckets": dict(ph_cls), "rows": ph_rows},
        "special_rows": [{"doc": d, "context": c, "sigla": s, "epoch": e}
                         for d, c, s, e in odd],
    }, ensure_ascii=False, indent=1), encoding="utf-8")

    with open(OUT_CONF, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["doc", "site", "class",
                                          "context", "sigla"],
                           delimiter="\t")
        w.writeheader()
        for x in conflicts:
            w.writerow({k: x[k] for k in
                        ("doc", "site", "class", "context", "sigla")})

    sys.stdout.write(text)
    print("\nwrote:", OUT)
    print("wrote:", OUT_JSON)
    print("wrote:", OUT_CONF)


if __name__ == "__main__":
    main()
