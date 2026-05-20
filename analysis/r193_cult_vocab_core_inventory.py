"""
R193 -- CORE CULT VOCABULARY INVENTORY
======================================

Question
--------
R178+R192 confirm cult vocabulary preserves preferentially across the
LA -> LB -> Eteocretan -> Classical Greek pipeline.  R187 fitted a
cult-reseeded fraction f_cult = 29.9%.  Fresh angle: which LA HEAVY
families form the "core cult vocabulary" by attestation breadth, and
does breadth (n distinct find-sites; n distinct inscription periods)
predict next-period survival?

Hypothesis (the cult-reseeding mechanism, R187):
  A family attested at multiple PEAK sanctuaries (Iouktas, Palaikastro,
  Knossos, Troullos, Kophinas, Syme...) is geographically diffused and
  therefore harder to lose in any single language-replacement event.
  So breadth (n sites) should positively correlate with the actual
  number of subsequent-period reflexes (LB / Eteocretan / CM / Classical).

Algorithm
---------
1. Parse R161 to extract per-family find-site distributions (depth =
   token count per site).
2. Parse R163, R171, R172 (STRICT verdict), R177 (STRICT verdict) to
   extract per-family per-period continuity verdicts.  Code MATCHED=1,
   PARTIAL=0.5, NOT-FOUND=0.
3. Per family, compute:
     n_sites       = distinct find-sites on Crete
     n_peak_sites  = distinct PEAK-sanctuary find-sites
     total_depth   = sum of token attestations
     periods_survived = continuity score across LB, Et, CM-strict, CL-strict
4. Core-ness score = n_sites * total_depth * (1 + periods_survived).
5. Split families into breadth bins (1, 2, 3+ sites); compute
   next-period (LB) survival probability per bin.
6. Spearman correlation between n_sites (and depth) and periods_survived.
7. Rank top-5 core-cult families.
8. Verdict on the cult-reseeding hypothesis.

Inputs (read-only)
------------------
  E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
  E:/OneDrive/Coding/LinA/analysis/r158_final_fair_bayesian_results.txt
  E:/OneDrive/Coding/LinA/analysis/r161_l2_geography_by_findsite_results.txt
  E:/OneDrive/Coding/LinA/analysis/r163_la_heavy_lb_continuity_results.txt
  E:/OneDrive/Coding/LinA/analysis/r171_eteocretan_substrate_continuity_results.txt
  E:/OneDrive/Coding/LinA/analysis/r172_cypro_minoan_continuity_results.txt
  E:/OneDrive/Coding/LinA/analysis/r177_classical_greek_substrate_loans_results.txt

Output
------
  E:/OneDrive/Coding/LinA/analysis/r193_cult_vocab_core_inventory_results.txt

Constraints
-----------
- Stdlib only.
- N=13 STRICT families; CIs are wide -- report honestly.
"""
from __future__ import annotations

import math
import re
from datetime import datetime
from pathlib import Path

# ----------------------------------------------------------------------
# Paths
# ----------------------------------------------------------------------
ROOT = Path("E:/OneDrive/Coding/LinA")
ANA = ROOT / "analysis"

R161 = ANA / "r161_l2_geography_by_findsite_results.txt"
R163 = ANA / "r163_la_heavy_lb_continuity_results.txt"
R171 = ANA / "r171_eteocretan_substrate_continuity_results.txt"
R172 = ANA / "r172_cypro_minoan_continuity_results.txt"
R177 = ANA / "r177_classical_greek_substrate_loans_results.txt"

OUT = ANA / "r193_cult_vocab_core_inventory_results.txt"

# ----------------------------------------------------------------------
# Static site-type classification (R161 annotations consolidated)
# ----------------------------------------------------------------------
PEAK_SANCTUARIES = {
    "Iouktas",
    "Kophinas",
    "Troullos",
    "Vrysinas",
    "Psykhro",       # cave-sanctuary, treated as peak-class ritual site
    "Syme",          # rural sanctuary (Hermes-Aphrodite)
}
ADMIN_CENTRES = {
    "HagiaTriada",
    "Knossos",
    "Khania",
    "Zakros",
}
MISC_SITES = {
    "Palaikastro",   # east coastal town + Roussolakkos sanctuary
    "Platanos",
    "Petras",
    "Apodoulou",
    "Arkalochori",
    "Mokhilos",
    "Phaistos",
}

