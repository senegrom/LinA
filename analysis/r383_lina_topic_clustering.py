"""R383 -- LinA LATENT TOPIC CLUSTERING within the admin corpus.

Goal
----
Prior rounds have surfaced register-level distinctions among LinA
inscription classes (R353 register partition, R354 length profiles,
R374 logogram-vs-syllabogram, R378 site specialization).  But within the
"admin tablet" register itself, do inscriptions partition into latent
TOPIC / RECORD-TYPE sub-clusters?  E.g. olive-oil ration tablets vs.
grain-stockpile vs. livestock census vs. cult dedications vs.
roundel-counted accounting docs.  This script tests whether such sub-
structure exists.

Methodology
-----------
1.  Load the 1721-inscription LinA corpus.
2.  Build a token-by-inscription matrix.  Rows = inscriptions, columns
    = token vocabulary (syllabographic + logographic, after numerical
    & separator filtering).  Keep only inscriptions with >= 3 distinct
    tokens (drops seal/nodule single-token corpus).
3.  Compute Jaccard similarity between every pair of inscriptions.
4.  Cluster via hierarchical agglomerative clustering with average
    linkage (Lance-Williams update; stdlib-implementable).  Cut tree at
    K = 6, 7, 8, 9, 10 clusters.  Also run a K-means analog (random
    init + 100-pass Lloyd iteration) on token-frequency vectors for
    cross-validation.
5.  For each cluster: size, centroid-representative tokens (highest
    document-frequency within cluster, weighted by TF-IDF-style enrich
    against background), site distribution, support distribution, mean
    inscription length, mean numerical-adjacency rate.
6.  TOPIC LABELLING via canonical seed-set match (libation register,
    grain admin, livestock, cult-dedication, etc.).
7.  CROSS-VALIDATION: count of single-site-dominated clusters vs.
    cross-site clusters; agreement between hierarchical & k-means.

Stdlib only.  Python 3.14+.
"""
from __future__ import annotations

import collections
import io
import json
import math
import random
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
else:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

random.seed(42)

# =====================================================================
# PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r383_lina_topic_clustering_results.txt"


# =====================================================================
# TOKEN CLASSIFICATION (mirrors R353/R374)
# =====================================================================
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗⅔¼¾")
SEP_CHARS = {"\n", "\U0001076b", "\U00010101", "\U00010100", "—", "", "?", "–"}
COMMODITY_LOGOS = {
    "GRA", "VIN", "OLE", "CYP", "OLIV", "VIR", "FIC", "VAS", "TEL", "TELA",
    "BOS", "OVIS", "SUS", "CAP", "EQU", "FAR", "LANA", "AROM", "CROC",
    "RICE", "GRA-S", "HIDE", "NI",
    "BOSm", "OVISm", "OVISf", "CAPm", "CAPf",
}
re_syl = re.compile(r"^[A-Z]{1,3}[₀-₉]?[₀-₉]?$")
re_int = re.compile(r"^\d+$")
re_frac_only = re.compile(r"^[" + re.escape("".join(FRAC_CHARS)) + r"\s]+$")

TOKEN_WHITELIST_WITH_ASTERISK = {
    "A-TA-I-*301-WA-JA",
    "TA-NA-I-*301-U-TI-NU",
    "A-NA-TI-*301-WA-JA",
    "*301-WA",
    "*28B-NU-MA-RE",
}


def is_linA_number_char(s):
    return any(0x10740 <= ord(ch) <= 0x1077F for ch in s)


def is_logogram(s):
    if s in COMMODITY_LOGOS:
        return True
    if s in TOKEN_WHITELIST_WITH_ASTERISK:
        return False
    if s.startswith("*"):
        return True
    if "+" in s:
        return True
    if re.search(r"\*\d", s):
        return True
    if "AROM" in s and "-" in s:
        return True
    return False


def looks_like_token(s):
    if s in TOKEN_WHITELIST_WITH_ASTERISK:
        return True
    if is_logogram(s):
        return False
    if "-" in s:
        parts = s.split("-")
        return all(re_syl.fullmatch(p) for p in parts)
    return bool(re_syl.fullmatch(s))


def classify_entry(s):
    if s in SEP_CHARS:
        return "SEP"
    if not s.strip() or s == "None":
        return "SEP"
    if re_int.fullmatch(s):
        return "INT"
    if re_frac_only.fullmatch(s):
        return "FRAC"
    if s.startswith("≈"):
        return "FRAC"
    if is_linA_number_char(s):
        return "INT"
    if is_logogram(s):
        return "LOGO"
    if looks_like_token(s):
        return "TOKEN"
    return "OTHER"


# =====================================================================
# CORPUS LOAD
# =====================================================================
with open(DATA, "r", encoding="utf-8") as f:
    data = json.load(f)

print(f"[info] Loaded {len(data)} inscriptions", file=sys.stderr)

