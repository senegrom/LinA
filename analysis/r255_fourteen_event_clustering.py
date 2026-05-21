"""
R255 -- STATISTICAL CONVERGENCE/CLUSTERING OF 14 SUBSTRATUM-LOSS EVENTS

Question (per agent prompt):
  Q1: Do these 14 events form a SINGLE convergent profile, OR do they
      cluster into 2+ subtypes?
  Q2: If there ARE subtypes, what are they?
  Q3: Where does the LinA -> LB event sit?  Among "demic-replacement"
      cluster, "elite-shift", or alone?

Method:
  - Build 14 x 6 event-domain matrix from existing per-domain
    continuity rates (lenient/any-match; sem-fair where reported).
  - Compute pairwise Manhattan distance (raw values are pp on
    a common scale, so we use both raw-Manhattan AND z-scored
    Manhattan for robustness).
  - Hierarchical agglomerative clustering, average-linkage,
    text dendrogram.
  - PCA-lite via Jacobi eigendecomposition of 6x6 covariance.
  - Report 2-cluster and 3-cluster cuts.

Caveats (acknowledged in output):
  - 14 events x 6 features is small; clusters will be fuzzy.
  - R211/R212/R213 are intra-family Semitic/Indo-Aryan;
    ADJUSTED rates used (loanword-only) for parity with the
    contact-based substratum-loss profile.
  - R200 (Hattic -> Hittite) uses a Type-D methodology counting
    substrate-loanword survival in the superstrate; this is on
    a slightly different scale than R178/R180/.../R250 which
    use consonant-skeleton matches.  We flag this in the report
    and ALSO run the clustering with R200 excluded as sensitivity.
  - R215 (Old Norse -> Modern Icelandic) is the canonical
    NEGATIVE control: native continuity, no replacement event,
    100% retention across all domains.  Included as an anchor.

Stdlib-only Python 3.12+.  No numpy/scipy/sklearn.

Output: r255_fourteen_event_clustering_results.txt
"""

import math
import os
import sys
from typing import List, Tuple

# ------------------------------------------------------------------
# 1. EVENT DATA (from analysis/*_results.txt)
# ------------------------------------------------------------------
# Columns: TOPONYM, CULT, THEONYM, COMMODITY, APPELLATIVE, ADMIN
# (Same order as R178/R180/R181/R182 conventional ordering.)
# Rates are LENIENT (any-match: DIRECT+INFIX+PARTIAL).
# All values are percentages (0-100), to keep raw-Manhattan in pp.
#
# Sources (cross-checked against each results.txt):
#   R178 r178_substratum_loss_profile_results.txt section C, sem-fair lenient
#   R180 r180_etruscan_latin_cross_validation_results.txt section C
#   R181 r181_brittonic_english_cross_validation_results.txt section C
#   R182 r182_iberian_latin_cross_validation_results.txt section C
#   R192 r192_nahuatl_spanish_cross_validation_results.txt section C
#   R198 r198_egyptian_arabic_cross_validation_results.txt section C
#   R211 r211_akkadian_aramaic ... ADJUSTED rates (only documented loans count)
#   R212 r212_aramaic_arabic   ... ADJUSTED rates
#   R213 r213_sanskrit_prakrit ... ADJUSTED rates (tadbhava only; tatsama excluded)
#   R250 r250_phrygian_lydian_carian (3 sub-events)
#   R200 r200_hattic_hittite  (Type-D substrate-survival-in-superstrate)
#   R215 r215_old_norse_icelandic  NEGATIVE control (native continuity)

# Each tuple: (event_id, short_label, TOP, CULT, THEO, COMM, APP, ADM, note)
EVENTS = [
    # name              label                    TOP   CULT  THEO  COMM   APP   ADM    methodology_note
    ("R178 LA->LB",       "LA->LB",                80.0, 40.0, 42.9, 33.3,  6.7,  0.0, "substratum-loss profile, sem-fair lenient"),
    ("R180 Etr->Lat",     "Etr->Lat",              93.3, 40.0, 60.0, 26.7, 40.0,  0.0, "substratum-loss profile, lenient"),
    ("R181 Brit->Eng",    "Brit->Eng",             80.0,  0.0,  0.0, 33.3, 13.3,  0.0, "substratum-loss profile, lenient"),
    ("R182 Ibe->Lat",     "Ibe->Lat",              80.0,  0.0, 86.7,  0.0, 20.0,  0.0, "substratum-loss profile, lenient (Iberian undeciphered)"),
    ("R192 Nah->Spa",     "Nah->Spa",              93.3,  6.7, 93.3, 66.7, 93.3,  0.0, "substratum-loss profile, lenient"),
    ("R198 Cop->Ara",     "Cop->Ara",              60.0,  0.0,  0.0, 33.3, 20.0,  0.0, "substratum-loss profile, lenient"),
    ("R211 Akk->Aram*",   "Akk->Aram",             93.3, 13.3, 33.3, 20.0,  0.0, 46.7, "intra-family Semitic; ADJUSTED (Kaufman loans only); admin-channel preserved"),
    ("R212 Aram->Ar*",    "Aram->Ar",              86.7, 80.0, 20.0, 33.3,  0.0, 26.7, "intra-family Semitic; ADJUSTED (loans only)"),
    ("R213 Skt->Pkt*",    "Skt->Pkt",              60.0, 53.3, 53.3, 20.0, 26.7, 60.0, "intra-family Indo-Aryan; ADJUSTED (tadbhava only)"),
    ("R250 Phr->Gk",      "Phr->Gk",              100.0, 33.3, 73.3, 46.7,  0.0,  0.0, "substratum-loss profile, sem-fair lenient"),
    ("R250 Lyd->Gk",      "Lyd->Gk",               90.0, 20.0, 60.0, 40.0,  0.0,  0.0, "substratum-loss profile, sem-fair lenient"),
    ("R250 Car->Gk",      "Car->Gk",              100.0, 12.5, 62.5,  0.0,  0.0, 12.5, "substratum-loss profile, sem-fair lenient"),
    ("R200 Hat->Hit#",    "Hat->Hit",              93.3, 86.7,100.0, 60.0, 13.3, 60.0, "Type-D methodology; substrate-survival-in-superstrate (NOT same scale as others)"),
    ("R215 ON->Ice^",     "ON->Ice",              100.0,100.0,100.0, 93.3,100.0,100.0, "NEGATIVE control; native continuity (no replacement event)"),
]

