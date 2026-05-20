"""
R189: Substrate Timeline Visualisation
ASCII timeline + per-family flow chart + network diagram for the 5-period
substrate continuity chain identified by Rounds 163, 171, 172, 177.
"""

from __future__ import annotations

import sys
from pathlib import Path

OUT = Path("E:/OneDrive/Coding/LinA/analysis/r189_substrate_timeline_visualisation_results.txt")


def header(s: str) -> str:
    line = "=" * 78
    return f"{line}\n{s}\n{line}"


def section(s: str) -> str:
    line = "-" * 78
    return f"{line}\n{s}\n{line}"


# --------------------------------------------------------------------------
# (1) Horizontal timeline (5 periods, ~1500 BCE -> ~500 CE)
# --------------------------------------------------------------------------

def timeline_diagram() -> str:
    lines = []
    lines.append(section("(A) HORIZONTAL TIMELINE  (~1620 BCE  ->  ~500 CE)"))
    lines.append("")
    lines.append("Time -->  [BCE]                                              [CE]")
    lines.append("")
    # axis with markers
    lines.append("  1620   1450      1300      1180   1100  800   600   300   1   500")
    lines.append("   |      |         |         |     |     |     |     |     |    |")
    lines.append("   v      v         v         v     v     v     v     v     v    v")
    lines.append("   *------*=========*=========*-----+-----+-----*-----*-----*----*")
    lines.append("   ^      ^         ^         ^     ^     ^     ^     ^     ^")
    lines.append("   |      |         |         |     |     |     |     |     |")
    lines.append("   |      |         |         |     |     |     |     |     +-- Classical Greek")
    lines.append("   |      |         |         |     |     |     |     |         (R177: 23.1% STRICT)")
    lines.append("   |      |         |         |     |     |     |     +-- Hellenistic Cretan epigraphy")
    lines.append("   |      |         |         |     |     |     +-- Iron Age Eteocretan")
    lines.append("   |      |         |         |     |     |         (R171: 38.5% 3-period)")
    lines.append("   |      |         |         |     |     +-- (Greek Dark Age dim record)")
    lines.append("   |      |         |         |     +-- Greek Dark Age begins")
    lines.append("   |      |         |         +-- Mycenaean palatial collapse")
    lines.append("   |      |         +-- Cypro-Minoan (CM, 1500-1100 BCE, lateral)")
    lines.append("   |      |             (R172: 53.8% lateral overlap with LA)")
    lines.append("   |      +-- LM IB destruction; Linear B (LB) emerges")
    lines.append("   |          (R163: 53.8% continuity LA -> LB)")
    lines.append("   +-- Theran eruption (~1620 BCE)  /  Linear A (LA) tablets in use")
    lines.append("       LA: 13 STRICT substrate families (R158 baseline)")
    lines.append("")
    lines.append("Legend:")
    lines.append("  '*' = inscription corpus attested in period")
    lines.append("  '=' = strong continuity arc (LA->LB->CM lateral; >=50% retention)")
    lines.append("  '-' = weaker / dim record (Dark Age, gap)")
    lines.append("  '+' = lacuna marker, no direct corpus continuity")
    return "\n".join(lines)


# --------------------------------------------------------------------------
# (2) Per-family flow chart
# --------------------------------------------------------------------------

FAMILIES = [
    # (LA, layer, LB, CM, Eteocretan, Classical, periods_count)
    ("A-TA-NA",          "PG ",  "A-TA-NA",      "ATANA",     "athana",        "Athena",     5),
    ("DI-KI-TE",         "PG ",  "Dikta",        "dikta(?)",  "Dikte",         "Diktynna",   5),
    ("SA-SA-RA",         "Hat",  "Asasara",      "Sasara(?)", "Asasaramoth(?)","sasamon",    4),
    ("KA-NA",            "Hat",  "KA-NA-PE-U",   "AKANA",     "-",             "knakos",     4),
    ("MA-RU",            "Sum",  "MA-RU (top.)", "MA-RU",     "-",             "-",          3),
    ("TA-NA-RA-TE-U-TI-NU","Hat", "Tanana",      "-",         "-",             "-",          2),
    ("A-TA-I-WA-JA",     "Luw",  "A-NA-TI",      "-",         "-",             "-",          2),
]