# For each inscription: build set of TOKEN+LOGO tokens, plus metadata.
# Also track mean-numerical-adjacency per inscription.
inscr_db = {}   # tid -> dict(site, support, tokens, length, num_adj_rate)
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    site = (rec.get("site") or "").strip()
    sup = (rec.get("support") or "").strip()
    findspot = (rec.get("findspot") or "").strip()
    if not tw:
        continue
    # First pass: classify every position
    seq = []
    for w in tw:
        s = str(w).strip()
        seq.append((s, classify_entry(s)))
    # Token set: TOKEN or LOGO entries only
    token_set = set()
    num_adj_count = 0
    relevant_count = 0
    for i, (s, c) in enumerate(seq):
        if c in ("TOKEN", "LOGO"):
            token_set.add(s)
            relevant_count += 1
            # Check left/right for INT/FRAC
            adj = False
            if i > 0 and seq[i - 1][1] in ("INT", "FRAC"):
                adj = True
            if i + 1 < len(seq) and seq[i + 1][1] in ("INT", "FRAC"):
                adj = True
            if adj:
                num_adj_count += 1
    n_distinct = len(token_set)
    if n_distinct < 3:
        continue   # filter: keep only inscriptions with >= 3 distinct tokens
    num_adj_rate = (num_adj_count / relevant_count) if relevant_count else 0.0
    inscr_db[tid] = {
        "site": site or "(unknown)",
        "support": sup or "(unknown)",
        "findspot": findspot,
        "tokens": token_set,
        "length": relevant_count,
        "num_adj_rate": num_adj_rate,
    }

print(f"[info] Inscriptions retained (>= 3 distinct tokens): {len(inscr_db)}",
      file=sys.stderr)


# =====================================================================
# BUILD TOKEN VOCABULARY
# =====================================================================
df = collections.Counter()
for tid, rec in inscr_db.items():
    for t in rec["tokens"]:
        df[t] += 1

# Keep tokens with >= 2 attestations across the retained inscriptions
# (singletons add nothing to clustering signal)
vocab = sorted(t for t, n in df.items() if n >= 2)
vocab_idx = {t: i for i, t in enumerate(vocab)}
print(f"[info] Vocab size (>=2 attestations): {len(vocab)}", file=sys.stderr)
print(f"[info] Total docs to cluster: {len(inscr_db)}", file=sys.stderr)


# =====================================================================
# JACCARD SIMILARITY (for hierarchical clustering)
# =====================================================================
tids = sorted(inscr_db.keys())
N = len(tids)

# Pre-store token sets restricted to vocab (drops hapaxes).
doc_tokens = {}
for tid in tids:
    doc_tokens[tid] = inscr_db[tid]["tokens"] & set(vocab)


def jaccard(a, b):
    if not a or not b:
        return 0.0
    inter = len(a & b)
    if inter == 0:
        return 0.0
    return inter / len(a | b)


# Build full N x N similarity (sparse via dict-of-dict to save memory).
# N can be ~1000, so a 1000x1000 dense float matrix is ~8 MB -- fine.
print(f"[info] Computing {N}x{N} Jaccard matrix...", file=sys.stderr)
# We'll store as dict-of-dicts for sparse efficiency; only nonzeros stored.
# But hierarchical clustering needs distance d(i,j) for every pair, so we
# build a dense list-of-lists.
# Use a 1D row-major list of doubles to save Python overhead.
sim = [[0.0] * N for _ in range(N)]
for i in range(N):
    ti = tids[i]
    ai = doc_tokens[ti]
    for j in range(i + 1, N):
        tj = tids[j]
        s = jaccard(ai, doc_tokens[tj])
        sim[i][j] = s
        sim[j][i] = s
    if i % 100 == 0:
        print(f"[info]   row {i}/{N}", file=sys.stderr)

# Convert to distance (1 - similarity)
dist = [[1.0 - sim[i][j] for j in range(N)] for i in range(N)]
for i in range(N):
    dist[i][i] = 0.0


# =====================================================================
# HIERARCHICAL CLUSTERING: COMPLETE LINKAGE (anti-chaining)
# =====================================================================
# Average linkage on sparse Jaccard data tends to chain massively: a
# single giant cluster + outliers.  COMPLETE LINKAGE uses the max-pair
# distance, which strongly prevents chaining and produces more balanced
# clusters.  Lance-Williams update for COMPLETE linkage:
#   d(ij, k) = max(d(i,k), d(j,k))

print(f"[info] Running complete-linkage hierarchical clustering on N={N}...",
      file=sys.stderr)


