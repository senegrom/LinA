"""
R228: Token x find-site spatial distribution clustering.

Hypothesis (fresh angle vs. R225/R226 within-tablet co-occurrence):
  If we ignore tablet-internal co-occurrence entirely and look only at how each
  token's occurrences distribute over find-sites, three structural classes should
  fall out:
    * Single-site / single-dominant -> place name or single-location entity
      (e.g. PA-I-TO concentrated at Phaistos, KU-DO-NI at Khania, KU-NI-SU at
      one regional centre).
    * Few-site (regional cluster)  -> regional commodity or specialised item
      shared by a small set of related find-spots.
    * Multi-site (widespread)      -> universal accounting term, function word,
      or pan-Cretan commodity (e.g. KU-RO 'total', GRA*, OLE*).

This is genuinely independent of the within-tablet PMI network used in R225/R226:
the only signal is per-site count.  We then ask whether spatial clusters re-
produce, refine or contradict the within-tablet clusters.

Stdlib only.  Reads inscriptions.json + R225 results (for comparison).
"""

from __future__ import annotations

import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
ROOT = Path("E:/OneDrive/Coding/LinA")
INSCRIPTIONS = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
R225_OUT = ROOT / "analysis" / "r225_admin_cooccurrence_network_results.txt"
OUT = ROOT / "analysis" / "r228_spatial_distribution_clustering_results.txt"

# ---------------------------------------------------------------------------
# 1. Load and tokenise tablets  (same normalisation as R225/R226)
# ---------------------------------------------------------------------------
with INSCRIPTIONS.open(encoding="utf-8") as fh:
    raw = json.load(fh)


def is_number(tok: str) -> bool:
    return bool(re.fullmatch(r"\d+", tok))


def is_separator(tok: str) -> bool:
    return tok in {"\n", "·"} or tok == ""


LOGOGRAM_PATTERN = re.compile(
    r"^(?:OLE|GRA|VIN|VIR|FIC|MUL|EQU|CYP|OLIV|TELA|VINUM|BOS|SUS|ZE|TI|AB)"
)


def normalise(tok: str) -> str | None:
    if not isinstance(tok, str):
        return None
    t = tok.strip()
    if not t or is_separator(t):
        return None
    if t in {"\U00010101", "[", "]", "(", ")"}:
        return None
    if is_number(t):
        return "NUM"
    t = (t.replace("₂", "2").replace("₃", "3")
           .replace("RA₂", "RA2").replace("RA₃", "RA3")
           .replace("PA₃", "PA3"))
    if LOGOGRAM_PATTERN.match(t):
        fam = re.match(r"^([A-Z]+)", t).group(1)
        return f"{fam}*"
    return t


# ---------------------------------------------------------------------------
# 2. Build per-tablet token sets, recording find-site
# ---------------------------------------------------------------------------
tablet_tokens: dict[str, set[str]] = {}
tablet_site: dict[str, str] = {}
all_sites: set[str] = set()

for tname, rec in raw.items():
    twords = rec.get("transliteratedWords") or []
    toks = [normalise(t) for t in twords]
    toks_set = {t for t in toks if t is not None}
    if not toks_set:
        continue
    site = (rec.get("site") or "").strip() or "UNKNOWN"
    tablet_tokens[tname] = toks_set
    tablet_site[tname] = site
    all_sites.add(site)

N_TABLETS = len(tablet_tokens)
SITES = sorted(all_sites)
SITE_TABLETS: dict[str, int] = Counter(tablet_site.values())

# ---------------------------------------------------------------------------
# 3. Frequency, top-100 LA admin token selection
# ---------------------------------------------------------------------------
df = Counter()  # document (tablet) frequency
for toks in tablet_tokens.values():
    df.update(toks)