OFF_ISLAND_PREFIX = "OFFISLAND:"

# ----------------------------------------------------------------------
# Static fall-back attestation data extracted directly from R161 (the
# inscriptions.json corpus has already been crunched there).  We re-
# parse R161 below, but keep a sanity table here.
# ----------------------------------------------------------------------

# ----------------------------------------------------------------------
# Verdict coding
# ----------------------------------------------------------------------
VERDICT_SCORE = {
    "MATCHED": 1.0,
    "PARTIAL": 0.5,
    "NOT-FOUND": 0.0,
}


# ----------------------------------------------------------------------
# Parsing helpers
# ----------------------------------------------------------------------
def parse_r161_findsites(path: Path) -> dict[str, dict[str, int]]:
    """Return {family_name: {site: count, ...}}.  Off-island finds are
    kept with the OFFISLAND: prefix because they bear on diffusion."""
    families: dict[str, dict[str, int]] = {}
    current: str | None = None
    in_sites_block = False
    text = path.read_text(encoding="utf-8")
    for raw_line in text.splitlines():
        m = re.match(r"\s*FAMILY\s+(.+?)\s+\[", raw_line)
        if m:
            current = m.group(1).strip()
            families[current] = {}
            in_sites_block = False
            continue
        if current is None:
            continue
        if raw_line.strip().startswith("by find-site:"):
            in_sites_block = True
            continue
        if in_sites_block:
            # End of block: blank line OR a new header line.
            if not raw_line.strip() or raw_line.lstrip().startswith("-"):
                in_sites_block = False
                continue
            # Lines look like "      Iouktas                   5    [North-..]"
            m2 = re.match(r"\s+(\S+)\s+(\d+)\s+\[", raw_line)
            if m2:
                site = m2.group(1)
                cnt = int(m2.group(2))
                families[current][site] = families[current].get(site, 0) + cnt
            else:
                # not a site line; end the block
                if raw_line.strip() and not raw_line.startswith("    by"):
                    in_sites_block = False
    return families


def parse_r158_affiliation(path: Path) -> dict[str, tuple[str, float]]:
    """From R163 header (which embeds the R158 STRICT affiliation per
    family) -> {family: (affiliation, phon)}."""
    aff: dict[str, tuple[str, float]] = {}
    text = path.read_text(encoding="utf-8")
    for m in re.finditer(
        r"FAMILY\s+(.+?)\s+\[(\w[\w\-]*),\s*phon=([0-9.]+)",
        text,
    ):
        fam = m.group(1).strip()
        lang = m.group(2).strip()
        phon = float(m.group(3))
        if fam not in aff:
            aff[fam] = (lang, phon)
    return aff


def parse_r163_lb_verdict(path: Path) -> dict[str, str]:
    """R163 section B has the per-family verdict explicitly."""
    text = path.read_text(encoding="utf-8")
    out: dict[str, str] = {}
    # Look for "Per-family verdict (...)" block lines like
    #   [Pre-Greek ]  A-TA-NA family             -> MATCHED
    in_block = False
    for line in text.splitlines():
        if "Per-family verdict" in line:
            in_block = True
            continue
        if in_block:
            m = re.match(r"\s*\[[^\]]+\]\s+(.+?)\s+->\s+(\S+)", line)
            if m:
                out[m.group(1).strip()] = m.group(2).strip()
            elif line.strip().startswith("=="):
                break
    return out


def parse_r171_et_verdict(path: Path) -> dict[str, str]:
    """R171: 'Verdict (Eteocretan): X' line per family."""
    text = path.read_text(encoding="utf-8")
    out: dict[str, str] = {}
    current: str | None = None
    for line in text.splitlines():
        m = re.match(r"FAMILY\s+(.+?)\s+\[", line)
        if m:
            current = m.group(1).strip()
            continue
        m2 = re.match(r"\s*Verdict \(Eteocretan\):\s+(\S+)", line)
        if m2 and current:
            out[current] = m2.group(1).strip()
            current = None
    return out