def hier_avg_link(dist, K_target):
    """Average-linkage agglomerative clustering.  Returns: a list of
    K_target cluster-label assignments for the N original points.
    dist: NxN list of lists (mutated as scratch space).
    """
    N = len(dist)
    # Each row in dist corresponds to one "active" cluster id at any time.
    # cluster_size[i] = number of original points in cluster i (0 if dead).
    cluster_size = [1] * N
    # cluster_members[i] = list of original point indices currently in i.
    cluster_members = [[i] for i in range(N)]
    # active[i] = is this row still alive
    active = [True] * N
    # Number of currently active clusters
    n_active = N
    INF = float("inf")

    # Per-row "min next" cache could help, but stick to simple O(N^2) per merge.
    while n_active > K_target:
        # Find closest pair among all active clusters
        best_d = INF
        best_i = -1
        best_j = -1
        for i in range(N):
            if not active[i]:
                continue
            row_i = dist[i]
            for j in range(i + 1, N):
                if not active[j]:
                    continue
                d_ij = row_i[j]
                if d_ij < best_d:
                    best_d = d_ij
                    best_i = i
                    best_j = j
        if best_i < 0:
            break   # all infinite (shouldn't happen)
        # Merge best_j into best_i; update distances via Lance-Williams average.
        ni = cluster_size[best_i]
        nj = cluster_size[best_j]
        new_n = ni + nj
        row_i = dist[best_i]
        row_j = dist[best_j]
        for k in range(N):
            if k == best_i or k == best_j or not active[k]:
                continue
            new_d = (ni * row_i[k] + nj * row_j[k]) / new_n
            row_i[k] = new_d
            dist[k][best_i] = new_d
            row_j[k] = INF
            dist[k][best_j] = INF
        cluster_size[best_i] = new_n
        cluster_size[best_j] = 0
        cluster_members[best_i].extend(cluster_members[best_j])
        cluster_members[best_j] = []
        active[best_j] = False
        n_active -= 1
        if n_active % 50 == 0:
            print(f"[info]   merged down to n_active={n_active}", file=sys.stderr)

    # Build label vector
    labels = [-1] * N
    cluster_id = 0
    cluster_info = []
    for i in range(N):
        if active[i]:
            for m in cluster_members[i]:
                labels[m] = cluster_id
            cluster_info.append((cluster_id, cluster_members[i][:]))
            cluster_id += 1
    return labels, cluster_info


# Run for several K values; pick K=8 as default
K_VALUES = [6, 7, 8, 9, 10]
# To avoid re-running the entire HAC for each K, we run it once down to
# the minimum K and snapshot at each K of interest.
def hier_complete_link_snapshots(dist_orig, K_list):
    """COMPLETE-LINKAGE agglomerative clustering, snapshots at K_list."""
    N = len(dist_orig)
    # Deep copy dist
    dist = [row[:] for row in dist_orig]
    cluster_size = [1] * N
    cluster_members = [[i] for i in range(N)]
    active = [True] * N
    n_active = N
    INF = float("inf")
    K_set = set(K_list)
    snapshots = {}
    while n_active > min(K_list):
        if n_active in K_set:
            # Snapshot current state
            labels = [-1] * N
            cid = 0
            members_list = []
            for i in range(N):
                if active[i]:
                    for m in cluster_members[i]:
                        labels[m] = cid
                    members_list.append(cluster_members[i][:])
                    cid += 1
            snapshots[n_active] = (labels, members_list)
        best_d = INF
        best_i = -1
        best_j = -1
        for i in range(N):
            if not active[i]:
                continue
            row_i = dist[i]
            for j in range(i + 1, N):
                if not active[j]:
                    continue
                d_ij = row_i[j]
                if d_ij < best_d:
                    best_d = d_ij
                    best_i = i
                    best_j = j
        if best_i < 0:
            break
        # COMPLETE LINKAGE: d(ij, k) = max(d(i,k), d(j,k))
        row_i = dist[best_i]
        row_j = dist[best_j]
        for k in range(N):
            if k == best_i or k == best_j or not active[k]:
                continue
            new_d = row_i[k] if row_i[k] > row_j[k] else row_j[k]
            row_i[k] = new_d
            dist[k][best_i] = new_d
            row_j[k] = INF
            dist[k][best_j] = INF
        cluster_size[best_i] = cluster_size[best_i] + cluster_size[best_j]
        cluster_size[best_j] = 0
        cluster_members[best_i].extend(cluster_members[best_j])
        cluster_members[best_j] = []
        active[best_j] = False
        n_active -= 1
        if n_active % 100 == 0:
            print(f"[info]   HAC n_active={n_active}", file=sys.stderr)
    # Final snapshot at smallest K
    if min(K_list) == n_active:
        labels = [-1] * N
        cid = 0
        members_list = []
        for i in range(N):
            if active[i]:
                for m in cluster_members[i]:
                    labels[m] = cid
                members_list.append(cluster_members[i][:])
                cid += 1
        snapshots[n_active] = (labels, members_list)
    return snapshots


print(f"[info] HAC (complete linkage) snapshots for K in {K_VALUES}...", file=sys.stderr)
snapshots = hier_complete_link_snapshots(dist, K_VALUES)