# Anchors we always want present so the comparison-to-R225/R226 is meaningful.
SEED_ANCHORS = [
    "KU-RO", "KI-RO", "A-DU", "JE-DI", "SA-RA2",
    "KU-PA3-NU", "MA-DI", "DA-RE", "PA-JA-RE", "DA-RI-DA", "KI-DA-RO", "SA-RU",
    "PA-I-TO", "KU-DO-NI", "KU-NI-SU", "SU-KI-RI-TA", "SE-TO-I-JA",
    "OLE*", "GRA*", "VIN*", "VIR*", "FIC*",
    "DA-QE-RA", "MA-KA-RI-TE", "PI-TA-KA-SE", "KA-U-DE-TA", "*21F-TU-NE",
]

# Skip NUM (uninformative) and the punctuation/word-sep glyph that survives
# normalisation.  KU/KA/SI etc. are single-syllable tokens kept by R225 too.
EXCLUDE = {"NUM"}

selected: list[str] = []
seen: set[str] = set()
for t in SEED_ANCHORS:
    if t in df and t not in seen and t not in EXCLUDE:
        selected.append(t)
        seen.add(t)

# Top up by df until we have 100.
remaining = [t for t in df if t not in EXCLUDE and t not in seen]
remaining.sort(key=lambda t: (-df[t], t))
for t in remaining:
    if len(selected) >= 100:
        break
    selected.append(t)
    seen.add(t)

# ---------------------------------------------------------------------------
# 4. Token x find-site matrix.  Cell = # of tablets at SITE containing TOKEN.
# ---------------------------------------------------------------------------
matrix: dict[str, Counter] = {t: Counter() for t in selected}
for tname, toks in tablet_tokens.items():
    site = tablet_site[tname]
    for t in toks:
        if t in matrix:
            matrix[t][site] += 1


def total_count(t: str) -> int:
    return sum(matrix[t].values())


def num_distinct_sites(t: str) -> int:
    return sum(1 for v in matrix[t].values() if v > 0)


def herfindahl(t: str) -> float:
    """Sum of squared site-share.  1.0 = single site; ~1/k = uniform over k sites."""
    n = total_count(t)
    if n == 0:
        return 0.0
    return sum((v / n) ** 2 for v in matrix[t].values())


def top_site(t: str) -> tuple[str, int, float]:
    if not matrix[t]:
        return ("-", 0, 0.0)
    s, v = matrix[t].most_common(1)[0]
    return (s, v, v / total_count(t))


# ---------------------------------------------------------------------------
# 5. Per-tablet base-rate correction is dominated by Haghia Triada (1110/1721
#    tablets).  Naively, ANY common token will look "concentrated at HT" just
#    because HT dominates the corpus.  We compute a residual = observed - expected
#    where expected_t,s = total_count(t) * (SITE_TABLETS[s] / N_TABLETS).
#    Concentration ratio = obs / exp -- >>1 means "more at this site than HT-
#    base-rate predicts".
# ---------------------------------------------------------------------------
def expected_at(t: str, site: str) -> float:
    return total_count(t) * (SITE_TABLETS.get(site, 0) / N_TABLETS)


def top_site_corrected(t: str) -> tuple[str, int, float, float]:
    """Return (site, observed_count, obs/exp_ratio, expected)."""
    best = ("-", 0, 0.0, 0.0)
    for s, v in matrix[t].items():
        e = expected_at(t, s)
        ratio = (v / e) if e > 0 else float("inf") if v > 0 else 0.0
        if ratio > best[2]:
            best = (s, v, ratio, e)
    return best


# ---------------------------------------------------------------------------
# 6. Cosine similarity of site-distribution vectors, then average-linkage
#    agglomerative clustering (same primitive as R225 to make comparison fair).
# ---------------------------------------------------------------------------
def vec(t: str) -> list[float]:
    return [matrix[t].get(s, 0) for s in SITES]


def cosine(a: list[float], b: list[float]) -> float:
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    if na == 0 or nb == 0:
        return 0.0
    return sum(x * y for x, y in zip(a, b)) / (na * nb)


VECS: dict[str, list[float]] = {t: vec(t) for t in selected}


