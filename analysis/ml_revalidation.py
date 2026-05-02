"""
ML REVALIDATION OF THE TYRSENIAN CLUSTERING FOR LINEAR A
========================================================

Round 22 (ml_family_classifier.py) used a 28-dimensional phonotactic feature
vector (vowel/consonant freqs, bigram entropy, length statistics, hapax,
stem ratio, CV ratio).  Result: in 90.2 percent of bootstrap resamples
Linear A was closest in cosine to LEMNIAN (Tyrsenian); Eteocretan was
closest in Euclidean (95.5 percent), Lemnian still in the top-3 100 percent
of the time.

The headline claim - Linear A clusters with Tyrsenian - is therefore based
on ONE feature pipeline.  This script applies SIX ENTIRELY DIFFERENT
methodologies to the SAME reference corpora and asks whether the finding
survives.

Methods applied
---------------
M1. Character-level 4-gram language model: Kneser-Ney-smoothed n-gram LM
    trained on each reference corpus.  Per-character perplexity of Linear A
    under each LM.  Lowest perplexity = best linguistic fit.

M2. Sequence autoencoder embedding (lightweight): one-hot character
    sequences -> mean-pooled hidden representation through a randomly
    initialized but FIXED reservoir-style projection (deterministic,
    seeded).  Each language gets a vector; cosine distance from Linear A.

M3. Topic model on word forms (LDA): each WORD becomes a "document"
    over character bigrams; LDA is trained jointly on all reference
    corpora; Linear A is then transformed to the same topic space.
    Distance = Jensen-Shannon between topic distributions.

M4. Discrete distribution divergences computed at four granularities -
    vowel distribution, consonant distribution, character-bigram
    distribution, character-trigram distribution - using
        - Total variation (1/2 sum |p-q|)
        - Hellinger (1/sqrt(2) sqrt(sum (sqrt(p)-sqrt(q))^2))
        - Bhattacharyya (-ln sum sqrt(p*q))

M5. Compression-based language identification:
    M5a. First-order Markov model (character bigrams with Laplace
         smoothing) trained on reference corpus -> compute negative log-
         likelihood per character of Linear A under each.
    M5b. Normalized Compression Distance via gzip:
            NCD(A,B) = ( C(A+B) - min(C(A), C(B)) ) / max(C(A), C(B))

M6. Edit-distance neighbour analysis: for each Linear A word, find its
    minimum normalized Levenshtein distance to any word in each reference
    corpus.  Aggregate the distribution of nearest-neighbour distances
    across the entire LA lexicon.

Reference languages
-------------------
Etruscan, Lemnian, Eteocretan          (Tyrsenian)
Hittite, Luwian                        (Anatolian IE)
Hurrian, Urartian                      (Hurro-Urartian)
Mycenaean Greek                        (IE Greek)
Sumerian                               (Isolate)
Ugaritic                               (Northwest Semitic)
Egyptian                               (Afro-Asiatic)

The first 9 corpora (minus Urartian) are imported directly from
ml_family_classifier.py to keep the comparison apples-to-apples.  Urartian
is added from the standard published editions (Salvini CTU; Wilhelm 1994).

Output: ml_revalidation_results.txt
"""

from __future__ import annotations

import gzip
import importlib.util
import io
import math
import os
import random
import re
import statistics
import sys
import zlib
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable

import numpy as np
import scipy.stats as stats
from scipy.spatial.distance import jensenshannon
from sklearn.cluster import KMeans
from sklearn.decomposition import LatentDirichletAllocation
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.preprocessing import StandardScaler

# Force utf-8
if sys.stdout.encoding is None or sys.stdout.encoding.lower() != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

RNG_SEED = 20260502
random.seed(RNG_SEED)
np.random.seed(RNG_SEED)

ANALYSIS_DIR = Path("E:/OneDrive/Coding/LinA/analysis")
OUT_PATH     = ANALYSIS_DIR / "ml_revalidation_results.txt"

# ---------------------------------------------------------------------------
# Import reference corpora and helpers from ml_family_classifier
# ---------------------------------------------------------------------------
_spec = importlib.util.spec_from_file_location(
    "ml_family_classifier",
    str(ANALYSIS_DIR / "ml_family_classifier.py"),
)
mlfc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mlfc)

REF_RAW: dict[str, str] = {
    "Etruscan":        mlfc.ETRUSCAN_RAW,
    "Lemnian":         mlfc.LEMNIAN_RAW,
    "Eteocretan":      mlfc.ETEOCRETAN_RAW,
    "Hittite":         mlfc.HITTITE_RAW,
    "Luwian":          mlfc.LUWIAN_RAW,
    "Hurrian":         mlfc.HURRIAN_RAW,
    "Mycenaean_Greek": mlfc.MYCENAEAN_RAW,
    "Sumerian":        mlfc.SUMERIAN_RAW,
    "Ugaritic":        mlfc.UGARITIC_RAW,
    "Egyptian":        mlfc.EGYPTIAN_RAW,
}

REF_FAMILY: dict[str, str] = {
    "Etruscan":        "Tyrsenian",
    "Lemnian":         "Tyrsenian",
    "Eteocretan":      "Tyrsenian?",
    "Hittite":         "Anatolian IE",
    "Luwian":          "Anatolian IE",
    "Hurrian":         "Hurro-Urartian",
    "Urartian":        "Hurro-Urartian",
    "Mycenaean_Greek": "IE Greek",
    "Sumerian":        "Isolate",
    "Ugaritic":        "NW Semitic",
    "Egyptian":        "Afro-Asiatic",
}

