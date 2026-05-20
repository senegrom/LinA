"""
R218 Honesty Audit
==================
Comprehensive catalog of every claim across R148-R217 that was
retracted, falsified, refined, downgraded, or vindicated through
adversarial cross-checking.

This is an intellectual integrity record, not a defense.
"""
from __future__ import annotations

import io
import sys
from dataclasses import dataclass, field
from typing import List

OUT_PATH = "E:/OneDrive/Coding/LinA/analysis/r218_honesty_audit_results.txt"


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------
@dataclass
class AuditItem:
    claim_id: str           # e.g. "R149"
    claim: str              # short statement of the original claim
    status: str             # RETRACTED | FALSIFIED | REFINED | DOWNGRADED | OPEN | VINDICATED
    correction_round: str   # round that produced the correction
    mechanism: str          # how it was overturned/refined
    note: str = ""          # optional extra context


# ---------------------------------------------------------------------------
# Catalog
# ---------------------------------------------------------------------------
RETRACTED: List[AuditItem] = [
    AuditItem(
        claim_id="R149",
        claim="LA modal classification flipped to H_HATTIC under expanded testing",
        status="RETRACTED",
        correction_round="R153",
        mechanism=(
            "Adversarial falsifier (R153) showed R149's 'flip' was single-DB "
            "cherry-picking; under multi-DB and prior-stable conditions the "
            "modal returns to Pre-Greek. R149 retraction is documented in R153."
        ),
        note="First major self-retraction; established the adversarial-falsifier protocol.",
    ),
    AuditItem(
        claim_id="R148",
        claim="SA-SA-RA is a STRICT Hattic deity-name cognate (29 lexical hits)",
        status="RETRACTED",
        correction_round="R151",
        mechanism=(
            "R151 stripped the 29-hit STRICT score down to 1-2 robust evidence "
            "pieces and reclassified as title-cognate, not deity-name cognate. "
            "Effective deflation: 29 -> ~1-2."
        ),
        note="Direction-of-borrowing remains undecidable LA-internally (see Q3).",
    ),
    AuditItem(
        claim_id="R161",
        claim="Sumerian administrative signal present in LA",
        status="FALSIFIED",
        correction_round="R162",
        mechanism=(
            "R162 traced R161's signal to short-word collision artifact; the "
            "apparent Sumerian admin overlap dissolved under length-controlled "
            "and random-baseline tests."
        ),
        note="Residual Sumerian noise still listed as Q5 (open).",
    ),
    AuditItem(
        claim_id="R202",
        claim="Prediction: Elamite -> Old Persian transition will be Type D",
        status="FALSIFIED",
        correction_round="R203",
        mechanism=(
            "R203 falsified R202's Type D prediction and refined the Type D "
            "mechanism to require 'substrate-death-as-vernacular' rather than "
            "elite-replacement-only."
        ),
        note="Refinement now standing as Q11 open caveat.",
    ),
    AuditItem(
        claim_id="R211",
        claim="A Type E typological signature exists alongside A-D",
        status="FALSIFIED",
        correction_round="R212+R213",
        mechanism=(
            "R212 and R213 jointly showed R211's Type E was a one-off "
            "signature, not a reproducible typological class. Typology was "
            "re-bounded to inter-family A-D only."
        ),
        note="Drove the R211/R212/R213 intra-family refinement listed under REFINED.",
    ),
    AuditItem(
        claim_id="R156",
        claim="DA-MA-TE is IE-internal (purely Greek -mater compound)",
        status="PARTLY RETRACTED",
        correction_round="R208",
        mechanism=(
            "R208 partly revised R156: a substrate ROOT plus secondary Greek "
            "-mater attachment now best fits the data. The pure IE-internal "
            "label is withdrawn; hybrid origin replaces it."
        ),
        note="Classic 'refined-not-discarded' outcome.",
    ),
]