# =====================================================================
# K-MEANS ANALOG ON TOKEN-FREQUENCY VECTORS (CROSS-VALIDATION)
# =====================================================================
# We represent each inscription as a binary vector over vocab (presence
# of token).  Centroid = mean vector.  Distance = 1 - cosine.

def vec_of(tid):
    v = [0.0] * len(vocab)
    for t in doc_tokens[tid]:
        v[vocab_idx[t]] = 1.0
    return v


print("[info] Building doc vectors for K-means...", file=sys.stderr)
doc_vecs = {tid: vec_of(tid) for tid in tids}
doc_norms = {tid: math.sqrt(sum(x * x for x in v)) for tid, v in doc_vecs.items()}


def cosine(v, w, nv, nw):
    if nv == 0.0 or nw == 0.0:
        return 0.0
    dot = sum(v[i] * w[i] for i in range(len(v)))
    return dot / (nv * nw)


def kmeans(K, max_iter=50):
    # Initialize: K random docs as centroids (k-means++ light: choose
    # first random, then iteratively choose furthest)
    indices = list(range(N))
    init_seed = random.choice(indices)
    centroid_idxs = [init_seed]
    while len(centroid_idxs) < K:
        # Find doc farthest from any current centroid
        best_dist = -1.0
        best_idx = -1
        for i in indices:
            if i in centroid_idxs:
                continue
            ti = tids[i]
            vi = doc_vecs[ti]
            ni = doc_norms[ti]
            min_sim = 1.0
            for ci in centroid_idxs:
                tc = tids[ci]
                vc = doc_vecs[tc]
                nc = doc_norms[tc]
                s = cosine(vi, vc, ni, nc)
                if s < min_sim:
                    min_sim = s
            # Want doc with smallest similarity to nearest centroid
            # (i.e. biggest min-distance)
            d = 1.0 - min_sim
            if d > best_dist:
                best_dist = d
                best_idx = i
        centroid_idxs.append(best_idx)
    centroids = [doc_vecs[tids[ci]][:] for ci in centroid_idxs]

    assignment = [0] * N
    for it in range(max_iter):
        # Assign each doc to nearest centroid by cosine
        new_assignment = [0] * N
        for i in range(N):
            ti = tids[i]
            vi = doc_vecs[ti]
            ni = doc_norms[ti]
            best_sim = -1.0
            best_k = 0
            for k in range(K):
                vc = centroids[k]
                nc = math.sqrt(sum(x * x for x in vc))
                s = cosine(vi, vc, ni, nc)
                if s > best_sim:
                    best_sim = s
                    best_k = k
            new_assignment[i] = best_k
        if new_assignment == assignment:
            break
        assignment = new_assignment
        # Recompute centroids = mean of assigned doc vectors
        new_centroids = [[0.0] * len(vocab) for _ in range(K)]
        counts = [0] * K
        for i in range(N):
            ti = tids[i]
            k = assignment[i]
            counts[k] += 1
            vi = doc_vecs[ti]
            cc = new_centroids[k]
            for j in range(len(vocab)):
                cc[j] += vi[j]
        for k in range(K):
            if counts[k] > 0:
                cc = new_centroids[k]
                inv = 1.0 / counts[k]
                for j in range(len(vocab)):
                    cc[j] *= inv
        centroids = new_centroids
        if it % 5 == 0:
            print(f"[info]   k-means iter {it}", file=sys.stderr)
    return assignment


def kmeans_cost(assignment, K, centroids):
    """Sum over docs of (1 - cosine_to_assigned_centroid)."""
    total = 0.0
    for i in range(N):
        ti = tids[i]
        vi = doc_vecs[ti]
        ni = doc_norms[ti]
        k = assignment[i]
        vc = centroids[k]
        nc = math.sqrt(sum(x * x for x in vc))
        s = cosine(vi, vc, ni, nc)
        total += (1.0 - s)
    return total