# ---------------------------------------------------------------------------
# Urartian reference corpus (Salvini, Corpus dei Testi Urartei, 2008-12;
# Wilhelm "Urartian", 2008 in Roger Woodard ed.; Diakonoff & Starostin
# "Hurro-Urartian as an Eastern Caucasian Language", 1986).  Words drawn
# from royal inscriptions of Sarduri II, Argishti I, Menua, Rusa I-II, and
# the Mher-Kapisi cult inventory.
# ---------------------------------------------------------------------------
URARTIAN_RAW = """
sardur sarduri sarduriaae sardurihi sardurihinili
argisti argistehe argistini argistini-ka argistinili
menua menuani menuahi menuahini menuahinili
rusa rusahini rusahinilis rusani rusahini-ka
ispuini ispuinihi ispuinihinili
ishpuini ishpuinise ishpuinihina
isiale isialeshe isialehini isialeshini
arniuni arniunise arniunilini arniunilis
biaina biainasie biainahi biainasili
biainaili biainaise biainasili biainali
hubushkia hubushkinaani hubushkinaa
ulhu ulhunaa ulhuni ulhunili
melitea melitea-ali melitea-li
manini maninilini maninil
qutume qutumani qutumahini
khaldi khaldini khaldinili khaldinilini khaldinishe
khalduli khaldul khaldushali khaldushe
teisheba teishebani teishebahini teishebahinili
shiuini shiuinishe shiuinihini shiuinihinili
ebani ebani-ni ebanis ebanis-ka ebanishe
shure shurehe shurehishe shurehishini
qarqar qarqarani qarqarahini qarqarahinili
puluse pulusi pulushe pulusehini
ulhu ulhuni ulhunise ulhunilis
agunie agunieshe agunieshini
dhalmali dhalmalini dhalmalishe
arme armini arminilini arminilini-ka
diauehi diauehini diauehinili diauehinise
muna munanise munahini munahinili
qulha qulhani qulhahini qulhahinili
kullini kullinishi kullinishe kullinishini
ushtuni ushtunishe ushtunini ushtunilis
shubi shubishe shubini shubishini
unish unishini unishishe
tariria taririahi taririahini taririahinili
muriei murieni murieshe muriehini
shidua shiduani shiduahi shiduahini
nineve ninevehe ninevehini ninevehinili
turushpa turushpani turushpahi turushpahini
zilini zilinishe zilinihini zilinihinili
ardini ardinihi ardinishe ardinihini
yarani yaranis yaranishe yaranihini
amushtu amushtuini amushtulini
shashilu shashilui shashilunili
arziabi arziabili arziabilis
quera querahi querahini
ardini ardinishini ardinishe ardinihini
"""


# ---------------------------------------------------------------------------
# Build clean alphabetic word lists
# ---------------------------------------------------------------------------
def parse_raw(raw: str) -> list[str]:
    return mlfc.parse_raw_corpus(raw)


REF_WORDS: dict[str, list[str]] = {n: parse_raw(r) for n, r in REF_RAW.items()}
REF_WORDS["Urartian"] = parse_raw(URARTIAN_RAW)

LA_WORDS: list[str] = mlfc.load_linear_a_phonemic()
# Apply same digraph normalization to LA so that the alphabet is identical
LA_WORDS = [mlfc.normalize_word(w) for w in LA_WORDS]
LA_WORDS = [w for w in LA_WORDS if len(w) >= 2]

LANG_ORDER = [
    "Etruscan", "Lemnian", "Eteocretan",
    "Hittite", "Luwian",
    "Hurrian", "Urartian",
    "Mycenaean_Greek", "Sumerian", "Ugaritic", "Egyptian",
]

VOWELS = mlfc.VOWELS
CONSONANTS = mlfc.CONSONANTS
ALPHABET = sorted(set(VOWELS) | set(CONSONANTS))   # 5 + 15 = 20 chars
START = "<"
END = ">"
ALPHA_PAD = ALPHABET + [START, END]