REFINED: List[AuditItem] = [
    AuditItem(
        claim_id="L2-substrate",
        claim="LA L2 substrate is a 4-event blend (4 independent contact layers)",
        status="REFINED",
        correction_round="R207",
        mechanism=(
            "R207 relabelled the 4-event blend as a single Aegean-Anatolian "
            "Neolithic substrate operating across two sociolinguistic niches "
            "(administrative vs religious). Same data, simpler model."
        ),
    ),
    AuditItem(
        claim_id="R169",
        claim="Substrate timing localised to LM IA Neopalatial",
        status="REFINED",
        correction_round="R206",
        mechanism=(
            "R206 extended the substrate operating window back to ~1900 BCE "
            "(MM II), broadening the timing rather than overturning it."
        ),
    ),
    AuditItem(
        claim_id="R178",
        claim="LA -> LB transition is folk language replacement",
        status="REFINED",
        correction_round="R190",
        mechanism=(
            "R190 refined R178: the replacement was ELITE-led, not folk "
            "migration. The replacement claim stands; the social vector is "
            "now narrower and more accurate."
        ),
    ),
    AuditItem(
        claim_id="R178-gap",
        claim="Substratum-loss diagnostic = rank-order gap criterion (R178)",
        status="REFINED",
        correction_round="R182",
        mechanism=(
            "R182 showed rank-order ordering is culture-dependent and "
            "fragile; the robust core is the gap + chi^2 joint signal. "
            "Diagnostic was tightened, not abandoned."
        ),
    ),
    AuditItem(
        claim_id="R192",
        claim="rho-based saturation effects are stable",
        status="REFINED",
        correction_round="R192 (self-correction)",
        mechanism=(
            "R192 itself recorded the methodological lesson that rho is "
            "fragile under saturation; downstream rounds avoid rho as a "
            "stand-alone diagnostic."
        ),
        note="Listed in OPEN as Q9.",
    ),
    AuditItem(
        claim_id="R211-13",
        claim="Typology A-D extends across intra-family contacts",
        status="REFINED",
        correction_round="R211/R212/R213",
        mechanism=(
            "Intra-family cases produced typology-breaking complications. "
            "Boundary refined: A-D applies to inter-family contacts only."
        ),
    ),
]

DOWNGRADED: List[AuditItem] = [
    AuditItem(
        claim_id="R155-R158",
        claim="Substrate effect significant under BH-FDR at per-corpus level",
        status="DOWNGRADED",
        correction_round="R210",
        mechanism=(
            "Per-corpus BH-FDR returned null in R155-R158. R210 lifted the "
            "test to cross-event composite level and recovered p = 5e-23. "
            "Per-corpus null is acknowledged; composite-level signal is the "
            "load-bearing claim."
        ),
    ),
    AuditItem(
        claim_id="R163",
        claim="Hittite continuity = 0 of 3 (no Hittite carry-through)",
        status="DOWNGRADED",
        correction_round="R167",
        mechanism=(
            "R167 noted that ~9% DMic coverage makes 0/3 statistically "
            "inconclusive. The 'no Hittite continuity' claim is downgraded "
            "to 'sample-size-limited, undetermined'."
        ),
        note="Still listed as Q1 open.",
    ),
    AuditItem(
        claim_id="R148-strict",
        claim="R148 produced 29 STRICT Hattic hits",
        status="DOWNGRADED",
        correction_round="R151",
        mechanism=(
            "R151 SA-SA-RA title-cognate audit deflated 29 STRICT hits to "
            "1-2 robust pieces. The count was inflated by a single recurring "
            "title."
        ),
    ),
]

