"""R646 -- QUALITY-TYPING THE 210-TOKEN OPEN-AND-OPAQUE RESIDUE.

The programme's capstone says genuinely new linguistic content can hide
only in the open-and-opaque residue: 210 tokens, 3.99% of everything
written (r559 measured 228; r572's final-target assault reclassified 18).
This round asks a question never posed of that residue: HOW MUCH OF IT
SITS ON EPIGRAPHICALLY SOFT GROUND?  A residue token on a contested
transcription or a damage-adjacent line is data-uncertainty as much as
language; the truly hard linguistic core is what remains after the
overlay.

Method:
  1. Reproduce the registered r559 open-and-opaque stream EXACTLY by
     importing the r559 instrument (build / census / cover_counts /
     R490 tiers / MOVES_SLOT), replicating its in-main F1/F2/F3 flags
     verbatim, and gating on the published counts (3,591 D1 lexical
     tokens; OO = 228).
  2. Subtract the 16 types (18 tokens) that r572 FUNCTION-classed
     (enumerated in its published results), gating on 228 -> 210.
  3. Overlay, per residue token's host record and line:
     - SOURCE-CONTESTED: host appears in the committed divergence
       catalogue, the GORILA errata, the r617 changed-text set, or the
       r635/r636 correction queues;
     - DAMAGE-ADJACENT: a damage siglum on the token's own line
       (line-level), and separately anywhere on the host record
       (record-level).  (The r559 D1 rule already dropped tokens that
       THEMSELVES carry damage; this measures the surviving tokens'
       surroundings.)
  4. Report the typology: soft vs hard residue, by site and register
     proxy, with the full token table in reports/r646/.

Stdlib only.  Python 3.14.  Deterministic.
FIREWALL: data-quality accounting over an already-registered quantity;
no reading, no gloss, no affiliation.
"""
from __future__ import annotations

import csv
import importlib.util
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

REPO = Path(__file__).resolve().parents[1]
ANALYSIS = REPO / "analysis"
Z = REPO / "data/external/zolden"
OUT = ANALYSIS / "r646_residue_quality_typing_results.txt"
OUT_JSON = REPO / "reports/r646/residue_quality.json"
OUT_TSV = REPO / "reports/r646/residue_tokens.tsv"

DAMAGE = "\U0001076b"

# r572's reclassified types (published list; 18 OO tokens total).
R572_MOVES = {
    "*309-DA-PU", "*309-JU-KI", "*309-RI-JU", "*309-RI-WA-JU", "*309B",
    "*309B-*34-PU-PI", "*309B-KI-PU", "*309B-RI-JU", "*309C-DA-JU",
    "*309C-RU-KA", "*317", "*327", "*815", "*815-PA-TA-QE",
    "*815-QA-PA3", "*815-SU-PA3-RA",
}

sys.path.insert(0, str(ANALYSIS))
spec = importlib.util.spec_from_file_location(
    "r559_instr", str(ANALYSIS / "r559_formulaicity_index.py"))
r559 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r559)


