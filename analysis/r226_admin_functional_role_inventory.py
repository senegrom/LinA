"""
R226: Comprehensive functional-role inventory for the top-80 Linear A admin tokens.

Extends R225 (which clustered the top-30 admin tokens) to the top-80 by document
frequency. For each token, compute:
   * cluster assignment (agglomerative average-linkage on NPMI distance)
   * inferred functional role (personnel / commodity / quantity / place / header /
     unanchored)
   * confidence score, based on (a) cluster purity, (b) token's max-NPMI to an
     anchor, (c) document frequency robustness.

This is structural inference: we never read the signs.  The question is whether
the network alone separates admin functions, and how far that goes with N ~ 1700
tablets.

Stdlib only.  Reads inscriptions.json + comprehensive_glossary_results.txt +
R225 result file (for reference / continuity).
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
R225_OUT = ROOT / "analysis" / "r225_admin_cooccurrence_network_results.txt"
OUT = ROOT / "analysis" / "r226_admin_functional_role_inventory_results.txt"

# ---------------------------------------------------------------------------
# 1. Load and tokenise tablets
# ---------------------------------------------------------------------------
with INSCRIPTIONS.open(encoding="utf-8") as fh:
    raw = json.load(fh)


def is_number(tok: str) -> bool:
    return bool(re.fullmatch(r"\d+", tok))


def is_separator(tok: str) -> bool:
    return tok in {"\n", "·"} or tok == ""


# Collapse logogram families to FAMILY*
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


tablet_tokens: dict[str, list[str]] = {}
for tname, rec in raw.items():
    twords = rec.get("transliteratedWords") or []
    toks = [normalise(t) for t in twords]
    toks = [t for t in toks if t is not None]
    if toks:
        tablet_tokens[tname] = toks

N = len(tablet_tokens)

# ---------------------------------------------------------------------------
# 2. Document-frequency frequency table, exclude NUM, select top-80
# ---------------------------------------------------------------------------
df = Counter()
for toks in tablet_tokens.values():
    df.update(set(toks))

# Tokens we always want to keep (anchors + R225 selection)
SEED_ANCHORS = [
    # quantity / total
    "KU-RO", "KI-RO", "PO-TO-KU-RO",
    # headers (per glossary)
    "A-DU", "JE-DI", "SA-RA2", "DA-QE-RA", "PI-TA-KA-SE", "KA-U-DE-TA",
    "MA-KA-RI-TE", "*21F-TU-NE",
    # personnel
    "KU-PA3-NU", "MA-DI", "DA-RE", "PA-JA-RE", "DA-RI-DA",
    "KI-DA-RO", "SA-RU",
    # places
    "PA-I-TO", "KU-DO-NI", "KU-NI-SU", "SU-KI-RI-TA", "SE-TO-I-JA",
    # commodity families
    "OLE*", "GRA*", "VIN*", "VIR*", "FIC*", "TELA*", "MUL*", "OLIV*",
    "BOS*", "SUS*", "EQU*", "CYP*", "ZE*", "TI*", "AB*",
]

# Restrict candidate pool to "admin tokens" = tokens whose document
# frequency >= 2 and that are not pure-numeric.  We don't want to over-claim
# hapaxes.
pool = [t for t, c in df.items() if t != "NUM" and c >= 2]
pool.sort(key=lambda t: (-df[t], t))

selected: list[str] = []
seen: set[str] = set()
for t in SEED_ANCHORS:
    if t in df and t not in seen:
        selected.append(t)
        seen.add(t)
TARGET = 80
for t in pool:
    if len(selected) >= TARGET:
        break
    if t not in seen:
        selected.append(t)
        seen.add(t)

# ---------------------------------------------------------------------------
# 3. Co-occurrence + NPMI
# ---------------------------------------------------------------------------
pair = defaultdict(int)
solo = Counter()
sel_set = set(selected)
for toks in tablet_tokens.values():
    s = set(toks) & sel_set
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
    return math.log2((nij / N) / ((ni / N) * (nj / N)))


def npmi(a: str, b: str) -> float:
    nij = pair.get((min(a, b), max(a, b)), 0)
    if nij == 0:
        return 0.0
    raw_pmi = pmi(a, b)
    if raw_pmi == float("-inf"):
        return 0.0
    p_ij = nij / N
    denom = -math.log2(p_ij)
    if denom == 0:
        return 0.0
    return raw_pmi / denom


def dist(a: str, b: str) -> float:
    if a == b:
        return 0.0
    return 1.0 - max(0.0, npmi(a, b))

# Pre-compute pairwise distances (80x80 is small enough to cache)
D: dict[tuple[str, str], float] = {}
for i, a in enumerate(selected):
    for b in selected[i + 1:]:
        D[(a, b)] = dist(a, b)


def d_lookup(a: str, b: str) -> float:
    if a == b:
        return 0.0
    if a < b:
        return D.get((a, b), 1.0)
    return D.get((b, a), 1.0)


# ---------------------------------------------------------------------------
# 4. Agglomerative average-linkage clustering
# ---------------------------------------------------------------------------
def cluster(tokens: list[str], threshold: float = 0.92) -> list[list[str]]:
    clusters = [[t] for t in tokens]
    while len(clusters) > 1:
        best = (float("inf"), -1, -1)
        for i in range(len(clusters)):
            for j in range(i + 1, len(clusters)):
                ci, cj = clusters[i], clusters[j]
                total = 0.0
                for a in ci:
                    for b in cj:
                        total += d_lookup(a, b)
                d = total / (len(ci) * len(cj))
                if d < best[0]:
                    best = (d, i, j)
        if best[0] > threshold:
            break
        _, i, j = best
        clusters[i] = clusters[i] + clusters[j]
        del clusters[j]
    return clusters


# ---------------------------------------------------------------------------
# 5. Anchor definitions
# ---------------------------------------------------------------------------
ANCHORS: dict[str, set[str]] = {
    "quantity":   {"KU-RO", "KI-RO", "PO-TO-KU-RO"},
    "commodity":  {"OLE*", "GRA*", "VIN*", "FIC*", "TELA*", "MUL*", "OLIV*",
                   "BOS*", "SUS*", "EQU*", "CYP*", "ZE*", "TI*", "AB*"},
    "personnel":  {"KU-PA3-NU", "MA-DI", "DA-RE", "PA-JA-RE", "DA-RI-DA",
                   "KI-DA-RO", "SA-RU", "VIR*"},
    "place":      {"PA-I-TO", "KU-DO-NI", "KU-NI-SU", "SU-KI-RI-TA",
                   "SE-TO-I-JA"},
    "header":     {"A-DU", "JE-DI", "DA-QE-RA", "PI-TA-KA-SE", "KA-U-DE-TA",
                   "MA-KA-RI-TE", "*21F-TU-NE", "SA-RA2"},
}


def cluster_anchor_score(members: list[str]) -> tuple[str, dict[str, int]]:
    score = {k: 0 for k in ANCHORS}
    for m in members:
        for k, s in ANCHORS.items():
            if m in s:
                score[k] += 1
    nonzero = {k: v for k, v in score.items() if v > 0}
    if not nonzero:
        return "unanchored", score
    best = max(nonzero.items(), key=lambda kv: kv[1])
    return best[0], score


def max_npmi_to_anchor_class(t: str, cls: str) -> float:
    best = 0.0
    for a in ANCHORS[cls]:
        if a == t or a not in sel_set:
            continue
        v = npmi(t, a)
        if v > best:
            best = v
    return best


def token_best_anchor(t: str) -> tuple[str, float]:
    """Return (best-anchor-class, max-npmi to that class)."""
    if not isinstance(t, str):
        return "unanchored", 0.0
    # If token IS an anchor, return its own class
    for k, s in ANCHORS.items():
        if t in s:
            return k, 1.0  # self-membership = certainty
    best_cls, best_val = "unanchored", 0.0
    for k in ANCHORS:
        v = max_npmi_to_anchor_class(t, k)
        if v > best_val:
            best_val = v
            best_cls = k
    return best_cls, best_val


# ---------------------------------------------------------------------------
# 6. Glossary status
# ---------------------------------------------------------------------------
GLOSSARY_TEXT = GLOSSARY.read_text(encoding="utf-8", errors="ignore") if GLOSSARY.exists() else ""


def glossary_status(token: str) -> tuple[str, str]:
    """(tier, gloss-meaning) for a token."""
    if not GLOSSARY_TEXT:
        return "unknown", ""
    tiers = ["CONFIRMED", "HIGH", "MODERATE", "SPECULATIVE", "FUNCTIONAL"]
    cur = None
    for line in GLOSSARY_TEXT.splitlines():
        upper = line.upper()
        for k in tiers:
            if f"TIER: {k}" in upper:
                cur = k
                break
        if cur is None:
            continue
        stripped = line.strip()
        if stripped.startswith(token + " ") or stripped == token or stripped.startswith(token + "\t"):
            # Pull meaning column heuristically
            parts = re.split(r"\s{2,}", stripped, maxsplit=2)
            meaning = parts[1] if len(parts) >= 2 else ""
            return cur.title(), meaning
    return "unattested-in-glossary", ""


# ---------------------------------------------------------------------------
# 7. Build per-token inventory
# ---------------------------------------------------------------------------
clusters = cluster(selected, threshold=0.92)
token_cluster: dict[str, int] = {}
for ci, c in enumerate(clusters):
    for t in c:
        token_cluster[t] = ci


def confidence(t: str, cluster_label: str, best_npmi: float, df_t: int) -> str:
    """
    Confidence heuristic:
       high  : token is an anchor itself, OR cluster_label != unanchored AND
               best_npmi >= 0.30 AND df >= 3
       med   : cluster_label != unanchored AND best_npmi >= 0.15
       low   : cluster_label != unanchored AND best_npmi >= 0.05
       none  : otherwise
    """
    for s in ANCHORS.values():
        if t in s:
            return "high"
    if cluster_label == "unanchored":
        if best_npmi >= 0.15:
            return "low"
        return "none"
    if best_npmi >= 0.30 and df_t >= 3:
        return "high"
    if best_npmi >= 0.15:
        return "med"
    if best_npmi >= 0.05:
        return "low"
    return "none"


token_inventory: list[dict] = []
for t in selected:
    ci = token_cluster.get(t, -1)
    members = clusters[ci] if ci >= 0 else [t]
    cluster_label, cluster_scores = cluster_anchor_score(members)
    best_cls, best_val = token_best_anchor(t)
    role = cluster_label if cluster_label != "unanchored" else best_cls
    df_t = solo.get(t, 0)
    conf = confidence(t, cluster_label, best_val, df_t)
    tier, meaning = glossary_status(t)
    is_anchor = any(t in s for s in ANCHORS.values())
    token_inventory.append({
        "token": t,
        "df": df_t,
        "cluster_id": ci,
        "cluster_label": cluster_label,
        "cluster_scores": cluster_scores,
        "best_anchor_class": best_cls,
        "best_anchor_npmi": best_val,
        "role": role,
        "confidence": conf,
        "is_anchor": is_anchor,
        "tier": tier,
        "meaning": meaning,
    })

# ---------------------------------------------------------------------------
# 8. Output
# ---------------------------------------------------------------------------
lines: list[str] = []
W = "=" * 78
lines.append(W)
lines.append("R226  ADMIN FUNCTIONAL-ROLE INVENTORY  (top-80 admin tokens)")
lines.append(W)
lines.append("")
lines.append(f"Tablets considered:        {N}")
lines.append(f"Selected admin tokens:     {len(selected)}")
lines.append(f"Clustering threshold:      d <= 0.92  (npmi >= 0.08)")
lines.append(f"Linkage:                   average")
lines.append(f"NPMI distance cache size:  {len(D)}")
lines.append("")
lines.append("Anchors used:")
for k, s in ANCHORS.items():
    present = sorted(x for x in s if x in sel_set)
    lines.append(f"   {k:<10}  ({len(present)} present)  {', '.join(present)}")
lines.append("")

# --- selection list ---
lines.append(W)
lines.append("TOKEN SELECTION  (sorted by document frequency)")
lines.append(W)
ranked = sorted(token_inventory, key=lambda r: (-r["df"], r["token"]))
for i, r in enumerate(ranked, 1):
    flag = "*" if r["is_anchor"] else " "
    lines.append(f" {i:3d}.{flag} {r['token']:<16} df={r['df']:3d}  "
                 f"tier={r['tier']:<22}  ")
lines.append("")

# --- top NPMI pairs (for inspection) ---
lines.append(W)
lines.append("TOP NPMI PAIRS  (|npmi| >= 0.10, sorted desc, top 60)")
lines.append(W)
pairs_scored = []
for i, a in enumerate(selected):
    for b in selected[i + 1:]:
        nij = pair.get((a, b), 0)
        if nij == 0:
            continue
        n_p = npmi(a, b)
        if abs(n_p) >= 0.10:
            pairs_scored.append((a, b, nij, solo[a], solo[b], pmi(a, b), n_p))
pairs_scored.sort(key=lambda r: -r[6])
lines.append(f"{'A':<16} {'B':<16}  {'co':>4} {'na':>4} {'nb':>4}   {'pmi':>7}  {'npmi':>6}")
for a, b, co, na, nb, pm, np_ in pairs_scored[:60]:
    lines.append(f"{a:<16} {b:<16}  {co:>4} {na:>4} {nb:>4}   {pm:>7.2f}  {np_:>6.2f}")
lines.append(f"... ({max(0, len(pairs_scored) - 60)} more |npmi|>=0.10 pairs not shown)")
lines.append("")

# --- clusters ---
lines.append(W)
lines.append(f"CLUSTERS  ({len(clusters)} clusters, threshold d <= 0.92)")
lines.append(W)
for ci, c in enumerate(clusters):
    label, score = cluster_anchor_score(c)
    nonzero = {k: v for k, v in score.items() if v > 0}
    lines.append(f"\nCluster {ci}   anchor-label = {label}   "
                 f"size={len(c)}")
    if nonzero:
        anchor_str = ", ".join(f"{k}:{v}" for k, v in nonzero.items())
        lines.append(f"   anchor support: {anchor_str}")
    for m in sorted(c):
        is_a = " *" if any(m in s for s in ANCHORS.values()) else "  "
        tier, mean = glossary_status(m)
        lines.append(f"   - {m:<16}{is_a} df={solo.get(m, 0):3d}  "
                     f"tier={tier:<22}")
lines.append("")

# --- per-token inventory table ---
lines.append(W)
lines.append("FUNCTIONAL-ROLE INVENTORY  (per token)")
lines.append(W)
lines.append(f"{'token':<16} {'df':>4} {'cl':>3} {'role':<10} {'conf':<5} "
             f"{'best-anchor':<10} {'max-npmi':>7}  {'tier':<22}")
for r in sorted(token_inventory, key=lambda r: (-r["df"], r["token"])):
    lines.append(f"{r['token']:<16} {r['df']:>4} {r['cluster_id']:>3} "
                 f"{r['role']:<10} {r['confidence']:<5} "
                 f"{r['best_anchor_class']:<10} {r['best_anchor_npmi']:>7.2f}  "
                 f"{r['tier']:<22}")
lines.append("")

# --- per-role-class summary ---
lines.append(W)
lines.append("PER-ROLE-CLASS SUMMARY")
lines.append(W)
by_role: dict[str, list[dict]] = defaultdict(list)
for r in token_inventory:
    by_role[r["role"]].append(r)

ROLE_ORDER = ["quantity", "header", "personnel", "place", "commodity", "unanchored"]
for role in ROLE_ORDER:
    rows = by_role.get(role, [])
    if not rows:
        continue
    lines.append(f"\n## {role.upper()}  ({len(rows)} tokens)")
    rows.sort(key=lambda r: (-(["high", "med", "low", "none"].index(r["confidence"]) * -1), -r["df"]))
    # sort: anchors first, then by confidence high->low, then by df
    def sortkey(r):
        conf_rank = {"high": 0, "med": 1, "low": 2, "none": 3}[r["confidence"]]
        return (0 if r["is_anchor"] else 1, conf_rank, -r["df"])
    rows.sort(key=sortkey)
    for r in rows:
        anc = " *" if r["is_anchor"] else "  "
        m = r["meaning"][:36] if r["meaning"] else ""
        lines.append(f"  {r['token']:<16}{anc} df={r['df']:>3}  "
                     f"conf={r['confidence']:<5}  npmi={r['best_anchor_npmi']:.2f}  "
                     f"tier={r['tier']:<14} {m}")
lines.append("")

# --- notable findings ---
lines.append(W)
lines.append("NOTABLE FINDINGS")
lines.append(W)


def is_unknown(r):
    """A token is 'unknown' (not yet assigned a meaning) if its glossary tier
    is Functional or unattested."""
    return r["tier"] in {"Functional", "unattested-in-glossary"}


# new personnel candidates
pers_unknowns = [r for r in token_inventory
                 if r["role"] == "personnel" and is_unknown(r) and not r["is_anchor"]
                 and r["confidence"] in {"high", "med"}]
lines.append(f"\nNEW PERSONNEL CANDIDATES  (clustered with KI-RO / personnel anchors,"
             f" conf >= med, opaque in glossary)")
if pers_unknowns:
    for r in sorted(pers_unknowns, key=lambda r: -r["best_anchor_npmi"]):
        lines.append(f"   - {r['token']:<16} df={r['df']:>3}  conf={r['confidence']:<4}"
                     f"  max-npmi-to-personnel={r['best_anchor_npmi']:.2f}")
else:
    lines.append("   (none beyond the existing anchor set)")

# new headers
hdr_unknowns = [r for r in token_inventory
                if r["role"] == "header" and is_unknown(r) and not r["is_anchor"]
                and r["confidence"] in {"high", "med"}]
lines.append(f"\nNEW HEADER CANDIDATES  (clustered with KU-RO / A-DU / SA-RA2,"
             f" conf >= med)")
if hdr_unknowns:
    for r in sorted(hdr_unknowns, key=lambda r: -r["best_anchor_npmi"]):
        lines.append(f"   - {r['token']:<16} df={r['df']:>3}  conf={r['confidence']:<4}"
                     f"  max-npmi-to-header={r['best_anchor_npmi']:.2f}")
else:
    lines.append("   (none beyond the existing anchor set)")

# commodity detail
com_unknowns = [r for r in token_inventory
                if r["role"] == "commodity" and is_unknown(r) and not r["is_anchor"]
                and r["confidence"] in {"high", "med"}]
lines.append(f"\nNEW COMMODITY-DETAIL CANDIDATES  (clustered with OLE* / GRA* / VIN*,"
             f" conf >= med)")
if com_unknowns:
    for r in sorted(com_unknowns, key=lambda r: -r["best_anchor_npmi"]):
        lines.append(f"   - {r['token']:<16} df={r['df']:>3}  conf={r['confidence']:<4}"
                     f"  max-npmi-to-commodity={r['best_anchor_npmi']:.2f}")
else:
    lines.append("   (none beyond the existing anchor set)")

# place
pl_unknowns = [r for r in token_inventory
               if r["role"] == "place" and is_unknown(r) and not r["is_anchor"]
               and r["confidence"] in {"high", "med"}]
lines.append(f"\nNEW PLACE-NAME CANDIDATES  (clustered with PA-I-TO / KU-DO-NI / KU-NI-SU)")
if pl_unknowns:
    for r in sorted(pl_unknowns, key=lambda r: -r["best_anchor_npmi"]):
        lines.append(f"   - {r['token']:<16} df={r['df']:>3}  conf={r['confidence']:<4}"
                     f"  max-npmi-to-place={r['best_anchor_npmi']:.2f}")
else:
    lines.append("   (none beyond the existing anchor set)")

# unanchored = decipherment-free clustering FAILED for these tokens
isolated = [r for r in token_inventory if r["role"] == "unanchored"]
lines.append(f"\nUNANCHORED / ISOLATED  ({len(isolated)} tokens — clustering failed)")
for r in sorted(isolated, key=lambda r: -r["df"])[:25]:
    lines.append(f"   - {r['token']:<16} df={r['df']:>3}  best-class={r['best_anchor_class']:<10}"
                 f"  max-npmi={r['best_anchor_npmi']:.2f}")
if len(isolated) > 25:
    lines.append(f"   ... ({len(isolated) - 25} more)")
lines.append("")

# --- coverage / verdict ---
lines.append(W)
lines.append("VERDICT")
lines.append(W)

# coverage counts
total = len(token_inventory)
n_anchor = sum(1 for r in token_inventory if r["is_anchor"])
n_high = sum(1 for r in token_inventory if r["confidence"] == "high" and not r["is_anchor"])
n_med = sum(1 for r in token_inventory if r["confidence"] == "med")
n_low = sum(1 for r in token_inventory if r["confidence"] == "low")
n_none = sum(1 for r in token_inventory if r["confidence"] == "none")

# unknown-token assignment success
unknown_total = sum(1 for r in token_inventory if is_unknown(r))
unknown_assigned = sum(1 for r in token_inventory
                       if is_unknown(r) and r["role"] != "unanchored"
                       and r["confidence"] in {"high", "med"})
unknown_assigned_low = sum(1 for r in token_inventory
                           if is_unknown(r) and r["role"] != "unanchored"
                           and r["confidence"] in {"high", "med", "low"})

# per-role counts of opaque-glossary tokens placed in a single-anchor cluster
single_anchor_clusters = [
    ci for ci, c in enumerate(clusters)
    if sum(1 for v in cluster_anchor_score(c)[1].values() if v > 0) == 1
]
opaque_in_pure = sum(
    1
    for r in token_inventory
    if is_unknown(r) and r["cluster_id"] in single_anchor_clusters
)

lines.append(f"  Total tokens inventoried:           {total}")
lines.append(f"  Anchor tokens:                       {n_anchor}")
lines.append(f"  Non-anchor, confidence high:         {n_high}")
lines.append(f"  Non-anchor, confidence med:          {n_med}")
lines.append(f"  Non-anchor, confidence low:          {n_low}")
lines.append(f"  Non-anchor, confidence none:         {n_none}")
lines.append("")
lines.append(f"  Opaque-glossary tokens:              {unknown_total}")
lines.append(f"    assigned to role (conf >= med):    {unknown_assigned}")
lines.append(f"    assigned to role (conf >= low):    {unknown_assigned_low}")
lines.append(f"    in single-anchor cluster:          {opaque_in_pure}")
lines.append("")
lines.append(f"  Pure (single-anchor) clusters:       {len(single_anchor_clusters)}")
lines.append(f"  Mixed-anchor clusters:               "
             f"{sum(1 for c in clusters if sum(1 for v in cluster_anchor_score(c)[1].values() if v > 0) >= 2)}")
lines.append(f"  Unanchored mega/singletons:          "
             f"{sum(1 for c in clusters if cluster_anchor_score(c)[0] == 'unanchored')}")

# Conclusion
if unknown_assigned >= 8 and len(single_anchor_clusters) >= 3:
    lines.append("\n  Conclusion: METHOD SCALES")
    lines.append("    Decipherment-free clustering does produce a non-trivial functional")
    lines.append("    inventory at 80 tokens: at least 3 pure single-anchor clusters and")
    lines.append("    >= 8 opaque tokens receive medium-or-better confidence assignments.")
elif unknown_assigned >= 4:
    lines.append("\n  Conclusion: METHOD PARTIALLY SCALES")
    lines.append("    Some opaque tokens get role assignments, but most fall into mixed")
    lines.append("    or unanchored clusters; signal is dominated by a few high-df anchors.")
else:
    lines.append("\n  Conclusion: METHOD DOES NOT SCALE PAST ~30 TOKENS")
    lines.append("    Beyond the top-30 admin tokens, NPMI signal is too noisy to assign")
    lines.append("    medium-or-better confidence roles; tail tokens fall into a mega-cluster.")

lines.append("")
lines.append("CAVEATS")
lines.append("  * N = {} tablets; many pairs have co-counts < 3, so NPMI is noisy.".format(N))
lines.append("  * Tokens with df < 3 inevitably get low confidence — sample size is the cap.")
lines.append("  * Place names rarely co-occur (one tablet per district), so 'place'")
lines.append("    clustering is conservative by construction.")
lines.append("  * Single-letter sign-form tokens (KU, KA, SI, etc.) appear in nearly every")
lines.append("    tablet and act like stop-words — they fall out as unanchored.")
lines.append("  * Anchor-class definitions ARE prior knowledge from the glossary. This is")
lines.append("    STRUCTURAL inference, not unsupervised semantic discovery: we use known")
lines.append("    members of each class to label the clusters.")
lines.append("  * Confidence tiers are heuristic; they have not been calibrated against a")
lines.append("    held-out gold set.")
lines.append("")
lines.append("Inputs:  inscriptions.json, comprehensive_glossary_results.txt, R225 result")
lines.append("Method:  doc-level co-occurrence -> NPMI -> avg-linkage clustering -> anchor labelling")
lines.append(W)

OUT.write_text("\n".join(lines), encoding="utf-8")
print(f"Wrote {OUT}")
print(f"N tablets:           {N}")
print(f"Selected tokens:     {len(selected)}")
print(f"Clusters:            {len(clusters)}")
print(f"Single-anchor:       {len(single_anchor_clusters)}")
print(f"Opaque tokens:       {unknown_total}")
print(f"  assigned (med+):   {unknown_assigned}")
print(f"  assigned (low+):   {unknown_assigned_low}")