def dist_cos(a: str, b: str) -> float:
    return 1.0 - cosine(VECS[a], VECS[b])


def cluster_avg_linkage(tokens: list[str], threshold: float) -> list[list[str]]:
    """Agglomerative average-linkage clustering with stop-distance threshold."""
    clusters: list[list[str]] = [[t] for t in tokens]
    while len(clusters) > 1:
        best = (float("inf"), -1, -1)
        for i in range(len(clusters)):
            for j in range(i + 1, len(clusters)):
                d = sum(dist_cos(a, b) for a in clusters[i] for b in clusters[j]) / (
                    len(clusters[i]) * len(clusters[j])
                )
                if d < best[0]:
                    best = (d, i, j)
        if best[0] > threshold:
            break
        _, i, j = best
        clusters[i] = clusters[i] + clusters[j]
        del clusters[j]
    return clusters


# ---------------------------------------------------------------------------
# 7. R225 cluster lookup for comparison.
# ---------------------------------------------------------------------------
def load_r225_assignments() -> dict[str, tuple[int, str]]:
    """Parse R225 results to get token -> (cluster_id, inferred_label).

    The block layout in r225 is:
        FUNCTIONAL INFERENCE PER TOKEN
        ===... (closing rule of the section title)
        token       cluster inferred  ...   (column header line)
        KU-RO         0 header        Confirmed
        ...
        (blank line)
        ===... (next section title rule)
        VERDICT
    """
    assign: dict[str, tuple[int, str]] = {}
    if not R225_OUT.exists():
        return assign
    txt = R225_OUT.read_text(encoding="utf-8", errors="ignore")
    state = "before"  # before -> saw_title -> in_block
    for line in txt.splitlines():
        if state == "before":
            if "FUNCTIONAL INFERENCE PER TOKEN" in line:
                state = "saw_title"
            continue
        if state == "saw_title":
            # Skip the closing === rule under the title line.
            if line.startswith("==="):
                continue
            state = "in_block"
            # fall through to parse this line if it isn't the column header
        if state == "in_block":
            if line.startswith("==="):
                break
            parts = line.split()
            if len(parts) < 3:
                continue
            if parts[0] == "token":
                continue
            tok = parts[0]
            try:
                cid = int(parts[1])
            except ValueError:
                continue
            label = parts[2]
            assign[tok] = (cid, label)
    return assign


R225_ASSIGN = load_r225_assignments()


# ---------------------------------------------------------------------------
# 8. Run analysis
# ---------------------------------------------------------------------------
# Classify tokens by spatial concentration tier.
def spatial_tier(t: str) -> str:
    n_sites = num_distinct_sites(t)
    h = herfindahl(t)
    ts, _, top_share = top_site(t)
    if n_sites == 1:
        return "SINGLE-SITE"
    if h >= 0.85:
        return "SINGLE-DOMINANT"     # n>=2 sites but >=85% concentration on one
    if n_sites <= 3 and h >= 0.5:
        return "REGIONAL"            # 2-3 sites, moderate concentration
    if n_sites <= 6:
        return "FEW-SITES"
    return "WIDESPREAD"


# Cluster tokens by cosine similarity of site-distribution vector.
# Use 0.6 distance threshold (cosine sim >= 0.4) as a moderately permissive cut.
CLUSTERS = cluster_avg_linkage(selected, threshold=0.6)

token_to_cluster: dict[str, int] = {}
for ci, c in enumerate(CLUSTERS):
    for t in c:
        token_to_cluster[t] = ci


# Label each cluster by the dominant site of its members.
def cluster_top_site(members: list[str]) -> tuple[str, float]:
    site_pool: Counter = Counter()
    for m in members:
        site_pool.update(matrix[m])
    if not site_pool:
        return ("-", 0.0)
    total = sum(site_pool.values())
    s, v = site_pool.most_common(1)[0]
    return (s, v / total)


# ---------------------------------------------------------------------------
# 9. Output
# ---------------------------------------------------------------------------
lines: list[str] = []
W = "=" * 78

