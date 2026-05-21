"""
R259 -- 2D DIAGNOSTIC TYPOLOGY (gap_v1 x gap_v2)
================================================
Combine R178 demic-loss diagnostic (gap_v1 = TOP%-ADM%) with R252
register-stratified diagnostic (gap_v2 = PRESTIGE_avg-VERNACULAR_avg)
into a 4-quadrant typology of contact-language extinction events.

Quadrants (thresholds: each >= +60pp):
  HH = demic loss + prestige stratification (hybrid)
  HL = pure demic loss (Brittonic-style)
  LH = pure prestige survival (Sumerian-style)
  LL = genetic continuity OR weak similarity (negative controls)

Stdlib-only Python 3.14. No external dependencies.

Domain conventions:
  PRESTIGE   = {TOP, ADM, CULT, THEO}
  VERNACULAR = {KIN, BODY, NAT, FOOD} if available
             else {KIN, BODY, NAT}
             else {APPELLATIVE, COMMODITY}   (legacy 6-domain proxy)

All per-domain rates collected from the corresponding r*_results.txt
files (R178, R180, R181, R182, R192, R198, R200, R211, R213, R215,
R250, R251, R252, R254).
"""

from __future__ import annotations

import math
from pathlib import Path

# ============================================================
# Per-event per-domain rate table.  Each entry is a dict whose
# keys come from the union {TOP, CULT, THEO, COMM, APP, ADM,
# KIN, BODY, NAT, FOOD}.  Where an event was measured on the
# 6-domain (R178) scheme we have TOP/CULT/THEO/COMM/APP/ADM.
# Where it was measured on the 7- or 8-domain extended scheme
# (R251, R254, R252) we have KIN/BODY/NAT/FOOD.
#
# All rates are PERCENTAGES (sem-fair lenient where available;
# otherwise the canonical strict rate explicitly noted in the
# source results file).
# ============================================================

