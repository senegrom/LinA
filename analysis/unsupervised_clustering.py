"""
UNSUPERVISED clustering of Linear A multi-syllable words by distributional
behavior. Makes NO assumptions about language family -- just looks at how
words co-occur, where they appear, what supports/commodities they are
attached to, and what affixes they carry.

Outputs to unsupervised_clustering_results.txt.

Usage (Windows / Git Bash):
    source /d/PyEnv/312/Scripts/activate
    python E:/OneDrive/Coding/LinA/analysis/unsupervised_clustering.py
"""

from __future__ import annotations

import json
import os
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler


# ---------------------------------------------------------------------------
# Paths (Windows, forward-slash form accepted by pathlib on Python 3.12)
# ---------------------------------------------------------------------------
CORPUS_PATH = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
OUTPUT_PATH = Path("E:/OneDrive/Coding/LinA/analysis/unsupervised_clustering_results.txt")

RNG_SEED = 42

# ---------------------------------------------------------------------------
# Token classification (aligned with word_frequency_deep.py conventions)
# ---------------------------------------------------------------------------
# Primary commodity / ideogram labels that appear as ASCII transliterations
LOGOGRAM_PREFIXES = {
    "GRA", "OLE", "VIN", "CYP", "OLIV", "VIR", "OVIS", "CAP", "BOS",
    "SUS", "TELA", "GAL", "AROM", "HIDE", "VAS", "FIC", "LANA", "AES",
    "AUR", "ARG", "COR", "HORD", "LUNA", "SOL", "EQU", "PYC",
}

SINGLE_LOGOGRAMS = {
    "GRA", "VIN", "OLE", "CYP", "OLIV", "CAP", "BOS", "SUS",
    "TELA", "GAL", "AROM", "FIC", "LANA", "VAS", "L", "NI",
}

# Signs frequently used as transaction abbreviations when standalone on
# sealings / nodules -- but they are ALSO legitimate syllables inside
# multi-syllable words. So we only treat them as logograms when *standalone*.
NUMBER_RE = re.compile(r"^[0-9./]+$")
STAR_LOGOGRAM_RE = re.compile(r"^\*\d+")


def is_ascii_token(w: str) -> bool:
    try:
        w.encode("ascii")
    except UnicodeEncodeError:
        return False
    return True


def is_number(w: str) -> bool:
    return bool(NUMBER_RE.match(w))


def is_logogram_standalone(w: str) -> bool:
    if STAR_LOGOGRAM_RE.match(w):
        return True
    if "+" in w:
        return True
    if w in SINGLE_LOGOGRAMS:
        return True
    return False


def is_multisyllable_word(w: str) -> bool:
    """A 'word' for clustering: ASCII, hyphenated, not a pure logogram compound."""
    if not is_ascii_token(w):
        return False
    if is_number(w):
        return False
    if STAR_LOGOGRAM_RE.match(w):
        return False
    if "+" in w:
        return False
    if "-" not in w:
        return False
    # Exclude compounds that are purely logographic like "OLE-KI" shouldn't
    # normally appear (compound notation uses "+"), but guard anyway.
    parts = w.split("-")
    if all(p in SINGLE_LOGOGRAMS for p in parts if p):
        return False
    return True


def syllable_count(w: str) -> int:
    return len([p for p in w.split("-") if p.strip()])


# ---------------------------------------------------------------------------
# Support-type bucketing
# ---------------------------------------------------------------------------
SUPPORT_BUCKETS = {
    "tablet": {"Tablet", "3-sided bar", "4-sided bar",
               "Lames (short thin tablet)"},
    "stone_vessel": {"Stone vessel", "Stone object"},
    "nodule": {"Nodule", "Sealing", "Roundel"},
    "clay_vessel": {"Clay vessel", "clay vessel"},
    "metal_ivory": {"Metal object", "ivory object"},
    "other": {"Architecture", "Graffito", "Inked inscription", "Label",
              "Loom weight", "Triton"},
}
SUPPORT_LABELS = list(SUPPORT_BUCKETS.keys())


def support_bucket(s: str) -> str:
    for bucket, names in SUPPORT_BUCKETS.items():
        if s in names:
            return bucket
    return "other"


# ---------------------------------------------------------------------------
# Commodity signals to track
# ---------------------------------------------------------------------------
COMMODITIES = ["GRA", "OLE", "VIN", "CYP", "OLIV", "VIR", "TELA",
               "CAP", "BOS", "OVIS", "SUS", "NI", "FIC", "AROM"]