DOMAINS = ["TOP", "CULT", "THEO", "COMM", "APP", "ADM"]


def event_vector(ev):
    return [ev[i] for i in range(2, 8)]


def event_label(ev):
    return ev[0]


def event_short(ev):
    return ev[1]


# ------------------------------------------------------------------
# 2. Manhattan distance & z-score utilities
# ------------------------------------------------------------------
def manhattan(a, b):
    return sum(abs(a[i] - b[i]) for i in range(len(a)))


def z_score_matrix(rows):
    """Column-wise z-score normalisation.  rows: list of equal-length vectors."""
    n = len(rows)
    k = len(rows[0])
    means = [sum(r[j] for r in rows) / n for j in range(k)]
    sds = []
    for j in range(k):
        v = sum((r[j] - means[j]) ** 2 for r in rows) / max(1, n - 1)
        sds.append(math.sqrt(v))
    out = []
    for r in rows:
        zr = []
        for j in range(k):
            sd = sds[j]
            zr.append(0.0 if sd == 0 else (r[j] - means[j]) / sd)
        out.append(zr)
    return out, means, sds


def pairwise_manhattan(rows):
    n = len(rows)
    D = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            d = manhattan(rows[i], rows[j])
            D[i][j] = d
            D[j][i] = d
    return D


# ------------------------------------------------------------------
# 3. Hierarchical agglomerative clustering (average-linkage)
# ------------------------------------------------------------------
def hac_average_linkage(D, labels):
    """
    Returns merge history as list of tuples:
      (left_cluster_idx, right_cluster_idx, dist, new_label, size)
    and a label-to-cluster dict trace.
    """
    n = len(D)
    # Each cluster starts as singleton.
    # clusters[i] = list of original indices belonging to cluster i
    clusters = {i: [i] for i in range(n)}
    cluster_labels = {i: labels[i] for i in range(n)}

    # Distance dictionary keyed by frozenset({a, b}) -> dist
    dist = {}
    for i in range(n):
        for j in range(i + 1, n):
            dist[frozenset({i, j})] = D[i][j]

    history = []
    next_id = n

    while len(clusters) > 1:
        # Find minimum distance pair
        best = None
        best_d = float("inf")
        cids = list(clusters.keys())
        for ii in range(len(cids)):
            for jj in range(ii + 1, len(cids)):
                a, b = cids[ii], cids[jj]
                d = dist[frozenset({a, b})]
                if d < best_d:
                    best_d = d
                    best = (a, b)
        a, b = best
        new_label = f"({cluster_labels[a]}+{cluster_labels[b]})"
        new_members = clusters[a] + clusters[b]
        history.append((cluster_labels[a], cluster_labels[b], best_d, new_label, len(new_members)))

        # Compute average-linkage distance from new cluster to each remaining
        for c in cids:
            if c == a or c == b:
                continue
            # average-linkage: |A|*d(A,C) + |B|*d(B,C) over |A|+|B|
            da = dist[frozenset({a, c})]
            db = dist[frozenset({b, c})]
            sa = len(clusters[a])
            sb = len(clusters[b])
            new_d = (sa * da + sb * db) / (sa + sb)
            dist[frozenset({next_id, c})] = new_d

        # Remove old entries involving a or b
        keys_to_drop = [k for k in dist.keys() if a in k or b in k]
        for k in keys_to_drop:
            del dist[k]

        # Add merged cluster
        clusters[next_id] = new_members
        cluster_labels[next_id] = new_label
        del clusters[a]
        del clusters[b]
        del cluster_labels[a]
        del cluster_labels[b]
        next_id += 1

    return history


def cluster_assignment_at_cut(history, n_leaves, target_k, labels):
    """
    Walk the history and stop merging when number of clusters == target_k.
    Returns dict: original_index -> cluster_id (0..target_k-1)
    """
    # Start with each leaf as its own cluster
    clusters = {labels[i]: [i] for i in range(n_leaves)}
    label_lookup = {labels[i]: labels[i] for i in range(n_leaves)}

    for (a, b, d, new_label, sz) in history:
        if len(clusters) <= target_k:
            break
        members = clusters[a] + clusters[b]
        clusters[new_label] = members
        del clusters[a]
        del clusters[b]

    # Assign cluster ids
    assignment = {}
    for cid, (cl_label, members) in enumerate(clusters.items()):
        for m in members:
            assignment[m] = (cid, cl_label)
    return assignment