lines.append(W)
lines.append("R228  TOKEN x FIND-SITE SPATIAL DISTRIBUTION CLUSTERING")
lines.append(W)
lines.append("")
lines.append(f"Tablets considered:              {N_TABLETS}")
lines.append(f"Distinct find-sites:             {len(SITES)}")
lines.append(f"Top-N tokens:                    {len(selected)}")
lines.append(f"Clustering:                      average-linkage, cosine distance")
lines.append(f"Stop threshold:                  d <= 0.60  (cosine sim >= 0.40)")
lines.append("")

lines.append("Site counts (tablets per find-site, top 20):")
for site, n in SITE_TABLETS.most_common(20):
    safe = site or "(blank)"
    lines.append(f"   {safe:<25}  {n:>5d}")
lines.append("")

# --- Site-distribution metrics, per token ---
lines.append(W)
lines.append("PER-TOKEN SPATIAL METRICS  (sorted by Herfindahl desc)")
lines.append(W)
lines.append(f"{'token':<14} {'df':>4} {'sites':>5} {'H':>5} "
             f"{'top_site':<22} {'top_n':>5} {'top%':>5} "
             f"{'obs/exp':>7} {'tier':<16}")

rows = []
for t in selected:
    h = herfindahl(t)
    n_sites = num_distinct_sites(t)
    ts, tn, tshare = top_site(t)
    bs, bn, bratio, _ = top_site_corrected(t)
    tier = spatial_tier(t)
    rows.append((t, df[t], n_sites, h, ts, tn, tshare, bs, bratio, tier))

# Sort by H descending then tier so place-name-like tokens float to top.
rows.sort(key=lambda r: (-r[3], -r[1]))
for (t, dft, ns, h, ts, tn, tshare, bs, bratio, tier) in rows:
    site_disp = (ts[:21]) if ts else "-"
    ratio_disp = f"{bratio:>7.1f}" if bratio != float("inf") else "    inf"
    lines.append(f"{t:<14} {dft:>4} {ns:>5} {h:>5.2f} "
                 f"{site_disp:<22} {tn:>5} {tshare:>5.0%} "
                 f"{ratio_disp} {tier:<16}")
lines.append("")

# --- Sanity check on known examples ---
lines.append(W)
lines.append("KNOWN-EXAMPLE SANITY CHECK")
lines.append(W)
KNOWN = [
    ("PA-I-TO",   "place",     "Phaistos-only or dominant"),
    ("KU-RO",     "quantity",  "widespread"),
    ("KU-DO-NI",  "place",     "Khania-area"),
    ("KI-RO",     "quantity",  "widespread"),
    ("KU-NI-SU",  "place?",    "regional/single-dominant"),
    ("SU-KI-RI-TA", "place",   "single-dominant"),
    ("SE-TO-I-JA", "place",    "single-dominant"),
    ("GRA*",      "commodity", "widespread"),
    ("OLE*",      "commodity", "widespread"),
    ("VIN*",      "commodity", "widespread"),
]
for tok, role, expectation in KNOWN:
    if tok not in matrix:
        lines.append(f"   {tok:<12}  NOT IN TOP-100 SELECTION")
        continue
    n_sites = num_distinct_sites(tok)
    h = herfindahl(tok)
    ts, tn, tshare = top_site(tok)
    bs, bn, bratio, _ = top_site_corrected(tok)
    tier = spatial_tier(tok)
    flag = "OK"
    if role == "place" and tier not in {"SINGLE-SITE", "SINGLE-DOMINANT", "REGIONAL"}:
        flag = "MISMATCH"
    if role == "quantity" and tier not in {"FEW-SITES", "WIDESPREAD"}:
        flag = "MISMATCH"
    if role == "commodity" and tier not in {"FEW-SITES", "WIDESPREAD"}:
        flag = "MISMATCH"
    lines.append(f"   {tok:<12} expect={role:<10} ({expectation})")
    lines.append(f"      sites={n_sites:<3} H={h:.2f}  top={ts} ({tn},{tshare:.0%}) "
                 f"obs/exp@top={bratio:.1f}x  tier={tier}  --> {flag}")