OPEN: List[AuditItem] = [
    AuditItem(
        claim_id="Q1",
        claim="Hittite continuity into LB",
        status="OPEN",
        correction_round="(R163->R167)",
        mechanism="Sample-size limited (~9% DMic coverage). Cannot be resolved with current corpus.",
    ),
    AuditItem(
        claim_id="Q2",
        claim="Pre-Greek vs Hattic modal under prior variation",
        status="OPEN",
        correction_round="(R153, R158)",
        mechanism="Modal classification is prior-sensitive at +/-5 percentage points; stable but not bulletproof.",
    ),
    AuditItem(
        claim_id="Q3",
        claim="SA-SA-RA deity-name vs title-cognate direction",
        status="OPEN",
        correction_round="(R151)",
        mechanism="Undecidable from LA-internal evidence; external Hattic corpus too sparse.",
    ),
    AuditItem(
        claim_id="Q4",
        claim="BH-FDR null at per-DB level",
        status="OPEN (composite resolved)",
        correction_round="(R155-R158 -> R210)",
        mechanism="Per-DB null persists; composite level rescues significance. The two-level discrepancy is noted but not closed.",
    ),
    AuditItem(
        claim_id="Q5",
        claim="Sumerian residual after R162 falsification",
        status="OPEN",
        correction_round="(R162)",
        mechanism="Short-word collision accounts for most of R161; small residual signal not yet explained.",
    ),
    AuditItem(
        claim_id="Q6",
        claim="No direct Hattusha-Crete material link",
        status="OPEN",
        correction_round="(R196)",
        mechanism="R196 documented a 4-hop indirect transmission chain; direct archaeological link absent.",
    ),
    AuditItem(
        claim_id="Q7",
        claim="'Hattic' label may be proxy for North-Anatolian non-IE generally",
        status="OPEN",
        correction_round="(R196, R207)",
        mechanism="Source language might be a broader non-IE North Anatolian cluster, not Hattic specifically.",
    ),
    AuditItem(
        claim_id="Q8",
        claim="Pre-Greek strong-marker absence",
        status="OPEN",
        correction_round="(R184)",
        mechanism="Typological prediction (strong markers) is not observed; explanation pending.",
    ),
    AuditItem(
        claim_id="Q9",
        claim="rho fragility under saturation",
        status="OPEN",
        correction_round="(R192)",
        mechanism="Methodological caveat: rho saturates and becomes unreliable above contact-density threshold.",
    ),
    AuditItem(
        claim_id="Q10",
        claim="R176 network model under-determination",
        status="OPEN",
        correction_round="(R176)",
        mechanism="Network topology under-constrained by data; multiple network models fit equally well.",
    ),
    AuditItem(
        claim_id="Q11",
        claim="Type D requires substrate-death-as-vernacular",
        status="OPEN",
        correction_round="(R203)",
        mechanism="Refinement of R202: Type D only fires under a specific sociolinguistic precondition not yet generalised.",
    ),
]

VINDICATED: List[AuditItem] = [
    AuditItem(
        claim_id="R178",
        claim="LA -> LB transition involved a language replacement event",
        status="VINDICATED",
        correction_round="R180/R181/R182/R192/R198",
        mechanism=(
            "Five independent positive-control rounds (R180, R181, R182, "
            "R192, R198) reproduced R178's replacement signature on "
            "external benchmarks. Vector refined to elite-led (R190) but "
            "core claim survives."
        ),
    ),
    AuditItem(
        claim_id="Substrate-borrowing",
        claim="Substrate-borrowing model for LA lexicon",
        status="VINDICATED",
        correction_round="R163/R171/R172/R177",
        mechanism=(
            "Four independent continuity-period checks (R163, R171, R172, "
            "R177) returned consistent substrate-borrowing signatures. "
            "Model survives all four checks."
        ),
    ),
    AuditItem(
        claim_id="Substrate-loss-diagnostic",
        claim="Substrate-loss diagnostic detects a real linguistic event",
        status="VINDICATED",
        correction_round="R210",
        mechanism=(
            "Cross-event composite analysis (R210) yielded p = 5e-23 for "
            "the substrate-loss diagnostic. Diagnostic survived BH-FDR "
            "scrutiny at the composite level."
        ),
    ),
    AuditItem(
        claim_id="R55",
        claim="LA-CORE lexicon closest to Pre-Greek",
        status="VINDICATED (refined)",
        correction_round="R127 -> R155",
        mechanism=(
            "R127 challenged R55 as a syllabary-shape artifact. R155 "
            "vindicated R55 at the LEXICAL level (independent of syllabary). "
            "Original conclusion survives; mechanism is lexical not graphical."
        ),
    ),
]