COL_W = [22, 5, 16, 12, 18, 12]


def fmt_row(c0, c1, c2, c3, c4, c5):
    cells = [c0, c1, c2, c3, c4, c5]
    return "  ".join(c.ljust(COL_W[i]) for i, c in enumerate(cells))


def family_chart() -> str:
    lines = []
    lines.append(section("(B) PER-FAMILY FLOW CHART  (Substrate family survival across periods)"))
    lines.append("")
    lines.append(fmt_row("LA (1450 BCE)", "Layer", "LB (1300 BCE)", "CM (1300)", "Et (600 BCE)", "Cl (300 CE)"))
    lines.append(fmt_row("=" * 14, "=====", "=" * 13, "=" * 10, "=" * 12, "=" * 11))
    for la, layer, lb, cm, et, cl, _ in FAMILIES:
        lines.append(fmt_row(la, layer, lb, cm, et, cl))
    lines.append("")
    lines.append("Layer key:")
    lines.append("  PG  = Pre-Greek (LA-CORE substrate, R55/R57 qualified)")
    lines.append("  Hat = Hattic-style (north-central Anatolian, non-IE)")
    lines.append("  Sum = Sumerogram (cultic/toponym borrowing)")
    lines.append("  Luw = Luwian / Anatolian IE")
    return "\n".join(lines)


# --------------------------------------------------------------------------
# (3) Cross-script lateral arrow diagram (CM <-> LA <-> LB)
# --------------------------------------------------------------------------

def network_diagram() -> str:
    lines = []
    lines.append(section("(C) CROSS-SCRIPT LATERAL DIFFUSION NETWORK"))
    lines.append("")
    lines.append("                         +------------------+")
    lines.append("                         |   Cypro-Minoan   |")
    lines.append("                         |    (CM corpus)   |")
    lines.append("                         |   1500-1100 BCE  |")
    lines.append("                         +--------+---------+")
    lines.append("                                  ^  ^")
    lines.append("                                  |  |   lateral (R172)")
    lines.append("                          53.8%   |  |   shared substrate")
    lines.append("                                  |  |")
    lines.append("                                  v  v")
    lines.append("    +------------------+    +-----+----+----+    +------------------+")
    lines.append("    |   Linear A (LA)  |--->|   shared      |--->|  Linear B (LB)   |")
    lines.append("    |   ~1800-1450 BCE |    |  substrate    |    |  1450-1180 BCE   |")
    lines.append("    |  13 STRICT fams  |    |  pool         |    |  Mycenaean Greek |")
    lines.append("    +---------+--------+    +---------------+    +---------+--------+")
    lines.append("              |                                            |")
    lines.append("              |       direct continuity (R163, 53.8%)      |")
    lines.append("              +--------------------------------------------+")
    lines.append("                                  |")
    lines.append("                                  v")
    lines.append("                         +------------------+")
    lines.append("                         |   Eteocretan     |   (R171: 38.5%")
    lines.append("                         |   600-300 BCE    |    3-period continuity)")
    lines.append("                         +--------+---------+")
    lines.append("                                  |")
    lines.append("                                  v")
    lines.append("                         +------------------+")
    lines.append("                         | Classical Greek  |   (R177: 23.1%")
    lines.append("                         |   ~300 BCE-CE    |    STRICT loans)")
    lines.append("                         +------------------+")
    lines.append("")
    lines.append("Arrows:")
    lines.append("  ---> direct chronological continuity (within Aegean)")
    lines.append("  <--> lateral diffusion (CM/LA/LB share substrate via sea contact)")
    return "\n".join(lines)


# --------------------------------------------------------------------------
# (4) Event marker table
# --------------------------------------------------------------------------

EVENTS = [
    ("~1620 BCE", "Theran (Santorini) eruption; LMIA/LMIB transition disrupted"),
    ("~1450 BCE", "LM IB destruction horizon; LA largely ends, LB emerges"),
    ("1450-1180 BCE", "Mycenaean palatial period; Linear B in use across Crete + mainland"),
    ("~1180 BCE", "Bronze Age collapse: Mycenaean palaces destroyed"),
    ("1100-800 BCE", "Greek Dark Age: alphabetic record largely absent"),
    ("~600 BCE", "Iron Age Eteocretan inscriptions (Praisos, Dreros) appear"),
    ("~300 BCE", "Hellenistic Cretan epigraphy; Eteocretan record fades"),
    ("~4th c CE", "Classical/Late-Antique Greek lexicon: substrate loans retained"),
]