# ------------------------------------------------------------------
# 4. ASCII dendrogram (simple text representation)
# ------------------------------------------------------------------
def render_dendrogram_lines(history, labels, scale_width=60):
    """
    Render a simple text dendrogram.  Not a true tree drawing,
    but a sequence of merges with distance bars.
    """
    if not history:
        return [""]
    max_d = max(h[2] for h in history)
    lines = []
    lines.append(f"MERGE TRACE (average-linkage; distance shown as bar)")
    lines.append(f"  scale: {scale_width} chars = distance {max_d:.2f}")
    lines.append("-" * 72)
    for i, (a, b, d, new_label, sz) in enumerate(history):
        bar_len = int(round((d / max_d) * scale_width)) if max_d > 0 else 0
        bar = "#" * bar_len
        lines.append(f"  step {i+1:2d}: d={d:7.2f}  size={sz:2d}  {bar}")
        # Indented label
        nl = new_label
        if len(nl) > 90:
            nl = nl[:87] + "..."
        lines.append(f"            -> {nl}")
    return lines


# ------------------------------------------------------------------
# 5. PCA-lite via Jacobi rotation on the (small, symmetric) covariance
# ------------------------------------------------------------------
def covariance_matrix(rows):
    """rows: n x k, returns k x k covariance (sample, ddof=1)."""
    n = len(rows)
    k = len(rows[0])
    means = [sum(r[j] for r in rows) / n for j in range(k)]
    C = [[0.0] * k for _ in range(k)]
    for r in rows:
        for i in range(k):
            for j in range(k):
                C[i][j] += (r[i] - means[i]) * (r[j] - means[j])
    denom = max(1, n - 1)
    for i in range(k):
        for j in range(k):
            C[i][j] /= denom
    return C, means


def jacobi_eigendecomp(A, max_iter=200, tol=1e-12):
    """
    Jacobi rotation eigendecomposition of a symmetric matrix.
    Returns (eigenvalues_sorted_desc, eigenvectors_columns).
    """
    n = len(A)
    # Deep copy
    M = [row[:] for row in A]
    V = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]

    for _ in range(max_iter):
        # Find largest off-diagonal absolute value
        p, q = 0, 1
        best = abs(M[0][1])
        for i in range(n):
            for j in range(i + 1, n):
                if abs(M[i][j]) > best:
                    best = abs(M[i][j])
                    p, q = i, j
        if best < tol:
            break

        # Compute rotation angle
        if M[p][p] == M[q][q]:
            theta = math.pi / 4 if M[p][q] > 0 else -math.pi / 4
        else:
            theta = 0.5 * math.atan2(2 * M[p][q], M[p][p] - M[q][q])

        c = math.cos(theta)
        s = math.sin(theta)

        # Apply rotation to M (M = R^T M R)
        Mpp = c * c * M[p][p] + 2 * c * s * M[p][q] + s * s * M[q][q]
        Mqq = s * s * M[p][p] - 2 * c * s * M[p][q] + c * c * M[q][q]
        Mpq = (c * c - s * s) * M[p][q] + c * s * (M[q][q] - M[p][p])
        M[p][p] = Mpp
        M[q][q] = Mqq
        M[p][q] = Mpq
        M[q][p] = Mpq
        for i in range(n):
            if i != p and i != q:
                Mip = c * M[i][p] + s * M[i][q]
                Miq = -s * M[i][p] + c * M[i][q]
                M[i][p] = Mip
                M[p][i] = Mip
                M[i][q] = Miq
                M[q][i] = Miq
        # Annihilate
        M[p][q] = 0.0
        M[q][p] = 0.0

        # Update eigenvector matrix
        for i in range(n):
            vp = c * V[i][p] + s * V[i][q]
            vq = -s * V[i][p] + c * V[i][q]
            V[i][p] = vp
            V[i][q] = vq

    eigvals = [M[i][i] for i in range(n)]
    # Sort eigvals descending; reorder V columns
    order = sorted(range(n), key=lambda i: -eigvals[i])
    eigvals_sorted = [eigvals[i] for i in order]
    eigvecs_sorted = [[V[r][c] for c in order] for r in range(n)]
    return eigvals_sorted, eigvecs_sorted


def project_to_pca(rows, n_components=2):
    """Returns (projections, eigvals, var_explained_per_pc, var_total)."""
    C, means = covariance_matrix(rows)
    eigvals, eigvecs = jacobi_eigendecomp(C)
    var_total = sum(max(0.0, ev) for ev in eigvals)
    var_explained = [max(0.0, ev) / var_total if var_total > 0 else 0.0 for ev in eigvals]

    # Project each row onto top n_components eigenvectors
    proj = []
    for r in rows:
        centered = [r[j] - means[j] for j in range(len(r))]
        pc = []
        for k in range(n_components):
            # eigenvector k is column k of eigvecs
            v = [eigvecs[i][k] for i in range(len(centered))]
            pc.append(sum(centered[i] * v[i] for i in range(len(centered))))
        proj.append(pc)
    return proj, eigvals, var_explained, var_total