lines.append("")

# --- Site-vector cosine clusters ---
lines.append(W)
lines.append("SPATIAL CLUSTERS  (cosine distance <= 0.60)")
lines.append(W)
# Sort clusters by size descending so the headline clusters lead.
cluster_idxs = sorted(range(len(CLUSTERS)), key=lambda i: -len(CLUSTERS[i]))
for rank, ci in enumerate(cluster_idxs):
    c = CLUSTERS[ci]
    top_site_lbl, top_site_share = cluster_top_site(c)
    safe_site = top_site_lbl or "-"
    lines.append(f"\nCluster {ci}  (n={len(c)})  dominant_site={safe_site} "
                 f"share={top_site_share:.0%}")
    # Tier mix in the cluster.
    tier_ctr: Counter = Counter(spatial_tier(t) for t in c)
    lines.append("   tier mix: " + ", ".join(f"{k}={v}" for k, v in tier_ctr.most_common()))
    for m in sorted(c, key=lambda x: -df[x]):
        r225 = R225_ASSIGN.get(m)
        r225_disp = f"R225_cl={r225[0]}/{r225[1]}" if r225 else "R225_cl=-"
        ts, tn, tshare = top_site(m)
        tier = spatial_tier(m)
        lines.append(f"      {m:<14} df={df[m]:>4} top={ts[:18]:<18} "
                     f"{tshare:>4.0%} tier={tier:<15} {r225_disp}")
lines.append("")

# --- Cross-tabulate R225 cluster vs R228 spatial cluster ---
lines.append(W)
lines.append("CROSS-TAB:  R225 cluster x R228 spatial cluster  (tokens common to both)")
lines.append(W)
common_tokens = [t for t in selected if t in R225_ASSIGN]
if not common_tokens:
    lines.append("   (no overlap with R225 selection)")
else:
    r225_cluster_ids = sorted({R225_ASSIGN[t][0] for t in common_tokens})
    r228_cluster_ids = sorted({token_to_cluster[t] for t in common_tokens})
    # Header
    header = " " * 18 + "  ".join(f"S{cid:>2}" for cid in r228_cluster_ids) + "  | total"
    lines.append(header)
    for r225_id in r225_cluster_ids:
        row_cells = []
        row_total = 0
        for r228_id in r228_cluster_ids:
            cnt = sum(1 for t in common_tokens
                      if R225_ASSIGN[t][0] == r225_id
                      and token_to_cluster[t] == r228_id)
            row_cells.append(f"{cnt:>3d}")
            row_total += cnt
        # Find a label for the R225 cluster.
        labels = [R225_ASSIGN[t][1] for t in common_tokens
                  if R225_ASSIGN[t][0] == r225_id]
        label_ctr = Counter(labels)
        label_disp = label_ctr.most_common(1)[0][0] if label_ctr else "-"
        lines.append(f"R225 c{r225_id:>2} {label_disp:<10}  " + "  ".join(row_cells) + f"  | {row_total}")
    # totals row
    totals = []
    for r228_id in r228_cluster_ids:
        cnt = sum(1 for t in common_tokens
                  if token_to_cluster[t] == r228_id)
        totals.append(f"{cnt:>3d}")
    lines.append("                  " + "  ".join(totals))
lines.append("")

# --- Spatial-only outliers vs R225 categorisation ---
lines.append(W)
lines.append("SPATIAL FINDINGS NOT VISIBLE IN R225/R226")
lines.append(W)

# (a) Tokens R225 inferred as 'header' (general accounting) yet spatial says
#     SINGLE-SITE -> candidate local-administrative term or place name R225 missed.
# (b) Tokens R225 inferred as 'place' yet spatial says WIDESPREAD -> functional
#     misclassification by R225 (place name should not be widespread).
# (c) Tokens not seeded as place anchors but spatial-tier = SINGLE-DOMINANT and
#     obs/exp@top_site >= 3 -> place-name candidates by spatial signal alone.
SEED_PLACES = {"PA-I-TO", "KU-DO-NI", "KU-NI-SU", "SU-KI-RI-TA", "SE-TO-I-JA",
               "DA-QE-RA"}