# ---------------------------------------------------------------------------
# Method 1: Kneser-Ney 4-gram language model
# ---------------------------------------------------------------------------
def kn_ngram_perplexity(train_words: list[str],
                         eval_words: list[str],
                         order: int = 4,
                         discount: float = 0.75) -> float:
    """Train an n-gram char LM with interpolated absolute discounting
    (a simplified Kneser-Ney variant) on train_words and return the
    per-character cross-entropy of eval_words in bits, then convert to
    perplexity = 2**H.

    Each word is wrapped with order-1 START symbols and one END symbol so
    that initial/final phonotactics are captured.

    The smoothing follows Jurafsky & Martin SLP3 ch.3 absolute-discount
    interpolation:
        p_kn(w | h) = max(c(h,w) - d, 0)/c(h)  +  lambda(h) * p_kn(w | h')
    with lambda(h) = d * |types after h| / c(h).
    The lowest-order model is the unigram; we floor with a tiny additive
    constant so unseen characters never give -inf.
    """
    if order < 1:
        raise ValueError("order must be >= 1")
    pad = START * (order - 1)
    # Counts at each order from 1..order
    ngram_counts: list[Counter] = [Counter() for _ in range(order)]
    history_counts: list[Counter] = [Counter() for _ in range(order)]
    history_types: list[defaultdict] = [defaultdict(set) for _ in range(order)]

    for w in train_words:
        s = pad + w + END
        for n in range(1, order + 1):
            for i in range(len(s) - n + 1):
                gram = s[i:i+n]
                ngram_counts[n-1][gram] += 1
                if n > 1:
                    h = gram[:-1]
                    nxt = gram[-1]
                    history_counts[n-1][h] += 1
                    history_types[n-1][h].add(nxt)

    V = len(set(ALPHA_PAD))
    floor = 1e-9

    # Unigram base distribution
    uni_total = sum(ngram_counts[0].values())
    def unigram_prob(c: str) -> float:
        return (ngram_counts[0].get(c, 0) + 1) / (uni_total + V)

    def kn_prob(history: str, ch: str) -> float:
        if not history:
            return unigram_prob(ch)
        n = len(history) + 1
        h_count = history_counts[n-1].get(history, 0)
        if h_count == 0:
            return kn_prob(history[1:], ch)
        c_full = ngram_counts[n-1].get(history + ch, 0)
        first = max(c_full - discount, 0.0) / h_count
        n_types = len(history_types[n-1].get(history, set()))
        lam = discount * n_types / h_count
        return first + lam * kn_prob(history[1:], ch)

    # Compute cross-entropy on eval set
    total_logp = 0.0
    total_chars = 0
    for w in eval_words:
        s = pad + w + END
        for i in range(order - 1, len(s)):
            history = s[i-(order-1):i]
            ch = s[i]
            p = kn_prob(history, ch)
            if p < floor:
                p = floor
            total_logp += math.log2(p)
            total_chars += 1
    if total_chars == 0:
        return float("inf")
    H = -total_logp / total_chars
    return 2.0 ** H


# ---------------------------------------------------------------------------
# Method 2: reservoir-style autoencoder embedding (deterministic, no training)
# ---------------------------------------------------------------------------
def reservoir_embedding(words: list[str], hidden: int = 128) -> np.ndarray:
    """Random-projection-RNN embedding.  We don't need to TRAIN an
    autoencoder to discover similarity structure: a fixed random RNN with
    the same seed acts as a deterministic, language-agnostic feature
    extractor whose state captures n-gram-like context.  This is the
    classic "echo state network" / reservoir approach (Jaeger 2001).

    Pipeline per word: one-hot per char -> matmul with W_in -> tanh ->
    h_t = tanh(W * h_{t-1} + W_in * x_t).  Mean-pool h_t over the word.
    Average the per-word embeddings to obtain the language vector.
    """
    rng = np.random.default_rng(RNG_SEED + 7)
    char2idx = {c: i for i, c in enumerate(ALPHA_PAD)}
    V = len(ALPHA_PAD)
    # Sparse-random reservoir with spectral radius < 1 to ensure echo state
    W_in = rng.standard_normal((hidden, V)) * 0.4
    W = rng.standard_normal((hidden, hidden)) * 0.1
    # Rescale W to spectral radius 0.85
    eig = np.linalg.eigvals(W)
    rho = float(np.max(np.abs(eig)))
    if rho > 0:
        W = W * (0.85 / rho)
    pooled = []
    for w in words:
        s = START + w + END
        h = np.zeros(hidden)
        states = []
        for ch in s:
            idx = char2idx.get(ch, char2idx[END])
            x = np.zeros(V); x[idx] = 1.0
            h = np.tanh(W @ h + W_in @ x)
            states.append(h.copy())
        if states:
            pooled.append(np.mean(states, axis=0))
    if not pooled:
        return np.zeros(hidden)
    return np.mean(pooled, axis=0)


def cosine_dist(u: np.ndarray, v: np.ndarray) -> float:
    nu = np.linalg.norm(u); nv = np.linalg.norm(v)
    if nu == 0 or nv == 0:
        return 1.0
    return 1.0 - float(np.dot(u, v) / (nu * nv))


# ---------------------------------------------------------------------------
# Method 3: LDA topic model on character bigrams of word types
# ---------------------------------------------------------------------------
def lda_topic_distribution(corpora: dict[str, list[str]],
                            target: list[str],
                            n_topics: int = 8) -> dict[str, np.ndarray]:
    """Treat each WORD as a document over character-bigrams.  Train LDA
    on the union of all reference words; then transform each language's
    bag of words into a single mean topic distribution per language.
    Compute Jensen-Shannon divergence between target and each reference.
    Returns: dict language -> mean topic distribution (length n_topics).
    """
    docs: list[str] = []
    spans: dict[str, tuple[int, int]] = {}
    cursor = 0
    for name, words in corpora.items():
        # Convert each word to a string of space-separated character bigrams
        for w in words:
            if len(w) < 2:
                continue
            bigrams = " ".join(w[i:i+2] for i in range(len(w) - 1))
            docs.append(bigrams)
        spans[name] = (cursor, len(docs))
        cursor = len(docs)
    target_start = len(docs)
    for w in target:
        if len(w) < 2:
            continue
        bigrams = " ".join(w[i:i+2] for i in range(len(w) - 1))
        docs.append(bigrams)
    target_end = len(docs)

    vec = CountVectorizer(token_pattern=r"\S+", min_df=1)
    X = vec.fit_transform(docs)
    lda = LatentDirichletAllocation(
        n_components=n_topics,
        max_iter=40,
        learning_method="batch",
        random_state=RNG_SEED,
    )
    lda.fit(X)
    doc_topic = lda.transform(X)   # (N_docs, n_topics)

    out: dict[str, np.ndarray] = {}
    for name, (a, b) in spans.items():
        if b > a:
            out[name] = doc_topic[a:b].mean(axis=0)
        else:
            out[name] = np.ones(n_topics) / n_topics
    if target_end > target_start:
        out["LinearA"] = doc_topic[target_start:target_end].mean(axis=0)
    else:
        out["LinearA"] = np.ones(n_topics) / n_topics
    return out