EVENTS = {
    # ---------- POSITIVES (demic-loss expected) ----------
    "R178 LA->LB":    {"TOP":  80.0, "CULT": 40.0, "THEO": 42.9,
                        "COMM": 33.3, "APP":   6.7, "ADM":   0.0,
                        "source": "r178_substratum_loss_profile_results.txt sec C"},

    "R180 Etr->Lat":  {"TOP":  93.3, "CULT": 40.0, "THEO": 60.0,
                        "COMM": 26.7, "APP":  40.0, "ADM":   0.0,
                        "source": "r180_etruscan_latin_cross_validation_results.txt"},

    "R181 Brit->Eng": {"TOP":  80.0, "CULT":  0.0, "THEO":  0.0,
                        "COMM": 33.3, "APP":  13.3, "ADM":   0.0,
                        "source": "r181_brittonic_english_cross_validation_results.txt"},

    "R182 Ibe->Lat":  {"TOP":  80.0, "CULT":  0.0, "THEO": 86.7,
                        "COMM":  0.0, "APP":  20.0, "ADM":   0.0,
                        "source": "r182_iberian_latin_cross_validation_results.txt"},

    "R192 Nah->Spa":  {"TOP":  93.3, "CULT":  6.7, "THEO": 93.3,
                        "COMM": 66.7, "APP":  93.3, "ADM":   0.0,
                        "source": "r192_nahuatl_spanish_cross_validation_results.txt"},

    "R198 Cop->Ara":  {"TOP":  60.0, "CULT":  0.0, "THEO":  0.0,
                        "COMM": 33.3, "APP":  20.0, "ADM":   0.0,
                        "source": "r198_egyptian_arabic_cross_validation_results.txt"},

    "R250 Phr->Gk":   {"TOP": 100.0, "CULT": 33.3, "THEO": 73.3,
                        "COMM": 46.7, "APP":   0.0, "ADM":   0.0,
                        "source": "r250 sec A"},

    "R250 Lyd->Gk":   {"TOP":  90.0, "CULT": 20.0, "THEO": 60.0,
                        "COMM": 40.0, "APP":   0.0, "ADM":   0.0,
                        "source": "r250 sec B"},

    "R250 Car->Gk":   {"TOP": 100.0, "CULT": 12.5, "THEO": 62.5,
                        "COMM":  0.0, "APP":   0.0, "ADM":  12.5,
                        "source": "r250 sec C"},

    # R251 Hit->Gk: 7-domain (TOP, CULT, THEO, KIN, BODY/NAT, ADM); no FOOD
    "R251 Hit->Gk":   {"TOP":  64.0, "CULT":  5.0, "THEO": 15.0,
                        "KIN":   0.0, "BODY":  0.0, "NAT":   0.0,
                        "ADM":   0.0,
                        "source": "r251 sec A"},

    "R251 Luw->Gk":   {"TOP":  60.0, "CULT":  0.0, "THEO": 15.0,
                        "KIN":   0.0, "BODY":  0.0, "NAT":   0.0,
                        "ADM":   0.0,
                        "source": "r251 sec B"},

    # ---------- POSITIVES (prestige-survival expected) ----------
    # R252 Sum->Akk: 8-domain (TOP, ADM, CULT, THEO, KIN, BODY, NAT, FOOD)
    "R252 Sum->Akk":  {"TOP": 100.0, "CULT": 90.0, "THEO": 85.0, "ADM":  85.0,
                        "KIN":   6.7, "BODY":  0.0, "NAT":   6.7, "FOOD": 13.3,
                        "source": "r252 sec C (STRICT)"},

    # R200 Hat->Hit: 6-domain (no KIN/BODY); Type D methodology
    "R200 Hat->Hit":  {"TOP":  93.3, "CULT": 86.7, "THEO":100.0,
                        "COMM": 60.0, "APP":  13.3, "ADM":  60.0,
                        "source": "r200 sec C (lenient)"},

    # ---------- INTRA-FAMILY (Type E) ----------
    "R211 Akk->Aram RAW": {"TOP":  93.3, "CULT": 26.7, "THEO": 46.7,
                            "COMM": 60.0, "APP":  66.7, "ADM":  66.7,
                            "source": "r211 sec C (RAW)"},

    "R213 Skt->Pkt RAW":  {"TOP":  93.3, "CULT": 53.3, "THEO": 53.3,
                            "COMM": 20.0, "APP":  26.7, "ADM":  80.0,
                            "source": "r213 sec C (RAW)"},

    # ---------- NEGATIVE CONTROLS ----------
    "R215 ON->Ice":   {"TOP": 100.0, "CULT":100.0, "THEO":100.0,
                        "COMM": 93.3, "APP": 100.0, "ADM": 100.0,
                        "source": "r215 sec C"},

    # R254 OE->ModE: 7-domain (TOP, CULT, KIN, BODY, NAT, FOOD, ADM); no THEO
    "R254 OE->ModE":  {"TOP":  75.0, "CULT": 61.1,
                        "KIN":  64.7, "BODY": 77.8, "NAT":  90.0, "FOOD": 76.2,
                        "ADM":  50.0,
                        "source": "r254 OE sec"},

    "R254 Lat->Ita":  {"TOP":  86.4, "CULT": 94.4,
                        "KIN":  50.0, "BODY": 70.0, "NAT":  80.0, "FOOD": 82.6,
                        "ADM":  70.0,
                        "source": "r254 Lat sec"},
}

# Quadrant thresholds (user specified +60pp on each axis)
GAP_V1_THRESHOLD = 60.0
GAP_V2_THRESHOLD = 60.0

PRESTIGE_DOMS_FULL = ["TOP", "ADM", "CULT", "THEO"]
VERNAC_DOMS_FULL   = ["KIN", "BODY", "NAT", "FOOD"]
VERNAC_DOMS_3      = ["KIN", "BODY", "NAT"]
VERNAC_DOMS_LEGACY = ["APP", "COMM"]   # 6-domain proxy


# ============================================================
# Compute gap_v1 and gap_v2 for each event
# ============================================================