def events_table() -> str:
    lines = []
    lines.append(section("(D) KEY EVENT MARKERS"))
    lines.append("")
    for when, what in EVENTS:
        lines.append(f"  {when:<16}  {what}")
    return "\n".join(lines)


# --------------------------------------------------------------------------
# (5) Summary stats
# --------------------------------------------------------------------------

def summary_stats() -> str:
    lines = []
    lines.append(section("(E) SUMMARY STATISTICS"))
    lines.append("")
    n_total = len(FAMILIES)
    n_pg = sum(1 for f in FAMILIES if f[1].strip() == "PG")
    n_hat = sum(1 for f in FAMILIES if f[1].strip() == "Hat")
    n_3plus = sum(1 for f in FAMILIES if f[6] >= 4)  # 4 cells filled = LA + 3 later periods
    n_all4 = sum(1 for f in FAMILIES if f[6] == 5)   # LA + LB + CM + Et + Cl
    lines.append(f"  Total tracked families:                  {n_total}")
    lines.append(f"  Pre-Greek (PG) layer families:           {n_pg}  (A-TA-NA, DI-KI-TE)")
    lines.append(f"  Hattic-style layer families:             {n_hat}  (SA-SA-RA, KA-NA, TA-NA-RA-...)")
    lines.append(f"  Families with 3+ later-period reflexes:  {n_3plus}")
    lines.append(f"  Families with all-period continuity:     {n_all4}  (Athana, Diktynna)")
    lines.append("")
    lines.append("  Period continuity rates (from R163/R171/R172/R177):")
    lines.append("    LA -> LB           (R163):   53.8%  (7 of 13 STRICT)")
    lines.append("    LA <-> CM lateral  (R172):   53.8%  (7 of 13 STRICT)")
    lines.append("    LA -> Eteocretan   (R171):   38.5%  (5 of 13 STRICT, 3-period)")
    lines.append("    LA -> Classical Gr (R177):   23.1%  (3 of 13 STRICT)")
    return "\n".join(lines)


# --------------------------------------------------------------------------
# (6) Verdict
# --------------------------------------------------------------------------

def verdict() -> str:
    lines = []
    lines.append(section("(F) VERDICT"))
    lines.append("")
    lines.append("  This visualisation captures the project's central diachronic finding:")
    lines.append("")
    lines.append("    A subset of the Linear A STRICT substrate pool (13 families) survives")
    lines.append("    as a NESTED, MONOTONICALLY-DECAYING chain of reflexes across four")
    lines.append("    later periods.  The decay is gradual (53.8 -> 53.8 -> 38.5 -> 23.1)")
    lines.append("    rather than catastrophic, and is dominated by two onomastic anchors")
    lines.append("    (Athana, Diktynna) supplemented by Hattic-style and Sumerogram items.")
    lines.append("")
    lines.append("  The five-period chain (LA -> LB -> CM-lateral -> Et -> Classical) is the")
    lines.append("  strongest evidence for a real, identifiable Pre-Greek + Hattic-flavoured")
    lines.append("  substrate underlying Aegean toponymy and theonymy for ~2000 years.")
    return "\n".join(lines)


def main() -> int:
    parts = [
        header("R189: SUBSTRATE TIMELINE VISUALISATION"),
        "",
        "Five-period substrate continuity chain across the Aegean:",
        "  Linear A  ->  Linear B  ->  Cypro-Minoan (lateral)  ->  Eteocretan  ->  Classical Greek",
        "",
        "Sources: R158 (baseline), R163 (LA->LB), R171 (Eteocretan), R172 (CM), R177 (Classical Greek).",
        "",
        timeline_diagram(),
        "",
        family_chart(),
        "",
        network_diagram(),
        "",
        events_table(),
        "",
        summary_stats(),
        "",
        verdict(),
        "",
        header("END OF R189"),
        "",
    ]
    text = "\n".join(parts)
    OUT.write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