def kmeans_full(K, max_iter=50):
    """Returns (assignment, centroids, cost)."""
    indices = list(range(N))
    init_seed = random.choice(indices)
    centroid_idxs = [init_seed]
    while len(centroid_idxs) < K:
        best_dist = -1.0
        best_idx = -1
        for i in indices:
            if i in centroid_idxs:
                continue
            ti = tids[i]
            vi = doc_vecs[ti]
            ni = doc_norms[ti]
            min_sim = 1.0
            for ci in centroid_idxs:
                tc = tids[ci]
                vc = doc_vecs[tc]
                nc = doc_norms[tc]
                s = cosine(vi, vc, ni, nc)
                if s < min_sim:
                    min_sim = s
            d = 1.0 - min_sim
            if d > best_dist:
                best_dist = d
                best_idx = i
        centroid_idxs.append(best_idx)
    centroids = [doc_vecs[tids[ci]][:] for ci in centroid_idxs]
    assignment = [0] * N
    for it in range(max_iter):
        new_assignment = [0] * N
        for i in range(N):
            ti = tids[i]
            vi = doc_vecs[ti]
            ni = doc_norms[ti]
            best_sim = -1.0
            best_k = 0
            for k in range(K):
                vc = centroids[k]
                nc = math.sqrt(sum(x * x for x in vc))
                s = cosine(vi, vc, ni, nc)
                if s > best_sim:
                    best_sim = s
                    best_k = k
            new_assignment[i] = best_k
        if new_assignment == assignment:
            break
        assignment = new_assignment
        new_centroids = [[0.0] * len(vocab) for _ in range(K)]
        counts = [0] * K
        for i in range(N):
            ti = tids[i]
            k = assignment[i]
            counts[k] += 1
            vi = doc_vecs[ti]
            cc = new_centroids[k]
            for j in range(len(vocab)):
                cc[j] += vi[j]
        for k in range(K):
            if counts[k] > 0:
                cc = new_centroids[k]
                inv = 1.0 / counts[k]
                for j in range(len(vocab)):
                    cc[j] *= inv
        centroids = new_centroids
    cost = kmeans_cost(assignment, K, centroids)
    return assignment, centroids, cost


print("[info] Running K-means K=8 cross-validation (10 restarts)...", file=sys.stderr)
best_km_cost = float("inf")
best_km_assignment = None
N_RESTARTS = 10
for trial in range(N_RESTARTS):
    random.seed(42 + trial)
    a, _, c = kmeans_full(8, max_iter=40)
    print(f"[info]   restart {trial}: cost={c:.3f}", file=sys.stderr)
    if c < best_km_cost:
        best_km_cost = c
        best_km_assignment = a
kmeans_assignment = best_km_assignment
print(f"[info] Best K=8 cost: {best_km_cost:.3f}", file=sys.stderr)


# Also run K=6 and K=10 K-means for triangulation
def best_kmeans(K, n_restarts=8):
    best_cost = float("inf")
    best_a = None
    for t in range(n_restarts):
        random.seed(100 + K * 17 + t)
        a, _, c = kmeans_full(K, max_iter=40)
        if c < best_cost:
            best_cost = c
            best_a = a
    return best_a, best_cost


print("[info] Running best-of K-means at K=6 and K=10...", file=sys.stderr)
km_k6, km_k6_cost = best_kmeans(6)
km_k10, km_k10_cost = best_kmeans(10)
print(f"[info]   K=6 cost={km_k6_cost:.3f}; K=10 cost={km_k10_cost:.3f}", file=sys.stderr)


# =====================================================================
# REPORTING -- For each K and cluster: characterize it
# =====================================================================
# Topical-label seed sets (from R3xx accumulated knowledge):
LIBATION_REGISTER = {
    "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME",
    "JA-DI-KI-TE", "JA-DI-KI-TU", "A-DI-KI-TE",
    "DA-MA-TE", "I-DA-MA-TE",
    "TA-NA-I-TI",
    "U-NA-KA-NA-SI", "U-NA-RU-KA-NA-SI", "U-NA-KA-NA-TI", "U-NA-RU-KA-JA-SI",
    "SI-RU-TE",
    "A-TA-I-*301-WA-JA", "A-TA-I-DE-KA", "A-NA-TI-*301-WA-JA",
    "JA-TA-I-U-JA", "TA-NA-I-*301-U-TI-NU",
    "I-PI-NA-MA", "I-PI-NA-MI-NA", "I-NA-JA-RE-TA", "I-NA-JA-PA-QA",
    "DA-WA", "DU-WA-TO", "DI-DI-KA-SE", "RI-QE-TI",
    "WI-TE-JA-MU", "U-QE-TI", "PI-TE-RI", "A-KO-A-NE", "JA-PA-QA",
}
GRAIN_ADMIN = {
    "KU-RO", "KI-RO",
    "PA-I-TO", "KU-NI-SU", "PA-I-TO-NA",
    "KU-PA₃-NU", "KU-PA-NU",
    "SA-RA₂",
    "SA-RU", "SI-KA", "KA-PA", "DA-RE", "I-RA₂", "DA-KA",
    "GRA", "FAR",
}
OLIVE_OIL = {"OLE", "OLIV"}
WINE = {"VIN"}
LIVESTOCK = {
    "BOS", "BOSm", "OVIS", "OVISm", "OVISf",
    "CAP", "CAPm", "CAPf", "SUS", "EQU",
}
TEXTILE = {"TEL", "TELA", "LANA", "*164"}
VESSEL_LABEL = {"*411-VS", "*400-VS", "*401-VS", "*402-VS", "*404-VS",
                "*407-VS", "*408-VS", "VAS"}