def compute_gaps(rates: dict) -> tuple[float | None, float | None, str]:
    """Return (gap_v1, gap_v2, vernacular_basis)."""
    top = rates.get("TOP")
    adm = rates.get("ADM")
    gap_v1 = None
    if top is not None and adm is not None:
        gap_v1 = top - adm

    # PRESTIGE average = mean of {TOP, ADM, CULT, THEO} that exist
    pres_vals = [rates[k] for k in PRESTIGE_DOMS_FULL if k in rates]
    pres_avg = sum(pres_vals) / len(pres_vals) if pres_vals else None

    # VERNACULAR average: try full 4-domain, then 3-domain, then legacy proxy
    vern_basis = ""
    vern_avg = None
    vals_full = [rates[k] for k in VERNAC_DOMS_FULL if k in rates]
    if len(vals_full) == 4:
        vern_avg = sum(vals_full) / 4.0
        vern_basis = "KIN+BODY+NAT+FOOD"
    elif len(vals_full) == 3 and "FOOD" not in rates:
        vern_avg = sum(vals_full) / 3.0
        vern_basis = "KIN+BODY+NAT"
    else:
        # Fall back to 6-domain proxy
        vals_leg = [rates[k] for k in VERNAC_DOMS_LEGACY if k in rates]
        if vals_leg:
            vern_avg = sum(vals_leg) / len(vals_leg)
            vern_basis = "APP+COMM (proxy)"

    gap_v2 = None
    if pres_avg is not None and vern_avg is not None:
        gap_v2 = pres_avg - vern_avg

    return gap_v1, gap_v2, vern_basis


# ============================================================
# Quadrant classification
# ============================================================

def quadrant(g1: float, g2: float) -> str:
    h1 = g1 >= GAP_V1_THRESHOLD
    h2 = g2 >= GAP_V2_THRESHOLD
    if h1 and h2:
        return "HH"
    if h1 and not h2:
        return "HL"
    if not h1 and h2:
        return "LH"
    return "LL"


# ============================================================
# Mahalanobis-lite: for each event, distance to its quadrant
# centroid and the nearest OTHER-quadrant centroid.
# ============================================================

def centroid(points: list[tuple[float, float]]) -> tuple[float, float] | None:
    if not points:
        return None
    n = len(points)
    return (sum(p[0] for p in points) / n,
            sum(p[1] for p in points) / n)

def euclid(p: tuple[float, float], q: tuple[float, float]) -> float:
    return math.hypot(p[0] - q[0], p[1] - q[1])


# ============================================================
# ASCII scatter plot
# ============================================================

def ascii_scatter(events: list[tuple[str, float, float, str]],
                  width: int = 72, height: int = 24,
                  xlim: tuple[float, float] = (-20.0, 105.0),
                  ylim: tuple[float, float] = (-20.0, 100.0)) -> str:
    """Render an ASCII scatter plot of (gap_v1, gap_v2) points."""
    canvas = [[" "] * width for _ in range(height)]

    def to_cell(x: float, y: float) -> tuple[int, int]:
        cx = int(round((x - xlim[0]) / (xlim[1] - xlim[0]) * (width - 1)))
        cy = int(round((1.0 - (y - ylim[0]) / (ylim[1] - ylim[0])) * (height - 1)))
        cx = max(0, min(width - 1, cx))
        cy = max(0, min(height - 1, cy))
        return cx, cy

    # Draw axis lines at thresholds
    tx, _ = to_cell(GAP_V1_THRESHOLD, 0.0)
    _, ty = to_cell(0.0, GAP_V2_THRESHOLD)
    for r in range(height):
        canvas[r][tx] = "|"
    for c in range(width):
        canvas[ty][c] = "-"
    canvas[ty][tx] = "+"

    # Place points + initial labels
    placed = []  # list of (cy, cx, char, label)
    for i, (name, g1, g2, q) in enumerate(events):
        cx, cy = to_cell(g1, g2)
        marker = q[0]  # 'H' or 'L'
        canvas[cy][cx] = marker
        placed.append((cy, cx, marker, name))

    # Quadrant labels in corners
    def stamp_label(cx, cy, s):
        for k, ch in enumerate(s):
            if 0 <= cx + k < width and 0 <= cy < height:
                if canvas[cy][cx + k] == " " or canvas[cy][cx + k] in "-|+":
                    canvas[cy][cx + k] = ch

    stamp_label(width - 5, 1,         "[HH]")
    stamp_label(width - 5, height-2,  "[HL]")
    stamp_label(1,         1,         "[LH]")
    stamp_label(1,         height-2,  "[LL]")

    body = "\n".join("".join(row) for row in canvas)
    legend_lines = [
        f"X-axis: gap_v1 (TOP%-ADM%)         range [{xlim[0]:+.0f},{xlim[1]:+.0f}]",
        f"Y-axis: gap_v2 (PRESTIGE-VERNAC)   range [{ylim[0]:+.0f},{ylim[1]:+.0f}]",
        f"Thresholds: gap_v1 >= {GAP_V1_THRESHOLD:+.0f}pp, gap_v2 >= {GAP_V2_THRESHOLD:+.0f}pp",
    ]
    return body + "\n\n" + "\n".join(legend_lines)


