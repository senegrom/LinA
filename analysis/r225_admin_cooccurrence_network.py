"""
R225: Admin token co-occurrence network analysis.

Goal: Even if individual Linear A admin tokens are phonetically opaque, their
co-occurrence patterns across tablets may segregate them into semantic-functional
clusters (quantity terms vs. personal names vs. commodities vs. place names).

Algorithm:
  1. Tokenise each tablet's transliteratedWords stream.
  2. Build co-occurrence matrix over the top-30 admin tokens.
  3. Compute Pointwise Mutual Information (PMI) per pair.
  4. Convert to distance (d = 1 - normalised_PMI) and run agglomerative
     average-linkage hierarchical clustering (stdlib).
  5. Map each token's cluster to a semantic anchor (KU-RO/KI-RO = quantity,
     KU-PA3-NU/MA-DI = personnel, OLIV/GRA/VIN logograms = commodity,
     PA-I-TO/KU-DO-NI = place) and inferred functional role per unknown token.
  6. Sanity caveats about small-N stability.

Stdlib-only.  Reads inscriptions.json + comprehensive_glossary_results.txt.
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
GLOSSARY = ROOT / "analysis" / "comprehensive_glossary_results.txt"
OUT = ROOT / "analysis" / "r225_admin_cooccurrence_network_results.txt"

# ---------------------------------------------------------------------------
# 1. Load and tokenise
# ---------------------------------------------------------------------------
with INSCRIPTIONS.open(encoding="utf-8") as fh:
    raw = json.load(fh)


def is_number(tok: str) -> bool:
    """Numeric counters (Arabic digits in the dataset)."""
    return bool(re.fullmatch(r"\d+", tok))


def is_separator(tok: str) -> bool:
    return tok in {"\n", "·"} or tok == ""


# Common Linear A logograms we want to keep visible as commodity anchors.
LOGOGRAM_PATTERN = re.compile(
    r"^(?:OLE|GRA|VIN|VIR|FIC|MUL|EQU|CYP|OLIV|TELA|VINUM|BOS|SUS|ZE|TI|AB)"
)


def normalise(tok: str) -> str | None:
    """Return canonical token form or None to discard."""
    if not isinstance(tok, str):
        return None
    t = tok.strip()
    if not t or is_separator(t):
        return None
    # word separator dot (𐄁) and bracket
    if t in {"𐄁", "[", "]", "(", ")"}:
        return None
    if is_number(t):
        return "NUM"  # collapse all numerals to a single "NUM" class
    # subscript-2 / subscript-3 normalisation for cross-tablet matching
    t = t.replace("₂", "2").replace("₃", "3").replace("RA₂", "RA2").replace("RA₃", "RA3").replace("PA₃", "PA3")
    # commodity logograms collapsed to family
    if LOGOGRAM_PATTERN.match(t):
        # Family: OLE+U / OLE+A → OLE; GRA+X → GRA; VINa → VIN
        fam = re.match(r"^([A-Z]+)", t).group(1)
        return f"{fam}*"
    return t


tablet_tokens: dict[str, list[str]] = {}
for tname, rec in raw.items():
    twords = rec.get("transliteratedWords") or []
    toks = [normalise(t) for t in twords]
    toks = [t for t in toks if t is not None]
    if toks:
        tablet_tokens[tname] = toks

# ---------------------------------------------------------------------------
# 2. Frequency and top-30 admin token selection
# ---------------------------------------------------------------------------
freq = Counter()
for toks in tablet_tokens.values():
    freq.update(set(toks))  # document frequency

# Drop pure-numeric class from "admin token" focus list but keep it as context.
focus_pool = [t for t in freq if t != "NUM"]
focus_pool.sort(key=lambda t: (-freq[t], t))

# Always seed: anchor tokens from the brief (if present in data).
SEED_ANCHORS = [
    "KU-RO", "KI-RO", "A-DU", "JE-DI", "SA-RA2",
    "KU-PA3-NU", "MA-DI", "DA-RE", "PA-JA-RE", "DA-RI-DA", "KI-DA-RO", "SA-RU",
    "PA-I-TO", "KU-DO-NI", "KU-NI-SU", "SU-KI-RI-TA", "SE-TO-I-JA",
    "OLE*", "GRA*", "VIN*", "VIR*", "FIC*",
    "DA-QE-RA", "MA-KA-RI-TE", "PI-TA-KA-SE", "KA-U-DE-TA", "*21F-TU-NE",
]

selected: list[str] = []
seen = set()
for t in SEED_ANCHORS:
    if t in freq and t not in seen:
        selected.append(t)
        seen.add(t)
# top up to ~30 by document frequency
for t in focus_pool:
    if len(selected) >= 30:
        break
    if t not in seen:
        selected.append(t)
        seen.add(t)

# ---------------------------------------------------------------------------
# 3. Co-occurrence + PMI
# ---------------------------------------------------------------------------
N = len(tablet_tokens)
pair = defaultdict(int)
solo = Counter()
for toks in tablet_tokens.values():
    s = set(toks) & set(selected)
    for a in s:
        solo[a] += 1
        for b in s:
            if a < b:
                pair[(a, b)] += 1


def pmi(a: str, b: str) -> float:
    nij = pair.get((min(a, b), max(a, b)), 0)
    ni = solo.get(a, 0)
    nj = solo.get(b, 0)
    if nij == 0 or ni == 0 or nj == 0:
        return float("-inf")
    p_ij = nij / N
    p_i = ni / N
    p_j = nj / N
    return math.log2(p_ij / (p_i * p_j))


def npmi(a: str, b: str) -> float:
    """Normalised PMI ∈ [-1, +1].  Returns 0 for no co-occurrence."""
    nij = pair.get((min(a, b), max(a, b)), 0)
    if nij == 0:
        return 0.0
    p_ij = nij / N
    raw = pmi(a, b)
    if raw == float("-inf"):
        return 0.0
    denom = -math.log2(p_ij)
    if denom == 0:
        return 0.0
    return raw / denom


# distance matrix (lower = closer / more associated)
def dist(a: str, b: str) -> float:
    if a == b:
        return 0.0
    return 1.0 - max(0.0, npmi(a, b))  # clip negatives to 0 → max distance 1


# ---------------------------------------------------------------------------
# 4. Agglomerative average-linkage clustering (stdlib)
# ---------------------------------------------------------------------------
def cluster(tokens: list[str], threshold: float = 0.85) -> list[list[str]]:
    """Average-linkage agglomerative clustering.

    Stop when the minimum inter-cluster distance exceeds `threshold`.
    """
    clusters = [[t] for t in tokens]
    # cache pairwise distances
    while len(clusters) > 1:
        best = (float("inf"), -1, -1)
        for i in range(len(clusters)):
            for j in range(i + 1, len(clusters)):
                d = sum(dist(a, b) for a in clusters[i] for b in clusters[j]) / (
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


def linkage_tree(tokens: list[str]):
    """Build a binary merge tree with merge heights for ASCII dendrogram."""
    nodes: list = [{"label": t, "members": [t], "children": None, "h": 0.0} for t in tokens]
    while len(nodes) > 1:
        best = (float("inf"), -1, -1)
        for i in range(len(nodes)):
            for j in range(i + 1, len(nodes)):
                d = sum(dist(a, b) for a in nodes[i]["members"] for b in nodes[j]["members"]) / (
                    len(nodes[i]["members"]) * len(nodes[j]["members"])
                )
                if d < best[0]:
                    best = (d, i, j)
        h, i, j = best
        merged = {
            "label": f"({nodes[i]['label']}+{nodes[j]['label']})",
            "members": nodes[i]["members"] + nodes[j]["members"],
            "children": (nodes[i], nodes[j]),
            "h": h,
        }
        del nodes[j]
        nodes[i] = merged
    return nodes[0]


def ascii_dendrogram(root) -> list[str]:
    """Render the merge tree as an indented ASCII tree."""
    lines: list[str] = []

    def walk(node, depth: int = 0):
        if node["children"] is None:
            lines.append(f"{'  ' * depth}- {node['label']}")
        else:
            lines.append(f"{'  ' * depth}+ merge @ d={node['h']:.3f}  (n={len(node['members'])})")
            for c in node["children"]:
                walk(c, depth + 1)

    walk(root)
    return lines


# ---------------------------------------------------------------------------
# 5. Anchor-based semantic labelling
# ---------------------------------------------------------------------------
ANCHORS = {
    "quantity":   {"KU-RO", "KI-RO", "PO-TO-KU-RO"},
    "commodity":  {"OLE*", "GRA*", "VIN*", "FIC*", "TELA*"},
    "personnel":  {"KU-PA3-NU", "MA-DI", "DA-RE", "PA-JA-RE", "DA-RI-DA",
                   "KI-DA-RO", "SA-RU", "VIR*"},
    "place":      {"PA-I-TO", "KU-DO-NI", "KU-NI-SU", "SU-KI-RI-TA", "SE-TO-I-JA"},
    "header":     {"A-DU", "JE-DI", "DA-QE-RA", "PI-TA-KA-SE", "KA-U-DE-TA",
                   "MA-KA-RI-TE", "*21F-TU-NE", "SA-RA2"},
}


def label_cluster(members: list[str]) -> tuple[str, dict[str, int]]:
    score: dict[str, int] = {k: 0 for k in ANCHORS}
    for m in members:
        for k, s in ANCHORS.items():
            if m in s:
                score[k] += 1
    best = max(score.items(), key=lambda kv: kv[1])
    if best[1] == 0:
        return ("unanchored", score)
    return (best[0], score)


# ---------------------------------------------------------------------------
# 6. Glossary status lookup (for verdict per unknown token)
# ---------------------------------------------------------------------------
def glossary_status(token: str) -> str:
    """Coarse tier from comprehensive glossary."""
    if not GLOSSARY.exists():
        return "unknown"
    txt = GLOSSARY.read_text(encoding="utf-8", errors="ignore")
    tiers = {"Confirmed": None, "High": None, "Moderate": None,
             "Speculative": None, "Functional": None}
    cur = None
    for line in txt.splitlines():
        for k in tiers:
            if f"TIER: {k.upper()}" in line:
                cur = k
                break
        if cur is None:
            continue
        stripped = line.strip()
        if stripped.startswith(token + " ") or stripped == token or stripped.startswith(token + "\t"):
            return cur
    return "unattested-in-glossary"


# ---------------------------------------------------------------------------
# 7. Run
# ---------------------------------------------------------------------------
clusters = cluster(selected, threshold=0.92)
tree = linkage_tree(selected)
dendro = ascii_dendrogram(tree)

# token -> cluster index
token_cluster: dict[str, int] = {}
for ci, c in enumerate(clusters):
    for t in c:
        token_cluster[t] = ci

# ---------------------------------------------------------------------------
# 8. Output
# ---------------------------------------------------------------------------
lines: list[str] = []
W = "=" * 78

lines.append(W)
lines.append("R225  ADMIN TOKEN CO-OCCURRENCE NETWORK")
lines.append(W)
lines.append("")
lines.append(f"Tablets considered:        {N}")
lines.append(f"Tokens in selection:       {len(selected)}")
lines.append(f"Clustering threshold:      d <= 0.92  (npmi >= 0.08)")
lines.append(f"Linkage:                   average")
lines.append("")
lines.append("Selection (by document frequency):")
for t in selected:
    lines.append(f"   {t:<14} df={solo.get(t, 0):3d}   total_df={freq[t]:3d}")
lines.append("")

# --- PMI table ---
lines.append(W)
lines.append("PMI / NPMI TABLE  (pairs with |npmi| >= 0.10, sorted by npmi desc)")
lines.append(W)
lines.append(f"{'A':<14} {'B':<14}  {'co':>4} {'na':>4} {'nb':>4}   {'pmi':>7}  {'npmi':>6}")
pairs_scored = []
for i, a in enumerate(selected):
    for b in selected[i + 1:]:
        nij = pair.get((min(a, b), max(a, b)), 0)
        if nij == 0:
            continue
        n_p = npmi(a, b)
        n_r = pmi(a, b)
        if abs(n_p) >= 0.10:
            pairs_scored.append((a, b, nij, solo[a], solo[b], n_r, n_p))
pairs_scored.sort(key=lambda r: -r[6])
for a, b, co, na, nb, pm, np_ in pairs_scored[:80]:
    lines.append(f"{a:<14} {b:<14}  {co:>4} {na:>4} {nb:>4}   {pm:>7.2f}  {np_:>6.2f}")
if len(pairs_scored) > 80:
    lines.append(f"... ({len(pairs_scored) - 80} more pairs trimmed)")
lines.append("")

# --- Dendrogram ---
lines.append(W)
lines.append("DENDROGRAM  (average-linkage, distance = 1 - npmi)")
lines.append(W)
lines.extend(dendro)
lines.append("")

# --- Cluster assignments ---
lines.append(W)
lines.append("CLUSTERS  (threshold d <= 0.92)")
lines.append(W)
for ci, c in enumerate(clusters):
    label, score = label_cluster(c)
    lines.append(f"\nCluster {ci}   anchor-label = {label}")
    score_str = ", ".join(f"{k}:{v}" for k, v in score.items() if v)
    if score_str:
        lines.append(f"   anchor support: {score_str}")
    for m in sorted(c):
        st = glossary_status(m)
        lines.append(f"   - {m:<14}  df={solo.get(m, 0):3d}   glossary={st}")
lines.append("")

# --- Per-token functional inference ---
lines.append(W)
lines.append("FUNCTIONAL INFERENCE PER TOKEN")
lines.append(W)
lines.append(f"{'token':<14} {'cluster':>3} {'inferred':<12} {'glossary':<24}")
for t in selected:
    ci = token_cluster.get(t, -1)
    if ci < 0:
        lab = "n/a"
    else:
        lab, _ = label_cluster(clusters[ci])
    st = glossary_status(t)
    lines.append(f"{t:<14} {ci:>3} {lab:<12} {st:<24}")
lines.append("")

# --- Verdict ---
lines.append(W)
lines.append("VERDICT")
lines.append(W)
n_clusters = len(clusters)
labelled = [label_cluster(c)[0] for c in clusters]
labelled_anchored = [l for l in labelled if l != "unanchored"]
mixed_anchor = 0
for c in clusters:
    _, sc = label_cluster(c)
    if sum(1 for v in sc.values() if v > 0) >= 2:
        mixed_anchor += 1
pure = sum(1 for c in clusters if sum(1 for v in label_cluster(c)[1].values() if v > 0) == 1)
unknown_inferred = sum(
    1
    for t in selected
    if glossary_status(t) in {"Functional", "unattested-in-glossary"}
    and label_cluster(clusters[token_cluster[t]])[0] != "unanchored"
)
lines.append(f"  Total clusters:                  {n_clusters}")
lines.append(f"  Anchored clusters:               {len(labelled_anchored)}")
lines.append(f"  Single-anchor (pure) clusters:   {pure}")
lines.append(f"  Mixed-anchor clusters:           {mixed_anchor}")
lines.append(f"  Unknown tokens with inferred fn: {unknown_inferred}")
lines.append("")
if pure >= 2 and unknown_inferred >= 3:
    lines.append("  Conclusion: PARTIAL SUPPORT")
    lines.append("    Co-occurrence does separate at least 2 anchor categories,")
    lines.append("    and >=3 opaque tokens are placed in single-anchor clusters.")
    lines.append("    Decipherment-free functional labelling is feasible for those tokens.")
elif n_clusters <= 2:
    lines.append("  Conclusion: NEGATIVE")
    lines.append("    Network collapses into 1-2 mega-clusters; PMI signal is too")
    lines.append("    weak at this N to separate semantic categories.")
else:
    lines.append("  Conclusion: WEAK / NOISY")
    lines.append("    Mixed-anchor clusters dominate; clustering is unstable at this N.")
lines.append("")
lines.append("Caveats:")
lines.append("  * N = {} tablets is small; many pair counts < 5, PMI is noisy.".format(N))
lines.append("  * Place names rarely co-occur with each other (one tablet per district),")
lines.append("    so the 'place' anchor often distributes across multiple clusters.")
lines.append("  * NUM was collapsed; numerical signs are present on essentially every")
lines.append("    admin tablet so they provide little discriminative signal.")
lines.append("  * Logogram families (OLE*, GRA*, ...) collapse OLE+U / OLE+A subtypes.")
lines.append("  * Average-linkage with a hard threshold is one of several reasonable")
lines.append("    cluster definitions; ward/complete linkage might draw different lines.")
lines.append("")
lines.append("Inputs: inscriptions.json, comprehensive_glossary_results.txt")
lines.append("Method: doc-level co-occurrence -> NPMI -> agglomerative avg-linkage")
lines.append(W)

OUT.write_text("\n".join(lines), encoding="utf-8")
print(f"Wrote {OUT}")
print(f"N tablets: {N}  selected tokens: {len(selected)}  clusters: {len(clusters)}")