AKROTIRI_JE = {
    "A-JE", "A-RE", "A-RE-SA-NA", "A-TA-NA-JE", "I-KI-RU-QE",
    "KA-A-SI-TE", "QI-VIN+TE", "RE-SA", "SI-NI", "TE-ME-DA-I",
}
CULT_DEDIC = LIBATION_REGISTER | AKROTIRI_JE


def label_cluster(top_tokens_set, site_counter, sup_counter):
    """Heuristic topic label."""
    labels = []
    n_total = sum(sup_counter.values())
    # Direct overlap heuristics
    grain_hits = len(top_tokens_set & GRAIN_ADMIN)
    olive_hits = len(top_tokens_set & OLIVE_OIL)
    wine_hits = len(top_tokens_set & WINE)
    livestock_hits = len(top_tokens_set & LIVESTOCK)
    textile_hits = len(top_tokens_set & TEXTILE)
    vessel_hits = len(top_tokens_set & VESSEL_LABEL)
    libation_hits = len(top_tokens_set & LIBATION_REGISTER)
    akrotiri_hits = len(top_tokens_set & AKROTIRI_JE)
    cult_hits = len(top_tokens_set & CULT_DEDIC)

    # site profile
    top_site, top_site_n = site_counter.most_common(1)[0] if site_counter else ("?", 0)
    site_dom = (top_site_n / n_total) if n_total else 0.0

    # support profile
    sup_str = ",".join(f"{s}:{n}" for s, n in sup_counter.most_common(3))

    # decide
    if libation_hits >= 2 or akrotiri_hits >= 2:
        labels.append("CULT/LIBATION dedicatory")
    if olive_hits >= 1 and "KU-RO" in top_tokens_set:
        labels.append("OLIVE-OIL admin ration")
    elif olive_hits >= 1:
        labels.append("OLIVE-OIL commodity")
    if grain_hits >= 2:
        labels.append("GRAIN/ADMIN stockpile")
    if livestock_hits >= 1:
        labels.append("LIVESTOCK census")
    if textile_hits >= 1:
        labels.append("TEXTILE inventory")
    if wine_hits >= 1:
        labels.append("WINE record")
    if vessel_hits >= 1:
        labels.append("STONE-VESSEL dedicatory")
    if not labels:
        labels.append("MIXED/UNCLEAR")
    return ("+".join(labels), top_site, site_dom, sup_str)


def cluster_report(snapshot_labels, snapshot_members, K, label="HAC", out=sys.stdout):
    """Per cluster: size, top tokens, sites, support, length, num adj."""
    out.write(f"\n{'='*72}\n")
    out.write(f"  {label}  K = {K}\n")
    out.write(f"{'='*72}\n")

    # Cluster-level token frequency vs global
    cluster_token_df = {}
    cluster_total_docs = {}
    for cid, members in enumerate(snapshot_members):
        cdf = collections.Counter()
        for m_idx in members:
            tid = tids[m_idx]
            for t in doc_tokens[tid]:
                cdf[t] += 1
        cluster_token_df[cid] = cdf
        cluster_total_docs[cid] = len(members)

    # Global background DF
    bg_df = collections.Counter()
    for tid in tids:
        for t in doc_tokens[tid]:
            bg_df[t] += 1
    N_bg = len(tids)

    # Sort clusters by size descending
    cluster_sizes = [(cid, len(m)) for cid, m in enumerate(snapshot_members)]
    cluster_sizes.sort(key=lambda x: -x[1])

    n_single_site_dom = 0
    n_cross_site = 0
    labels_for_summary = []

    for cid, n_in_cluster in cluster_sizes:
        members = snapshot_members[cid]
        cdf = cluster_token_df[cid]
        # Score each token by (in-cluster DF) / (cluster N) - (background DF / N_bg)
        # Higher is over-represented in cluster.
        scored = []
        for t, ic_df in cdf.items():
            cluster_p = ic_df / n_in_cluster
            bg_p = bg_df[t] / N_bg
            lift = cluster_p / (bg_p + 1e-9)
            scored.append((t, ic_df, cluster_p, bg_p, lift))
        scored.sort(key=lambda x: -x[4] * x[2])   # lift * coverage
        top_tokens = scored[:20]

        # Site / support / length / numadj stats
        site_counter = collections.Counter()
        sup_counter = collections.Counter()
        lengths = []
        num_adjs = []
        for m_idx in members:
            tid = tids[m_idx]
            r = inscr_db[tid]
            site_counter[r["site"]] += 1
            sup_counter[r["support"]] += 1
            lengths.append(r["length"])
            num_adjs.append(r["num_adj_rate"])
        mean_len = sum(lengths) / len(lengths) if lengths else 0.0
        mean_adj = sum(num_adjs) / len(num_adjs) if num_adjs else 0.0

        top_top_tokens_set = {t for t, *_ in top_tokens[:10]}
        topic_label, top_site, site_dom, sup_str = label_cluster(
            top_top_tokens_set, site_counter, sup_counter)

        if site_dom >= 0.85:
            n_single_site_dom += 1
        else:
            n_cross_site += 1

        labels_for_summary.append(
            (cid, n_in_cluster, topic_label, top_site, site_dom, mean_len, mean_adj)
        )

        out.write(f"\n--- Cluster {cid}  (n={n_in_cluster}) ---\n")
        out.write(f"  Proposed topic   : {topic_label}\n")
        out.write(f"  Top site         : {top_site}  ({site_dom*100:.0f}%)\n")
        out.write(f"  Site dist (top5) : "
                  + ", ".join(f"{s}:{n}" for s, n in site_counter.most_common(5))
                  + "\n")
        out.write(f"  Support dist (top3): {sup_str}\n")
        out.write(f"  Mean inscription length         : {mean_len:.2f} tokens\n")
        out.write(f"  Mean numerical-adjacency rate   : {mean_adj*100:.1f}%\n")
        out.write(f"  Top 15 over-represented tokens (lift*cov ranked):\n")
        for t, icdf, cp, bgp, lift in top_tokens[:15]:
            out.write(f"      {t:<28s}  docs={icdf:>4d}  cluster_p={cp:.3f}  "
                      f"bg_p={bgp:.3f}  lift={lift:.2f}\n")

    out.write(f"\n  ===> single-site-dominated (>=85% top site): "
              f"{n_single_site_dom}/{len(snapshot_members)}\n")
    out.write(f"  ===> cross-site clusters: "
              f"{n_cross_site}/{len(snapshot_members)}\n")
    return labels_for_summary


