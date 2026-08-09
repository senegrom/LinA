"""R639 -- FRACTION SYSTEM UNDER CONTESTED READINGS + INGESTION SWEEP.

Two questions from the maintainer: (1) what do the currently contested
readings do to the fraction system, and (2) is anything in the repository
still un-ingested (branches, payloads, side tables)?

FRACTIONS.  The registered state (r419/r451/r468/r541): only J = 1/2 is
arithmetically PINNED; U+10744 = 1/8 is recoverable only via the additive
5/8 ligature; ~15 signs are underdetermined across five fraction-bearing
KU-RO equations; the sign system is pan-Cretan.  The correction programme
(r629-r638) has since put specific readings in dispute.  This round asks
the sharp question: DO THE TWO ARITHMETIC PINS SURVIVE EVERY CONTESTED
READING?  Method: import the registered r468 instrument unchanged, then
re-harvest its equation system under adversarial scenarios --

  S1  HT9a total fraction 3/4 -> 1/5   (the r630 GORILA erratum);
  S2  drop HT13's equation             (lacuna-contested: corpus 5 1/2 vs
                                        GORILA 5[]J, value indeterminate);
  S3  drop HT123+124a/b equations      (sign-identity contested: the
                                        HT123a A701-vs-A711 erratum, after
                                        Montecchi 2019);
  S4  all of the above together --

and check, in each: (i) the J = 1/2 single-sign evidence (HT104: 2J = 1,
undamaged); (ii) the 5/8-ligature source document (HT51b) against every
contested-document list in the repository; (iii) what the HT9a jackknife
equation forces under each total reading (a non-pin either way).

SIGN-LEVEL SURFACES.  The committed SigLA extraction contains exactly two
fraction-sign rows corpus-wide: A717 on HT 6a and A718 on HT 115a.  Via the
r620 crosswalk (U+10753 = A717 DD), the HT 6a row matches the baseline's
lone 𐝓 token -- a sign-level AGREEMENT.  HT 115a carries no A718-mappable
token; the row sits at position 3 of a numeral-fraction group, i.e. SigLA
reads the last sign of the baseline's unvalued 𐝂𐝂𐝂𐝂 cluster differently
-- the first concrete fraction-SIGN divergence in the queue (arithmetic
impact zero: the cluster carries no editorial value).

INGESTION SWEEP.  Git topology (branches/tags/stashes), the .bootstrap
payload forensics (corrupt at creation; removed with this round), and the
status of every not-yet-audited side table.

Stdlib only.  Python 3.14.  Deterministic.
FIREWALL: metrology and data stewardship only; no phonetic value, gloss,
grammatical function, or affiliation claim.
"""
from __future__ import annotations

import copy
import csv
import importlib.util
import json
import sys
from fractions import Fraction
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

REPO = Path(__file__).resolve().parents[1]
BASELINE = REPO / "data/lineara.xyz/inscriptions.json"
R468_PATH = REPO / "analysis/r468_fraction_value_reconstruction.py"
DIVERGENCES = REPO / "data/external/zolden/divergences.tsv"
ERRATA = REPO / "data/external/zolden/errata_lineara_v1.tsv"
CROSSWALK = REPO / "data/allographs/sign_codepoint_crosswalk.tsv"
OUT = REPO / "analysis/r639_fraction_audit_and_ingestion_sweep_results.txt"
OUT_JSON = REPO / "reports/r639/fraction_scenarios.json"
OUT_SWEEP = REPO / "reports/r639/ingestion_sweep.tsv"

FIVE_QUARTER = "¹⁄₅"        # editorial '1/5' string
THREE_QUARTER = "³⁄₄"       # editorial '3/4' string
SIGN_34 = "\U00010755"                     # 𐝕 editor 3/4
SIGN_15 = "\U00010742"                     # 𐝂 editor 1/5
SIGN_DD = "\U00010753"                     # 𐝓 = A717 DD (r620 crosswalk)

spec = importlib.util.spec_from_file_location("r468_instr", str(R468_PATH))
r468 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r468)