new_place_candidates = []
header_but_local = []
place_but_widespread = []

for t in selected:
    tier = spatial_tier(t)
    _, _, bratio, _ = top_site_corrected(t)
    r225 = R225_ASSIGN.get(t)
    if t not in SEED_PLACES and tier in {"SINGLE-SITE", "SINGLE-DOMINANT"}\
            and bratio >= 3.0 and df[t] >= 3:
        new_place_candidates.append((t, df[t], tier, bratio,
                                     top_site(t), r225))
    if r225 and r225[1] == "header" and tier in {"SINGLE-SITE", "SINGLE-DOMINANT"}\
            and df[t] >= 3:
        header_but_local.append((t, df[t], tier, top_site(t)))
    if r225 and r225[1] == "place" and tier == "WIDESPREAD":
        place_but_widespread.append((t, df[t], tier, top_site(t)))

lines.append("")
lines.append("(a) New place-name candidates  (not seeded; df>=3; SINGLE-*; obs/exp>=3)")
if not new_place_candidates:
    lines.append("       (none)")
for t, dft, tier, ratio, (ts, tn, tshare), r225 in new_place_candidates:
    r225_disp = f"R225={r225[1]}" if r225 else "R225=n/a"
    lines.append(f"   {t:<14} df={dft:<3} {tier:<16} obs/exp={ratio:>5.1f}x  "
                 f"top={ts} ({tn},{tshare:.0%})  {r225_disp}")
lines.append("")
lines.append("(b) R225 'header' tokens that are SINGLE-SITE/DOMINANT  (header surprise)")
if not header_but_local:
    lines.append("       (none)")
for t, dft, tier, (ts, tn, tshare) in header_but_local:
    lines.append(f"   {t:<14} df={dft:<3} {tier:<16} top={ts} ({tn},{tshare:.0%})")
lines.append("")
lines.append("(c) R225 'place' tokens that are WIDESPREAD  (place misclassified by R225?)")
if not place_but_widespread:
    lines.append("       (none)")
for t, dft, tier, (ts, tn, tshare) in place_but_widespread:
    lines.append(f"   {t:<14} df={dft:<3} {tier:<16} top={ts} ({tn},{tshare:.0%})")
lines.append("")

# --- Verdict ---
lines.append(W)
lines.append("VERDICT")
lines.append(W)
n_clusters = len(CLUSTERS)
ht_dominated = 0
non_ht_dominated = 0
for c in CLUSTERS:
    s, share = cluster_top_site(c)
    if s == "Haghia Triada" and share >= 0.6:
        ht_dominated += 1
    else:
        non_ht_dominated += 1

place_sane = []
for tok, role, _expect in KNOWN:
    if role == "place" and tok in matrix:
        tier = spatial_tier(tok)
        if tier in {"SINGLE-SITE", "SINGLE-DOMINANT", "REGIONAL"}:
            place_sane.append(tok)
widespread_sane = []
for tok, role, _expect in KNOWN:
    if role in {"quantity", "commodity"} and tok in matrix:
        tier = spatial_tier(tok)
        if tier in {"FEW-SITES", "WIDESPREAD"}:
            widespread_sane.append(tok)

lines.append(f"  Spatial clusters formed:           {n_clusters}")
lines.append(f"  HT-dominated clusters (>=60% HT):  {ht_dominated}")
lines.append(f"  Non-HT-dominated clusters:         {non_ht_dominated}")
lines.append(f"  Place anchors with sane tier:      {len(place_sane)}/"
             f"{sum(1 for k,r,_ in KNOWN if r=='place' and k in matrix)} "
             f"({', '.join(place_sane)})")
