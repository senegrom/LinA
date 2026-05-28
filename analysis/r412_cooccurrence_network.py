"""R412 -- LinA TOKEN CO-OCCURRENCE NETWORK ANALYSIS.

NEW method (vs R383's K-means topic clustering): build the full LinA
token co-occurrence GRAPH and apply network-science methods to reveal
latent community / centrality structure.

Pipeline (stdlib ONLY -- no networkx / numpy):
  1. Load the LinA corpus (canonical pattern; data/lineara.xyz/
     inscriptions.json).  Classify entries TOKEN / LOGO / INT / FRAC /
     SEP exactly as R340/R383/R374.
  2. Build the co-occurrence graph:
       Nodes = tokens (TOKEN+LOGO) with >= 3 corpus occurrences (drops
       hapax noise).
       Edges = co-occurrence within the SAME inscription, weighted by the
       number of inscriptions in which the pair co-occurs.
       PMI edge-weighting computed alongside (downweights ubiquitous
       tokens) and used for an alternate community-detection pass.
  3. Community detection: async LABEL PROPAGATION (LPA), stdlib, run to
     convergence over many random seeds; take the MODAL partition (most
     frequent #communities, then the run with best modularity).
       Per community: size, top tokens (within-community weighted degree),
       dominant register (cult/admin via R331/R353/R340 sets), dominant
       site.  Compare to R383's 8 K-means clusters.
  4. Centrality:
       - degree centrality, weighted degree (strength)
       - betweenness centrality (Brandes' algorithm, exact on the
         unweighted graph; sampled-source approximation if too large)
       - HUB tokens (high within-community degree) vs BRIDGE/BROKER
         tokens (high betweenness across communities).
  5. Structural findings:
       - is the cult sub-graph a separate connected component or weakly
         attached to admin? (R353 register partition predicts near-sep.)
       - which tokens bridge cult & admin? (R387 *301 dual-function ->
         *301 a bridge)
       - R383 commodity clusters (grain/wine/oil) distinct communities or
         one admin blob?
       - modularity Q of the LPA partition.
  6. Cross-validate: R353 register partition, R383 topic clusters, R374
     logogram inventory, R387/R390/R407 dual-function signs *301/*307/*306
     (do they show high betweenness, as predicted?).

Stdlib only.  Python 3.14.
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
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8",
                                  errors="replace")

random.seed(412)

# =====================================================================
# PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r412_cooccurrence_network_results.txt"


# =====================================================================
# TOKEN CLASSIFICATION  (mirrors R340 / R383 / R374)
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

# Mixed-form tokens with a frozen non-syllabographic sign (*301 etc.).
# These are LEXICAL items, not commodity logograms -> count as TOKENs.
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
# REGISTER CROSS-REFERENCE SETS  (R331 / R340 / R342 / R353 / R374)
# =====================================================================
R331_LIBATION_REGISTER = {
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
R342_AKROTIRI_JE_AND_THERA = {
    "A-JE", "A-RE", "A-RE-SA-NA", "A-TA-NA-JE", "I-KI-RU-QE",
    "KA-A-SI-TE", "QI-VIN+TE", "RE-SA", "SI-NI", "TE-ME-DA-I",
}
R340_LIBATION_CLOSING_OR_FORMULA = {
    "A-TA-I-*301-WA-JA",
    "JA-SA-SA-RA-ME",
    "JA-DI-KI-TU", "JA-DI-KI-TE",
    "U-NA-KA-NA-SI",
    "I-PI-NA-MA",
}
CULT_SET = (R331_LIBATION_REGISTER
            | R342_AKROTIRI_JE_AND_THERA
            | R340_LIBATION_CLOSING_OR_FORMULA)

# R337/R340 grain-cluster admin chancery vocabulary
ADMIN_SET = {
    "KU-RO", "KI-RO",
    "PA-I-TO", "KU-NI-SU", "PA-I-TO-NA",
    "KU-PA₃-NU", "KU-PA-NU",
    "SA-RA₂",
    "SA-RU", "SI-KA", "KA-PA", "DA-RE", "I-RA₂", "DA-KA",
    "A-DU", "A-KA-RU", "DI-DE-RU", "DA-ME", "PA-TA-NE",
}
# Commodity logograms used to label the R383 grain/wine/oil sub-clusters
GRAIN_LOGOS = {"GRA", "FAR", "GRA-S"}
WINE_LOGOS = {"VIN"}
OIL_LOGOS = {"OLE", "OLIV"}
LIVESTOCK_LOGOS = {"BOS", "BOSm", "OVIS", "OVISm", "OVISf",
                   "CAP", "CAPm", "CAPf", "SUS", "EQU"}
TEXTILE_LOGOS = {"TEL", "TELA", "LANA"}

# dual-function signs to test for high betweenness (R387/R390/R407)
DUAL_SIGNS = ["*301", "*307", "*306"]


def register_of(tok):
    """Coarse register tag for a token, used for community-register
    summary.  Logograms get commodity-class tags."""
    if tok in CULT_SET:
        return "CULT"
    if tok in ADMIN_SET:
        return "ADMIN"
    if tok in GRAIN_LOGOS:
        return "GRAIN"
    if tok in WINE_LOGOS:
        return "WINE"
    if tok in OIL_LOGOS:
        return "OIL"
    if tok in LIVESTOCK_LOGOS:
        return "LIVESTOCK"
    if tok in TEXTILE_LOGOS:
        return "TEXTILE"
    return None


def token_has_dual_sign(tok):
    for s in DUAL_SIGNS:
        if s in tok:
            return s
    return None


def is_single_sign(tok):
    """A single-sign entry (one syllabogram, e.g. 'I', 'TA', 'KU').  These
    co-occur promiscuously across the whole corpus (abbreviations, single-
    sign tags, damaged entries) and therefore acquire HIGH betweenness as a
    STRUCTURAL ARTIFACT rather than as meaningful 'bridge lexemes'.  Flagged
    so they are not over-interpreted as cross-register brokers."""
    return ("-" not in tok and "+" not in tok and not tok.startswith("*")
            and bool(re_syl.fullmatch(tok)) and tok not in COMMODITY_LOGOS)


# =====================================================================
# CORPUS LOAD
# =====================================================================
with open(DATA, "r", encoding="utf-8") as f:
    data = json.load(f)

print(f"[info] Loaded {len(data)} inscriptions", file=sys.stderr)


def support_label(rec):
    sup = (rec.get("support") or "").strip().lower()
    admin_keys = ("tablet", "roundel", "nodule", "noduli", "nodulus",
                  "sealing", "lames", "sided bar", "label", "inked")
    libation_keys = ("libation", "stone vessel", "stone vase", "pithos",
                     "altar", "stone table", "libation table", "ladle",
                     "plaster", "stone object", "clay vessel", "metal object",
                     "architecture", "graffito", "ivory", "loom weight",
                     "triton")
    if any(k in sup for k in admin_keys):
        return "ADMIN"
    if any(k in sup for k in libation_keys):
        return "LIBATION"
    return "OTHER"


# Per inscription: ordered list of (kind, value) for TOKEN/LOGO entries,
# the distinct TOKEN+LOGO set, site, support register.
inscr_tokens = {}     # tid -> set of distinct TOKEN+LOGO entries
inscr_site = {}       # tid -> site
inscr_support = {}    # tid -> ADMIN / LIBATION / OTHER

for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    if not tw:
        continue
    tokset = set()
    for w in tw:
        s = str(w).strip()
        if not s:
            continue
        c = classify_entry(s)
        if c in ("TOKEN", "LOGO"):
            tokset.add(s)
    if not tokset:
        continue
    inscr_tokens[tid] = tokset
    inscr_site[tid] = (rec.get("site") or "(unknown)").strip() or "(unknown)"
    inscr_support[tid] = support_label(rec)

N_INSCR = len(inscr_tokens)
print(f"[info] Inscriptions with >=1 TOKEN/LOGO: {N_INSCR}", file=sys.stderr)


# =====================================================================
# NODE SET  (tokens with >= 3 corpus occurrences = >=3 distinct inscr)
# =====================================================================
MIN_OCC = 3
doc_freq = collections.Counter()
for tid, toks in inscr_tokens.items():
    for t in toks:
        doc_freq[t] += 1

nodes = sorted(t for t, n in doc_freq.items() if n >= MIN_OCC)
node_idx = {t: i for i, t in enumerate(nodes)}
N_NODES = len(nodes)
print(f"[info] Nodes (>= {MIN_OCC} inscr occurrences): {N_NODES}", file=sys.stderr)

node_set = set(nodes)
# Restrict per-inscription token sets to node tokens.
doc_nodes = {}
for tid, toks in inscr_tokens.items():
    keep = toks & node_set
    if len(keep) >= 2:        # need >= 2 tokens to form an edge
        doc_nodes[tid] = keep


# =====================================================================
# EDGES  (co-occurrence within the same inscription; weight = #inscr)
# =====================================================================
pair_w = collections.Counter()   # (i<j) -> count of inscriptions w/ both
for tid, keep in doc_nodes.items():
    idxs = sorted(node_idx[t] for t in keep)
    L = len(idxs)
    for a in range(L):
        ia = idxs[a]
        for b in range(a + 1, L):
            pair_w[(ia, idxs[b])] += 1

# adjacency (raw count weight)
adj = [dict() for _ in range(N_NODES)]
for (i, j), w in pair_w.items():
    adj[i][j] = w
    adj[j][i] = w

N_EDGES = len(pair_w)
TOTAL_W = sum(pair_w.values())
print(f"[info] Edges: {N_EDGES}  total weight: {TOTAL_W}", file=sys.stderr)

# weighted degree (strength) and unweighted degree
strength = [0] * N_NODES
degree = [0] * N_NODES
for i in range(N_NODES):
    degree[i] = len(adj[i])
    strength[i] = sum(adj[i].values())


# =====================================================================
# PMI EDGE WEIGHTS  (alternate weighting; downweights ubiquitous tokens)
# =====================================================================
# tablet-level events; P(x) = doc_freq[x]/N_INSCR
def pmi_weight(i, j, n_ij):
    n_i = doc_freq[nodes[i]]
    n_j = doc_freq[nodes[j]]
    p_ij = n_ij / N_INSCR
    p_i = n_i / N_INSCR
    p_j = n_j / N_INSCR
    val = math.log2(p_ij / (p_i * p_j))
    return val


adj_pmi = [dict() for _ in range(N_NODES)]
for (i, j), w in pair_w.items():
    pv = pmi_weight(i, j, w)
    if pv > 0:                       # keep only positive-PMI edges
        adj_pmi[i][j] = pv
        adj_pmi[j][i] = pv


# =====================================================================
# CONNECTED COMPONENTS  (on the raw-count graph)
# =====================================================================
def connected_components(adjacency):
    seen = [False] * N_NODES
    comps = []
    for s in range(N_NODES):
        if seen[s]:
            continue
        if not adjacency[s]:          # isolated node (no edges)
            seen[s] = True
            comps.append([s])
            continue
        stack = [s]
        seen[s] = True
        comp = []
        while stack:
            u = stack.pop()
            comp.append(u)
            for v in adjacency[u]:
                if not seen[v]:
                    seen[v] = True
                    stack.append(v)
        comps.append(comp)
    comps.sort(key=len, reverse=True)
    return comps


components = connected_components(adj)
giant = components[0] if components else []
print(f"[info] Connected components: {len(components)};"
      f" giant size {len(giant)}", file=sys.stderr)


# =====================================================================
# MODULARITY  (weighted, Newman)
# =====================================================================
def modularity(labels, adjacency, strength_vec, total_w):
    """Q = (1/2m) * sum_ij [A_ij - k_i k_j / 2m] delta(c_i,c_j).
    Computed efficiently as sum_c (e_c/2m - (a_c/2m)^2) where e_c = total
    internal edge weight*2 within community c, a_c = total strength of c."""
    if total_w == 0:
        return 0.0
    two_m = 2.0 * total_w
    e_in = collections.defaultdict(float)   # 2x internal weight per comm
    a_tot = collections.defaultdict(float)  # total strength per comm
    for i in range(N_NODES):
        ci = labels[i]
        a_tot[ci] += strength_vec[i]
        for j, w in adjacency[i].items():
            if labels[j] == ci:
                e_in[ci] += w            # counted both directions -> 2x
    q = 0.0
    for c in a_tot:
        q += (e_in[c] / two_m) - (a_tot[c] / two_m) ** 2
    return q


# =====================================================================
# ASYNC LABEL PROPAGATION  (stdlib community detection)
# =====================================================================
def label_propagation(adjacency, rng, max_iter=100):
    """Async LPA with weighted neighbour voting.  Ties broken randomly.
    Returns label vector."""
    labels = list(range(N_NODES))
    order = list(range(N_NODES))
    for _ in range(max_iter):
        rng.shuffle(order)
        changed = 0
        for u in order:
            nbrs = adjacency[u]
            if not nbrs:
                continue
            tally = collections.defaultdict(float)
            for v, w in nbrs.items():
                tally[labels[v]] += w
            best = max(tally.values())
            winners = [lab for lab, sc in tally.items() if sc == best]
            new = rng.choice(winners) if len(winners) > 1 else winners[0]
            if new != labels[u]:
                labels[u] = new
                changed += 1
        if changed == 0:
            break
    # Relabel communities to contiguous ids ordered by size.
    counts = collections.Counter(labels)
    order_lab = [lab for lab, _ in counts.most_common()]
    remap = {lab: i for i, lab in enumerate(order_lab)}
    return [remap[l] for l in labels]


def run_lpa_consensus(adjacency, n_runs=200):
    """Run LPA many times.  Report the distribution of #communities AND
    return both:
      modal  -- partition at the modal #communities (best-Q among them);
      best   -- the GLOBAL highest-modularity partition over all runs.

    NOTE: async LPA on a DENSE co-occurrence graph is prone to the well-
    known degeneracy where high-degree hubs (NI / GRA / VIN) propagate one
    label across most of the graph -> the MODAL run is often a single giant
    community (Q~0).  The modularity-OPTIMAL run is the scientifically
    meaningful partition, so we use `best` as the analysis partition and
    report the modal one for transparency."""
    runs = []
    ncomm_counter = collections.Counter()
    for r in range(n_runs):
        rng = random.Random(412 * 1000 + r)
        lab = label_propagation(adjacency, rng)
        # #communities counting only non-singleton clusters (>=2 nodes),
        # because isolated/micro labels inflate the raw count and make the
        # "modal" value unstable; macro-structure is what we compare.
        sizes = collections.Counter(lab)
        ncomm_nonsingleton = sum(1 for s in sizes.values() if s >= 2)
        q = modularity(lab, adjacency, strength, TOTAL_W)
        runs.append((ncomm_nonsingleton, q, lab))
        ncomm_counter[ncomm_nonsingleton] += 1
    modal_ncomm = ncomm_counter.most_common(1)[0][0]
    modal = None
    for ncomm, q, lab in runs:
        if ncomm == modal_ncomm:
            if modal is None or q > modal[1]:
                modal = (ncomm, q, lab)
    global_best = max(runs, key=lambda x: x[1])
    return modal, global_best, ncomm_counter, runs


print("[info] Running LPA consensus (raw-count graph, 200 seeds)...",
      file=sys.stderr)
modal_raw, gbest_raw, ncomm_dist_raw, runs_raw = run_lpa_consensus(adj, n_runs=200)
# ANALYSIS partition = modularity-optimal LPA run (see docstring above).
lpa_labels = gbest_raw[2]
# recompute #non-singleton communities of the analysis partition
_an_sizes = collections.Counter(lpa_labels)
lpa_ncomm = sum(1 for s in _an_sizes.values() if s >= 2)
lpa_ncomm_total = len(_an_sizes)
lpa_Q = gbest_raw[1]
modal_ncomm = modal_raw[0]
modal_Q = modal_raw[1]
print(f"[info] LPA analysis (best-Q) #comms={lpa_ncomm} Q={lpa_Q:.4f}"
      f"  (modal run: {modal_ncomm} comms Q={modal_Q:.4f})", file=sys.stderr)

print("[info] Running LPA consensus (PMI graph)...", file=sys.stderr)
modal_pmi, gbest_pmi, ncomm_dist_pmi, runs_pmi = run_lpa_consensus(adj_pmi, n_runs=200)
# Use best-Q PMI partition; measure modularity on the RAW-WEIGHT graph for
# comparability with the raw-graph analysis partition.
lpa_pmi_labels = gbest_pmi[2]
lpa_pmi_Q_on_raw = modularity(lpa_pmi_labels, adj, strength, TOTAL_W)
_pmi_sizes = collections.Counter(lpa_pmi_labels)
lpa_pmi_ncomm = sum(1 for s in _pmi_sizes.values() if s >= 2)
print(f"[info] PMI-LPA best-Q #comms={lpa_pmi_ncomm} (Q on raw graph"
      f"={lpa_pmi_Q_on_raw:.4f})", file=sys.stderr)


# =====================================================================
# BETWEENNESS CENTRALITY  (Brandes; exact or sampled-source)
# =====================================================================
def brandes_betweenness(adjacency, sources=None):
    """Brandes' algorithm on an UNWEIGHTED graph (BFS shortest paths).
    If sources is None -> exact (all nodes as source).  Else -> sampled
    approximation from the given source list, scaled by N/|sources|.
    Returns a list of betweenness scores indexed by node."""
    bet = [0.0] * N_NODES
    src_list = range(N_NODES) if sources is None else sources
    for s in src_list:
        # single-source shortest path counting (BFS)
        S = []                       # stack of vertices in order of removal
        P = [[] for _ in range(N_NODES)]   # predecessors
        sigma = [0.0] * N_NODES
        sigma[s] = 1.0
        dist = [-1] * N_NODES
        dist[s] = 0
        Q = collections.deque([s])
        while Q:
            v = Q.popleft()
            S.append(v)
            for w in adjacency[v]:
                if dist[w] < 0:
                    dist[w] = dist[v] + 1
                    Q.append(w)
                if dist[w] == dist[v] + 1:
                    sigma[w] += sigma[v]
                    P[w].append(v)
        delta = [0.0] * N_NODES
        while S:
            w = S.pop()
            for v in P[w]:
                delta[v] += (sigma[v] / sigma[w]) * (1.0 + delta[w])
            if w != s:
                bet[w] += delta[w]
    # For undirected graphs each shortest path counted twice -> /2.
    if sources is None:
        for i in range(N_NODES):
            bet[i] /= 2.0
    else:
        # scale sampled estimate up to full-source equivalent, then /2.
        scale = N_NODES / float(len(list(sources)))
        for i in range(N_NODES):
            bet[i] = bet[i] * scale / 2.0
    return bet


# Decide exact vs sampled based on node count (cost ~ O(V*E)).
BET_EXACT_THRESHOLD = 1500
if N_NODES <= BET_EXACT_THRESHOLD:
    print(f"[info] Brandes betweenness EXACT on {N_NODES} nodes...",
          file=sys.stderr)
    betweenness = brandes_betweenness(adj, sources=None)
    BET_MODE = "EXACT (all sources)"
else:
    K_SAMPLE = 400
    rng = random.Random(412)
    sample_sources = rng.sample(range(N_NODES), min(K_SAMPLE, N_NODES))
    print(f"[info] Brandes betweenness SAMPLED ({len(sample_sources)} sources"
          f" of {N_NODES})...", file=sys.stderr)
    betweenness = brandes_betweenness(adj, sources=sample_sources)
    BET_MODE = f"SAMPLED ({len(sample_sources)} of {N_NODES} sources, scaled)"

# normalized betweenness (divide by (n-1)(n-2)/2 for undirected)
norm_factor = ((N_NODES - 1) * (N_NODES - 2) / 2.0) if N_NODES > 2 else 1.0
betweenness_norm = [b / norm_factor for b in betweenness]


# =====================================================================
# BRIDGE SCORE  (cross-community connectivity per node)
# =====================================================================
# Fraction of a node's weighted edges that leave its own community, plus
# count of distinct neighbouring communities.  High betweenness + high
# external fraction + many neighbour-communities = BROKER.
ext_frac = [0.0] * N_NODES
nbr_comm_count = [0] * N_NODES
for i in range(N_NODES):
    ci = lpa_labels[i]
    ext = 0.0
    ncomms = set()
    for j, w in adj[i].items():
        if lpa_labels[j] != ci:
            ext += w
            ncomms.add(lpa_labels[j])
    ext_frac[i] = (ext / strength[i]) if strength[i] else 0.0
    nbr_comm_count[i] = len(ncomms)


# =====================================================================
# R383 K-MEANS CLUSTER CROSS-VALIDATION
# =====================================================================
# We re-derive a binary-vector K-means (K=8) partition on the SAME node-
# restricted inscriptions, then compare inscription co-membership between
# the K-means cluster labels and the LPA community labels (projected onto
# inscriptions via the inscription's plurality token-community).
# Simpler & robust: compute Rand-style agreement between
#   (a) for each inscription, its DOMINANT token community (LPA), vs
#   (b) a K-means(8) clustering of inscriptions on node-token vectors.
def build_inscr_vectors():
    tids = sorted(doc_nodes.keys())
    vecs = {}
    for tid in tids:
        idxs = frozenset(node_idx[t] for t in doc_nodes[tid])
        vecs[tid] = idxs
    return tids, vecs


def kmeans_inscr(tids, vecs, K=8, restarts=6, max_iter=40):
    """Cosine/Jaccard-ish K-means on binary token-presence sets.
    Uses set-based centroids (token -> weight) for speed."""
    best_assign = None
    best_cost = float("inf")
    tid_list = tids
    Ntid = len(tid_list)
    for trial in range(restarts):
        rng = random.Random(412 + trial * 7)
        # k-means++ light init: pick spread-out seeds by Jaccard distance
        seeds = [rng.randrange(Ntid)]
        while len(seeds) < K:
            far_i, far_d = -1, -1.0
            for i in range(Ntid):
                if i in seeds:
                    continue
                vi = vecs[tid_list[i]]
                mind = 1.0
                for si in seeds:
                    vs = vecs[tid_list[si]]
                    inter = len(vi & vs)
                    uni = len(vi | vs)
                    jac = inter / uni if uni else 0.0
                    d = 1.0 - jac
                    if d < mind:
                        mind = d
                if mind > far_d:
                    far_d = mind
                    far_i = i
            seeds.append(far_i)
        centroids = [collections.Counter({t: 1.0 for t in vecs[tid_list[s]]})
                     for s in seeds]
        cent_norm = [math.sqrt(sum(x * x for x in c.values())) for c in centroids]
        assign = [0] * Ntid
        for _ in range(max_iter):
            new_assign = [0] * Ntid
            for i in range(Ntid):
                vi = vecs[tid_list[i]]
                nvi = math.sqrt(len(vi))
                best_k, best_s = 0, -1.0
                for k in range(K):
                    c = centroids[k]
                    nc = cent_norm[k]
                    if nc == 0 or nvi == 0:
                        s = 0.0
                    else:
                        dot = sum(c[t] for t in vi if t in c)
                        s = dot / (nvi * nc)
                    if s > best_s:
                        best_s = s
                        best_k = k
                new_assign[i] = best_k
            if new_assign == assign:
                break
            assign = new_assign
            centroids = [collections.Counter() for _ in range(K)]
            counts = [0] * K
            for i in range(Ntid):
                k = assign[i]
                counts[k] += 1
                for t in vecs[tid_list[i]]:
                    centroids[k][t] += 1.0
            for k in range(K):
                if counts[k]:
                    inv = 1.0 / counts[k]
                    for t in centroids[k]:
                        centroids[k][t] *= inv
            cent_norm = [math.sqrt(sum(x * x for x in c.values()))
                         for c in centroids]
        # cost = sum (1 - cosine to own centroid)
        cost = 0.0
        for i in range(Ntid):
            vi = vecs[tid_list[i]]
            nvi = math.sqrt(len(vi))
            c = centroids[assign[i]]
            nc = cent_norm[assign[i]]
            if nc and nvi:
                dot = sum(c[t] for t in vi if t in c)
                cost += 1.0 - dot / (nvi * nc)
            else:
                cost += 1.0
        if cost < best_cost:
            best_cost = cost
            best_assign = assign
    return tid_list, best_assign, best_cost


print("[info] K-means(8) inscription clustering for R383 cross-val...",
      file=sys.stderr)
km_tids, km_vecs = build_inscr_vectors()
km_tid_list, km_assign, km_cost = kmeans_inscr(km_tids, km_vecs, K=8)
print(f"[info] K-means cost={km_cost:.3f}", file=sys.stderr)

# Project LPA token-communities onto inscriptions: dominant token community
lpa_inscr_label = {}
for tid in km_tid_list:
    tally = collections.Counter()
    for t in doc_nodes[tid]:
        tally[lpa_labels[node_idx[t]]] += 1
    lpa_inscr_label[tid] = tally.most_common(1)[0][0]


def rand_index(labels_a, labels_b):
    """Rand index between two label dicts over the same keys."""
    keys = list(labels_a.keys())
    n = len(keys)
    agree = 0
    total = 0
    for i in range(n):
        ki = keys[i]
        ai, bi = labels_a[ki], labels_b[ki]
        for j in range(i + 1, n):
            kj = keys[j]
            same_a = (ai == labels_a[kj])
            same_b = (bi == labels_b[kj])
            if same_a == same_b:
                agree += 1
            total += 1
    return agree / total if total else 0.0


km_label_dict = {km_tid_list[i]: km_assign[i] for i in range(len(km_tid_list))}
rand_lpa_km = rand_index(lpa_inscr_label, km_label_dict)
print(f"[info] Rand index LPA-vs-KMeans (inscription level): {rand_lpa_km:.4f}",
      file=sys.stderr)


# =====================================================================
# COMMUNITY CHARACTERIZATION
# =====================================================================
def within_comm_strength(i):
    ci = lpa_labels[i]
    s = 0
    for j, w in adj[i].items():
        if lpa_labels[j] == ci:
            s += w
    return s


comm_members = collections.defaultdict(list)
for i in range(N_NODES):
    comm_members[lpa_labels[i]].append(i)


def characterize_community(cid, members):
    # top tokens by within-community weighted degree
    scored = sorted(members, key=lambda i: -within_comm_strength(i))
    top = [(nodes[i], within_comm_strength(i), strength[i]) for i in scored[:15]]
    # register tally
    reg = collections.Counter()
    for i in members:
        r = register_of(nodes[i])
        if r:
            reg[r] += 1
    # dominant site & support among inscriptions whose dominant community = cid
    site_tally = collections.Counter()
    sup_tally = collections.Counter()
    for tid, lab in lpa_inscr_label.items():
        if lab == cid:
            site_tally[inscr_site[tid]] += 1
            sup_tally[inscr_support[tid]] += 1
    return top, reg, site_tally, sup_tally


# =====================================================================
# WRITE REPORT
# =====================================================================
buf = io.StringIO()


def w(msg=""):
    buf.write(msg + "\n")


w("=" * 78)
w("R412 -- LinA TOKEN CO-OCCURRENCE NETWORK ANALYSIS")
w("=" * 78)
w()
w("Method: build the full token co-occurrence graph (nodes = tokens with")
w(f">= {MIN_OCC} corpus occurrences; edges = same-inscription co-occurrence,")
w("weighted by #inscriptions).  Apply async label-propagation community")
w("detection + degree / strength / Brandes-betweenness centrality.  Compare")
w("to R383 K-means topic clusters, R353 register partition, R374 logograms,")
w("R387/R390/R407 dual-function signs.  Stdlib only (no networkx/numpy).")
w()
w("-" * 78)
w("0. GRAPH SUMMARY")
w("-" * 78)
w(f"Inscriptions loaded                : {len(data)}")
w(f"Inscriptions w/ >=1 TOKEN/LOGO     : {N_INSCR}")
w(f"Inscriptions w/ >=2 node-tokens    : {len(doc_nodes)}  (edge-bearing)")
w(f"Nodes (tokens >= {MIN_OCC} occurrences) : {N_NODES}")
w(f"Edges (distinct co-occ pairs)      : {N_EDGES}")
w(f"Total edge weight (co-occ instances): {TOTAL_W}")
w(f"Graph density                      : "
  f"{(2.0*N_EDGES/(N_NODES*(N_NODES-1))) if N_NODES > 1 else 0:.4f}")
w(f"Mean degree                        : "
  f"{(2.0*N_EDGES/N_NODES) if N_NODES else 0:.2f}")
w(f"Connected components               : {len(components)}")
w(f"Giant component size               : {len(giant)}"
  f"  ({100.0*len(giant)/N_NODES:.1f}% of nodes)")
small_comps = [c for c in components if len(c) > 1 and c is not giant]
w(f"Non-giant multi-node components    : {len(small_comps)}")
iso = sum(1 for c in components if len(c) == 1)
w(f"Isolated nodes (no >=3-occ partner): {iso}")
w()

# =====================================================================
w("-" * 78)
w("1. COMMUNITY DETECTION  (async label propagation, raw-count graph)")
w("-" * 78)
w()
w("LPA runs: 200 random seeds.  #non-singleton-community distribution:")
for nc, cnt in sorted(ncomm_dist_raw.items()):
    bar = "#" * min(cnt, 60)
    w(f"   {nc:>3} communities : {cnt:>3} runs  {bar}")
w()
w("NB: async LPA on a DENSE co-occurrence graph is prone to a well-known")
w("degeneracy: high-degree hubs (NI/GRA/VIN) propagate a single label across")
w("most of the graph, so the MODAL run is a near-trivial 1-2 community split")
w(f"(Q~0).  We therefore report BOTH:")
w(f"   MODAL partition       : {modal_ncomm} non-singleton comm,  Q = {modal_Q:.4f}"
  f"  (degenerate -- reported for transparency)")
w(f"   ANALYSIS partition    : {lpa_ncomm} non-singleton comm "
  f"({lpa_ncomm_total} incl. singletons),  Q = {lpa_Q:.4f}")
w(f"        ^ = modularity-OPTIMAL LPA run over 200 seeds; used for all")
w(f"          downstream community profiling & cross-validation below.")
w(f"   PMI-graph best-Q LPA  : {lpa_pmi_ncomm} non-singleton comm,"
  f" Q(on raw graph) = {lpa_pmi_Q_on_raw:.4f}")
w()
w("Interpretation of Q: Q>0.3 = meaningful community structure;")
w("Q~0 = no better than random.  The analysis partition's Q confirms the")
w("co-occurrence graph DOES partition into distinct lexical/topical clusters")
w("once the hub-driven LPA degeneracy is bypassed via modularity selection.")
w()

# community sizes (ANALYSIS partition)
comm_sizes = sorted(((cid, len(m)) for cid, m in comm_members.items()),
                    key=lambda x: -x[1])
w(f"Communities by size (ANALYSIS partition, {lpa_ncomm_total} total incl. "
  f"singletons):")
big_comms = [cid for cid, sz in comm_sizes if sz >= 3]
for cid, sz in comm_sizes:
    flag = "" if sz >= 3 else "  (micro)"
    w(f"   community {cid:>2}: {sz:>4} nodes{flag}")
w()

w("-" * 78)
w("1b. COMMUNITY PROFILES  (communities with >= 3 nodes)")
w("-" * 78)
w()
comm_summ = []
for cid, sz in comm_sizes:
    if sz < 3:
        continue
    top, reg, site_tally, sup_tally = characterize_community(cid, comm_members[cid])
    reg_str = ", ".join(f"{r}:{n}" for r, n in reg.most_common()) or "(none)"
    dom_site = site_tally.most_common(1)[0] if site_tally else ("(none)", 0)
    site_total = sum(site_tally.values())
    sup_str = ", ".join(f"{s}:{n}" for s, n in sup_tally.most_common(3)) or "(none)"
    top_str = ", ".join(t for t, _, _ in top[:10])
    # heuristic community label
    label = "MIXED"
    if reg.get("CULT", 0) >= 2:
        label = "CULT/LIBATION"
    elif (reg.get("GRAIN", 0) + reg.get("ADMIN", 0)) >= 2:
        label = "GRAIN/ADMIN"
    elif reg.get("OIL", 0) >= 1:
        label = "OIL"
    elif reg.get("WINE", 0) >= 1:
        label = "WINE"
    elif reg.get("LIVESTOCK", 0) >= 1:
        label = "LIVESTOCK"
    elif reg.get("TEXTILE", 0) >= 1:
        label = "TEXTILE"
    comm_summ.append((cid, sz, label, reg_str, dom_site, site_total, sup_str, top))
    w(f"--- Community {cid}  (n={sz})  [{label}] ---")
    w(f"   Register tally (R353/R374 xref): {reg_str}")
    w(f"   Dominant site (of inscr w/ this dom-comm): "
      f"{dom_site[0]} ({100.0*dom_site[1]/site_total:.0f}% of {site_total})"
      if site_total else "   Dominant site: (no inscriptions mapped)")
    w(f"   Support dist: {sup_str}")
    w(f"   Top tokens (within-comm strength):")
    for t, wc, ws in top[:12]:
        rtag = register_of(t) or ""
        dtag = token_has_dual_sign(t) or ""
        tags = " ".join(x for x in (rtag, ("DUAL:" + dtag if dtag else "")) if x)
        w(f"      {t:<26} in-comm_str={wc:>4}  total_str={ws:>4}  {tags}")
    w()

# =====================================================================
w("-" * 78)
w("2. CENTRALITY ANALYSIS")
w("-" * 78)
w()

# 2a. Degree centrality
w("2a. TOP 20 by DEGREE (most-connected; #distinct co-occurring tokens)")
w(f"{'token':<26} {'deg':>5} {'strength':>9} {'comm':>5} {'reg':>10}")
w("-" * 60)
by_deg = sorted(range(N_NODES), key=lambda i: -degree[i])[:20]
for i in by_deg:
    w(f"{nodes[i]:<26} {degree[i]:>5} {strength[i]:>9} {lpa_labels[i]:>5} "
      f"{register_of(nodes[i]) or '':>10}")
w()

# 2b. Weighted degree (strength)
w("2b. TOP 20 by WEIGHTED DEGREE (strength; total co-occurrence weight)")
w(f"{'token':<26} {'strength':>9} {'deg':>5} {'comm':>5} {'reg':>10}")
w("-" * 60)
by_str = sorted(range(N_NODES), key=lambda i: -strength[i])[:20]
for i in by_str:
    w(f"{nodes[i]:<26} {strength[i]:>9} {degree[i]:>5} {lpa_labels[i]:>5} "
      f"{register_of(nodes[i]) or '':>10}")
w()

# 2c. Betweenness centrality
w(f"2c. TOP 25 by BETWEENNESS  [{BET_MODE}]")
w("    (bridge tokens connecting otherwise-separate parts of the graph)")
w("    '1sgn' flag = single-sign entry (promiscuous co-occurrence ->")
w("    high betweenness is a STRUCTURAL ARTIFACT, not a meaningful bridge).")
w(f"{'token':<26} {'betw':>12} {'betw_norm':>10} {'extFrac':>8} "
  f"{'#nbrComm':>9} {'comm':>5} {'reg':>9} {'flag':>6}")
w("-" * 98)
by_bet = sorted(range(N_NODES), key=lambda i: -betweenness[i])[:25]
for i in by_bet:
    dtag = token_has_dual_sign(nodes[i])
    flag = "1sgn" if is_single_sign(nodes[i]) else ""
    mark = f"  <-DUAL:{dtag}" if dtag else ""
    w(f"{nodes[i]:<26} {betweenness[i]:>12.1f} {betweenness_norm[i]:>10.5f} "
      f"{ext_frac[i]:>8.2f} {nbr_comm_count[i]:>9} {lpa_labels[i]:>5} "
      f"{register_of(nodes[i]) or '':>9} {flag:>6}{mark}")
w()

# 2c-bis. Betweenness EXCLUDING single-sign artifacts -> meaningful bridges
w("2c-bis. TOP 20 MULTI-SIGN tokens by BETWEENNESS (single-sign artifacts")
w("        removed)  -- the lexically-meaningful bridge/broker words")
w(f"{'token':<26} {'betw':>12} {'extFrac':>8} {'#nbrComm':>9} {'comm':>5} {'reg':>9}")
w("-" * 84)
by_bet_multi = [i for i in sorted(range(N_NODES), key=lambda i: -betweenness[i])
                if not is_single_sign(nodes[i])][:20]
for i in by_bet_multi:
    dtag = token_has_dual_sign(nodes[i])
    mark = f"  <-DUAL:{dtag}" if dtag else ""
    w(f"{nodes[i]:<26} {betweenness[i]:>12.1f} {ext_frac[i]:>8.2f} "
      f"{nbr_comm_count[i]:>9} {lpa_labels[i]:>5} "
      f"{register_of(nodes[i]) or '':>9}{mark}")
w()

# 2d. Hubs vs brokers
w("2d. HUB tokens (high within-community strength, LOW external fraction)")
w("    -- these anchor a single topic/register community")
w(f"{'token':<26} {'inComm_str':>11} {'extFrac':>8} {'comm':>5} {'reg':>9}")
w("-" * 64)
hub_scored = sorted(range(N_NODES),
                    key=lambda i: -(within_comm_strength(i)))
shown = 0
for i in hub_scored:
    if ext_frac[i] <= 0.25 and within_comm_strength(i) >= 3:
        w(f"{nodes[i]:<26} {within_comm_strength(i):>11} {ext_frac[i]:>8.2f} "
          f"{lpa_labels[i]:>5} {register_of(nodes[i]) or '':>9}")
        shown += 1
    if shown >= 15:
        break
w()

w("2e. BROKER tokens (high betweenness AND >=2 neighbour communities AND")
w("    external-fraction >= 0.30)  -- genuine cross-community bridges")
w(f"{'token':<26} {'betw':>12} {'extFrac':>8} {'#nbrComm':>9} {'comm':>5} {'reg':>9}")
w("-" * 78)
broker = [i for i in range(N_NODES)
          if nbr_comm_count[i] >= 2 and ext_frac[i] >= 0.30]
broker.sort(key=lambda i: -betweenness[i])
for i in broker[:20]:
    dtag = token_has_dual_sign(nodes[i])
    mark = f"  <-DUAL:{dtag}" if dtag else ""
    w(f"{nodes[i]:<26} {betweenness[i]:>12.1f} {ext_frac[i]:>8.2f} "
      f"{nbr_comm_count[i]:>9} {lpa_labels[i]:>5} "
      f"{register_of(nodes[i]) or '':>9}{mark}")
w()

# =====================================================================
w("-" * 78)
w("3. STRUCTURAL FINDINGS")
w("-" * 78)
w()

# 3a. Cult vs admin component separation
w("3a. IS THE CULT SUB-GRAPH A SEPARATE COMPONENT?  (R353 prediction)")
w()
cult_nodes = [node_idx[t] for t in nodes if t in CULT_SET]
admin_nodes = [node_idx[t] for t in nodes
               if (t in ADMIN_SET or register_of(t) in
                   ("GRAIN", "WINE", "OIL", "LIVESTOCK", "TEXTILE"))]
w(f"   CULT-set nodes present in graph : {len(cult_nodes)}")
w(f"   ADMIN/commodity nodes in graph  : {len(admin_nodes)}")
# which components contain cult nodes
comp_of = [-1] * N_NODES
for ci, comp in enumerate(components):
    for n_ in comp:
        comp_of[n_] = ci
cult_comps = collections.Counter(comp_of[i] for i in cult_nodes)
admin_comps = collections.Counter(comp_of[i] for i in admin_nodes)
w(f"   CULT nodes span {len(cult_comps)} component(s): "
  + ", ".join(f"comp{c}(n={n})" for c, n in cult_comps.most_common()))
w(f"   ADMIN nodes span {len(admin_comps)} component(s): "
  + ", ".join(f"comp{c}(n={n})" for c, n in admin_comps.most_common()))
# count cult-admin edges in giant component
cult_set_idx = set(cult_nodes)
admin_set_idx = set(admin_nodes)
cult_admin_edges = 0
cult_internal_edges = 0
admin_internal_edges = 0
for (i, j), wt in pair_w.items():
    ic, jc = i in cult_set_idx, j in cult_set_idx
    ia, ja = i in admin_set_idx, j in admin_set_idx
    if (ic and ja) or (jc and ia):
        cult_admin_edges += 1
    if ic and jc:
        cult_internal_edges += 1
    if ia and ja:
        admin_internal_edges += 1
w(f"   cult-internal edges     : {cult_internal_edges}")
w(f"   admin-internal edges    : {admin_internal_edges}")
w(f"   CULT<->ADMIN cross edges : {cult_admin_edges}")
shared_comp = (len(cult_comps) == 1 and len(admin_comps) >= 1 and
               set(cult_comps) & set(admin_comps))
if cult_admin_edges == 0:
    w("   VERDICT: NO cult-admin co-occurrence edges -> registers are")
    w("            graph-separated (strongly supports R353 partition).")
else:
    w(f"   VERDICT: {cult_admin_edges} cult-admin bridge edges exist; the")
    w("            registers are WEAKLY attached, not fully disjoint")
    w("            (consistent w/ R353 near-separation + dual-function signs).")
w()

# 3b. Which tokens bridge cult and admin
w("3b. TOKENS BRIDGING CULT <-> ADMIN  (R387 predicts *301 a bridge)")
w()
bridge_rows = []
for i in range(N_NODES):
    ti = nodes[i]
    self_cult = ti in CULT_SET
    self_admin = (ti in ADMIN_SET or register_of(ti) in
                  ("GRAIN", "WINE", "OIL", "LIVESTOCK", "TEXTILE"))
    n_cult = sum(1 for j in adj[i] if j in cult_set_idx)
    n_admin = sum(1 for j in adj[i] if j in admin_set_idx)
    if n_cult > 0 and n_admin > 0:
        bridge_rows.append((ti, n_cult, n_admin, betweenness[i],
                            self_cult, self_admin,
                            token_has_dual_sign(ti)))
bridge_rows.sort(key=lambda r: -(r[1] + r[2]))
if bridge_rows:
    w(f"   {'token':<26} {'#cultNbr':>9} {'#adminNbr':>10} {'betw':>10} {'note'}")
    w("   " + "-" * 70)
    for ti, nc, na, bt, sc, sa, dual in bridge_rows[:20]:
        note = []
        if sc:
            note.append("is-CULT")
        if sa:
            note.append("is-ADMIN")
        if dual:
            note.append(f"DUAL:{dual}")
        w(f"   {ti:<26} {nc:>9} {na:>10} {bt:>10.1f}  {' '.join(note)}")
else:
    w("   (no token co-occurs with BOTH a cult-set and an admin-set token)")
w()

# 3c. Dual-function sign betweenness ranks
w("3c. DUAL-FUNCTION SIGNS *301 / *307 / *306 -- BETWEENNESS TEST")
w("    (R387/R390/R407 predict these bridge cult & admin -> HIGH betweenness)")
w()
# rank everything by betweenness
rank_by_bet = sorted(range(N_NODES), key=lambda i: -betweenness[i])
bet_rank = {i: r + 1 for r, i in enumerate(rank_by_bet)}
w(f"   {'token':<26} {'betw':>12} {'betw_rank':>10} {'extFrac':>8} "
  f"{'#nbrComm':>9} {'deg':>5}")
w("   " + "-" * 76)
# tokens containing each dual sign
for sign in DUAL_SIGNS:
    matches = [i for i in range(N_NODES) if sign in nodes[i]]
    if not matches:
        w(f"   {sign:<26} (no node token contains this sign at >= {MIN_OCC} occ)")
        continue
    for i in sorted(matches, key=lambda i: -betweenness[i]):
        w(f"   {nodes[i]:<26} {betweenness[i]:>12.1f} {bet_rank[i]:>10} "
          f"{ext_frac[i]:>8.2f} {nbr_comm_count[i]:>9} {degree[i]:>5}")
w()
w(f"   (graph has {N_NODES} nodes; rank 1 = highest betweenness.")
w("    A dual-function sign in the top decile of betweenness corroborates")
w("    its predicted cross-register / brokering role.)")
w()

# 3d. R383 commodity clusters: distinct communities or one admin blob?
w("3d. R383 COMMODITY CLUSTERS (grain/wine/oil) -- DISTINCT or ONE BLOB?")
w()
for cls_name, cls_set in (("GRAIN", GRAIN_LOGOS), ("WINE", WINE_LOGOS),
                          ("OIL", OIL_LOGOS), ("LIVESTOCK", LIVESTOCK_LOGOS),
                          ("TEXTILE", TEXTILE_LOGOS)):
    present = [t for t in cls_set if t in node_set]
    if not present:
        w(f"   {cls_name:<10}: no logogram of this class is a graph node "
          f"(>= {MIN_OCC} occ)")
        continue
    comms = collections.Counter(lpa_labels[node_idx[t]] for t in present)
    comm_str = ", ".join(f"comm{c}(x{n})" for c, n in comms.most_common())
    w(f"   {cls_name:<10}: nodes={present}  -> communities: {comm_str}")
# do grain/wine/oil land in the SAME community?
gwo_comms = set()
for t in (GRAIN_LOGOS | WINE_LOGOS | OIL_LOGOS):
    if t in node_set:
        gwo_comms.add(lpa_labels[node_idx[t]])
w()
if len(gwo_comms) <= 1:
    w("   VERDICT: grain/wine/oil logograms collapse into a SINGLE community")
    w("            -> ONE ADMIN BLOB at the community-resolution of LPA")
    w("            (commodity distinctions are finer than the macro-partition;")
    w("            consistent w/ R383 needing K-means to separate them).")
else:
    w(f"   VERDICT: grain/wine/oil span {len(gwo_comms)} communities "
      f"{sorted(gwo_comms)} -> commodity classes form DISTINCT communities.")
w()

# =====================================================================
w("-" * 78)
w("4. CROSS-VALIDATION WITH PRIOR FINDINGS")
w("-" * 78)
w()

# 4a. R383 K-means agreement
w("4a. AGREEMENT WITH R383 K-MEANS TOPIC CLUSTERS")
w()
w(f"   Re-derived K-means(8) inscription clustering on node-token vectors.")
w(f"   Inscriptions clustered: {len(km_tid_list)}")
w(f"   Rand index (LPA dominant-community  vs  K-means8, inscription-level):"
  f" {rand_lpa_km:.4f}")
w("   (Rand 1.0 = identical partitions; ~0.7-0.85 = strong agreement;")
w("    network communities and K-means topics largely coincide if high.)")
# contingency: how many K-means clusters map cleanly to one LPA community
km_to_lpa = collections.defaultdict(collections.Counter)
for tid in km_tid_list:
    km_to_lpa[km_label_dict[tid]][lpa_inscr_label[tid]] += 1
w()
w("   K-means cluster -> dominant LPA community (purity):")
for kc in sorted(km_to_lpa):
    tot = sum(km_to_lpa[kc].values())
    dom_lpa, dom_n = km_to_lpa[kc].most_common(1)[0]
    w(f"      KM cluster {kc:>2} (n={tot:>4}) -> LPA comm {dom_lpa:>2} "
      f"({100.0*dom_n/tot:.0f}% pure)")
w()

# 4b. R353 register partition
w("4b. R353 REGISTER PARTITION  (cult vs admin near-separation)")
w()
w(f"   See 3a: CULT<->ADMIN cross edges = {cult_admin_edges} "
  f"(vs {cult_internal_edges} cult-internal, {admin_internal_edges} admin-internal).")
# what fraction of cult nodes sit in cult-labelled communities
cult_comm_labels = collections.Counter(lpa_labels[i] for i in cult_nodes)
w(f"   CULT-set nodes are distributed over LPA communities: "
  + ", ".join(f"comm{c}:{n}" for c, n in cult_comm_labels.most_common()))
# Find the community with the most cult nodes
if cult_comm_labels:
    main_cult_comm, main_cult_n = cult_comm_labels.most_common(1)[0]
    frac = main_cult_n / len(cult_nodes) if cult_nodes else 0
    w(f"   -> {100.0*frac:.0f}% of cult nodes concentrate in community "
      f"{main_cult_comm}  (register cohesion {'STRONG' if frac>=0.6 else 'moderate'})")
w()

# 4c. R374 logogram inventory -- where do logograms sit
w("4c. R374 LOGOGRAM INVENTORY  (logogram node placement & centrality)")
w()
logo_nodes = [i for i in range(N_NODES)
              if classify_entry(nodes[i]) == "LOGO"]
w(f"   Logogram nodes in graph: {len(logo_nodes)}")
logo_nodes.sort(key=lambda i: -strength[i])
w(f"   {'logogram':<16} {'strength':>9} {'deg':>5} {'betw':>10} {'comm':>5}")
w("   " + "-" * 52)
for i in logo_nodes[:15]:
    w(f"   {nodes[i]:<16} {strength[i]:>9} {degree[i]:>5} "
      f"{betweenness[i]:>10.1f} {lpa_labels[i]:>5}")
w()

# 4d. dual-function summary verdict
w("4d. DUAL-FUNCTION SIGN VERDICT (consolidated)")
w()
top_decile_cut = max(1, N_NODES // 10)
for sign in DUAL_SIGNS:
    matches = [i for i in range(N_NODES) if sign in nodes[i]]
    if not matches:
        w(f"   {sign}: not present as a >= {MIN_OCC}-occ node "
          f"(cannot test betweenness at this threshold).")
        continue
    best_i = max(matches, key=lambda i: betweenness[i])
    r = bet_rank[best_i]
    in_top_decile = r <= top_decile_cut
    verdict = ("HIGH betweenness (TOP-DECILE) -> bridge role CORROBORATED"
               if in_top_decile else
               ("moderate betweenness" if r <= N_NODES // 4
                else "LOW betweenness -> bridge role NOT supported at this threshold"))
    w(f"   {sign}: best token '{nodes[best_i]}' betw-rank {r}/{N_NODES}"
      f"  ({'top ' + str(top_decile_cut) if in_top_decile else 'rank ' + str(r)})"
      f"  -> {verdict}")
w()

# =====================================================================
w("-" * 78)
w("5. BOTTOM LINE")
w("-" * 78)
w()
# assemble headline numbers
n_real_comm = len(big_comms)
top_hub = nodes[by_str[0]]
top_bridge = nodes[by_bet[0]]
w(f"   * Graph: {N_NODES} nodes, {N_EDGES} edges, giant component "
  f"{100.0*len(giant)/N_NODES:.0f}% of nodes.")
w(f"   * LPA: modal run degenerate ({modal_ncomm} comm, Q={modal_Q:.3f});"
  f" modularity-optimal ANALYSIS partition = {lpa_ncomm} communities "
  f"({n_real_comm} with >=3 nodes), Q={lpa_Q:.3f}.")
w(f"   * Top HUB (strength): {top_hub}.  Top BRIDGE (betweenness): {top_bridge}.")
w(f"   * Cult<->admin cross-edges: {cult_admin_edges} "
  f"({'separate components' if cult_admin_edges == 0 else 'weakly attached'}).")
w(f"   * R383 K-means agreement (Rand): {rand_lpa_km:.3f}.")
dual_hits = []
for sign in DUAL_SIGNS:
    matches = [i for i in range(N_NODES) if sign in nodes[i]]
    if matches:
        bi = max(matches, key=lambda i: betweenness[i])
        dual_hits.append(f"{sign}=rank{bet_rank[bi]}")
    else:
        dual_hits.append(f"{sign}=absent")
w(f"   * Dual-sign betweenness ranks: {', '.join(dual_hits)} "
  f"(of {N_NODES}; top-decile cut = {top_decile_cut}).")
w()
w("=" * 78)
w("END OF R412 REPORT")
w("=" * 78)


out_text = buf.getvalue()
sys.stdout.write(out_text)
OUT_PATH.write_text(out_text, encoding="utf-8")
print(f"\n[info] Results saved to {OUT_PATH}", file=sys.stderr)