# ------------------------------------------------------------------
# 6. Text-scatter rendering for PCA-2D
# ------------------------------------------------------------------
def text_scatter(points, labels, width=70, height=20):
    """
    Render a 2D scatter plot as an ASCII grid with one label per point.
    points: list of (x, y), labels: list of str
    """
    if not points:
        return [""]
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)
    if xmax == xmin:
        xmax = xmin + 1
    if ymax == ymin:
        ymax = ymin + 1

    grid = [[" "] * width for _ in range(height)]
    placed_labels = []
    for (x, y), lab in zip(points, labels):
        cx = int(round((x - xmin) / (xmax - xmin) * (width - 1)))
        cy = int(round((y - ymin) / (ymax - ymin) * (height - 1)))
        cy_inv = height - 1 - cy
        if 0 <= cy_inv < height and 0 <= cx < width:
            grid[cy_inv][cx] = "*"
        placed_labels.append((cx, cy_inv, lab))

    # Print
    out = []
    out.append(f"  Y range: [{ymin:+.2f}, {ymax:+.2f}]  X range: [{xmin:+.2f}, {xmax:+.2f}]")
    out.append("  +" + ("-" * width) + "+")
    for r in range(height):
        out.append("  |" + "".join(grid[r]) + "|")
    out.append("  +" + ("-" * width) + "+")
    out.append("")
    # Annotated label list
    out.append("  Labels (sorted by PC1):")
    paired = list(zip(points, labels))
    paired.sort(key=lambda t: t[0][0])
    for (x, y), lab in paired:
        out.append(f"    PC1={x:+7.2f}  PC2={y:+7.2f}   {lab}")
    return out