def parse_r172_cm_strict_verdict(path: Path) -> dict[str, str]:
    """R172: 'Verdict (CM, STRICT)    : X' per family.  We use the STRICT
    verdict because permissive accepts all 13 -> uninformative."""
    text = path.read_text(encoding="utf-8")
    out: dict[str, str] = {}
    current: str | None = None
    for line in text.splitlines():
        m = re.match(r"FAMILY\s+(.+?)\s+\[", line)
        if m:
            current = m.group(1).strip()
            continue
        m2 = re.match(r"\s*Verdict \(CM, STRICT\)\s*:\s+(\S+)", line)
        if m2 and current:
            verdict = m2.group(1).strip()
            out[current] = verdict
            current = None
    return out


def parse_r177_cl_strict_verdict(path: Path) -> dict[str, str]:
    """R177: 'Verdict (CL, STRICT)    : X' per family."""
    text = path.read_text(encoding="utf-8")
    out: dict[str, str] = {}
    current: str | None = None
    for line in text.splitlines():
        m = re.match(r"FAMILY\s+(.+?)\s+\[", line)
        if m:
            current = m.group(1).strip()
            continue
        m2 = re.match(r"\s*Verdict \(CL, STRICT\)\s*:\s+(\S+)", line)
        if m2 and current:
            out[current] = m2.group(1).strip()
            current = None
    return out


# ----------------------------------------------------------------------
# Stats helpers
# ----------------------------------------------------------------------
def spearman(xs: list[float], ys: list[float]) -> float:
    """Spearman rank correlation, stdlib only.  Tied ranks via average."""
    n = len(xs)
    if n < 2:
        return float("nan")

    def rank(vals: list[float]) -> list[float]:
        idx = sorted(range(n), key=lambda i: vals[i])
        ranks = [0.0] * n
        i = 0
        while i < n:
            j = i
            while j + 1 < n and vals[idx[j + 1]] == vals[idx[i]]:
                j += 1
            avg = (i + j) / 2.0 + 1.0  # 1-based average rank
            for k in range(i, j + 1):
                ranks[idx[k]] = avg
            i = j + 1
        return ranks

    rx = rank(xs)
    ry = rank(ys)
    mean_x = sum(rx) / n
    mean_y = sum(ry) / n
    num = sum((rx[i] - mean_x) * (ry[i] - mean_y) for i in range(n))
    den_x = math.sqrt(sum((rx[i] - mean_x) ** 2 for i in range(n)))
    den_y = math.sqrt(sum((ry[i] - mean_y) ** 2 for i in range(n)))
    if den_x == 0.0 or den_y == 0.0:
        return float("nan")
    return num / (den_x * den_y)


def pearson(xs: list[float], ys: list[float]) -> float:
    n = len(xs)
    if n < 2:
        return float("nan")
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((xs[i] - mx) * (ys[i] - my) for i in range(n))
    den_x = math.sqrt(sum((xs[i] - mx) ** 2 for i in range(n)))
    den_y = math.sqrt(sum((ys[i] - my) ** 2 for i in range(n)))
    if den_x == 0.0 or den_y == 0.0:
        return float("nan")
    return num / (den_x * den_y)