def commodity_family(token: str) -> str | None:
    """Return the commodity family for a logographic token, if any.

    Handles compounds: OLE+U -> OLE; GRA+PA? -> GRA; *411-VS -> None.
    """
    # Strip trailing "?" / "!" marks (uncertainty notations)
    t = token.rstrip("?!")
    if t in COMMODITIES:
        return t
    if "+" in t:
        head = t.split("+", 1)[0]
        if head in COMMODITIES:
            return head
    if "-" in t and not is_multisyllable_word(t):
        # logographic compound e.g. "OLE-KI" (rare)
        head = t.split("-", 1)[0]
        if head in COMMODITIES:
            return head
    return None


# ---------------------------------------------------------------------------
# Affix inventory
# ---------------------------------------------------------------------------
# We track suffixes (last syllable) and prefixes (first syllable) that are
# known to be frequent in the corpus. We DO NOT hard-code a grammatical
# interpretation -- we just count their occurrence.
TRACKED_SUFFIXES = ["NA", "SI", "TI", "RI", "RE", "TE", "RO", "MA",
                    "NE", "SE", "JA", "WA", "U", "I", "DU", "KA",
                    "PI", "KI", "RA"]
TRACKED_PREFIXES = ["A", "I", "U", "JA", "PA", "KU", "KI", "DA",
                    "DI", "TE", "TI", "SA", "SI", "MA", "RA", "RE",
                    "TU", "NA", "WA", "QE"]


# ---------------------------------------------------------------------------
# Load corpus
# ---------------------------------------------------------------------------