lines.append(f"  Quantity/commodity sane tier:      {len(widespread_sane)}/"
             f"{sum(1 for k,r,_ in KNOWN if r in {'quantity','commodity'} and k in matrix)} "
             f"({', '.join(widespread_sane)})")
lines.append(f"  Common tokens with R225 mapping:   {len(common_tokens)}")
lines.append("")

agree = 0
disagree = 0
# Loosely: a token is "in agreement" if its spatial tier is consistent with its
# R225 label.  place -> SINGLE-*/REGIONAL ; quantity/commodity -> FEW-/WIDESPREAD ;
# personnel/header -> any (no strong prior, since personnel can be local).
for t in common_tokens:
    tier = spatial_tier(t)
    label = R225_ASSIGN[t][1]
    if label == "place":
        if tier in {"SINGLE-SITE", "SINGLE-DOMINANT", "REGIONAL"}:
            agree += 1
        else:
            disagree += 1
    elif label in {"quantity", "commodity"}:
        if tier in {"FEW-SITES", "WIDESPREAD"}:
            agree += 1
        else:
            disagree += 1
    else:
        # personnel / header / unanchored: not directly testable by spatial tier.
        pass
lines.append(f"  R225-label vs spatial-tier (place/qty/comm only):")
lines.append(f"     agreements:    {agree}")
lines.append(f"     disagreements: {disagree}")
lines.append("")

if len(place_sane) >= 2 and len(widespread_sane) >= 2 and disagree <= agree:
    verdict = "PARTIAL SUPPORT"
    note = ("Spatial signal independently reproduces the place vs. widespread\n"
            "    distinction for the anchor tokens, and is broadly consistent with\n"
            "    the R225/R226 within-tablet labels for place / quantity / commodity\n"
            "    classes.  New place-name candidates surfaced by spatial-only signal\n"
            "    are listed above.")
elif len(place_sane) >= 2:
    verdict = "WEAK SUPPORT"
    note = ("Place anchors are spatially clean but cluster structure beyond that\n"
            "    is dominated by the HT base-rate effect.")
else:
    verdict = "NEGATIVE"
    note = ("Spatial signal is swamped by HT-base-rate; cluster structure does\n"
            "    not reproduce known place/commodity distinctions.")

lines.append(f"  Conclusion: {verdict}")
lines.append("    " + note)
lines.append("")

lines.append("Caveats (be honest about small-N stability):")
lines.append(f"  * Corpus is HT-dominated: {SITE_TABLETS.get('Haghia Triada', 0)}/{N_TABLETS} tablets "
             f"({SITE_TABLETS.get('Haghia Triada', 0)/N_TABLETS:.0%}).  Any token")
lines.append("    seen mostly at HT looks 'concentrated' regardless of semantic role.")
lines.append("    The obs/exp ratio mitigates but does not eliminate this bias.")
lines.append(f"  * Many tokens have df < 5; H is a noisy estimator at low df.")
lines.append("  * Place names that only ever occur at one tablet (df=1) are tautologically")
lines.append("    'single-site' and tell us little new.")
lines.append("  * Cosine cluster threshold (0.6) is a heuristic; tighter thresholds would")
lines.append("    fragment into singleton place clusters; looser collapses everything into")
lines.append("    one HT-dominated mega-cluster.")
lines.append("  * Stone-vessel libation set tokens are at non-HT sites (PK, IO, KO, SY etc.),")
lines.append("    which biases their distribution away from HT independently of meaning.")
lines.append("")
lines.append("Inputs:  data/lineara.xyz/inscriptions.json")
lines.append("         analysis/r225_admin_cooccurrence_network_results.txt (for cross-tab)")
lines.append("Method:  token x find-site matrix -> Herfindahl + obs/exp + cosine clustering.")
lines.append(W)

OUT.write_text("\n".join(lines), encoding="utf-8")
print(f"Wrote {OUT}")
print(f"N tablets={N_TABLETS} sites={len(SITES)} selected={len(selected)} clusters={len(CLUSTERS)}")