def wilson_ci(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Two-sided Wilson 95% CI on a binomial proportion."""
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    denom = 1.0 + z * z / n
    centre = (p + z * z / (2.0 * n)) / denom
    halfw = z * math.sqrt(p * (1 - p) / n + z * z / (4.0 * n * n)) / denom
    return (max(0.0, centre - halfw), min(1.0, centre + halfw))


# ----------------------------------------------------------------------
# Main analysis
# ----------------------------------------------------------------------
def main() -> None:
    findsites = parse_r161_findsites(R161)
    aff = parse_r158_affiliation(R163)
    lb_verdict = parse_r163_lb_verdict(R163)
    et_verdict = parse_r171_et_verdict(R171)
    cm_verdict = parse_r172_cm_strict_verdict(R172)
    cl_verdict = parse_r177_cl_strict_verdict(R177)

    # Use the R161 family-name set (canonical 13) as the join key.  Some
    # files capitalise "family" differently, so normalise the join key.
    def norm(s: str) -> str:
        return s.strip()

    families = sorted(findsites.keys())

    rows = []
    for fam in families:
        sites_map = findsites.get(fam, {})
        cretan_sites = {s: c for s, c in sites_map.items()
                        if not s.startswith(OFF_ISLAND_PREFIX)}
        offisland_sites = {s: c for s, c in sites_map.items()
                           if s.startswith(OFF_ISLAND_PREFIX)}

        n_sites = len(cretan_sites)
        n_peak = sum(1 for s in cretan_sites if s in PEAK_SANCTUARIES)
        n_admin = sum(1 for s in cretan_sites if s in ADMIN_CENTRES)
        n_misc = sum(1 for s in cretan_sites if s in MISC_SITES)
        n_offisland = len(offisland_sites)
        total_depth = sum(cretan_sites.values()) + sum(offisland_sites.values())

        v_lb = lb_verdict.get(fam, "NOT-FOUND")
        v_et = et_verdict.get(fam, "NOT-FOUND")
        v_cm = cm_verdict.get(fam, "NOT-FOUND")
        v_cl = cl_verdict.get(fam, "NOT-FOUND")

        s_lb = VERDICT_SCORE.get(v_lb, 0.0)
        s_et = VERDICT_SCORE.get(v_et, 0.0)
        s_cm = VERDICT_SCORE.get(v_cm, 0.0)
        s_cl = VERDICT_SCORE.get(v_cl, 0.0)

        periods_survived = s_lb + s_et + s_cm + s_cl  # 0..4

        # Core-ness: breadth * depth * (1 + survival), preserves order
        # while keeping the score interpretable.
        core_score = n_sites * total_depth * (1.0 + periods_survived)

        lang, phon = aff.get(fam, ("?", float("nan")))

        rows.append({
            "family": fam,
            "lang": lang,
            "phon": phon,
            "n_sites": n_sites,
            "n_peak": n_peak,
            "n_admin": n_admin,
            "n_misc": n_misc,
            "n_offisland": n_offisland,
            "total_depth": total_depth,
            "v_lb": v_lb,
            "v_et": v_et,
            "v_cm": v_cm,
            "v_cl": v_cl,
            "s_lb": s_lb,
            "periods_survived": periods_survived,
            "core_score": core_score,
            "sites_cretan": cretan_sites,
            "sites_off": offisland_sites,
        })

    # Sort by core_score descending
    rows.sort(key=lambda r: (-r["core_score"], -r["periods_survived"], r["family"]))

    # Build text output
    out_lines: list[str] = []

    def w(s: str = "") -> None:
        out_lines.append(s)

    w("=" * 78)
    w("R193 -- CORE CULT VOCABULARY INVENTORY")
    w("Which LA HEAVY families form the geographically-diffused core,")
    w("and does breadth predict next-period survival?")
    w("=" * 78)
    w()
    w(f"Generated: {datetime.now().isoformat(timespec='seconds')}")
    w()
    w("Inputs:")
    w("  R158 STRICT family + affiliation (13 families)")
    w("  R161 per-family find-site distribution (Cretan + off-island)")
    w("  R163 LB verdict per family")
    w("  R171 Eteocretan verdict per family")
    w("  R172 CM STRICT verdict per family")
    w("  R177 Classical Greek STRICT verdict per family")
    w()
    w("Verdict coding: MATCHED=1.0, PARTIAL=0.5, NOT-FOUND=0.0")
    w("Periods aggregated: LB + Eteocretan + Cypro-Minoan + Classical (0..4)")
    w()
    w("Site-type classification (Cretan only):")
    w("  PEAK / sanctuary  : " + ", ".join(sorted(PEAK_SANCTUARIES)))
    w("  ADMIN centre      : " + ", ".join(sorted(ADMIN_CENTRES)))
    w("  MISC              : " + ", ".join(sorted(MISC_SITES)))
    w()

    # --------- A. Per-family breadth / depth / verdict table ---------
    w("=" * 78)
    w("A. PER-FAMILY BREADTH / DEPTH / VERDICT TABLE")
    w("=" * 78)
    w()
    hdr = (
        f"  {'family':30s} {'lang':10s} {'sites':>5s} {'peak':>4s} "
        f"{'admin':>5s} {'misc':>4s} {'off':>3s} {'depth':>5s}  "
        f"{'LB':<9s}{'Et':<9s}{'CM*':<9s}{'CL*':<9s}{'#per':>5s}  {'core':>6s}"
    )
    w(hdr)
    w("  " + "-" * (len(hdr) - 2))
    for r in rows:
        w(
            f"  {r['family'][:30]:30s} {r['lang'][:10]:10s} "
            f"{r['n_sites']:>5d} {r['n_peak']:>4d} {r['n_admin']:>5d} "
            f"{r['n_misc']:>4d} {r['n_offisland']:>3d} {r['total_depth']:>5d}  "
            f"{r['v_lb']:<9s}{r['v_et']:<9s}{r['v_cm']:<9s}{r['v_cl']:<9s}"
            f"{r['periods_survived']:>5.1f}  {r['core_score']:>6.1f}"
        )
    w()
    w("Note: #per = sum of period-survival scores (MATCHED=1, PARTIAL=0.5).")
    w("      core = n_sites * total_depth * (1 + periods_survived).")
    w()

    # --------- B. Site-by-site attestation breakdown ----------
    w("=" * 78)
    w("B. SITE-BY-SITE ATTESTATION (per family, in core-score order)")
    w("=" * 78)
    w()
    for r in rows:
        w(f"  {r['family']:30s} [{r['lang']}, phon={r['phon']:.3f}]")
        if r["sites_cretan"]:
            for site, cnt in sorted(r["sites_cretan"].items(),
                                    key=lambda kv: (-kv[1], kv[0])):
                if site in PEAK_SANCTUARIES:
                    tag = "PEAK"
                elif site in ADMIN_CENTRES:
                    tag = "ADMIN"
                else:
                    tag = "MISC"
                w(f"      {site:25s} {cnt:>3d}   [{tag}]")
        if r["sites_off"]:
            for site, cnt in sorted(r["sites_off"].items()):
                w(f"      {site:25s} {cnt:>3d}   [OFF-ISLAND]")
        if not r["sites_cretan"] and not r["sites_off"]:
            w("      (no on-corpus attestations under our parsing rules)")
        w()

    # --------- C. Top-5 core cult vocabulary ----------
    w("=" * 78)
    w("C. TOP-5 CORE CULT VOCABULARY (by core-ness score)")
    w("=" * 78)
    w()
    w("Rank by core_score = n_sites * total_depth * (1 + periods_survived).")
    w("Ties broken by periods_survived desc, then family name asc.")
    w()
    for i, r in enumerate(rows[:5], start=1):
        sites_str = ", ".join(
            f"{s}({c})" for s, c in sorted(r["sites_cretan"].items(),
                                            key=lambda kv: (-kv[1], kv[0]))
        )
        if r["sites_off"]:
            sites_str += "; " + ", ".join(
                f"{s}({c})" for s, c in sorted(r["sites_off"].items())
            )
        w(f"  #{i}  {r['family']}  [{r['lang']}, phon={r['phon']:.3f}]")
        w(f"      core_score={r['core_score']:.1f};  "
          f"n_sites={r['n_sites']} ({r['n_peak']} peak, "
          f"{r['n_admin']} admin, {r['n_misc']} misc, "
          f"{r['n_offisland']} off);  depth={r['total_depth']};  "
          f"periods_survived={r['periods_survived']:.1f}/4")
        w(f"      verdicts:  LB={r['v_lb']}, Et={r['v_et']}, "
          f"CM*={r['v_cm']}, CL*={r['v_cl']}")
        w(f"      sites:  {sites_str}")
        w()

    # --------- D. Breadth bins vs next-period (LB) survival ----------
    w("=" * 78)
    w("D. BREADTH BINS vs NEXT-PERIOD (LB) SURVIVAL")
    w("=" * 78)
    w()
    bins: dict[str, list[dict]] = {"1": [], "2": [], "3+": []}
    for r in rows:
        if r["n_sites"] <= 1:
            bins["1"].append(r)
        elif r["n_sites"] == 2:
            bins["2"].append(r)
        else:
            bins["3+"].append(r)

    w(f"  {'bin':>5s}  {'n_fam':>5s}  {'LB-MATCHED':>10s}  {'LB-PARTIAL':>10s}  "
      f"{'LB-NF':>5s}  {'rate':>6s}  {'95% Wilson CI':>20s}")
    w("  " + "-" * 70)
    bin_summary: dict[str, tuple[int, int, int, int]] = {}
    for k in ["1", "2", "3+"]:
        bs = bins[k]
        n = len(bs)
        m = sum(1 for r in bs if r["v_lb"] == "MATCHED")
        p = sum(1 for r in bs if r["v_lb"] == "PARTIAL")
        nf = sum(1 for r in bs if r["v_lb"] == "NOT-FOUND")
        # Effective survival = MATCHED + 0.5*PARTIAL
        eff = m + 0.5 * p
        rate = eff / n if n else 0.0
        # Wilson CI on count m+p (any LB reflex) for binary survival
        k_any = m + p
        lo, hi = wilson_ci(k_any, n)
        w(f"  {k:>5s}  {n:>5d}  {m:>10d}  {p:>10d}  {nf:>5d}  "
          f"{rate*100:>5.1f}%  [{lo*100:>5.1f}%, {hi*100:>5.1f}%]")
        bin_summary[k] = (n, m, p, nf)
    w()
    w("'LB-rate' is effective continuity (MATCHED=1, PARTIAL=0.5).  The")
    w("Wilson 95% CI is computed on the binary indicator 'any LB reflex'")
    w("(MATCHED OR PARTIAL).  N per bin is small; CIs are wide.")
    w()

    # --------- E. Same breakdown for 4-period survival ----------
    w("=" * 78)
    w("E. BREADTH BINS vs MEAN PERIODS-SURVIVED (LB+Et+CM*+CL*)")
    w("=" * 78)
    w()
    w(f"  {'bin':>5s}  {'n_fam':>5s}  {'mean periods':>12s}  {'min':>5s}  {'max':>5s}")
    w("  " + "-" * 45)
    bin_means: dict[str, float] = {}
    for k in ["1", "2", "3+"]:
        bs = bins[k]
        n = len(bs)
        vals = [r["periods_survived"] for r in bs]
        m = sum(vals) / n if n else 0.0
        bin_means[k] = m
        if vals:
            w(f"  {k:>5s}  {n:>5d}  {m:>12.2f}  {min(vals):>5.1f}  {max(vals):>5.1f}")
        else:
            w(f"  {k:>5s}  {n:>5d}  {'n/a':>12s}  {'n/a':>5s}  {'n/a':>5s}")
    w()

    # --------- F. Correlation: breadth vs survival ----------
    w("=" * 78)
    w("F. CORRELATION: BREADTH/DEPTH vs PERIODS-SURVIVED")
    w("=" * 78)
    w()
    xs_sites = [r["n_sites"] for r in rows]
    xs_peak = [r["n_peak"] for r in rows]
    xs_depth = [r["total_depth"] for r in rows]
    ys_per = [r["periods_survived"] for r in rows]
    ys_lb = [r["s_lb"] for r in rows]
    ys_core = [r["core_score"] for r in rows]

    pairs = [
        ("n_sites",         xs_sites, ys_per, "periods_survived"),
        ("n_peak_sites",    xs_peak,  ys_per, "periods_survived"),
        ("total_depth",     xs_depth, ys_per, "periods_survived"),
        ("n_sites",         xs_sites, ys_lb,  "LB survival score"),
        ("n_peak_sites",    xs_peak,  ys_lb,  "LB survival score"),
        ("total_depth",     xs_depth, ys_lb,  "LB survival score"),
        ("core_score",      ys_core,  ys_per, "periods_survived"),
    ]
    w(f"  {'predictor':15s}  {'response':18s}  {'Spearman rho':>12s}  {'Pearson r':>10s}")
    w("  " + "-" * 65)
    spearman_n_sites_lb = float("nan")
    spearman_n_sites_per = float("nan")
    for name_x, xs, ys, name_y in pairs:
        rho = spearman(xs, ys)
        rp = pearson(xs, ys)
        if name_x == "n_sites" and name_y == "LB survival score":
            spearman_n_sites_lb = rho
        if name_x == "n_sites" and name_y == "periods_survived":
            spearman_n_sites_per = rho
        w(f"  {name_x:15s}  {name_y:18s}  {rho:>12.3f}  {rp:>10.3f}")
    w()
    w("With N=13 families, |rho| ~ 0.55 is roughly the 95% threshold")
    w("for a 1-sided rank-correlation test (rough rule of thumb).")
    w()

    # --------- G. Predicted vs observed next-period survival ----------
    w("=" * 78)
    w("G. PREDICTED vs OBSERVED NEXT-PERIOD (LB) SURVIVAL BY BIN")
    w("=" * 78)
    w()
    # Train a simple linear predictor on n_sites -> s_lb.
    n = len(rows)
    mx = sum(xs_sites) / n
    my = sum(ys_lb) / n
    num = sum((xs_sites[i] - mx) * (ys_lb[i] - my) for i in range(n))
    den = sum((xs_sites[i] - mx) ** 2 for i in range(n))
    slope = num / den if den > 0 else 0.0
    intercept = my - slope * mx

    w(f"  Naive linear predictor:  s_LB_hat = {intercept:.3f} + {slope:.3f} * n_sites")
    w()
    w(f"  {'family':30s} {'n_sites':>7s} {'obs_LB':>7s} {'pred_LB':>8s} {'residual':>9s}")
    w("  " + "-" * 68)
    sse = 0.0
    sst = 0.0
    for r in rows:
        pred = intercept + slope * r["n_sites"]
        pred = max(0.0, min(1.0, pred))
        resid = r["s_lb"] - pred
        sse += (r["s_lb"] - pred) ** 2
        sst += (r["s_lb"] - my) ** 2
        w(f"  {r['family'][:30]:30s} {r['n_sites']:>7d} "
          f"{r['s_lb']:>7.2f} {pred:>8.2f} {resid:>+9.2f}")
    r_sq = 1.0 - sse / sst if sst > 0 else float("nan")
    w()
    w(f"  R^2 of naive n_sites -> LB-score linear predictor: {r_sq:.3f}")
    w()

    # --------- H. Cult-reseeding hypothesis test ----------
    w("=" * 78)
    w("H. CULT-RESEEDING HYPOTHESIS TEST")
    w("=" * 78)
    w()
    w("H_0  : breadth (n_sites) is INDEPENDENT of next-period survival.")
    w("H_1  : higher n_sites -> higher next-period survival (one-tailed).")
    w()
    w(f"Observed: Spearman rho(n_sites vs LB score)       = "
      f"{spearman_n_sites_lb:+.3f}")
    w(f"Observed: Spearman rho(n_sites vs periods)        = "
      f"{spearman_n_sites_per:+.3f}")
    w()
    # Compare bin rates with simple two-bin contrast
    bin1 = bins["1"]
    bin_multi = bins["2"] + bins["3+"]
    n1 = len(bin1)
    n_multi = len(bin_multi)
    k1 = sum(1 for r in bin1 if r["v_lb"] != "NOT-FOUND")
    k_multi = sum(1 for r in bin_multi if r["v_lb"] != "NOT-FOUND")
    rate1 = k1 / n1 if n1 else float("nan")
    rate_multi = k_multi / n_multi if n_multi else float("nan")
    lo1, hi1 = wilson_ci(k1, n1) if n1 else (0.0, 0.0)
    lo_m, hi_m = wilson_ci(k_multi, n_multi) if n_multi else (0.0, 0.0)
    w(f"Two-bin contrast (any LB reflex = MATCHED or PARTIAL):")
    w(f"  bin 1-site   : {k1}/{n1} = {rate1*100:5.1f}%  Wilson [{lo1*100:.1f}%, {hi1*100:.1f}%]")
    w(f"  bin 2+ sites : {k_multi}/{n_multi} = {rate_multi*100:5.1f}%  "
      f"Wilson [{lo_m*100:.1f}%, {hi_m*100:.1f}%]")
    w()

    # --------- I. Verdict ----------
    w("=" * 78)
    w("I. HONEST VERDICT")
    w("=" * 78)
    w()
    sup = (
        spearman_n_sites_lb is not None
        and not math.isnan(spearman_n_sites_lb)
        and spearman_n_sites_lb > 0.4
    )
    sup_per = (
        spearman_n_sites_per is not None
        and not math.isnan(spearman_n_sites_per)
        and spearman_n_sites_per > 0.4
    )

    if sup and sup_per and rate_multi > rate1:
        v = "SUPPORTED"
    elif rate_multi > rate1 and (sup or sup_per):
        v = "PARTIALLY SUPPORTED"
    elif rate_multi <= rate1 and not sup and not sup_per:
        v = "NOT SUPPORTED"
    else:
        v = "WEAK / MIXED"

    w(f"Cult-reseeding (R187) breadth-implies-survival hypothesis: {v}")
    w()
    w("Key findings:")
    w(f"  - n_sites x LB-score      Spearman rho = {spearman_n_sites_lb:+.3f}")
    w(f"  - n_sites x periods-sum   Spearman rho = {spearman_n_sites_per:+.3f}")
    w(f"  - bin 1-site any-LB rate  = {rate1*100:5.1f}%  (N={n1})")
    w(f"  - bin 2+sites any-LB rate = {rate_multi*100:5.1f}%  (N={n_multi})")
    w(f"  - delta                   = {(rate_multi-rate1)*100:+5.1f} pp")
    w()
    w("Top-5 core cult families (by core_score):")
    for i, r in enumerate(rows[:5], start=1):
        w(f"  #{i}  {r['family']}  [{r['lang']}]  "
          f"core={r['core_score']:.1f}  "
          f"sites={r['n_sites']} (peak={r['n_peak']})  "
          f"depth={r['total_depth']}  "
          f"per={r['periods_survived']:.1f}/4")
    w()
    w("Honest caveats:")
    w("  1. N=13 STRICT families -> Wilson 95% CIs are ~+-25 pp wide.")
    w("     The bin contrast and the rank-correlation are descriptive,")
    w("     NOT inferentially decisive.")
    w("  2. The find-site distribution from R161 was computed from the")
    w("     transliteratedWords field of inscriptions.json; a token")
    w("     with attestations=0 in R161 still belongs to the family.")
    w("     'Depth' aggregates attestation counts only.")
    w("  3. Site-type tags (PEAK / ADMIN / MISC) follow R161 annotations")
    w("     but Palaikastro is administratively complex (eastern coastal")
    w("     centre + Roussolakkos sanctuary); we tag it MISC.")
    w("  4. Period verdicts collapse three matching grades")
    w("     (MATCHED/PARTIAL/NOT-FOUND).  The 'periods_survived' score")
    w("     therefore ranges 0..4 in 0.5 steps; it is an ordinal index,")
    w("     not a hard count of periods.")
    w("  5. CM uses STRICT verdict (R172), not permissive -- under")
    w("     permissive CM-rate is 13/13, which is uninformative for")
    w("     a survival predictor.")
    w("  6. The cult-reseeding mechanism (R187, f_cult=29.9%) is a")
    w("     statistical fit on aggregate continuity; this round")
    w("     tests its per-family corollary, not the mechanism itself.")
    w()
    w("=" * 78)
    w("END R193")
    w("=" * 78)

    OUT.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