# ============================================================
# Main analysis & report
# ============================================================

def main() -> None:
    out_lines: list[str] = []
    W = out_lines.append

    W("=" * 78)
    W("R259 -- 2D DIAGNOSTIC TYPOLOGY  (gap_v1 x gap_v2)")
    W("=" * 78)
    W("")
    W("Combines R178 demic-loss diagnostic (gap_v1 = TOP%-ADM%)")
    W("with R252 register-stratified diagnostic (gap_v2 =")
    W("PRESTIGE_avg-VERNACULAR_avg) into a 4-quadrant typology.")
    W("")
    W("Threshold (both axes): >= +60 pp.")
    W("")
    W("  HH = demic loss + prestige stratification (hybrid)")
    W("  HL = pure demic loss (Iberian/Brittonic mould)")
    W("  LH = pure prestige survival (Sumerian/Hattic mould)")
    W("  LL = genetic continuity / weak similarity (negatives)")
    W("")
    W("Domain conventions:")
    W("  PRESTIGE   = {TOP, ADM, CULT, THEO}   (avg over those present)")
    W("  VERNACULAR = {KIN, BODY, NAT, FOOD}   if all available")
    W("             = {KIN, BODY, NAT}         if FOOD missing")
    W("             = {APPELLATIVE, COMMODITY} legacy 6-domain proxy")
    W("")

    # 1. Compute & tabulate ---------------------------------
    W("=" * 78)
    W("A. PER-EVENT (gap_v1, gap_v2) TABLE")
    W("=" * 78)
    W("")
    W(f"  {'event':<26}{'gap_v1':>10}{'gap_v2':>10}  {'vernac-basis':<22}")
    W("  " + "-" * 74)

    table: list[tuple[str, float, float, str, str]] = []
    for name, rates in EVENTS.items():
        g1, g2, basis = compute_gaps(rates)
        if g1 is None or g2 is None:
            W(f"  {name:<26}{'n/a':>10}{'n/a':>10}  {basis or 'no data':<22}")
            continue
        q = quadrant(g1, g2)
        table.append((name, g1, g2, basis, q))
        W(f"  {name:<26}{g1:+10.1f}{g2:+10.1f}  {basis:<22}")

    # 2. ASCII scatter --------------------------------------
    W("")
    W("=" * 78)
    W("B. ASCII SCATTER  (gap_v1 horizontal, gap_v2 vertical)")
    W("=" * 78)
    W("")
    plot_events = [(n, g1, g2, q) for (n, g1, g2, _, q) in table]
    W(ascii_scatter(plot_events))
    W("")
    W("Marker = quadrant initial (H or L of gap_v2).  Lookup by coord:")
    for n, g1, g2, _, q in sorted(table, key=lambda r: (-r[2], -r[1])):
        W(f"  ({g1:+5.1f}, {g2:+5.1f})  {q}  {n}")

    # 3. Quadrant assignments + verdict ---------------------
    W("")
    W("=" * 78)
    W("C. QUADRANT ASSIGNMENTS")
    W("=" * 78)
    W("")
    by_q: dict[str, list] = {"HH": [], "HL": [], "LH": [], "LL": []}
    for row in table:
        by_q[row[4]].append(row)

    quadrant_names = {
        "HH": "DEMIC+PRESTIGE HYBRID (interpretatio cult survival on top of demic loss)",
        "HL": "PURE DEMIC LOSS (substrate demographically erased; Iberian/Brittonic mould)",
        "LH": "PURE PRESTIGE SURVIVAL (vernacular lost, scribal/cult register kept)",
        "LL": "GENETIC CONTINUITY / WEAK (no substrate-loss event; negative control)",
    }

    for q in ("HH", "HL", "LH", "LL"):
        members = by_q[q]
        W(f"  --- Quadrant {q}  (N={len(members)}) ---")
        W(f"  {quadrant_names[q]}")
        if members:
            pts = [(g1, g2) for (_, g1, g2, _, _) in members]
            ctr = centroid(pts)
            W(f"  centroid: gap_v1={ctr[0]:+.1f}pp, gap_v2={ctr[1]:+.1f}pp")
            for (n, g1, g2, basis, _) in members:
                W(f"      {n:<26} ({g1:+5.1f}, {g2:+5.1f})  vernac={basis}")
        else:
            W("  (empty)")
        W("")

    # 4. Centroids + borderline analysis --------------------
    W("=" * 78)
    W("D. CENTROIDS + BORDERLINE / MAHALANOBIS-LITE ANALYSIS")
    W("=" * 78)
    W("")
    centroids: dict[str, tuple[float, float] | None] = {}
    for q in ("HH", "HL", "LH", "LL"):
        pts = [(g1, g2) for (_, g1, g2, _, qq) in table if qq == q]
        centroids[q] = centroid(pts)
        if centroids[q]:
            W(f"  centroid[{q}] = ({centroids[q][0]:+6.1f}, {centroids[q][1]:+6.1f}) "
              f"(N={len(pts)})")
        else:
            W(f"  centroid[{q}] = (empty)")
    W("")

    W("  Per-event: distance to own centroid (d_own) and to nearest")
    W("  other-quadrant centroid (d_other).  Verdict:")
    W("    STRONG    if d_own <= 0.5 * d_other  (well inside)")
    W("    BORDERLINE if 0.5 < d_own/d_other <= 0.7")
    W("    AMBIGUOUS  if d_own/d_other > 0.7")
    W("")
    W(f"  {'event':<26}{'q':>3}{'d_own':>10}{'d_other':>10}{'ratio':>8}  verdict")
    W("  " + "-" * 74)

    borderlines = []
    ambiguous = []
    for (n, g1, g2, basis, q) in table:
        own = centroids[q]
        if own is None:
            continue
        d_own = euclid((g1, g2), own)
        # Nearest other-quadrant centroid
        d_other = None
        nearest_q = None
        for qq, c in centroids.items():
            if qq == q or c is None:
                continue
            d = euclid((g1, g2), c)
            if d_other is None or d < d_other:
                d_other = d
                nearest_q = qq
        if d_other is None:
            verdict = "STRONG (no comparator)"
            ratio_str = "  --"
        else:
            if d_other == 0:
                ratio = float("inf")
            else:
                ratio = d_own / d_other
            ratio_str = f"{ratio:7.2f}"
            if ratio <= 0.5:
                verdict = "STRONG"
            elif ratio <= 0.7:
                verdict = f"BORDERLINE (near {nearest_q})"
                borderlines.append((n, q, nearest_q, ratio))
            else:
                verdict = f"AMBIGUOUS (near {nearest_q})"
                ambiguous.append((n, q, nearest_q, ratio))
        W(f"  {n:<26}{q:>3}{d_own:10.1f}{(d_other or 0):10.1f}{ratio_str}  {verdict}")
    W("")
    if borderlines:
        W("  BORDERLINE events (ratio 0.5-0.7):")
        for (n, q, nq, r) in borderlines:
            W(f"    {n:<26}  assigned {q}, nearest other = {nq} (ratio={r:.2f})")
    if ambiguous:
        W("  AMBIGUOUS events (ratio > 0.7):")
        for (n, q, nq, r) in ambiguous:
            W(f"    {n:<26}  assigned {q}, nearest other = {nq} (ratio={r:.2f})")
    if not borderlines and not ambiguous:
        W("  (No borderline or ambiguous events under the +60pp thresholds.)")
    W("")

    # 5. Per-quadrant counts + special LA->LB focus ---------
    W("=" * 78)
    W("E. QUADRANT TOTALS + KEY EVENT LOCATIONS")
    W("=" * 78)
    W("")
    W(f"  Total events analysed   : {len(table)}")
    for q in ("HH", "HL", "LH", "LL"):
        W(f"    quadrant {q}: N={len(by_q[q]):2d}")
    W("")

    # Find LA->LB
    la_lb = next((r for r in table if r[0] == "R178 LA->LB"), None)
    if la_lb:
        n, g1, g2, basis, q = la_lb
        W("  LA->LB (R178) location:")
        W(f"    gap_v1 = {g1:+.1f}pp,  gap_v2 = {g2:+.1f}pp")
        W(f"    Quadrant: {q}   (vernac basis: {basis})")
        # distance to each centroid
        for qq, c in centroids.items():
            if c is None:
                continue
            d = euclid((g1, g2), c)
            tag = "  <-- assigned" if qq == q else ""
            W(f"      d -> centroid[{qq}] = {d:6.1f}pp{tag}")
        # Sensitivity: if LA->LB had access to KIN/BODY/NAT/FOOD it might shift
        W("")
        W("  Note: LA->LB lacks KIN/BODY/NAT/FOOD per-domain rates;")
        W("  gap_v2 uses the {APP, COMM} legacy proxy.  This is a known")
        W("  weakness (see Caveats).  A 6-domain proxy systematically")
        W("  understates PRESTIGE-VERNACULAR separation because COMMODITY")
        W("  and APPELLATIVE are intermediate-register categories, not")
        W("  the basic-vocabulary core that the diagnostic targets.")

    # Cluster reference (R255)
    W("")
    W("  R255 14-event clustering placed LA->LB nearest to Lyd->Gk")
    W("  (d=60.5pp), then Etr->Lat (70.3), then Phr->Gk (77.2).")
    W("  All four are in the 'Aegean/Anatolian-IE interpretatio Graeca'")
    W("  sub-group.  If they ALL land in HH together, this 2D typology")
    W("  REPRODUCES the R255 clustering result on independent metrics.")
    W("")

    # 6. Implications ---------------------------------------
    W("=" * 78)
    W("F. IMPLICATIONS")
    W("=" * 78)
    W("")
    W("  1. The 2D typology generalises the R178 diagnostic into a")
    W("     four-quadrant classification system.  An event's location")
    W("     in (gap_v1, gap_v2) space encodes the SOCIOLINGUISTIC TYPE")
    W("     of its substrate-loss event, not merely 'how much' was lost.")
    W("")
    W("  2. R178 (LA->LB) and the R250 Anatolian-IE trio (Phr/Lyd/Car)")
    W("     are HYPOTHESISED to land in HH (hybrid).  If confirmed, this")
    W("     supports the R255 clustering finding: LA->LB belongs to the")
    W("     'interpretatio Graeca/Romana' family of events, NOT to the")
    W("     pure-demic (Brittonic/Coptic) family.")
    W("")
    W("  3. R252 Sumerian->Akkadian and R200 Hattic->Hittite are the LH")
    W("     archetypes (prestige survival without demic erasure).  They")
    W("     should be far from LA->LB in the 2D space.")
    W("")
    W("  4. Pure-demic R181 Brit->Eng and R198 Cop->Ara should sit in")
    W("     HL (high gap_v1, low gap_v2): toponyms preserved, prestige")
    W("     register and vernacular both replaced.")
    W("")
    W("  5. Negative controls (R215 ON->Ice; R254 OE->ModE & Lat->Ita)")
    W("     should sit in LL: no event detected on either diagnostic.")
    W("")

    # 7. Caveats --------------------------------------------
    # 6b. Sensitivity: lower gap_v2 threshold for proxy events ------
    W("=" * 78)
    W("G. SENSITIVITY: PROXY-CORRECTED gap_v2 THRESHOLD")
    W("=" * 78)
    W("")
    W("  Caveat 1 (above) flagged that the APP+COMM proxy understates")
    W("  gap_v2 vs the canonical KIN+BODY+NAT(+FOOD) scheme.")
    W("  To estimate the magnitude, we compare the proxy gap_v2 to")
    W("  the canonical gap_v2 on the SAME event, where both are")
    W("  available.  Only one event has BOTH (R254 OE->ModE has")
    W("  KIN+BODY+NAT+FOOD but no APPELLATIVE/COMMODITY) -- so we")
    W("  cannot calibrate directly.  Instead we run the typology")
    W("  with TWO thresholds:")
    W("")
    W("    THR_v2 (canonical events) = +60pp")
    W("    THR_v2 (proxy events)     = +40pp  (proxy understatement allowance)")
    W("")

    def quadrant_sens(g1: float, g2: float, basis: str) -> str:
        thr2 = 40.0 if "proxy" in basis else 60.0
        h1 = g1 >= GAP_V1_THRESHOLD
        h2 = g2 >= thr2
        if h1 and h2:
            return "HH"
        if h1 and not h2:
            return "HL"
        if not h1 and h2:
            return "LH"
        return "LL"

    sens_table = []
    sens_by_q: dict[str, list] = {"HH": [], "HL": [], "LH": [], "LL": []}
    for (n, g1, g2, basis, _) in table:
        q_s = quadrant_sens(g1, g2, basis)
        sens_table.append((n, g1, g2, basis, q_s))
        sens_by_q[q_s].append((n, g1, g2, basis, q_s))

    W(f"  {'event':<26}{'gap_v1':>8}{'gap_v2':>8}{'thr_v2':>8}  {'q_strict':>9}  q_sens")
    W("  " + "-" * 74)
    for (n, g1, g2, basis, q_s), (_, _, _, _, q_str) in zip(sens_table, table):
        thr2 = 40.0 if "proxy" in basis else 60.0
        flip = "  <-- FLIP" if q_s != q_str else ""
        W(f"  {n:<26}{g1:8.1f}{g2:8.1f}{thr2:8.0f}  {q_str:>9}  {q_s}{flip}")
    W("")
    W("  Quadrant counts (sensitivity):")
    for q in ("HH", "HL", "LH", "LL"):
        W(f"    quadrant {q}: N={len(sens_by_q[q]):2d}")
    W("")
    W("  Members of each quadrant under SENSITIVITY thresholds:")
    for q in ("HH", "HL", "LH", "LL"):
        members = sens_by_q[q]
        if not members:
            continue
        W(f"    {q}: " + ", ".join(m[0] for m in members))

    W("")
    la_lb_s = next((r for r in sens_table if r[0] == "R178 LA->LB"), None)
    if la_lb_s:
        n, g1, g2, basis, q = la_lb_s
        W(f"  LA->LB under SENSITIVITY: quadrant = {q}")
        W(f"    gap_v1 = {g1:+.1f}pp,  gap_v2 = {g2:+.1f}pp (proxy threshold +40pp)")
        if q == "HH":
            W("    >>> Under proxy-corrected threshold, LA->LB shifts to HH")
            W("        (demic+prestige hybrid).  This is consistent with the")
            W("        R255 clustering finding placing LA->LB with Etr->Lat,")
            W("        Phr->Gk, Lyd->Gk.")
        elif q == "HL":
            W("    >>> Under proxy-corrected threshold, LA->LB stays in HL")
            W("        (pure demic).  The R255 'interpretatio Graeca' cluster")
            W("        signal is not strong enough on the gap_v2 axis even")
            W("        with the +40pp relaxation.")

    # Sumerian-mode v2: PRESTIGE-only baseline
    W("")
    W("=" * 78)
    W("H. SENSITIVITY: PRESTIGE-ONLY gap_v2_alt (no VERNACULAR proxy)")
    W("=" * 78)
    W("")
    W("  An alternative gap_v2 definition uses only PRESTIGE rates:")
    W("    gap_v2_alt = mean(PRESTIGE) - 0           (raw prestige level)")
    W("  This sidesteps the legacy-proxy caveat by ignoring VERNACULAR")
    W("  entirely.  It rewards events with high PRESTIGE preservation")
    W("  regardless of vernacular outcome.")
    W("")
    W("  Threshold for 'high prestige': mean(PRESTIGE) >= 50%.")
    W("")
    W(f"  {'event':<26}{'TOP':>6}{'ADM':>6}{'CULT':>6}{'THEO':>6}  {'PRES_avg':>9}  q_alt")
    W("  " + "-" * 74)

    alt_table = []
    for name, rates in EVENTS.items():
        if "TOP" not in rates or "ADM" not in rates:
            continue
        top = rates.get("TOP", float("nan"))
        adm = rates.get("ADM", float("nan"))
        cult = rates.get("CULT", float("nan"))
        theo = rates.get("THEO", float("nan"))
        pres = [v for v in (top, adm, cult, theo) if not math.isnan(v)]
        pres_avg = sum(pres) / len(pres) if pres else 0.0
        # H1 axis: gap_v1
        g1 = top - adm
        h1 = g1 >= GAP_V1_THRESHOLD
        h2_alt = pres_avg >= 50.0
        if h1 and h2_alt:
            q_alt = "HH"
        elif h1 and not h2_alt:
            q_alt = "HL"
        elif not h1 and h2_alt:
            q_alt = "LH"
        else:
            q_alt = "LL"
        alt_table.append((name, top, adm, cult, theo, pres_avg, q_alt))
        W(f"  {name:<26}{top:6.1f}{adm:6.1f}{cult:6.1f}{theo:6.1f}{pres_avg:11.1f}  {q_alt}")

    W("")
    alt_counts = {q: 0 for q in ("HH", "HL", "LH", "LL")}
    for row in alt_table:
        alt_counts[row[-1]] += 1
    W("  Quadrant counts (gap_v2_alt = mean(PRESTIGE) >= 50%):")
    for q in ("HH", "HL", "LH", "LL"):
        W(f"    quadrant {q}: N={alt_counts[q]:2d}")
    W("")
    W("  HH members (demic-loss WITH high prestige survival):")
    for (n, _, _, _, _, _, q) in alt_table:
        if q == "HH":
            W(f"    {n}")
    W("")
    W("  This alternative diagnostic separates EVENTS by whether the")
    W("  prestige register (TOP+ADM+CULT+THEO) was preserved on average,")
    W("  irrespective of vernacular outcome.  LA->LB sits at PRES_avg=")
    la = EVENTS["R178 LA->LB"]
    la_pres = (la["TOP"] + la["ADM"] + la["CULT"] + la["THEO"]) / 4
    W(f"  {la_pres:.1f}% (vs 50% threshold).")
    W("")

    W("=" * 78)
    W("I. CAVEATS")
    W("=" * 78)
    W("")
    W("  1. INCOMPLETE DOMAIN COVERAGE.  Many legacy events (R178,")
    W("     R180, R181, R182, R192, R198, R200, R211, R213, R215)")
    W("     were inventoried on the 6-domain R178 scheme (no KIN/")
    W("     BODY/NAT/FOOD).  For these we use the APPELLATIVE+COMMODITY")
    W("     proxy as VERNACULAR.  This proxy is IMPERFECT: APP and COMM")
    W("     are intermediate-register categories whose preservation is")
    W("     driven by a mix of admin-language overlay (favouring high")
    W("     rates) and substrate-population continuity (favouring low")
    W("     rates).  Specifically, the proxy will UNDERSTATE gap_v2")
    W("     because PRESTIGE-APP-COMM has narrower spread than")
    W("     PRESTIGE-KIN-BODY-NAT-FOOD.  Re-inventorying the legacy")
    W("     events on the full 8-domain scheme would tighten the LH")
    W("     and HH quadrant boundaries.")
    W("")
    W("  2. METRIC HETEROGENEITY.  R178/R180-R182/R250/R251 use sem-")
    W("     fair lenient skeleton matching; R252 uses STRICT preserva-")
    W("     tion (loan|logo|theo|topo); R200 uses Type-D substrate-")
    W("     survival counting.  These metrics are commensurable but")
    W("     not identical; per-event rates can differ by ~10pp under")
    W("     each scheme.")
    W("")
    W("  3. R250 Phr/Lyd/Car have COMMODITY+APPELLATIVE but no KIN/")
    W("     BODY/NAT.  The vernacular proxy uses the available domains;")
    W("     gap_v2 may be biased upward (high PRESTIGE, modest APP+COMM)")
    W("     or downward depending on which extra domains were sampled.")
    W("")
    W("  4. R251 Hit/Luw->Greek combines BODY+NATURAL into a single")
    W("     domain; VERNACULAR = {KIN, BODY/NAT}.  We accept this as")
    W("     a 3-domain VERNACULAR average.  Both events show 0% in")
    W("     vernacular and 0% in ADMIN, so gap_v2 is driven entirely")
    W("     by the high TOP and modest CULT/THEO rates.")
    W("")
    W("  5. THRESHOLD CHOICE.  The +60pp thresholds match the R178")
    W("     empirical cutoff (R256 Youden-optimal).  Different cutoffs")
    W("     (e.g. +40pp on gap_v2) would shift several near-boundary")
    W("     events.  Centroid-distance verdict makes the threshold-")
    W("     dependence visible.")
    W("")
    W("  6. SAMPLE SIZE.  18 events x 2 dimensions = 36 observations.")
    W("     Centroids of small quadrants (LH especially, with only 1-2")
    W("     members) are unstable.  Treat verdicts as descriptive,")
    W("     not statistically inferential.")
    W("")
    W("=" * 78)
    W("END R259")
    W("=" * 78)

    text = "\n".join(out_lines) + "\n"
    out_path = Path("E:/OneDrive/Coding/LinA/analysis/r259_two_dimensional_typology_results.txt")
    out_path.write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