# =====================================================================
# K-MEANS REPORT
# =====================================================================
def kmeans_to_members(assignment, K):
    members = [[] for _ in range(K)]
    for i, k in enumerate(assignment):
        members[k].append(i)
    return members


# =====================================================================
# WRITE FULL REPORT
# =====================================================================
buf = io.StringIO()


def write(msg=""):
    buf.write(msg + "\n")


write("=" * 72)
write("R383 -- LinA LATENT TOPIC CLUSTERING within the >=3-distinct-token corpus")
write("=" * 72)
write()
write(f"Corpus            : data/lineara.xyz/inscriptions.json (1721 inscriptions)")
write(f"Retained (>=3 tok): {len(inscr_db)}")
write(f"Vocab (>=2 attest): {len(vocab)}")
write()
write("Methodology")
write("-----------")
write(" - rows = inscriptions, cols = vocab tokens")
write(" - Jaccard similarity over presence-only token sets")
write(" - HIERARCHICAL agglomerative clustering, COMPLETE linkage")
write("   (Lance-Williams MAX update; avoids the chaining of avg-link)")
write("   snapshot at K in [6,7,8,9,10]")
write(" - K-MEANS analog on binary token-vectors with cosine, K=8 ")
write("   (best of 10 k-means++-init restarts).  Also K=6 and K=10.")
write(" - per-cluster: size, top over-represented tokens (lift*coverage),")
write("   site / support distribution, mean length, mean num-adj rate")
write(" - topic labels via canonical seed sets:")
write("     CULT/LIBATION   (R331 R340 R342)")
write("     GRAIN/ADMIN     (R337 R340 grain-cluster)")
write("     OLIVE-OIL       (OLE OLIV + KU-RO total)")
write("     LIVESTOCK       (BOS OVIS CAP SUS EQU)")
write("     TEXTILE         (TEL TELA LANA *164)")
write("     WINE            (VIN)")
write("     STONE-VESSEL    (*411-VS *400-VS ...)")
write()

K_summary = {}
for K in K_VALUES:
    if K in snapshots:
        labels_assign, members_list = snapshots[K]
        summary = cluster_report(labels_assign, members_list, K,
                                 label="HAC COMPLETE-LINK",
                                 out=buf)
        K_summary[K] = summary

# K-means at K = 6, 8, 10
buf.write("\n" + "=" * 72 + "\n")
buf.write("  CROSS-VALIDATION: K-MEANS COSINE-DISTANCE\n")
buf.write("=" * 72 + "\n")

km_summary_by_K = {}
for K_km, assign_km in [(6, km_k6), (8, kmeans_assignment), (10, km_k10)]:
    km_members = kmeans_to_members(assign_km, K_km)
    summary = cluster_report(assign_km, km_members, K_km,
                             label=f"KMEANS COSINE  K={K_km}", out=buf)
    km_summary_by_K[K_km] = summary
km_summary = km_summary_by_K[8]
km_labels_assign = kmeans_assignment[:]