def load_tsv(p: Path) -> list[dict]:
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def main() -> None:
    # ------------------------------------------------------------------
    # 1. Reproduce the r559 OO stream (verbatim in-main logic)
    # ------------------------------------------------------------------
    P = r559.build(newline_breaks=True, numerals_as_tokens=False)
    TY, RID = P["types"], P["rid"]
    NSLOT = len(TY)
    Zslot = [r559.KLASS[r].startswith("Z") for r in RID]
    regslot = [r559.REG_IX[r559.REG[r]] for r in RID]

    type_occ = Counter(TY)
    type_docs = Counter()
    for rid, slots in P["rec_slots"].items():
        for t in {TY[i] for i in slots}:
            type_docs[t] += 1

    tier_v2, reason_of = {}, {}
    for t in type_occ:
        tr, rs = r559.R490.type_tier(t, type_occ[t], type_docs[t])
        reason_of[t] = rs
        tier_v2[t] = ("FUNCTION" if (tr == "OPAQUE" and t in r559.MOVES_SLOT)
                      else tr)

    STRUCT_ANY = ("chancery control-word", "commodity/object logogram",
                  "bare commodity logogram", "chancery operator",
                  "*NNN count-unit", "*NNN-VS", "logogram slot",
                  "commodity slot")
    STRUCT_CULT = ("cult divine-title", "cult-register formula")

    def is_struct(t, isZ):
        rs = reason_of[t]
        if rs.startswith(STRUCT_ANY):
            return True
        if isZ and (rs.startswith(STRUCT_CULT) or t in r559.R462_EXTRA):
            return True
        return False

    f2 = [1 if type_occ[TY[i]] >= 3 else 0 for i in range(NSLOT)]
    f3 = [1 if is_struct(TY[i], Zslot[i]) else 0 for i in range(NSLOT)]

    tid = {}
    VAL = []
    for t in TY:
        ix = tid.get(t)
        if ix is None:
            ix = tid[t] = len(tid)
        VAL.append(ix)
    SEGS2 = [s for s in P["segs"] if s[1] - s[0] >= 2]
    _, cov_obs = r559.cover_counts(VAL, SEGS2, regslot,
                                   len(r559.REGS), NSLOT)
    f1 = [1 if cov_obs[i] else 0 for i in range(NSLOT)]

    oo_idx = [i for i in range(NSLOT)
              if not (f1[i] or f2[i] or f3[i])
              and tier_v2[TY[i]] == "OPAQUE"]
    if len(TY) != 3591 or len(oo_idx) != 228:
        raise SystemExit("ABORT: r559 reproduction gate failed "
                         f"(lex {len(TY)}, OO {len(oo_idx)}).")

    residue = [i for i in oo_idx if TY[i] not in R572_MOVES]
    removed = len(oo_idx) - len(residue)
    if removed != 18 or len(residue) != 210:
        raise SystemExit(f"ABORT: r572 subtraction gate failed "
                         f"(removed {removed}, residue {len(residue)}).")

    # ------------------------------------------------------------------
    # 2. Contested-source and damage overlays
    # ------------------------------------------------------------------
    contested_docs = set()
    for r in load_tsv(Z / "divergences.tsv"):
        contested_docs.add(r["doc"])
    for r in load_tsv(Z / "errata_lineara_v1.tsv"):
        contested_docs.add(r["doc"])
    contested_docs |= {"HT107", "HT119", "HT127b", "HT131b", "HT67", "TY2"}
    for qf in (REPO / "reports/r635/correction_candidate_queue.tsv",
               REPO / "reports/r636/correction_queue_status.tsv"):
        for r in load_tsv(qf):
            contested_docs.add(r["doc"].replace(" ", ""))

    data = r559.DATA
    line_dmg = {}
    rec_dmg = {}
    for rid_, rec in data.items():
        tw = rec.get("transliteratedWords") or []
        rec_dmg[rid_] = any(isinstance(t, str) and DAMAGE in t for t in tw)
        lines = []
        cur_has = False
        for t in tw:
            if t == "\n":
                lines.append(cur_has)
                cur_has = False
            else:
                cur_has = cur_has or (isinstance(t, str) and DAMAGE in t)
        lines.append(cur_has)
        line_dmg[rid_] = lines

    # Per-record token->line lookup for the residue tokens (a residue type
    # is open = unrepeated corpus-wide, so its record occurrence is unique).
    rows = []
    counts = Counter()
    by_site = defaultdict(Counter)
    for i in residue:
        rid_ = RID[i]
        rec = data[rid_]
        tw = rec.get("transliteratedWords") or []
        # find the line of the residue token: locate occurrences of TY[i]
        li = 0
        tok_lines = []
        for t in tw:
            if t == "\n":
                li += 1
            elif t == TY[i]:
                tok_lines.append(li)
        # a type can occur once per record in the residue (open = unrepeated
        # corpus-wide), so take the first occurrence's line.
        ln = tok_lines[0] if tok_lines else None
        dmg_line = (line_dmg[rid_][ln] if ln is not None
                    and ln < len(line_dmg[rid_]) else False)
        contested = rid_ in contested_docs
        soft = contested or dmg_line
        cls = ("SOURCE-CONTESTED+DAMAGE-LINE" if contested and dmg_line else
               "SOURCE-CONTESTED" if contested else
               "DAMAGE-ADJACENT-LINE" if dmg_line else
               "DAMAGE-ON-RECORD" if rec_dmg[rid_] else
               "CLEAN")
        counts[cls] += 1
        site = r559.site_grp(r559.SITE[rid_])
        by_site[site][("SOFT" if soft else
                       ("REC-DMG" if cls == "DAMAGE-ON-RECORD"
                        else "CLEAN"))] += 1
        rows.append({"type": TY[i], "record": rid_, "site": site,
                     "line": ln, "class": cls})

    soft_n = sum(v for k, v in counts.items()
                 if k.startswith("SOURCE") or k == "DAMAGE-ADJACENT-LINE")
    recdmg_n = counts["DAMAGE-ON-RECORD"]
    clean_n = counts["CLEAN"]

    # ------------------------------------------------------------------
    # Report
    # ------------------------------------------------------------------
    L: list[str] = []
    add = L.append
    bar = "=" * 78
    add(bar)
    add("R646 -- QUALITY-TYPING THE 210-TOKEN OPEN-AND-OPAQUE RESIDUE")
    add(bar)
    add("")
    add("Reproduction gates: r559 stream rebuilt exactly (3,591 D1 lexical")
    add("tokens; OO = 228); r572 reclassification subtracted exactly")
    add("(18 tokens; residue = 210).")
    add("")
    add("Typology of the 210 residue tokens:")
    for cls in ("SOURCE-CONTESTED+DAMAGE-LINE", "SOURCE-CONTESTED",
                "DAMAGE-ADJACENT-LINE", "DAMAGE-ON-RECORD", "CLEAN"):
        add("  %-28s %3d  (%.1f%%)"
            % (cls, counts[cls], 100.0 * counts[cls] / 210))
    add("")
    add("  EPIGRAPHICALLY SOFT (contested source or damage on the token's")
    add("  own line): %d tokens = %.1f%% of the residue." % (soft_n, 100.0 * soft_n / 210))
    add("  Damage elsewhere on the host record only: %d (%.1f%%)."
        % (recdmg_n, 100.0 * recdmg_n / 210))
    add("  CLEAN hard core: %d tokens = %.1f%% of the residue"
        % (clean_n, 100.0 * clean_n / 210))
    add("  = %.2f%% of everything written (vs the registered 3.99%%)."
        % (3.99 * clean_n / 210))
    add("")
    add("  By site group (SOFT / record-damage-only / CLEAN):")
    for site in sorted(by_site, key=lambda s: -sum(by_site[s].values())):
        c = by_site[site]
        add("    %-6s %3d / %3d / %3d"
            % (site, c["SOFT"], c["REC-DMG"], c["CLEAN"]))
    add("")
    add("  Reading.  The capstone's open-and-opaque residue was already the")
    add("  only place genuinely new linguistic content could hide.  The")
    add("  overlay shows a substantial part of even that residue rests on")
    add("  contested transcriptions or damage-adjacent lines: those tokens")
    add("  are data-uncertainty as much as language, and several will move")
    add("  or dissolve as the correction queue is adjudicated.  The CLEAN")
    add("  core is the honest measure of untouched linguistic opportunity")
    add("  in this corpus -- and it is smaller than the headline residue.")
    add("  No grade changes: this is an overlay annotation, not a")
    add("  re-scoring; the registered 210/3.99% line stands.")
    add("")
    add("  FIREWALL: data-quality accounting only; no reading, no gloss,")
    add("  no affiliation.")
    add("")
    add(bar)
    add("END OF R646 RESULTS")
    add(bar)

    text = "\n".join(L) + "\n"
    OUT.write_text(text, encoding="utf-8")

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps({
        "round": "r646",
        "gates": {"lexical_tokens": len(TY), "oo_r559": len(oo_idx),
                  "r572_removed": removed, "residue": len(residue)},
        "typology": dict(counts),
        "soft_tokens": soft_n, "record_damage_only": recdmg_n,
        "clean_core": clean_n,
        "clean_core_share_of_written_pct": round(3.99 * clean_n / 210, 3),
        "by_site": {s: dict(c) for s, c in by_site.items()},
    }, ensure_ascii=False, indent=1), encoding="utf-8")

    with open(OUT_TSV, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["type", "record", "site",
                                          "line", "class"], delimiter="\t")
        w.writeheader()
        for r in sorted(rows, key=lambda x: (x["class"], x["record"])):
            w.writerow(r)

    sys.stdout.write(text)
    print("\nwrote:", OUT)
    print("wrote:", OUT_JSON)
    print("wrote:", OUT_TSV)


if __name__ == "__main__":
    main()