# ---------------------------------------------------------------------------
# Method 4: Discrete distribution divergences
# ---------------------------------------------------------------------------
def char_distribution(words: list[str], chars: list[str]) -> np.ndarray:
    cnt = Counter("".join(words))
    arr = np.array([cnt.get(c, 0) for c in chars], dtype=float)
    if arr.sum() == 0:
        return np.ones(len(chars)) / len(chars)
    return arr / arr.sum()


def ngram_distribution(words: list[str], n: int) -> tuple[list[str], np.ndarray]:
    cnt: Counter = Counter()
    for w in words:
        s = START + w + END
        for i in range(len(s) - n + 1):
            cnt[s[i:i+n]] += 1
    keys = sorted(cnt.keys())
    if not keys:
        return [], np.array([])
    total = sum(cnt.values())
    arr = np.array([cnt[k] / total for k in keys], dtype=float)
    return keys, arr


def align_distributions(p_keys: list[str], p: np.ndarray,
                         q_keys: list[str], q: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    union = sorted(set(p_keys) | set(q_keys))
    p_map = dict(zip(p_keys, p)); q_map = dict(zip(q_keys, q))
    pa = np.array([p_map.get(k, 0.0) for k in union])
    qa = np.array([q_map.get(k, 0.0) for k in union])
    # Tiny epsilon for Bhattacharyya
    eps = 1e-12
    pa = pa + eps; qa = qa + eps
    pa = pa / pa.sum(); qa = qa / qa.sum()
    return pa, qa


def total_variation(p: np.ndarray, q: np.ndarray) -> float:
    return 0.5 * float(np.sum(np.abs(p - q)))


def hellinger(p: np.ndarray, q: np.ndarray) -> float:
    return float(np.sqrt(0.5 * np.sum((np.sqrt(p) - np.sqrt(q)) ** 2)))


def bhattacharyya(p: np.ndarray, q: np.ndarray) -> float:
    bc = float(np.sum(np.sqrt(p * q)))
    bc = max(bc, 1e-12)
    return -math.log(bc)


# ---------------------------------------------------------------------------
# Method 5a: First-order Markov negative log-likelihood
# ---------------------------------------------------------------------------
def markov_nll(train_words: list[str], eval_words: list[str]) -> float:
    """Train a first-order Markov model (char bigrams) with Laplace
    smoothing on train_words; return per-character negative log-likelihood
    in bits of eval_words.
    """
    bigram_counts: dict[str, Counter] = defaultdict(Counter)
    state_counts: Counter = Counter()
    for w in train_words:
        s = START + w + END
        for i in range(len(s) - 1):
            a, b = s[i], s[i+1]
            bigram_counts[a][b] += 1
            state_counts[a] += 1
    V = len(ALPHA_PAD)
    total_logp = 0.0
    total_chars = 0
    for w in eval_words:
        s = START + w + END
        for i in range(len(s) - 1):
            a, b = s[i], s[i+1]
            num = bigram_counts.get(a, Counter()).get(b, 0) + 1
            den = state_counts.get(a, 0) + V
            p = num / den
            total_logp += math.log2(p)
            total_chars += 1
    if total_chars == 0:
        return float("inf")
    return -total_logp / total_chars   # bits per char


# ---------------------------------------------------------------------------
# Method 5b: gzip-based normalized compression distance
# ---------------------------------------------------------------------------
def gzip_size(text: str) -> int:
    raw = text.encode("utf-8")
    # Use the deflate / zlib payload with no header for tighter, more
    # repeatable compression independent of OS.
    return len(zlib.compress(raw, level=9))


def ncd(a: str, b: str) -> float:
    ca, cb = gzip_size(a), gzip_size(b)
    cab = gzip_size(a + b)
    return (cab - min(ca, cb)) / max(ca, cb)


# ---------------------------------------------------------------------------
# Method 6: Edit-distance nearest-neighbour analysis
# ---------------------------------------------------------------------------
def levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    la, lb = len(a), len(b)
    if la == 0:
        return lb
    if lb == 0:
        return la
    if la > lb:
        a, b = b, a
        la, lb = lb, la
    prev = list(range(la + 1))
    for j in range(1, lb + 1):
        curr = [j] + [0] * la
        bj = b[j-1]
        for i in range(1, la + 1):
            cost = 0 if a[i-1] == bj else 1
            curr[i] = min(prev[i] + 1, curr[i-1] + 1, prev[i-1] + cost)
        prev = curr
    return prev[la]


def normalized_levenshtein(a: str, b: str) -> float:
    if not a and not b:
        return 0.0
    return levenshtein(a, b) / max(len(a), len(b))


def nearest_neighbour_distances(target: list[str],
                                 reference: list[str],
                                 max_target: int | None = None) -> list[float]:
    """For each target word, find min normalized Levenshtein to any reference
    word.  If max_target given, sample uniformly without replacement.
    """
    if max_target is not None and len(target) > max_target:
        rng = random.Random(RNG_SEED + 11)
        target = rng.sample(target, max_target)
    out: list[float] = []
    ref_unique = list(set(reference))
    for tw in target:
        best = 1.0
        for rw in ref_unique:
            d = normalized_levenshtein(tw, rw)
            if d < best:
                best = d
                if best == 0.0:
                    break
        out.append(best)
    return out


# ---------------------------------------------------------------------------
# Helpers: rank from distance dict
# ---------------------------------------------------------------------------
def rank_languages(score_map: dict[str, float], smaller_is_closer: bool = True) -> list[tuple[int, str, float]]:
    items = list(score_map.items())
    items.sort(key=lambda x: x[1], reverse=not smaller_is_closer)
    return [(i+1, name, score) for i, (name, score) in enumerate(items)]


def print_block(out: list[str], title: str, char: str = "=") -> None:
    out.append("")
    out.append(char * 80)
    out.append(title)
    out.append(char * 80)
    out.append("")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    out: list[str] = []

    print_block(out, "ML REVALIDATION OF THE TYRSENIAN CLUSTERING FOR LINEAR A")
    out.append("Round 22 found Linear A clustering with Tyrsenian (Lemnian first")
    out.append("in 90.2 percent of cosine bootstraps; Eteocretan first in 95.5 percent")
    out.append("of Euclidean bootstraps).  This script applies SIX independent")
    out.append("methodology families to the same reference corpora (n-gram LM,")
    out.append("reservoir embedding, LDA, distribution divergences, compression-")
    out.append("based ID, edit-distance neighbours).  Method 5 is split into a")
    out.append("Markov-NLL stream (5a) and a gzip-NCD stream (5b) for a total")
    out.append("of seven independent rankings.")
    out.append("")
    out.append("Reference corpora:")
    out.append(f"  {'Language':<18}{'Family':<18}{'Types':>7}{'Tokens':>7}{'Chars':>8}")
    out.append("  " + "-" * 60)
    for name in LANG_ORDER:
        words = REF_WORDS[name]
        types = len(set(words))
        tokens = len(words)
        chars = sum(len(w) for w in words)
        out.append(f"  {name:<18}{REF_FAMILY[name]:<18}{types:>7}{tokens:>7}{chars:>8}")
    la_types = len(set(LA_WORDS))
    la_tokens = len(LA_WORDS)
    la_chars = sum(len(w) for w in LA_WORDS)
    out.append(f"  {'LinearA':<18}{'(target)':<18}{la_types:>7}{la_tokens:>7}{la_chars:>8}")

    # Track rankings across methods
    method_rankings: dict[str, list[str]] = {}

    # =====================================================================
    # METHOD 1: Kneser-Ney 4-gram perplexity
    # =====================================================================
    print_block(out, "METHOD 1: KNESER-NEY 4-GRAM CHARACTER LANGUAGE MODEL")
    out.append("Train an order-4 character LM with interpolated absolute-discount")
    out.append("smoothing on each reference corpus.  Compute per-character")
    out.append("perplexity of Linear A under each LM.  Lowest perplexity =")
    out.append("Linear A is most predictable under that language's phonotactics.")
    out.append("")
    out.append(f"  {'Rank':>4}  {'Language':<18}{'Family':<18}{'Perplexity':>12}")
    out.append("  " + "-" * 56)
    perps = {}
    for name in LANG_ORDER:
        ppl = kn_ngram_perplexity(REF_WORDS[name], LA_WORDS, order=4)
        perps[name] = ppl
    ranking = rank_languages(perps, smaller_is_closer=True)
    method_rankings["M1_KN4_perplexity"] = [n for _, n, _ in ranking]
    for r, name, score in ranking:
        out.append(f"  {r:>4}  {name:<18}{REF_FAMILY[name]:<18}{score:>12.3f}")

    # =====================================================================
    # METHOD 2: Reservoir embedding
    # =====================================================================
    print_block(out, "METHOD 2: RESERVOIR (FIXED-RNN) SEQUENCE EMBEDDING")
    out.append("Each word is fed through a deterministically seeded random RNN")
    out.append("(echo-state-network style; no training required).  Per-word")
    out.append("hidden states are mean-pooled, and per-language embeddings are")
    out.append("the mean over words.  Distance to Linear A = cosine.")
    out.append("")
    out.append(f"  {'Rank':>4}  {'Language':<18}{'Family':<18}{'CosDist':>12}")
    out.append("  " + "-" * 56)
    la_emb = reservoir_embedding(LA_WORDS)
    embs = {n: reservoir_embedding(REF_WORDS[n]) for n in LANG_ORDER}
    cos_d = {n: cosine_dist(la_emb, e) for n, e in embs.items()}
    ranking = rank_languages(cos_d, smaller_is_closer=True)
    method_rankings["M2_reservoir_cosine"] = [n for _, n, _ in ranking]
    for r, name, score in ranking:
        out.append(f"  {r:>4}  {name:<18}{REF_FAMILY[name]:<18}{score:>12.4f}")

    # =====================================================================
    # METHOD 3: LDA topic distribution
    # =====================================================================
    print_block(out, "METHOD 3: LDA TOPIC MODEL ON CHARACTER BIGRAMS")
    out.append("Each word is a 'document' of space-separated character bigrams.")
    out.append("LDA with 8 topics fit on the union of all corpora; per-language")
    out.append("mean topic distribution; distance = Jensen-Shannon divergence.")
    out.append("")
    out.append(f"  {'Rank':>4}  {'Language':<18}{'Family':<18}{'JSDiv':>12}")
    out.append("  " + "-" * 56)
    topic_dists = lda_topic_distribution(
        {n: REF_WORDS[n] for n in LANG_ORDER},
        LA_WORDS,
        n_topics=8,
    )
    la_topic = topic_dists["LinearA"]
    js = {}
    for name in LANG_ORDER:
        d = float(jensenshannon(la_topic, topic_dists[name], base=2.0))
        # jensenshannon returns sqrt of JS divergence, square it for the divergence itself
        js[name] = d * d
    ranking = rank_languages(js, smaller_is_closer=True)
    method_rankings["M3_LDA_JS"] = [n for _, n, _ in ranking]
    for r, name, score in ranking:
        out.append(f"  {r:>4}  {name:<18}{REF_FAMILY[name]:<18}{score:>12.5f}")

    # =====================================================================
    # METHOD 4: Discrete distribution divergences
    # =====================================================================
    print_block(out, "METHOD 4: DISCRETE DISTRIBUTION DIVERGENCES")
    out.append("Vowel, consonant, character-bigram and character-trigram")
    out.append("distributions compared via Total-Variation, Hellinger, and")
    out.append("Bhattacharyya distances.  Lower = more similar.")
    out.append("")

    # Build LA distributions once
    la_vowel = char_distribution(LA_WORDS, VOWELS)
    la_cons  = char_distribution(LA_WORDS, CONSONANTS)
    la_bi_keys, la_bi = ngram_distribution(LA_WORDS, 2)
    la_tri_keys, la_tri = ngram_distribution(LA_WORDS, 3)

    granularities: list[tuple[str, callable]] = [
        ("vowel",   lambda w: (VOWELS, char_distribution(w, VOWELS))),
        ("consonant", lambda w: (CONSONANTS, char_distribution(w, CONSONANTS))),
        ("bigram",  lambda w: ngram_distribution(w, 2)),
        ("trigram", lambda w: ngram_distribution(w, 3)),
    ]
    metrics: list[tuple[str, callable]] = [
        ("TV",   total_variation),
        ("Hell", hellinger),
        ("Bhat", bhattacharyya),
    ]

    # Build a (granularity x metric) table
    out.append("Per-language scores (lower = closer to Linear A):")
    out.append("")
    header = f"  {'Language':<18}"
    for g, _ in granularities:
        for m, _ in metrics:
            header += f"{g[:3]+'_'+m:>10}"
    out.append(header)
    out.append("  " + "-" * (18 + 10 * 12))

    method4_score: dict[str, dict[str, float]] = defaultdict(dict)
    for name in LANG_ORDER:
        words = REF_WORDS[name]
        line = f"  {name:<18}"
        for g_name, g_fn in granularities:
            ref_keys, ref_dist = g_fn(words)
            la_keys, la_dist = g_fn(LA_WORDS)
            if g_name in ("vowel", "consonant"):
                p = la_dist; q = ref_dist
                # already aligned to fixed alphabet
                p = p + 1e-12; q = q + 1e-12
                p = p / p.sum(); q = q / q.sum()
            else:
                p, q = align_distributions(la_keys, la_dist, ref_keys, ref_dist)
            for m_name, m_fn in metrics:
                v = m_fn(p, q)
                method4_score[name][f"{g_name}_{m_name}"] = v
                line += f"{v:>10.4f}"
        out.append(line)

    # Aggregate the 12 sub-distances per language by mean rank.  Lower =
    # closer.  We rank each (g,m) column independently 1..N then average.
    out.append("")
    out.append("Aggregate ranking (mean rank across the 12 (granularity,metric) cells):")
    out.append(f"  {'Rank':>4}  {'Language':<18}{'Family':<18}{'MeanRk':>8}")
    out.append("  " + "-" * 52)
    sub_keys = []
    for g, _ in granularities:
        for m, _ in metrics:
            sub_keys.append(f"{g}_{m}")
    rank_matrix: dict[str, list[int]] = {n: [] for n in LANG_ORDER}
    for k in sub_keys:
        vals = [(method4_score[n][k], n) for n in LANG_ORDER]
        vals.sort()
        for r, (_v, n) in enumerate(vals, 1):
            rank_matrix[n].append(r)
    mean_rank = {n: float(np.mean(rank_matrix[n])) for n in LANG_ORDER}
    ranking = rank_languages(mean_rank, smaller_is_closer=True)
    method_rankings["M4_dist_divergence"] = [n for _, n, _ in ranking]
    for r, name, score in ranking:
        out.append(f"  {r:>4}  {name:<18}{REF_FAMILY[name]:<18}{score:>8.2f}")

    # =====================================================================
    # METHOD 5a: First-order Markov NLL
    # =====================================================================
    print_block(out, "METHOD 5a: FIRST-ORDER MARKOV NEGATIVE LOG-LIKELIHOOD")
    out.append("Bigram char Markov model with Laplace smoothing trained on each")
    out.append("reference; per-character NLL of Linear A in bits.  Lower = better")
    out.append("fit.")
    out.append("")
    out.append(f"  {'Rank':>4}  {'Language':<18}{'Family':<18}{'NLL_bits/ch':>14}")
    out.append("  " + "-" * 58)
    nlls = {n: markov_nll(REF_WORDS[n], LA_WORDS) for n in LANG_ORDER}
    ranking = rank_languages(nlls, smaller_is_closer=True)
    method_rankings["M5a_markov_NLL"] = [n for _, n, _ in ranking]
    for r, name, score in ranking:
        out.append(f"  {r:>4}  {name:<18}{REF_FAMILY[name]:<18}{score:>14.4f}")

    # =====================================================================
    # METHOD 5b: gzip Normalized Compression Distance
    # =====================================================================
    print_block(out, "METHOD 5b: GZIP NORMALIZED COMPRESSION DISTANCE")
    out.append("NCD(A,B) = (C(A+B) - min(C(A),C(B))) / max(C(A),C(B)).")
    out.append("Each corpus is concatenated as one newline-separated string.")
    out.append("Lower = greater shared structure with Linear A.")
    out.append("")
    out.append(f"  {'Rank':>4}  {'Language':<18}{'Family':<18}{'NCD':>10}")
    out.append("  " + "-" * 54)
    la_str = "\n".join(LA_WORDS)
    ncds = {}
    for name in LANG_ORDER:
        ref_str = "\n".join(REF_WORDS[name])
        ncds[name] = ncd(la_str, ref_str)
    ranking = rank_languages(ncds, smaller_is_closer=True)
    method_rankings["M5b_gzip_NCD"] = [n for _, n, _ in ranking]
    for r, name, score in ranking:
        out.append(f"  {r:>4}  {name:<18}{REF_FAMILY[name]:<18}{score:>10.4f}")

    # =====================================================================
    # METHOD 6: Edit-distance nearest neighbours
    # =====================================================================
    print_block(out, "METHOD 6: EDIT-DISTANCE NEAREST-NEIGHBOUR ANALYSIS")
    out.append("For each Linear A word (sampled to 600 if larger), find its")
    out.append("minimum normalized Levenshtein distance to any word in each")
    out.append("reference corpus.  Aggregate via mean and proportion-very-close")
    out.append("(distance < 0.3) and proportion-exact (distance == 0.0).")
    out.append("")
    sample_n = 600
    out.append(f"  {'Rank':>4}  {'Language':<18}{'Family':<18}{'meanDist':>10}{'<0.3 frac':>10}{'exact':>8}")
    out.append("  " + "-" * 72)
    nn_summary = {}
    for name in LANG_ORDER:
        dists = nearest_neighbour_distances(LA_WORDS, REF_WORDS[name], max_target=sample_n)
        if dists:
            mean = float(np.mean(dists))
            close_frac = sum(1 for d in dists if d < 0.3) / len(dists)
            exact_frac = sum(1 for d in dists if d == 0.0) / len(dists)
        else:
            mean = 1.0; close_frac = 0.0; exact_frac = 0.0
        nn_summary[name] = (mean, close_frac, exact_frac)
    ranking = rank_languages({n: nn_summary[n][0] for n in LANG_ORDER},
                              smaller_is_closer=True)
    method_rankings["M6_edit_NN"] = [n for _, n, _ in ranking]
    for r, name, _ in ranking:
        mean, close_frac, exact_frac = nn_summary[name]
        out.append(f"  {r:>4}  {name:<18}{REF_FAMILY[name]:<18}"
                   f"{mean:>10.4f}{close_frac:>10.3f}{exact_frac:>8.3f}")

    # =====================================================================
    # CROSS-METHOD SYNTHESIS
    # =====================================================================
    print_block(out, "CROSS-METHOD SYNTHESIS")
    method_keys = list(method_rankings.keys())
    out.append(f"Methods used: {len(method_keys)}")
    for k in method_keys:
        out.append(f"  - {k}")
    out.append("")

    # 1) Top-1 winner table
    out.append("Top-1 closest reference language per method:")
    out.append(f"  {'Method':<22}{'Rank-1':<18}{'Rank-2':<18}{'Rank-3':<18}")
    out.append("  " + "-" * 76)
    for k in method_keys:
        rk = method_rankings[k]
        line = f"  {k:<22}"
        for n in rk[:3]:
            line += f"{n:<18}"
        out.append(line)
    out.append("")

    # 2) Mean rank per language across methods
    rank_mat = np.zeros((len(LANG_ORDER), len(method_keys)))
    for j, m in enumerate(method_keys):
        order = method_rankings[m]
        for i, lang in enumerate(LANG_ORDER):
            rank_mat[i, j] = order.index(lang) + 1
    mean_ranks = rank_mat.mean(axis=1)
    median_ranks = np.median(rank_mat, axis=1)
    var_ranks = rank_mat.var(axis=1)
    out.append("Aggregate ranking across all 6 methods (lower mean rank = closer to LA):")
    out.append(f"  {'Rank':>4}  {'Language':<18}{'Family':<18}"
               f"{'meanRk':>8}{'medRk':>7}{'varRk':>8}{'best':>5}{'worst':>6}")
    out.append("  " + "-" * 76)
    aggregate = sorted(zip(LANG_ORDER, mean_ranks, median_ranks, var_ranks),
                       key=lambda x: x[1])
    for r, (name, mr, md, vr) in enumerate(aggregate, 1):
        idx = LANG_ORDER.index(name)
        best = int(rank_mat[idx].min())
        worst = int(rank_mat[idx].max())
        out.append(f"  {r:>4}  {name:<18}{REF_FAMILY[name]:<18}"
                   f"{mr:>8.2f}{md:>7.1f}{vr:>8.2f}{best:>5d}{worst:>6d}")
    out.append("")

    # 3) Rank-correlation between methods (Spearman)
    out.append("Method-vs-method Spearman rank correlation:")
    out.append("  (positive = methods agree which language is closest)")
    out.append("")
    header = "  " + " " * 20
    for k in method_keys:
        header += f"{k[:14]:>15}"
    out.append(header)
    for j1, k1 in enumerate(method_keys):
        line = f"  {k1[:18]:<20}"
        for j2, k2 in enumerate(method_keys):
            r1 = rank_mat[:, j1]
            r2 = rank_mat[:, j2]
            sp, _ = stats.spearmanr(r1, r2)
            line += f"{sp:>15.3f}"
        out.append(line)
    out.append("")

    # 4) Family-level aggregation: mean of mean ranks of all members per family
    family_members: dict[str, list[str]] = defaultdict(list)
    for n in LANG_ORDER:
        family_members[REF_FAMILY[n]].append(n)
    out.append("Family-level mean rank (collapsing members):")
    out.append(f"  {'Rank':>4}  {'Family':<18}{'Members':<28}{'meanRk':>8}")
    out.append("  " + "-" * 62)
    fam_means = []
    for fam, members in family_members.items():
        idxs = [LANG_ORDER.index(m) for m in members]
        fam_mean = float(rank_mat[idxs, :].mean())
        fam_means.append((fam, members, fam_mean))
    fam_means.sort(key=lambda x: x[2])
    for r, (fam, members, score) in enumerate(fam_means, 1):
        members_str = ",".join(members)
        if len(members_str) > 26:
            members_str = members_str[:25] + "*"
        out.append(f"  {r:>4}  {fam:<18}{members_str:<28}{score:>8.2f}")
    out.append("")

    # 5) Tyrsenian-vs-rest robustness: in how many of the 6 methods is at
    #    least one Tyrsenian language in the top-3?
    tyr_set = {"Etruscan", "Lemnian", "Eteocretan"}
    tyr_top1_count = 0
    tyr_top3_count = 0
    tyr_top5_count = 0
    for k in method_keys:
        rk = method_rankings[k]
        if rk[0] in tyr_set:
            tyr_top1_count += 1
        if any(x in tyr_set for x in rk[:3]):
            tyr_top3_count += 1
        if any(x in tyr_set for x in rk[:5]):
            tyr_top5_count += 1
    n_methods = len(method_keys)
    out.append("Tyrsenian-cluster survival across the 6 methods:")
    out.append(f"  Methods placing a Tyrsenian language at rank 1 : {tyr_top1_count}/{n_methods}")
    out.append(f"  Methods placing a Tyrsenian language in top-3  : {tyr_top3_count}/{n_methods}")
    out.append(f"  Methods placing a Tyrsenian language in top-5  : {tyr_top5_count}/{n_methods}")
    out.append("")

    # Same for Anatolian and Hurro-Urartian for context
    for fam, members in [
        ("Anatolian", {"Hittite", "Luwian"}),
        ("Hurro-Urartian", {"Hurrian", "Urartian"}),
    ]:
        t1 = sum(1 for k in method_keys if method_rankings[k][0] in members)
        t3 = sum(1 for k in method_keys if any(x in members for x in method_rankings[k][:3]))
        t5 = sum(1 for k in method_keys if any(x in members for x in method_rankings[k][:5]))
        out.append(f"Comparison family {fam}:")
        out.append(f"  Methods placing a {fam} language at rank 1 : {t1}/{n_methods}")
        out.append(f"  Methods placing a {fam} language in top-3  : {t3}/{n_methods}")
        out.append(f"  Methods placing a {fam} language in top-5  : {t5}/{n_methods}")
        out.append("")

    # 6) Final verdict
    print_block(out, "FINAL VERDICT")
    best = aggregate[0]
    runner = aggregate[1]
    out.append(f"Aggregate rank-1 language: {best[0]} ({REF_FAMILY[best[0]]})")
    out.append(f"Aggregate rank-2 language: {runner[0]} ({REF_FAMILY[runner[0]]})")
    out.append("")
    if tyr_top3_count >= max(4, n_methods - 1):
        verdict = ("ROBUST: a Tyrsenian language sits in the top-3 of "
                   f"{tyr_top3_count}/{n_methods} methods.  Round 22's finding survives "
                   "this independent revalidation.")
    elif tyr_top1_count >= n_methods // 2:
        verdict = ("PARTIALLY ROBUST: a Tyrsenian language wins outright in "
                   f"{tyr_top1_count}/{n_methods} methods but does not dominate every "
                   "comparison.  Result is consistent with a Tyrsenian affinity, "
                   "though some methods see other neighbours first.")
    else:
        verdict = ("WEAK: Tyrsenian languages do not consistently top the "
                   "ranking under independent methods.  Round 22's finding "
                   "may be specific to that feature pipeline and should be "
                   "reframed.")
    out.append(verdict)
    out.append("")
    out.append("Per-method top language summary (for cross-reference):")
    for k in method_keys:
        rk = method_rankings[k]
        family = REF_FAMILY[rk[0]]
        out.append(f"  {k:<22} -> {rk[0]} ({family})")
    out.append("")
    out.append("=" * 80)
    out.append("END OF REPORT")
    out.append("=" * 80)

    text = "\n".join(out) + "\n"
    OUT_PATH.write_text(text, encoding="utf-8")
    sys.stdout.write(text)


if __name__ == "__main__":
    main()