def load_corpus():
    with open(CORPUS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------------------
# Build inscription token sequences and positions
# ---------------------------------------------------------------------------

def build_sequences(data):
    """Return dict insc_id -> list of (token, category, line_idx, pos_in_line).

    Categories: 'W' (multi-syllable word), 'N' (number), 'L' (logogram),
    'S' (single standalone syllable), 'X' (other / divider / damage).
    """
    seqs = {}
    support_map = {}
    for insc_id, insc in data.items():
        tokens = insc.get("transliteratedWords", [])
        seq = []
        line_idx = 0
        pos_in_line = 0
        for t in tokens:
            if t == "\n":
                line_idx += 1
                pos_in_line = 0
                continue
            s = (t or "").strip()
            if not s or s == "None":
                continue
            if not is_ascii_token(s):
                # Non-ASCII raw unicode token (word-divider, damage, raw
                # Linear A glyph). Skip.
                continue
            if is_number(s):
                cat = "N"
            elif is_multisyllable_word(s):
                cat = "W"
            elif is_logogram_standalone(s):
                cat = "L"
            elif "-" not in s and len(s) <= 3:
                cat = "S"   # single syllable standalone
            else:
                cat = "X"
            seq.append((s, cat, line_idx, pos_in_line))
            pos_in_line += 1
        seqs[insc_id] = seq
        support_map[insc_id] = insc.get("support", "other")
    return seqs, support_map


# ---------------------------------------------------------------------------
# Select top-N multi-syllable words
# ---------------------------------------------------------------------------

def select_target_words(seqs, top_n=200, min_count=2):
    counter = Counter()
    for seq in seqs.values():
        for tok, cat, _, _ in seq:
            if cat == "W":
                counter[tok] += 1
    # keep words with freq >= min_count
    filtered = [(w, c) for w, c in counter.items() if c >= min_count]
    filtered.sort(key=lambda x: (-x[1], x[0]))
    return [w for w, _ in filtered[:top_n]], dict(filtered[:top_n])


# ---------------------------------------------------------------------------
# Build feature vectors
# ---------------------------------------------------------------------------

def build_features(target_words, seqs, support_map, context_window=3):
    """Return (feature_matrix, feature_names, word_index)."""
    word_set = set(target_words)
    word_index = {w: i for i, w in enumerate(target_words)}
    n_words = len(target_words)

    # --- 1. Context vector (co-occurrence with OTHER target words) ---
    context_mat = np.zeros((n_words, n_words), dtype=np.float32)

    # --- 2. Position / neighbor features ---
    # - line_start frequency
    # - line_end frequency
    # - adjacent-to-number frequency
    # - adjacent-to-logogram frequency
    # - adjacent-to-single-sign frequency
    pos_features = {w: {"line_start": 0, "line_end": 0,
                         "next_to_num": 0, "next_to_logo": 0,
                         "next_to_single": 0, "total_occ": 0}
                    for w in target_words}

    # --- 3. Support-type vector ---
    support_vec = {w: {b: 0 for b in SUPPORT_LABELS} for w in target_words}

    # --- 4. Commodity-association vector ---
    #  how often does this word appear in same inscription or adjacent to
    #  commodity X (within same line, within +/- 5 positions)?
    commodity_vec = {w: {c: 0 for c in COMMODITIES} for w in target_words}

    # --- 5. Affix profile ---
    affix_vec = {w: {} for w in target_words}
    for w in target_words:
        parts = [p for p in w.split("-") if p.strip()]
        suf = parts[-1] if parts else ""
        pre = parts[0] if parts else ""
        for s in TRACKED_SUFFIXES:
            affix_vec[w][f"suf_{s}"] = 1 if suf == s else 0
        for p in TRACKED_PREFIXES:
            affix_vec[w][f"pre_{p}"] = 1 if pre == p else 0
        affix_vec[w]["ends_vowel"] = 1 if suf and suf[-1] in "AEIOU" else 0

    # --- 6. Length ---
    length_vec = {w: syllable_count(w) for w in target_words}

    # First pass: enumerate positions so we know per-line stats
    # Also keep a map: (insc_id, line_idx) -> tokens-on-line
    line_tokens = defaultdict(list)
    for insc_id, seq in seqs.items():
        for tok, cat, line, pos in seq:
            line_tokens[(insc_id, line)].append((tok, cat, pos))

    for (insc_id, line), toks in line_tokens.items():
        toks.sort(key=lambda x: x[2])

    # Second pass: fill features
    for insc_id, seq in seqs.items():
        support = support_bucket(support_map.get(insc_id, "other"))

        # index per line for line-start / line-end detection
        by_line = defaultdict(list)
        for tok, cat, line, pos in seq:
            by_line[line].append((tok, cat, pos))
        for line in by_line:
            by_line[line].sort(key=lambda x: x[2])

        for idx, (tok, cat, line, pos) in enumerate(seq):
            if cat != "W" or tok not in word_set:
                continue
            pos_features[tok]["total_occ"] += 1
            support_vec[tok][support] += 1

            # line-start / line-end
            line_list = by_line[line]
            if line_list and line_list[0][0] == tok and line_list[0][2] == pos:
                pos_features[tok]["line_start"] += 1
            if line_list and line_list[-1][0] == tok and line_list[-1][2] == pos:
                pos_features[tok]["line_end"] += 1

            # ---- neighbor scan within context_window positions in the flat
            # sequence (crossing line boundaries is allowed because words on
            # consecutive lines are often part of the same entry) ----
            lo = max(0, idx - context_window)
            hi = min(len(seq), idx + context_window + 1)
            for j in range(lo, hi):
                if j == idx:
                    continue
                ntok, ncat, _, _ = seq[j]
                if ncat == "W" and ntok in word_set and ntok != tok:
                    context_mat[word_index[tok], word_index[ntok]] += 1
                if ncat == "N":
                    pos_features[tok]["next_to_num"] += 1
                elif ncat == "L":
                    pos_features[tok]["next_to_logo"] += 1
                elif ncat == "S":
                    pos_features[tok]["next_to_single"] += 1

            # ---- commodity association (search whole inscription, any position) ----
            # we only want to count once per occurrence, and only for "nearby"
            # logograms (within +/- 5 positions).
            lo2 = max(0, idx - 5)
            hi2 = min(len(seq), idx + 6)
            seen_commodities = set()
            for j in range(lo2, hi2):
                if j == idx:
                    continue
                ntok, ncat, _, _ = seq[j]
                if ncat != "L":
                    continue
                fam = commodity_family(ntok)
                if fam and fam not in seen_commodities:
                    commodity_vec[tok][fam] += 1
                    seen_commodities.add(fam)

    # ---- Assemble matrix ----
    # context features: we'll use the top-K co-occurring partners per word
    # but stored as a full n x n matrix, projected via log-normalization.
    # Normalize context by row-sum (turn into distributional profile):
    row_sum = context_mat.sum(axis=1, keepdims=True) + 1e-9
    context_norm = context_mat / row_sum  # each row is a distribution

    # compress context matrix via SVD-like PCA later inside clustering, but
    # directly include it for now with log-scaling.
    context_log = np.log1p(context_mat)

    # Build feature rows
    feature_names = []

    # length
    feature_names.append("len_syll")

    # position / neighbor
    pos_names = ["line_start_rate", "line_end_rate", "next_to_num_rate",
                 "next_to_logo_rate", "next_to_single_rate"]
    feature_names.extend(pos_names)

    # support
    feature_names.extend([f"supp_{s}_rate" for s in SUPPORT_LABELS])

    # commodity
    feature_names.extend([f"com_{c}_rate" for c in COMMODITIES])

    # affix
    sample_keys = list(affix_vec[target_words[0]].keys())
    feature_names.extend(sample_keys)

    # context features (reduce to 30 dims via PCA later); for now flatten
    # Instead of exploding features, we pass the context matrix separately
    # and concatenate with other feats after dimensionality reduction.

    # Simple feature matrix (non-context)
    simple_rows = []
    for w in target_words:
        occ = max(pos_features[w]["total_occ"], 1)
        row = [length_vec[w]]
        for k in ["line_start", "line_end", "next_to_num",
                  "next_to_logo", "next_to_single"]:
            row.append(pos_features[w][k] / occ)
        for s in SUPPORT_LABELS:
            row.append(support_vec[w][s] / occ)
        for c in COMMODITIES:
            row.append(commodity_vec[w][c] / occ)
        for k in sample_keys:
            row.append(affix_vec[w][k])
        simple_rows.append(row)

    simple_mat = np.array(simple_rows, dtype=np.float32)

    # Reduce context via PCA (first 30 components or fewer)
    n_ctx_components = min(30, context_log.shape[1] - 1, context_log.shape[0] - 1)
    pca_ctx = PCA(n_components=n_ctx_components, random_state=RNG_SEED)
    ctx_reduced = pca_ctx.fit_transform(context_log)
    ctx_var = pca_ctx.explained_variance_ratio_

    # concat
    full_mat = np.concatenate([simple_mat, ctx_reduced], axis=1)
    ctx_names = [f"ctx_pc{i+1}" for i in range(ctx_reduced.shape[1])]
    feature_names.extend(ctx_names)

    # Store raw co-occurrence for interpretation later
    extras = {
        "context_mat": context_mat,
        "context_norm": context_norm,
        "pos_features": pos_features,
        "support_vec": support_vec,
        "commodity_vec": commodity_vec,
        "affix_vec": affix_vec,
        "length_vec": length_vec,
        "pca_ctx": pca_ctx,
        "ctx_var": ctx_var,
        "sample_affix_keys": sample_keys,
    }
    return full_mat, feature_names, extras


# ---------------------------------------------------------------------------
# Clustering
# ---------------------------------------------------------------------------

def run_kmeans(X, k, seed=RNG_SEED):
    km = KMeans(n_clusters=k, n_init=10, random_state=seed)
    labels = km.fit_predict(X)
    try:
        sil = silhouette_score(X, labels)
    except Exception:
        sil = float("nan")
    return labels, km, sil


def run_hier(X, k):
    hc = AgglomerativeClustering(n_clusters=k, linkage="ward")
    labels = hc.fit_predict(X)
    try:
        sil = silhouette_score(X, labels)
    except Exception:
        sil = float("nan")
    return labels, hc, sil


# ---------------------------------------------------------------------------
# Expected categories (for comparison only -- NOT used during clustering)
# ---------------------------------------------------------------------------
EXPECTED = {
    "TRANS": {"KI-RO", "KU-RO", "KI-RE-TA", "KI-RE-TA-NA", "PO-TO-KU-RO",
              "KU-RA", "KU-NI-SU"},
    "PLACE": {"PA-I-TO", "KA-PA", "SU-KI-RI-TA", "DA-ME", "TU-RU-SA",
              "SE-TO-I-JA", "PA-JA-RE", "U-MI-NA-SI"},
    "FORMULA": {"A-TA-I-*301-WA-JA", "JA-SA-SA-RA-ME", "U-NA-KA-NA-SI",
                "I-PI-NA-MA", "SI-RU-TE", "A-SA-SA-RA",
                "JA-DI-KI-TE-TE", "DU-PU2-RE", "A-DI-KI-TE"},
    "FUNC": {"A-DU", "TE-KI", "JA", "I-NA"},
}


def expected_tag(word: str) -> str:
    for tag, members in EXPECTED.items():
        if word in members:
            return tag
    return ""


# ---------------------------------------------------------------------------
# Cluster interpretation
# ---------------------------------------------------------------------------

def describe_cluster(cluster_words, extras, all_words_counts):
    """Derive a human-readable description of what makes this cluster similar."""
    if not cluster_words:
        return "(empty)"

    pos_f = extras["pos_features"]
    sup_v = extras["support_vec"]
    com_v = extras["commodity_vec"]
    aff_v = extras["affix_vec"]
    length_v = extras["length_vec"]

    # aggregate rates
    occ_total = sum(pos_f[w]["total_occ"] for w in cluster_words)
    if occ_total == 0:
        occ_total = 1

    agg = {"line_start": 0, "line_end": 0, "next_to_num": 0,
           "next_to_logo": 0, "next_to_single": 0}
    for w in cluster_words:
        for k in agg:
            agg[k] += pos_f[w][k]
    pos_rates = {k: v / occ_total for k, v in agg.items()}

    sup_agg = {b: 0 for b in SUPPORT_LABELS}
    for w in cluster_words:
        for b in SUPPORT_LABELS:
            sup_agg[b] += sup_v[w][b]
    sup_rates = {b: v / occ_total for b, v in sup_agg.items()}

    com_agg = {c: 0 for c in COMMODITIES}
    for w in cluster_words:
        for c in COMMODITIES:
            com_agg[c] += com_v[w][c]
    com_rates = {c: v / occ_total for c, v in com_agg.items()}

    # affix composition
    suf_counts = Counter()
    pre_counts = Counter()
    for w in cluster_words:
        parts = [p for p in w.split("-") if p.strip()]
        if parts:
            suf_counts[parts[-1]] += 1
            pre_counts[parts[0]] += 1

    avg_len = np.mean([length_v[w] for w in cluster_words])

    # total frequency captured
    total_freq = sum(all_words_counts.get(w, 0) for w in cluster_words)

    return {
        "size": len(cluster_words),
        "total_freq": total_freq,
        "avg_len": float(avg_len),
        "pos_rates": pos_rates,
        "sup_rates": sup_rates,
        "com_rates": com_rates,
        "top_suffixes": suf_counts.most_common(5),
        "top_prefixes": pre_counts.most_common(5),
    }


def dominant_feature_label(desc):
    """Pick the single most salient feature to label the cluster."""
    if desc == "(empty)":
        return "empty cluster"
    sup = desc["sup_rates"]
    com = desc["com_rates"]
    pos = desc["pos_rates"]

    top_sup = max(sup.items(), key=lambda x: x[1])
    top_com = max(com.items(), key=lambda x: x[1])

    signals = []
    if top_sup[1] > 0.7:
        signals.append(f"dominant support = {top_sup[0]} ({top_sup[1]:.0%})")
    if top_com[1] > 0.35:
        signals.append(f"often adjacent to {top_com[0]} ({top_com[1]:.0%})")
    if pos["line_start"] > 0.55:
        signals.append(f"line-start position ({pos['line_start']:.0%})")
    if pos["line_end"] > 0.35:
        signals.append(f"line-end position ({pos['line_end']:.0%})")
    if pos["next_to_num"] > 0.5:
        signals.append(f"adjacent to numbers ({pos['next_to_num']:.0%})")

    if not signals:
        signals.append("mixed distributional profile")
    return "; ".join(signals)


def cluster_interpretation(desc, cluster_words):
    """Attempt a rough functional interpretation from the dominant feature."""
    if desc == "(empty)":
        return "(empty)"
    sup = desc["sup_rates"]
    com = desc["com_rates"]
    pos = desc["pos_rates"]

    has_formula = any(w in EXPECTED["FORMULA"] for w in cluster_words)
    has_place = any(w in EXPECTED["PLACE"] for w in cluster_words)
    has_trans = any(w in EXPECTED["TRANS"] for w in cluster_words)

    # stone-vessel + formula signature
    if sup["stone_vessel"] > 0.5:
        return ("LIKELY RITUAL / VOTIVE formula "
                "(stone vessels dominate)")
    if pos["next_to_num"] > 0.55 and sup["tablet"] > 0.6:
        if com["GRA"] > 0.25 or com["OLE"] > 0.25 or com["VIN"] > 0.25:
            return ("LIKELY ADMINISTRATIVE QUANTIFIED ENTRIES "
                    "(commodity + number context)")
        return "LIKELY TRANSACTION / ACCOUNTING TERM"
    if pos["line_end"] > 0.35 and pos["next_to_num"] > 0.45:
        return "LIKELY TOTALS / BALANCE TERM"
    if pos["line_start"] > 0.6 and com["GRA"] + com["OLE"] + com["VIN"] < 0.2:
        return ("LIKELY HEADING / ENTRY-TITLE word "
                "(often personal or place name)")
    if has_formula:
        return "LIKELY RITUAL FORMULA ELEMENT"
    if has_place:
        return "LIKELY PLACE-NAME GROUP"
    if has_trans:
        return "LIKELY TRANSACTION GROUP"
    if sup["tablet"] > 0.75 and com["GRA"] > 0.15:
        return "LIKELY ADMINISTRATIVE COMMODITY ENTRY"
    return "UNRESOLVED / MIXED"


# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------

def fmt_header(title: str, width: int = 90) -> str:
    return "\n" + "=" * width + "\n" + title + "\n" + "=" * width


def fmt_subheader(title: str, width: int = 90) -> str:
    return "\n" + "-" * width + "\n" + title + "\n" + "-" * width


def print_cluster_block(cluster_id, cluster_words, desc, word_counts, out):
    out.append(f"\n[Cluster {cluster_id}]  size={len(cluster_words)}  "
               f"total-frequency={desc['total_freq'] if desc != '(empty)' else 0}")
    if desc == "(empty)":
        out.append("  (empty)")
        return
    out.append(f"  Avg syllables: {desc['avg_len']:.2f}")
    out.append("  Support mix : "
               + ", ".join(f"{b}={desc['sup_rates'][b]:.2f}"
                           for b in SUPPORT_LABELS
                           if desc["sup_rates"][b] > 0.01))
    pos = desc["pos_rates"]
    out.append(f"  Position    : line_start={pos['line_start']:.2f} "
               f"line_end={pos['line_end']:.2f} "
               f"next_num={pos['next_to_num']:.2f} "
               f"next_logo={pos['next_to_logo']:.2f} "
               f"next_single={pos['next_to_single']:.2f}")
    com_hits = [(c, r) for c, r in desc["com_rates"].items() if r > 0.05]
    com_hits.sort(key=lambda x: -x[1])
    if com_hits:
        out.append("  Commodities : "
                   + ", ".join(f"{c}={r:.2f}" for c, r in com_hits))
    else:
        out.append("  Commodities : (none > 5%)")
    out.append("  Top suffixes : "
               + ", ".join(f"-{s}({n})" for s, n in desc["top_suffixes"]))
    out.append("  Top prefixes : "
               + ", ".join(f"{p}-({n})" for p, n in desc["top_prefixes"]))
    out.append("  Dominant    : " + dominant_feature_label(desc))
    out.append("  Interpret.  : " + cluster_interpretation(desc, cluster_words))
    # List members with expected tags
    parts = []
    for w in sorted(cluster_words, key=lambda x: -word_counts.get(x, 0)):
        tag = expected_tag(w)
        tag_str = f"[{tag}]" if tag else ""
        parts.append(f"{w}({word_counts.get(w,0)}){tag_str}")
    # wrap at ~6 per line
    out.append("  Members     :")
    chunk = []
    for p in parts:
        chunk.append(p)
        if len(chunk) == 6:
            out.append("    " + ", ".join(chunk))
            chunk = []
    if chunk:
        out.append("    " + ", ".join(chunk))


# ---------------------------------------------------------------------------
# Expected-category overlap analysis
# ---------------------------------------------------------------------------

def overlap_analysis(labels, target_words, method_name, out):
    out.append(fmt_subheader(f"OVERLAP WITH EXPECTED CATEGORIES -- {method_name}"))
    word_to_cluster = {w: int(labels[i]) for i, w in enumerate(target_words)}
    for tag, members in EXPECTED.items():
        present = [w for w in members if w in word_to_cluster]
        if not present:
            out.append(f"  {tag}: none of the expected members made the top-200 list")
            continue
        cluster_of = [word_to_cluster[w] for w in present]
        cnt = Counter(cluster_of)
        dominant_cluster, dominant_count = cnt.most_common(1)[0]
        purity = dominant_count / len(present)
        detail = ", ".join(f"{w}->C{word_to_cluster[w]}" for w in present)
        out.append(f"  {tag} ({len(present)} words in top-200): "
                   f"dominant cluster C{dominant_cluster} "
                   f"with {dominant_count}/{len(present)} "
                   f"(purity {purity:.0%})")
        out.append(f"    Detail: {detail}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    out = []
    data = load_corpus()
    seqs, support_map = build_sequences(data)

    target_words, counts = select_target_words(seqs, top_n=200, min_count=2)

    out.append("=" * 90)
    out.append("UNSUPERVISED CLUSTERING OF LINEAR A MULTI-SYLLABLE WORDS")
    out.append("=" * 90)
    out.append("")
    out.append("Approach: distributional clustering. We build a feature")
    out.append("vector per word from (a) local co-occurrence with other")
    out.append("target words, (b) positional context (line start/end, next")
    out.append("to number/logogram/single sign), (c) support type of the")
    out.append("inscription it appears on, (d) nearby commodity labels, (e)")
    out.append("prefix and suffix identity, and (f) syllable length. We")
    out.append("then apply K-means (k=5/8/10) and Ward hierarchical")
    out.append("clustering WITHOUT any language-family assumption. Expected")
    out.append("categories from prior work (TRANS, PLACE, FORMULA, FUNC)")
    out.append("are shown for comparison only; they are NOT used as labels")
    out.append("during clustering.")
    out.append("")
    out.append(f"Total inscriptions processed: {len(data):,}")
    out.append(f"Top-N target words selected:  {len(target_words)}")
    out.append(f"Frequency cutoff (min count): 2")
    out.append(f"Highest-frequency target:     "
               f"{target_words[0]} ({counts[target_words[0]]})")
    out.append(f"Lowest-frequency target:      "
               f"{target_words[-1]} ({counts[target_words[-1]]})")
    out.append("")

    # Build features
    X, feat_names, extras = build_features(target_words, seqs, support_map)
    out.append(fmt_subheader("FEATURE MATRIX"))
    out.append(f"  Shape: {X.shape[0]} words x {X.shape[1]} features")
    out.append(f"  Feature families:")
    out.append(f"    - syllable length (1 dim)")
    out.append(f"    - positional rates (5 dims)")
    out.append(f"    - support-type rates ({len(SUPPORT_LABELS)} dims)")
    out.append(f"    - commodity-association rates ({len(COMMODITIES)} dims)")
    out.append(f"    - affix indicators "
               f"({len(extras['sample_affix_keys'])} dims)")
    out.append(f"    - context PCA components "
               f"({X.shape[1] - 1 - 5 - len(SUPPORT_LABELS) - len(COMMODITIES) - len(extras['sample_affix_keys'])} dims)")
    out.append(f"  Context PCA explained variance (first 5): "
               f"{[round(float(v),3) for v in extras['ctx_var'][:5]]}")
    out.append(f"  Cumulative context PCA var: "
               f"{round(float(sum(extras['ctx_var'])),3)}")

    # Standardize (zero mean, unit variance)
    scaler = StandardScaler()
    Xs = scaler.fit_transform(X)

    # Raw-feature PCA for interpretation
    out.append(fmt_subheader("PCA OVER STANDARDIZED FULL FEATURE MATRIX"))
    pca = PCA(n_components=min(10, Xs.shape[1]), random_state=RNG_SEED)
    Xp = pca.fit_transform(Xs)
    out.append(f"  Explained variance per component: "
               f"{[round(float(v),3) for v in pca.explained_variance_ratio_]}")
    out.append(f"  Cumulative (first 10): "
               f"{round(float(sum(pca.explained_variance_ratio_)),3)}")
    out.append("")
    out.append("  Top feature loadings per component:")
    for i in range(min(5, pca.components_.shape[0])):
        comp = pca.components_[i]
        order = np.argsort(-np.abs(comp))
        top = order[:8]
        pretty = ", ".join(f"{feat_names[j]}({comp[j]:+.2f})" for j in top)
        out.append(f"    PC{i+1} (var={pca.explained_variance_ratio_[i]:.3f}): {pretty}")

    # Rank words on PC1 (most variance) -- reveals primary functional axis
    out.append("")
    pc1 = Xp[:, 0]
    order = np.argsort(pc1)
    out.append("  Words with LOWEST PC1 score (one extreme of primary axis):")
    for idx in order[:10]:
        w = target_words[idx]
        tag = expected_tag(w)
        out.append(f"    {pc1[idx]:+.3f}  {w:20s}  "
                   f"freq={counts[w]:<4}  {('['+tag+']') if tag else ''}")
    out.append("  Words with HIGHEST PC1 score (other extreme):")
    for idx in order[-10:][::-1]:
        w = target_words[idx]
        tag = expected_tag(w)
        out.append(f"    {pc1[idx]:+.3f}  {w:20s}  "
                   f"freq={counts[w]:<4}  {('['+tag+']') if tag else ''}")

    # Run clustering
    cluster_configs = [("KMeans-k5", "kmeans", 5),
                       ("KMeans-k8", "kmeans", 8),
                       ("KMeans-k10", "kmeans", 10),
                       ("Hierarchical-k8", "hier", 8)]

    all_results = {}
    for name, method, k in cluster_configs:
        out.append(fmt_header(f"{name}  (k={k})"))
        if method == "kmeans":
            labels, _, sil = run_kmeans(Xs, k)
        else:
            labels, _, sil = run_hier(Xs, k)
        out.append(f"  Silhouette score: {sil:.4f}  "
                   f"(higher = cleaner clusters; range -1..+1)")

        # Group words per cluster
        groups = defaultdict(list)
        for i, lbl in enumerate(labels):
            groups[int(lbl)].append(target_words[i])

        # Describe each cluster
        for cid in sorted(groups.keys()):
            words = groups[cid]
            desc = describe_cluster(words, extras, counts)
            print_cluster_block(cid, words, desc, counts, out)

        # Overlap with expected categories
        overlap_analysis(labels, target_words, name, out)
        all_results[name] = (labels, sil, groups)

    # ------------------------------------------------------------------
    # Final cross-method comparison on the EXPECTED categories
    # ------------------------------------------------------------------
    out.append(fmt_header("CROSS-METHOD SUMMARY: DO EXPECTED GROUPS CLUSTER?"))
    out.append("")
    out.append("For each expected category we report, per clustering, how")
    out.append("concentrated the category's members are into one cluster")
    out.append("(purity = largest-single-cluster share).")
    out.append("")

    header = f"  {'Category':<10}{'N':>4}  " + "  ".join(
        f"{name:<20}" for name, _, _ in cluster_configs)
    out.append(header)

    for tag, members in EXPECTED.items():
        present = [w for w in members if w in target_words]
        if not present:
            row = f"  {tag:<10}{0:>4}  " + "  ".join(
                "---                 " for _ in cluster_configs)
            out.append(row)
            continue
        pur_vals = []
        for name, _, _ in cluster_configs:
            labels, _, _ = all_results[name]
            word_to_cluster = {w: int(labels[i])
                               for i, w in enumerate(target_words)}
            cnt = Counter(word_to_cluster[w] for w in present)
            dom_c, dom_n = cnt.most_common(1)[0]
            pur_vals.append(f"C{dom_c}:{dom_n}/{len(present)}={dom_n/len(present):.0%}")
        row = f"  {tag:<10}{len(present):>4}  " + "  ".join(
            f"{s:<20}" for s in pur_vals)
        out.append(row)

    # Clusters that contain well-known anchors
    out.append("")
    out.append("Anchor-word cluster membership (Hierarchical-k8):")
    labels_h, _, groups_h = all_results["Hierarchical-k8"]
    wtc = {w: int(labels_h[i]) for i, w in enumerate(target_words)}
    anchors = ["KU-RO", "KI-RO", "PO-TO-KU-RO",
               "JA-SA-SA-RA-ME", "A-TA-I-*301-WA-JA",
               "PA-I-TO", "SU-KI-RI-TA", "SE-TO-I-JA",
               "A-DU", "TE-KI", "I-NA",
               "DI-DE-RU", "DA-KU-NA", "SA-RU"]
    for a in anchors:
        if a in wtc:
            out.append(f"  {a:20s} -> C{wtc[a]}")
        else:
            out.append(f"  {a:20s} -> (not in top-200)")

    # -------------------------------------------------------------
    # Final takeaways (derived, not assumed)
    # -------------------------------------------------------------
    out.append(fmt_header("DATA-DRIVEN OBSERVATIONS"))
    out.append("")
    out.append("1. If TRANS terms (KU-RO, KI-RO, PO-TO-KU-RO) share a")
    out.append("   cluster with high 'next_to_num' + 'line_end' signals,")
    out.append("   the clustering has recovered a transaction/balance")
    out.append("   category purely from distribution -- no semantics")
    out.append("   assumed.")
    out.append("")
    out.append("2. If FORMULA elements (JA-SA-SA-RA-ME, etc.) cluster")
    out.append("   together and show stone-vessel dominance, the split")
    out.append("   between ritual and administrative registers is also")
    out.append("   distributional.")
    out.append("")
    out.append("3. Place names and personal names may or may not separate:")
    out.append("   place names tend to line-start without numbers; personal")
    out.append("   names likewise, so they may merge -- and the script does")
    out.append("   NOT force them apart.")
    out.append("")
    out.append("4. The PC1 axis below is the single strongest distributional")
    out.append("   signal in the corpus. Its loadings show what property")
    out.append("   (support type, commodity proximity, or position) most")
    out.append("   separates words -- this is the 'primary register axis'")
    out.append("   revealed by the data itself.")

    # Write to file
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out))

    # Minimal ASCII console message
    print("OK wrote", str(OUTPUT_PATH))
    print("words =", len(target_words), "features =", X.shape[1])


if __name__ == "__main__":
    main()