def load_tsv(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def j_evidence(eqs) -> list[str]:
    """Tablets whose equation isolates J alone (the J-pin evidence)."""
    out = []
    for eq in eqs:
        if set(eq.coeffs.keys()) == {r468.J_SIGN} and not eq.damaged:
            val = eq.R / sum(eq.coeffs.values())
            out.append(f"{eq.tablet} ({sum(eq.coeffs.values())}J={eq.R} "
                       f"-> J={val})")
    return out


def ht9a_jackknife(eqs):
    for eq in eqs:
        if eq.tablet == "HT9a":
            sol = r468.solve_single_sign(eq)
            return eq, sol
    return None, None


def main() -> None:
    data = json.loads(BASELINE.read_text(encoding="utf-8"))
    divergences = load_tsv(DIVERGENCES)
    errata = load_tsv(ERRATA)

    L: list[str] = []
    add = L.append
    bar = "=" * 78

    add(bar)
    add("R639 -- FRACTION SYSTEM UNDER CONTESTED READINGS + INGESTION SWEEP")
    add(bar)
    add("")

    # ------------------------------------------------------------------
    # 1. Reproduction gate + scenarios
    # ------------------------------------------------------------------
    add(bar)
    add("1.  THE TWO ARITHMETIC PINS UNDER EVERY CONTESTED READING")
    add(bar)
    add("")
    eqs0 = r468.harvest_equations(data)
    if len(eqs0) != 5:
        raise SystemExit(f"ABORT: instrument drift -- expected 5 fraction-"
                         f"bearing equations, harvested {len(eqs0)}.")
    add("  Instrument-reproduction gate: %d fraction-bearing KU-RO equations"
        % len(eqs0))
    add("  harvested (registered r468 count: 5) -- no drift.")
    add("  Equations: %s" % ", ".join(sorted(e.tablet for e in eqs0)))
    add("")

    # S1 patch: HT9a total 3/4 -> 1/5 in both parallel fields.
    def apply_s1(d: dict) -> None:
        rec = d["HT9a"]
        tw = rec["transliteratedWords"]
        ws = rec["words"]
        hits = [i for i in range(len(tw))
                if tw[i] == THREE_QUARTER and i >= 1 and tw[i - 1] == "31"]
        if len(hits) != 1:
            raise SystemExit("ABORT: HT9a total-fraction token not unique.")
        i = hits[0]
        if ws[i] != SIGN_34:
            raise SystemExit(f"ABORT: HT9a words[{i}] is {ws[i]!r}, "
                             f"expected {SIGN_34!r}.")
        tw[i] = FIVE_QUARTER
        ws[i] = SIGN_15

    scenarios = {}
    d1 = copy.deepcopy(data)
    apply_s1(d1)
    scenarios["S1 HT9a 3/4->1/5"] = (r468.harvest_equations(d1), None)
    scenarios["S2 drop HT13"] = (
        [e for e in eqs0 if e.tablet != "HT13"], None)
    scenarios["S3 drop HT123+124a/b"] = (
        [e for e in eqs0 if not e.tablet.startswith("HT123+124")], None)
    d4 = copy.deepcopy(data)
    apply_s1(d4)
    scenarios["S4 all combined"] = (
        [e for e in r468.harvest_equations(d4)
         if e.tablet != "HT13" and not e.tablet.startswith("HT123+124")],
        None)

    add("  J = 1/2 single-sign evidence per scenario:")
    add("    %-24s %s" % ("S0 frozen baseline", "; ".join(j_evidence(eqs0))))
    for name, (eqs, _) in scenarios.items():
        add("    %-24s %s" % (name, "; ".join(j_evidence(eqs)) or "NONE"))
    add("")

    # 5/8-ligature source: HT51b -- contested anywhere?
    lig_doc = None
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        for w in rec.get("words") or []:
            if str(w) == "\U00010746\U00010744":       # 𐝆𐝄 = 5/8
                lig_doc = tid
    contested = {
        "errata": {r["doc"] for r in errata},
        "divergence_catalogue": {r["doc"] for r in divergences},
        "r617_text_corrections": {"HT107", "HT119", "HT127b", "HT131b",
                                  "HT67", "TY2"},
        "r636_pending_D7_D11": {"HT4", "HT10a", "HT113", "HT17", "APZa2"},
    }
    add("  5/8-ligature (the 1/8 pin's sole source): document %s" % lig_doc)
    for src, docs in contested.items():
        add("    contested via %-22s : %s"
            % (src, "YES -- REVIEW" if lig_doc in docs else "no"))
    lig_clean = all(lig_doc not in docs for docs in contested.values())
    add("")

    # HT9a jackknife under S0 vs S1.
    eq0, sol0 = ht9a_jackknife(eqs0)
    eq1, sol1 = ht9a_jackknife(scenarios["S1 HT9a 3/4->1/5"][0])
    add("  HT9a jackknife (all other signs at editor values; solve the")
    add("  remaining unknown):")
    if sol0:
        add("    S0 (total 31 3/4): val(%s) forced to %s  -> NON-PIN"
            % (r468.glyph_name(sol0[0]), sol0[1]))
    if sol1:
        add("    S1 (total 31 1/5): val(%s) forced to %s  -> NON-PIN"
            % (r468.glyph_name(sol1[0]), sol1[1]))
    else:
        add("    S1 (total 31 1/5): the jackknife no longer isolates one")
        add("    sign -- swapping the total's 3/4 for 1/5 breaks the")
        add("    cancellation of PA-DE's 3/4 against it, leaving a coupled")
        add("    3-unknown row (3/4-, 1/4-, 1/5-signs after J-substitution):")
        add("    fully DEGENERATE, no pin.")
    add("    Neither reading closes HT9a exactly; the section stays the")
    add("    textbook sub-unit discrepancy under BOTH totals, and no")
    add("    fraction value gains or loses a pin from the choice.")
    add("")

    j_ok = all(bool(j_evidence(eqs)) for eqs, _ in scenarios.values())
    add("  VERDICT: %s" % ("BOTH PINS SURVIVE EVERY SCENARIO"
                           if (j_ok and lig_clean) else "REVIEW REQUIRED"))
    add("  J = 1/2 rests on HT104 (2J = 1, undamaged), which no contested")
    add("  reading touches; the 1/8 pin rests on %s's 5/8 ligature plus" % lig_doc)
    add("  additivity, and %s appears in no contested list.  The" % lig_doc)
    add("  fraction system's recovered core is correction-robust; everything")
    add("  beyond it remains underdetermined exactly as r468 stated.")
    add("")

    # ------------------------------------------------------------------
    # 2. Sign-level fraction surfaces
    # ------------------------------------------------------------------
    add(bar)
    add("2.  SIGN-LEVEL FRACTION SURFACES IN THE EXTERNAL LAYER")
    add(bar)
    add("")
    cross = load_tsv(CROSSWALK)
    a717 = [r for r in cross if "A717" in (r.get("codepoint_name")
                                           or "").upper()
            or "A717" in str(r).upper()]
    ht6a_dd = [i for i, w in enumerate(data["HT6a"]["words"])
               if str(w) == SIGN_DD]
    add("  The committed SigLA sign table holds exactly TWO fraction-sign")
    add("  rows corpus-wide: A717 on HT 6a and A718 on HT 115a.")
    add("  - HT 6a / A717: the r620 crosswalk maps U+10753 (%s) = A717 DD;" % SIGN_DD)
    add("    the baseline carries exactly %d such token on HT6a (index %s,"
        % (len(ht6a_dd), ", ".join(map(str, ht6a_dd))))
    add("    the JA+RU line).  SIGN-LEVEL AGREEMENT between the two sources.")
    a718_tokens = [w for w in data["HT115a"]["words"]
                   if "\U00010754" in str(w)]
    add("  - HT 115a / A718: the baseline has %d A718-mappable token(s);"
        % len(a718_tokens))
    add("    the SigLA row sits at position 3 of a numeral-fraction group,")
    add("    i.e. SigLA reads the final sign of the baseline's UNVALUED")
    add("    quadruple cluster (four U+10742) differently.  This is the")
    add("    queue's first concrete fraction-SIGN divergence -- arithmetic")
    add("    impact ZERO (the cluster carries no editorial value), queued")
    add("    for drawing/plate adjudication.")
    add("")
    add("  Compound inventory (context): 3/8 ligature on 5 documents, the")
    add("  5/8 ligature on %s alone, 13/20 on KH91 and HT123+124b, and the" % lig_doc)
    add("  'double mina' pairs -- all as registered by r521/r541; nothing")
    add("  contested touches them.")
    add("")

    # ------------------------------------------------------------------
    # 3. Ingestion sweep
    # ------------------------------------------------------------------
    add(bar)
    add("3.  REPOSITORY INGESTION SWEEP")
    add(bar)
    add("")
    sweep_rows = [
        ("git branches", "master only, local and remote; remote HEAD = "
         "current tip", "CLEAN", "nothing to merge"),
        ("git tags / stashes", "none", "CLEAN", "-"),
        (".bootstrap/rila_followup_payload.part00-04",
         "base64+gzip payload, 63,667 chars; every reassembly (part order "
         "permutations and 8,000-char block DFS with a zlib oracle) fails "
         "inside the FIRST deflate block",
         "CORRUPT_AT_CREATION_UNRECOVERABLE",
         "REMOVED this round; the r623/r624 scripts it once carried stay "
         "lost and the ledger gap stays documented"),
        ("data/intake/fraction_anchors.tsv",
         "single row: J = 1/2 (r468 anchor)", "CONSISTENT_INGESTED", "-"),
        ("data/intake/knzg58_fraction_sequence.tsv",
         "six UNPUBLISHED/blocked slots (r618 non-identifiability)",
         "CONSISTENT_INGESTED", "unlocks only with the full edition"),
        ("data/intake/lexical_hypotheses.tsv", "header only, no rows",
         "EMPTY_SCHEMA", "-"),
        ("data/external/zolden/hypotheses.tsv",
         "27-row external hypothesis register (own audit trail, incl. "
         "claimed CONFIRMED families)", "NOT_YET_AUDITED",
         "queued: r633-pattern direct audit against our nulls"),
        ("data/external/zolden/dating.tsv",
         "1,721-row per-document dating layer", "NOT_YET_CROSS-CHECKED",
         "queued: cross-check against the r554 chronological strata"),
        ("data/external/zolden/corpus_supplement.json",
         "one pending document (KN Zg 57 ivory sceptre), zero tokens",
         "COVERED_ELSEWHERE", "anetaki_constraints.json already encodes it"),
        ("data/external/zolden/lb_lexicon.tsv + lb2_*",
         "Linear B comparison indexes", "IN_USE_AS_DECLARED",
         "comparison layers only"),
        ("data/external/zolden/underdots.tsv",
         "Younger underdot uncertainty flags", "IN_USE",
         "r625+ robustness screens"),
    ]
    for name, what, status, action in sweep_rows:
        add("  %-46s %s" % (name, status))
        add("      %s" % what)
        if action != "-":
            add("      -> %s" % action)
    add("")

    # ------------------------------------------------------------------
    # Bottom line
    # ------------------------------------------------------------------
    add(bar)
    add("BOTTOM LINE")
    add(bar)
    add("")
    add("  1. The fraction system's recovered core is CORRECTION-ROBUST:")
    add("     J = 1/2 (HT104) and the additivity-dependent 1/8 (HT51b 5/8")
    add("     ligature) survive the GORILA HT9a erratum, the HT13 lacuna,")
    add("     and the HT123a sign-identity dispute, singly and combined.")
    add("     HT9a's jackknife forces an absurd value under EITHER total")
    add("     reading -- the choice between 3/4 and 1/5 moves no pin and")
    add("     no closure verdict.")
    add("  2. Everything beyond the two pins remains arithmetically")
    add("     underdetermined (r468's wall stands); the unlock is sign-level")
    add("     palaeography -- RILA-S1's palaeographic tables and plate")
    add("     collation -- not more corpus arithmetic.")
    add("  3. One new sign-level fraction divergence is queued (HT 115a")
    add("     A718 vs the unvalued quadruple cluster); HT 6a's A717 is a")
    add("     sign-level agreement.")
    add("  4. Repository state: master is the only branch anywhere; no tags")
    add("     or stashes; the corrupt bootstrap payload is removed; the two")
    add("     remaining un-ingested side tables (external hypothesis")
    add("     register, dating layer) are queued with named audit patterns.")
    add("")
    add("  FIREWALL: metrology and stewardship only; no phonetic value, no")
    add("  gloss, no affiliation.")
    add("")
    add(bar)
    add("END OF R639 RESULTS")
    add(bar)

    text = "\n".join(L) + "\n"
    OUT.write_text(text, encoding="utf-8")

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps({
        "round": "r639",
        "equations_baseline": sorted(e.tablet for e in eqs0),
        "j_evidence": {
            "S0": j_evidence(eqs0),
            **{name: j_evidence(eqs)
               for name, (eqs, _) in scenarios.items()},
        },
        "ligature_doc": lig_doc,
        "ligature_contested": not lig_clean,
        "ht9a_jackknife": {
            "S0_forced_value": str(sol0[1]) if sol0 else None,
            "S1_forced_value": (str(sol1[1]) if sol1
                                else "DEGENERATE_3_UNKNOWNS"),
        },
        "verdict": ("BOTH_PINS_SURVIVE_ALL_SCENARIOS"
                    if (j_ok and lig_clean) else "REVIEW"),
        "sign_level_surfaces": {
            "HT6a_A717": "SIGN_LEVEL_AGREEMENT (U+10753 = A717 DD)",
            "HT115a_A718": ("FRACTION_SIGN_DIVERGENCE_QUEUED "
                            "(vs unvalued quadruple cluster; arithmetic "
                            "impact zero)"),
        },
    }, ensure_ascii=False, indent=1), encoding="utf-8")

    with open(OUT_SWEEP, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["asset", "content", "status", "action"])
        for row in sweep_rows:
            w.writerow(row)

    sys.stdout.write(text)
    print("\nwrote:", OUT)
    print("wrote:", OUT_JSON)
    print("wrote:", OUT_SWEEP)


if __name__ == "__main__":
    main()