# ---------------------------------------------------------------------------
# Formatter
# ---------------------------------------------------------------------------
def fmt_table(title: str, items: List[AuditItem], buf: io.StringIO) -> None:
    buf.write("\n")
    buf.write("=" * 78 + "\n")
    buf.write(f"  {title}  (n = {len(items)})\n")
    buf.write("=" * 78 + "\n")
    for it in items:
        buf.write(f"\n[{it.claim_id}]  status: {it.status}\n")
        buf.write(f"  claim       : {it.claim}\n")
        buf.write(f"  corrected by: {it.correction_round}\n")
        buf.write(f"  mechanism   : {it.mechanism}\n")
        if it.note:
            buf.write(f"  note        : {it.note}\n")


def fmt_summary_counts(buf: io.StringIO) -> None:
    counts = {
        "RETRACTED / FALSIFIED": len(RETRACTED),
        "REFINED": len(REFINED),
        "DOWNGRADED": len(DOWNGRADED),
        "OPEN": len(OPEN),
        "VINDICATED": len(VINDICATED),
    }
    total = sum(counts.values())
    buf.write("\n")
    buf.write("=" * 78 + "\n")
    buf.write("  SUMMARY COUNTS\n")
    buf.write("=" * 78 + "\n")
    for k, v in counts.items():
        buf.write(f"  {k:<24}: {v:>3}\n")
    buf.write(f"  {'TOTAL audited items':<24}: {total:>3}\n")


def fmt_integrity_statement(buf: io.StringIO) -> None:
    buf.write("\n")
    buf.write("=" * 78 + "\n")
    buf.write("  FINAL INTELLECTUAL INTEGRITY STATEMENT\n")
    buf.write("=" * 78 + "\n")
    statement = """
The R148-R217 substrate program contains, by direct count above:

  - 6 retractions/falsifications of named claims (R149, R148-deity, R161,
    R202, R211, R156)
  - 6 refinements that narrowed the scope of an originally broader claim
    (L2-substrate, R169 timing, R178 social vector, R178 gap criterion,
    R192 rho, R211-13 typology boundary)
  - 3 downgrades from significance to honest qualification (R155-R158
    BH-FDR null, R163 Hittite 0/3, R148 STRICT inflation)
  - 11 still-open questions explicitly catalogued (Q1-Q11)
  - 4 claims independently vindicated by cross-validation (R178
    replacement, substrate-borrowing model, substrate-loss diagnostic,
    R55 LA-CORE = Pre-Greek at lexical level)

Pattern: every retraction was produced by an internal adversarial check
(typically the next round or one within 5 rounds), not by external
pressure. Every refinement preserved the smaller, evidentially supported
core of a larger initial claim rather than discarding it wholesale.
Every vindication was via independent cross-validation, not via repeating
the original test.

What this audit does NOT contain:
  - claims that were quietly walked back without record;
  - claims that survived only because contradicting evidence was ignored;
  - vindications produced by the same procedure that generated them.

The audited counts (6 retractions, 6 refinements, 3 downgrades, 11 open
questions against 4 vindicated claims and a substantial body of surviving
findings) are the project's record of how, in practice, it treated its
own conclusions when they were challenged.

This document is the honesty record. It is not a defense. Where claims
were wrong, they are listed as wrong. Where they survived, they are
listed with the cross-validation that supports them. Where they are
still undetermined, they are listed as open.
"""
    buf.write(statement)


def main() -> None:
    buf = io.StringIO()
    buf.write("R218  HONESTY AUDIT  -  R148 through R217\n")
    buf.write("=========================================\n")
    buf.write("Comprehensive catalog of retracted, refined, downgraded,\n")
    buf.write("open, and vindicated claims across the substrate program.\n")

    fmt_summary_counts(buf)
    fmt_table("RETRACTED / FALSIFIED CLAIMS", RETRACTED, buf)
    fmt_table("REFINED CLAIMS", REFINED, buf)
    fmt_table("DOWNGRADED CLAIMS", DOWNGRADED, buf)
    fmt_table("OPEN QUESTIONS", OPEN, buf)
    fmt_table("VINDICATED CLAIMS", VINDICATED, buf)
    fmt_integrity_statement(buf)

    text = buf.getvalue()
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write(text)

    # Echo to stdout so the run is visible.
    sys.stdout.reconfigure(encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