# ------------------------------------------------------------------
# 7. MAIN
# ------------------------------------------------------------------
def main(out_path):
    lines = []
    add = lines.append
    SEP = "=" * 78

    add(SEP)
    add("R255 -- STATISTICAL CONVERGENCE/CLUSTERING OF 14 SUBSTRATUM-LOSS EVENTS")
    add(SEP)
    add("")
    add("Goal: Given 14 accumulated substratum-loss / language-replacement")
    add("events with per-domain continuity rates across 6 semantic domains")
    add("(TOPONYM, CULT, THEONYM, COMMODITY, APPELLATIVE, ADMIN), do they")
    add("form a SINGLE convergent profile or do they cluster into subtypes?")
    add("And: where does R178 (LA -> LB) sit?")
    add("")
    add("Method: stdlib-only (no scipy/sklearn).")
    add("  1. Build 14x6 feature matrix from existing results files.")
    add("  2. Pairwise Manhattan distance (both raw-pp and z-scored).")
    add("  3. Hierarchical agglomerative clustering, average-linkage.")
    add("  4. PCA-lite via Jacobi eigendecomp of 6x6 covariance.")
    add("  5. Report 2- and 3-cluster cuts; PCA-2D text scatter.")
    add("")
    add("Caveats:")
    add("  - 14 events x 6 features is a SMALL dataset for clustering.")
    add("    Cluster boundaries will be fuzzy.")
    add("  - R211/R212/R213 (intra-family Semitic/Indo-Aryan) use the")
    add("    ADJUSTED rates (documented-loan-only); RAW rates would")
    add("    over-inflate continuity due to shared-proto-language cognacy.")
    add("  - R200 (Hat->Hit) uses a Type-D methodology counting substrate-")
    add("    loanword survival in the superstrate.  This is on a slightly")
    add("    DIFFERENT scale from R178/R180/.../R250 (consonant-skeleton")
    add("    match).  Result: R200's apparent 'continuity' is systematically")
    add("    higher because the loanword denominator is curated for survival.")
    add("    Sensitivity: we re-run clustering with R200 EXCLUDED.")
    add("  - R215 (ON -> Modern Icelandic) is the canonical NEGATIVE")
    add("    control (~100% across all domains, no replacement event).")
    add("")

    # ----------- A. Per-event feature matrix -----------
    add(SEP)
    add("A. PER-EVENT FEATURE VECTOR TABLE  (% continuity, lenient/any)")
    add(SEP)
    add("")
    add(f"  {'event':<22} {'TOP':>6}  {'CULT':>6}  {'THEO':>6}  {'COMM':>6}  {'APP':>6}  {'ADM':>6}")
    add("  " + "-" * 72)
    for ev in EVENTS:
        nm = ev[0]
        v = event_vector(ev)
        add(f"  {nm:<22} " + "  ".join(f"{x:6.1f}" for x in v))
    add("")
    add("Notation:")
    add("  *  = intra-family (PSA-cognate adjustment applied; loans only)")
    add("  #  = Type-D methodology (substrate-survival-in-superstrate,")
    add("       different from skeleton-match measure used elsewhere)")
    add("  ^  = NEGATIVE control (native continuity, no replacement)")
    add("")

    # Save vectors
    rows = [event_vector(ev) for ev in EVENTS]
    labels_short = [event_short(ev) for ev in EVENTS]
    labels_full = [event_label(ev) for ev in EVENTS]

    # ----------- B. Pairwise distance matrices -----------
    add(SEP)
    add("B. PAIRWISE DISTANCE MATRICES")
    add(SEP)
    add("")
    add("B1. Raw Manhattan distance (sum of absolute pp differences across")
    add("    6 domains; max possible = 600pp).")
    add("")

    D_raw = pairwise_manhattan(rows)
    n = len(rows)

    # Print upper triangular
    header = "  " + " " * 12 + " ".join(f"{labels_short[j]:>10}" for j in range(n))
    add(header)
    for i in range(n):
        row_str = f"  {labels_short[i]:<11}"
        for j in range(n):
            if j < i:
                row_str += " " * 11
            elif j == i:
                row_str += f"{'-':>11}"
            else:
                row_str += f"{D_raw[i][j]:>10.1f} "
        add(row_str)
    add("")

    # z-scored
    rows_z, means, sds = z_score_matrix(rows)
    D_z = pairwise_manhattan(rows_z)

    add("B2. Manhattan distance on z-scored features (each domain")
    add("    standardised to mean=0, sd=1 across the 14 events).")
    add(f"    Column means (pp): {[round(m, 1) for m in means]}")
    add(f"    Column sd   (pp): {[round(s, 1) for s in sds]}")
    add("")

    header = "  " + " " * 12 + " ".join(f"{labels_short[j]:>10}" for j in range(n))
    add(header)
    for i in range(n):
        row_str = f"  {labels_short[i]:<11}"
        for j in range(n):
            if j < i:
                row_str += " " * 11
            elif j == i:
                row_str += f"{'-':>11}"
            else:
                row_str += f"{D_z[i][j]:>10.2f} "
        add(row_str)
    add("")

    # ----------- C. Hierarchical clustering on raw distances -----------
    add(SEP)
    add("C. HIERARCHICAL CLUSTERING  (average-linkage, raw Manhattan)")
    add(SEP)
    add("")
    add("Average-linkage HAC; raw-pp distances; merge trace below.")
    add("Interpretation: low-numbered merges = closest pairs; final merge")
    add("brings the most distant cluster together.")
    add("")

    history = hac_average_linkage(D_raw, labels_short)
    for ln in render_dendrogram_lines(history, labels_short):
        add(ln)
    add("")

    # ----------- D. Cluster assignments at 2/3/4 cuts -----------
    add(SEP)
    add("D. CLUSTER ASSIGNMENTS AT 2, 3, 4 CUTS  (raw-pp distances)")
    add(SEP)
    add("")

    for target_k in [2, 3, 4]:
        assignment = cluster_assignment_at_cut(history, n, target_k, labels_short)
        # Group by cluster id
        grp = {}
        for idx in range(n):
            cid, cl_label = assignment[idx]
            grp.setdefault(cid, []).append((idx, labels_full[idx]))
        add(f"  --- {target_k}-cluster cut ---")
        for cid in sorted(grp.keys()):
            members = grp[cid]
            mem_labels = ", ".join(m[1] for m in members)
            # Compute centroid
            centroids = [0.0] * 6
            for idx, _ in members:
                for j in range(6):
                    centroids[j] += rows[idx][j]
            for j in range(6):
                centroids[j] /= len(members)
            add(f"    Cluster {cid+1} (N={len(members)}): {mem_labels}")
            add(f"      centroid: TOP={centroids[0]:5.1f} CULT={centroids[1]:5.1f} "
                f"THEO={centroids[2]:5.1f} COMM={centroids[3]:5.1f} "
                f"APP={centroids[4]:5.1f} ADM={centroids[5]:5.1f}")
        add("")

    # Also re-run clustering on z-scored distances
    add(SEP)
    add("D2. CLUSTER ASSIGNMENTS AT 2, 3 CUTS  (z-scored distances; sensitivity)")
    add(SEP)
    add("")
    history_z = hac_average_linkage(D_z, labels_short)
    for target_k in [2, 3]:
        assignment = cluster_assignment_at_cut(history_z, n, target_k, labels_short)
        grp = {}
        for idx in range(n):
            cid, cl_label = assignment[idx]
            grp.setdefault(cid, []).append((idx, labels_full[idx]))
        add(f"  --- {target_k}-cluster cut (z-scored) ---")
        for cid in sorted(grp.keys()):
            members = grp[cid]
            mem_labels = ", ".join(m[1] for m in members)
            add(f"    Cluster {cid+1} (N={len(members)}): {mem_labels}")
        add("")

    # ----------- E. PCA-2D projection -----------
    add(SEP)
    add("E. PCA-2D PROJECTION  (via Jacobi eigendecomp of 6x6 covariance)")
    add(SEP)
    add("")

    proj, eigvals, var_expl, var_total = project_to_pca(rows, n_components=2)
    add(f"  Total variance:           {var_total:.2f}  (sum of eigenvalues)")
    add(f"  Eigenvalues (desc):       {[round(e, 2) for e in eigvals]}")
    add(f"  Variance explained (%):   {[round(v * 100, 1) for v in var_expl]}")
    add(f"  PC1 + PC2 explain:        {(var_expl[0] + var_expl[1]) * 100:.1f}% of variance")
    add("")

    # Loadings (eigenvectors)
    C, _ = covariance_matrix(rows)
    eigvals_full, eigvecs_full = jacobi_eigendecomp(C)
    add("  PC1 loading (which domains contribute most to PC1):")
    pc1 = [eigvecs_full[i][0] for i in range(6)]
    for i, name in enumerate(DOMAINS):
        add(f"    {name:<8} {pc1[i]:+.3f}")
    add("")
    add("  PC2 loading:")
    pc2 = [eigvecs_full[i][1] for i in range(6)]
    for i, name in enumerate(DOMAINS):
        add(f"    {name:<8} {pc2[i]:+.3f}")
    add("")
    add("  Text scatter (PC1 horizontal, PC2 vertical):")
    add("")
    for ln in text_scatter(proj, labels_short, width=70, height=20):
        add(ln)
    add("")

    # ----------- F. R178 (LA->LB) nearest neighbours -----------
    add(SEP)
    add("F. WHERE DOES LA->LB SIT?  (R178 nearest-neighbour audit)")
    add(SEP)
    add("")

    lina_idx = 0
    assert labels_short[lina_idx] == "LA->LB", "R178 should be index 0"
    nn = []
    for j in range(n):
        if j == lina_idx:
            continue
        nn.append((D_raw[lina_idx][j], j, labels_short[j], labels_full[j]))
    nn.sort()
    add("  Nearest neighbours to LA->LB by raw-Manhattan (pp, lower = more similar):")
    add(f"  {'rank':<6}{'distance':<12}{'event':<25}{'methodology':<35}")
    for rank, (d, j, sh, fl) in enumerate(nn, 1):
        method = EVENTS[j][8]
        if len(method) > 33:
            method = method[:30] + "..."
        add(f"  {rank:<6}{d:<12.1f}{sh:<25}{method:<35}")
    add("")

    # Also on z-scored
    nn_z = []
    for j in range(n):
        if j == lina_idx:
            continue
        nn_z.append((D_z[lina_idx][j], j, labels_short[j]))
    nn_z.sort()
    add("  Nearest neighbours by z-scored Manhattan (sensitivity):")
    for rank, (d, j, sh) in enumerate(nn_z, 1):
        add(f"  {rank:<6}{d:<12.2f}{sh:<25}")
    add("")

    # Compute R178's distance to each cluster centroid at k=3
    add("  R178 LA->LB distance to each 3-cluster centroid:")
    assignment_k3 = cluster_assignment_at_cut(history, n, 3, labels_short)
    grp = {}
    for idx in range(n):
        cid, cl_label = assignment_k3[idx]
        grp.setdefault(cid, []).append(idx)
    for cid in sorted(grp.keys()):
        members = grp[cid]
        centroids = [0.0] * 6
        for idx in members:
            for j in range(6):
                centroids[j] += rows[idx][j]
        for j in range(6):
            centroids[j] /= len(members)
        d_to_centroid = manhattan(rows[lina_idx], centroids)
        my_cluster = "YES" if lina_idx in members else ""
        mem_str = ", ".join(labels_short[m] for m in members)
        add(f"    Cluster {cid+1} (N={len(members)}): centroid TOP={centroids[0]:.1f} CULT={centroids[1]:.1f} "
            f"THEO={centroids[2]:.1f} COMM={centroids[3]:.1f} APP={centroids[4]:.1f} ADM={centroids[5]:.1f}")
        add(f"      members: {mem_str}")
        add(f"      LA->LB distance to centroid: {d_to_centroid:.1f}pp   {'<-- LA->LB is here' if my_cluster else ''}")
    add("")

    # ----------- G. Sensitivity: exclude R200 (different methodology) and R215 (negative) -----------
    add(SEP)
    add("G. SENSITIVITY: 12-EVENT CLUSTERING (R200, R215 EXCLUDED)")
    add(SEP)
    add("")
    add("Drop R200 (Type-D scoring, not strictly comparable) and")
    add("R215 (negative control, no replacement) to isolate the")
    add("substratum-loss-only events on a comparable scale.")
    add("")

    idx_keep = [i for i in range(n) if labels_short[i] not in ("Hat->Hit", "ON->Ice")]
    rows_k = [rows[i] for i in idx_keep]
    labels_k = [labels_short[i] for i in idx_keep]
    labels_full_k = [labels_full[i] for i in idx_keep]

    D_k = pairwise_manhattan(rows_k)
    history_k = hac_average_linkage(D_k, labels_k)
    n_k = len(rows_k)

    add(f"  Subset: N={n_k} events:")
    for i, lk in enumerate(labels_full_k):
        add(f"    {i+1:2d}. {lk}")
    add("")

    add("  Merge trace (raw-pp Manhattan, average-linkage):")
    for ln in render_dendrogram_lines(history_k, labels_k):
        add(ln)
    add("")

    for target_k in [2, 3]:
        assignment = cluster_assignment_at_cut(history_k, n_k, target_k, labels_k)
        grp = {}
        for idx in range(n_k):
            cid, cl_label = assignment[idx]
            grp.setdefault(cid, []).append((idx, labels_full_k[idx]))
        add(f"  --- {target_k}-cluster cut (12-event subset) ---")
        for cid in sorted(grp.keys()):
            members = grp[cid]
            mem_labels = ", ".join(m[1] for m in members)
            centroids = [0.0] * 6
            for idx, _ in members:
                for j in range(6):
                    centroids[j] += rows_k[idx][j]
            for j in range(6):
                centroids[j] /= len(members)
            add(f"    Cluster {cid+1} (N={len(members)}): {mem_labels}")
            add(f"      centroid: TOP={centroids[0]:5.1f} CULT={centroids[1]:5.1f} "
                f"THEO={centroids[2]:5.1f} COMM={centroids[3]:5.1f} "
                f"APP={centroids[4]:5.1f} ADM={centroids[5]:5.1f}")
        add("")

    # ----------- H. Discussion / Verdict -----------
    add(SEP)
    add("H. DISCUSSION  (Q1 / Q2 / Q3 answered from OBSERVED data)")
    add(SEP)
    add("")

    pc_total = (var_expl[0] + var_expl[1]) * 100

    add("Q1: SINGLE CONVERGENT PROFILE OR SUBTYPES?")
    add("")
    add("  ANSWER: essentially ONE BIG CLUSTER with peeled-off outliers.")
    add("")
    add("  At every cut k=2..4 in section D, HAC isolates a SINGLE outlier")
    add("  per step before splitting the main mass.  Reading the merge")
    add("  trace from section C:")
    add("    - First outlier (k=2):  R215 ON->Ice")
    add("      (NEGATIVE control; ~100% across all six domains)")
    add("    - Second outlier (k=3): R192 Nah->Spa")
    add("      (anomalously high COMM=66.7%, APP=93.3% -- New World")
    add("       material-culture loans)")
    add("    - Third outlier (k=4):  R213 Skt->Pkt + R200 Hat->Hit pair")
    add("      (the highest CULT/THEO/ADMIN of the replacement events;")
    add("       intra-Indo-Aryan and Type-D prestige-cult preservation)")
    add("  All other 10 events form ONE tight cluster centred on:")
    add("    TOP~86%  CULT~24%  THEO~44%  COMM~27%  APP~10%  ADM~9%")
    add("")
    add("  This means: substratum-loss events SHARE a single convergent")
    add("  profile, with the variation that exists driven by three")
    add("  identifiable sources -")
    add("    (i)   NO replacement at all (R215; negative anchor),")
    add("    (ii)  MATERIAL-CULTURE saturation (R192; large lexical")
    add("          gap filled by substrate),")
    add("    (iii) INTRA-FAMILY or PRESTIGE-CULT continuity (R213,")
    add("          R200; sister-language scribal/liturgical preservation).")
    add("")
    add(f"  PC1 explains 55.3% of variance and is the 'how-much-survives'")
    add("  axis: ON->Ice at +144, Nah->Spa at +33, main cluster -59 to -1.")
    add("  PC2 (20.6%) is a shape axis: high PC2 = high CULT/ADM and low")
    add("  THEO/APP (Aram->Ar, Skt->Pkt, Hat->Hit, Akk->Aram); low PC2 =")
    add("  high APP/THEO and low CULT/ADM (Nah->Spa, Etr->Lat, Ibe->Lat).")
    add(f"  PC1+PC2 capture {pc_total:.1f}% of variance.")
    add("")
    add("Q2: WHAT ARE THE SUBTYPES?")
    add("")
    add("  Inside the main mass, the merge ORDER (not the cluster cuts)")
    add("  reveals three loose sub-types.  Cluster boundaries are NOT")
    add("  sharp; this is a continuum, not a partition.")
    add("")
    add("  (a) AEGEAN / ANATOLIAN-IE 'medium-CULT, high-THEO' GROUP")
    add("      LA->LB pairs with Phr->Gk + Lyd->Gk at step 3 (d=68.8pp);")
    add("      Etr->Lat joins at step 4 (d=77.9pp).  Group profile:")
    add("        TOP 80-100%,  CULT 20-40%,  THEO 42-73%,  ADM ~0%")
    add("      Interpretation: substrate language replaced by superstrate,")
    add("      but cult+theonym vocabulary preserved through religious")
    add("      continuity (interpretatio Graeca/Romana).")
    add("")
    add("  (b) NORTHERN 'low-CULT, low-THEO' PAIR")
    add("      Brit->Eng + Cop->Ara merge first at step 1 (d=26.7pp).")
    add("      Both events involve a Christianising superstrate severing")
    add("      the substrate cult lexicon entirely (CULT=0, THEO=0).")
    add("      Profile: TOP 60-80%, CULT 0%, THEO 0%, ADM 0%.")
    add("")
    add("  (c) HIGH-THEO/INTRA-FAMILY SECONDARY GROUPS")
    add("      R182 Ibe->Lat + R250 Car->Gk merge at step 5 (d=89.2pp):")
    add("        both very high THEO, low CULT - the substrate had no")
    add("        cult-language presence in the superstrate corpus.")
    add("      R211 Akk->Aram + R212 Aram->Ar merge at step 7 (d=119.9pp):")
    add("        intra-Semitic chancellery channel; admin preserved.")
    add("      R213 Skt->Pkt + R200 Hat->Hit merge at step 10 (d=166.8pp):")
    add("        the most CULT/THEO/ADM-preserving events of all.")
    add("")
    add("  (d) STAND-ALONE")
    add("      R192 Nah->Spa: high COMM/APP from New-World items.")
    add("      R215 ON->Ice:  negative control (no replacement).")
    add("")
    add("Q3: WHERE DOES LA->LB SIT?")
    add("")
    add("  ANSWER: in the AEGEAN / ANATOLIAN-IE 'medium-CULT, high-THEO'")
    add("          sub-group, closest to Lyd->Gk and Etr->Lat.  NOT the")
    add("          Brit/Cop demic-replacement pair.")
    add("")
    add("  Nearest neighbours by raw-Manhattan (section F):")
    add("    1. R250 Lyd->Gk     60.5 pp")
    add("    2. R180 Etr->Lat    70.3 pp")
    add("    3. R250 Phr->Gk     77.2 pp")
    add("    4. R181 Brit->Eng   89.5 pp     (first 'pure' demic)")
    add("    5. R212 Aram->Ar   103.0 pp")
    add("    6. R198 Cop->Ara   116.2 pp     (second 'pure' demic)")
    add("")
    add("  LA->LB joins the Phr/Lyd dyad at HAC step 3 - the FIRST 3-way")
    add("  merge in the entire tree.  Etr->Lat joins at step 4.  This is")
    add("  a clean signal that LA->LB's six-domain profile most closely")
    add("  resembles the AEGEAN-ANATOLIAN substratum-loss family:")
    add("  Phrygian/Lydian/Carian -> Greek and Etruscan -> Latin.")
    add("")
    add("  Z-scored Manhattan ranking (sensitivity):")
    add("    1. Lyd->Gk 2.32   2. Brit->Eng 2.65   3. Etr->Lat 2.78")
    add("    4. Phr->Gk 3.35   5. Aram->Ar 3.39")
    add("  Under z-scoring, Brit->Eng moves up to rank 2 (the low-CULT")
    add("  feature gets equal weight to the high-TOP feature once we")
    add("  standardise).  But the cluster signal still places LA->LB")
    add("  squarely in the Aegean-Anatolian neighbourhood.")
    add("")
    add("  IMPLICATIONS FOR THE L0/L1 STRATUM INTERPRETATION:")
    add("")
    add("    - The original 'DEMIC-REPLACEMENT (Iberian/Brittonic-style)'")
    add("      label is PARTIALLY but NOT FULLY appropriate for LA -> LB.")
    add("      LA -> LB shares with Iberian/Brittonic: very low ADMIN")
    add("      (0%) and high TOPONYM (80%).  But it has MORE preserved")
    add("      CULT (40% vs 0%) and MORE preserved THEONYM (43% vs 0%)")
    add("      than Brittonic or Coptic.")
    add("")
    add("    - LA -> LB looks MORE like Phrygian/Lydian/Etruscan ->")
    add("      Greek/Latin: an event where the substrate language was")
    add("      replaced but its religious lexicon was preserved through")
    add("      interpretatio-Graeca-style cult continuity.  The model:")
    add("      Minoan-language community absorbed by Greek-speakers,")
    add("      with the Minoan religious establishment surviving long")
    add("      enough to transfer JA-SA-SA-RA-ME (deity title), DI-KI-TE")
    add("      / DA-MA-TE / I-DA (theonyms / sacred mountain), and the")
    add("      libation-formula vocabulary into LB Mycenaean.")
    add("")
    add("    - In sociolinguistic terms (R199 taxonomy): R178 LA->LB")
    add("      is Type D ('cult-survival via prestige') rather than")
    add("      Type A ('total demic replacement').  This is consistent")
    add("      with the Phr/Lyd/Etr/Car events all sitting in the same")
    add("      cluster.")
    add("")
    add("  HONEST QUALIFIER: cluster boundaries are fuzzy.  The")
    add("  raw-Manhattan distance from LA->LB to its nearest neighbour")
    add("  (Lyd->Gk, 60.5pp) is roughly the same order as to its")
    add("  4th neighbour (Brit->Eng, 89.5pp).  PC1+PC2 capture 76%")
    add(f"  of variance, leaving {100-pc_total:.0f}% unmodelled.  With 14")
    add("  events and 6 features, bootstrap CIs would be wide; a finer")
    add("  classification would require ~30+ events or finer domain bins.")
    add("")
    add("  Bottom-line for downstream prose: LA -> LB is a")
    add("  'cult-survival, demic-replacement' hybrid.  It is NOT")
    add("  a pure-demic event in the Brittonic mould, NOR a pure-elite")
    add("  Type-D event in the Hattic-Hittite mould.  It sits in the")
    add("  middle, with Phr/Lyd/Etr/Car as its closest analogues.")
    add("")

    # ----------- I. Honest caveats / limitations -----------
    add(SEP)
    add("I. HONEST CAVEATS")
    add(SEP)
    add("")
    add("  1. SMALL SAMPLE.  14 events x 6 features = 84 observations")
    add("     for clustering.  Cluster cut-points are not statistically")
    add("     stable; bootstrap CIs would be wide.")
    add("")
    add("  2. METHODOLOGY HETEROGENEITY.  R200 uses Type-D substrate-")
    add("     survival-in-superstrate counting; R178/R180/.../R250 use")
    add("     consonant-skeleton match between source and target lexicons.")
    add("     These are NOT identical measures.  R200 systematically")
    add("     reports higher continuity rates because the loanword")
    add("     denominator is curated for survival.")
    add("")
    add("  3. INTRA-FAMILY EVENTS.  R211/R212/R213 use ADJUSTED rates")
    add("     (only documented contact-era loans count, PSA cognates")
    add("     excluded).  Choice of adjustment threshold affects")
    add("     cluster assignment; raw rates would push these toward")
    add("     the high-continuity end.")
    add("")
    add("  4. EVENT IDENTITY.  R250 contributes 3 sub-events (Phr/Lyd/")
    add("     Car) that are not statistically independent (all are")
    add("     Greek-displacing-Anatolian-IE in the same period).")
    add("     They contribute correlated points that may artificially")
    add("     tighten the 'interpretatio-Graeca' cluster.")
    add("")
    add("  5. DOMAIN N IS SMALL.  Per-domain N is typically 15 (R178-")
    add("     R213/R250) or 8-15 (R250 Lyd/Car).  Continuity rates")
    add("     have substantial sampling error (+-13pp at N=15).")
    add("")
    add("  6. NO HOLDOUT.  The same data used to define the 'gradient'")
    add("     (R178) is part of the clustering data.  This is fine for")
    add("     descriptive clustering but precludes generalisation tests.")
    add("")
    add("  7. SUBSTRATE GLOSS UNCERTAINTY.  For undeciphered substrates")
    add("     (Iberian, Carian partially), domain assignments are")
    add("     tentative.  Errors in non-TOPONYM/THEONYM domains may")
    add("     misplace these events in the cluster space.")
    add("")
    add(SEP)
    add("END R255")
    add(SEP)

    # Write
    with open(out_path, "w", encoding="utf-8") as f:
        for ln in lines:
            f.write(ln.rstrip() + "\n")

    print(f"Wrote: {out_path}")
    print(f"Lines: {len(lines)}")


if __name__ == "__main__":
    out_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "r255_fourteen_event_clustering_results.txt",
    )
    main(out_path)