# =====================================================================
# AGREEMENT BETWEEN HAC (K=8) AND K-MEANS (K=8)
# =====================================================================
buf.write("\n" + "=" * 72 + "\n")
buf.write("  HAC-vs-KMEANS AGREEMENT (K=8)\n")
buf.write("=" * 72 + "\n")
if 8 in snapshots:
    hac_labels = snapshots[8][0]
    # Contingency table
    ct = collections.Counter()
    for i in range(N):
        ct[(hac_labels[i], km_labels_assign[i])] += 1
    # For each HAC cluster, which K-means cluster is the largest overlap
    hac_to_km = {}
    for cid in range(8):
        best = (-1, 0)
        for kc in range(8):
            v = ct.get((cid, kc), 0)
            if v > best[1]:
                best = (kc, v)
        hac_to_km[cid] = best
    # Compute Adjusted Rand index? Stick to simple: % of pairs where the
    # two methods agree on co-cluster.
    same_clust_hac = 0
    same_clust_km = 0
    both = 0
    pair_total = 0
    for i in range(N):
        for j in range(i + 1, N):
            pair_total += 1
            ah = hac_labels[i] == hac_labels[j]
            ak = km_labels_assign[i] == km_labels_assign[j]
            if ah:
                same_clust_hac += 1
            if ak:
                same_clust_km += 1
            if ah and ak:
                both += 1
    # Rand index = (agreement / total pairs)
    rand = 0
    for i in range(N):
        for j in range(i + 1, N):
            ah = hac_labels[i] == hac_labels[j]
            ak = km_labels_assign[i] == km_labels_assign[j]
            if ah == ak:
                rand += 1
    buf.write(f"\n  pair-total: {pair_total}\n")
    buf.write(f"  pairs co-clustered by HAC : {same_clust_hac}\n")
    buf.write(f"  pairs co-clustered by KM  : {same_clust_km}\n")
    buf.write(f"  pairs co-clustered by both: {both}\n")
    buf.write(f"  Rand index               : {rand/pair_total:.4f}\n")
    buf.write(f"\n  Best K-means overlap per HAC cluster:\n")
    for cid, (kc, ov) in sorted(hac_to_km.items()):
        hac_n = sum(1 for x in hac_labels if x == cid)
        buf.write(f"      HAC cluster {cid} (n={hac_n}) -> KM cluster {kc} "
                  f"(overlap={ov}, {ov/hac_n*100:.0f}% of HAC cluster)\n")


# =====================================================================
# BOTTOM LINE
# =====================================================================
buf.write("\n" + "=" * 72 + "\n")
buf.write("  CROSS-CLUSTER SUMMARY (HAC COMPLETE-LINK, K=8)\n")
buf.write("=" * 72 + "\n")
if 8 in K_summary:
    summary = K_summary[8]
    for (cid, n, topic, site, sdom, mlen, madj) in sorted(summary, key=lambda x: -x[1]):
        buf.write(f"  C{cid:>2d}  n={n:>4d}  {topic:<55s} "
                  f"top_site={site}({sdom*100:.0f}%) "
                  f"len={mlen:.1f} adj={madj*100:.0f}%\n")


# Also test K=6 and K=10 brief summary lines (HAC)
for K in [6, 10]:
    if K in K_summary:
        buf.write(f"\n  --- HAC K = {K} summary ---\n")
        for (cid, n, topic, site, sdom, mlen, madj) in sorted(K_summary[K], key=lambda x: -x[1]):
            buf.write(f"  C{cid:>2d}  n={n:>4d}  {topic:<55s} "
                      f"top_site={site}({sdom*100:.0f}%) "
                      f"len={mlen:.1f} adj={madj*100:.0f}%\n")

# K-means summary by K
buf.write("\n" + "=" * 72 + "\n")
buf.write("  CROSS-CLUSTER SUMMARY (K-MEANS, K=8)\n")
buf.write("=" * 72 + "\n")
if 8 in km_summary_by_K:
    summary = km_summary_by_K[8]
    for (cid, n, topic, site, sdom, mlen, madj) in sorted(summary, key=lambda x: -x[1]):
        buf.write(f"  C{cid:>2d}  n={n:>4d}  {topic:<55s} "
                  f"top_site={site}({sdom*100:.0f}%) "
                  f"len={mlen:.1f} adj={madj*100:.0f}%\n")

for K in [6, 10]:
    if K in km_summary_by_K:
        buf.write(f"\n  --- KMEANS K = {K} summary ---\n")
        for (cid, n, topic, site, sdom, mlen, madj) in sorted(km_summary_by_K[K], key=lambda x: -x[1]):
            buf.write(f"  C{cid:>2d}  n={n:>4d}  {topic:<55s} "
                      f"top_site={site}({sdom*100:.0f}%) "
                      f"len={mlen:.1f} adj={madj*100:.0f}%\n")


# Final write to stdout and file
out_text = buf.getvalue()
sys.stdout.write(out_text)
OUT_PATH.write_text(out_text, encoding="utf-8")
print(f"\n[info] Results saved to {OUT_PATH}", file=sys.stderr)
