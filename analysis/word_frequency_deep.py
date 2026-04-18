"""
Comprehensive Word Frequency Analysis of the Linear A Corpus

Extracts all syllabographic words from the full corpus (1,721 inscriptions),
builds complete frequency tables, fits Zipf's law, traces vocabulary growth,
analyses hapax legomena, classifies core vocabulary, compares frequencies
across inscription types, and detects formulaic bigrams and multi-word
sequences.

Outputs results to word_frequency_deep_results.txt and generates plots.
"""

import json
import re
import math
import os
import sys
from collections import Counter, defaultdict, OrderedDict
from itertools import islice

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUTPUT = "E:/OneDrive/Coding/LinA/analysis/word_frequency_deep_results.txt"
PLOT_DIR = "E:/OneDrive/Coding/LinA/analysis/plots"

# ---------------------------------------------------------------------------
# Known logograms, ideograms, commodity signs, and their compounds
# ---------------------------------------------------------------------------
LOGOGRAMS = {
    "GRA", "OLE", "VIN", "NI", "CYP", "OLIV", "VIR", "OVIS", "CAP", "BOS",
    "SUS", "TELA", "GAL", "AROM", "HIDE", "VAS", "FIC", "LANA", "AES",
    "AUR", "ARG", "COR", "HORD", "LUNA", "SOL", "EQU",
    "L", "E", "J", "D", "PYC",
}

# Non-syllabographic standalone signs that appear as logographic abbreviations
SINGLE_LOGOGRAMS = {
    "GRA", "VIN", "OLE", "CYP", "OLIV", "CAP", "BOS", "SUS", "NI",
    "TELA", "GAL", "AROM", "FIC", "LANA", "VAS", "L",
}

# Word-divider character
WORD_DIVIDER = "\u10101"  # Linear A word divider

# Fraction patterns
FRACTION_RE = re.compile(
    r'^[\d\u00b9\u00b2\u00b3\u2070-\u209f\u2044\u2150-\u215f/\s.,]+$'
)

# Damage marker and other non-text
DAMAGE_CHARS = {"\u10f6b", "\u10f53", "\u10f49", "\u10f45", "\u10f41",
                "\u10f47", "\u10f4d", "\u10f55"}

# Signs that are known transaction/accounting logograms when standalone
TRANSACTION_LOGOGRAMS_SINGLE = {"KU", "SI", "TE", "KI"}

# ---------------------------------------------------------------------------
# Classification helpers
# ---------------------------------------------------------------------------

def is_number(w):
    """True if the token is a pure number (integer, fraction, or mixed)."""
    s = w.strip()
    if not s:
        return True
    # Pure digits
    if re.match(r'^\d+$', s):
        return True
    # Fractions
    if FRACTION_RE.match(s):
        return True
    # Approximate fractions
    if s.startswith("\u2248"):  # ≈
        return True
    if s == "double mina":
        return True
    return False


def is_logographic(w):
    """True if the token is a logogram or logographic compound."""
    s = w.strip()
    if not s:
        return False
    # Sign numbers like *301, *188
    if re.match(r'^\*\d+', s):
        return True
    # Compounds with + (OLE+U, GRA+PA, etc.)
    if '+' in s:
        return True
    # Standalone known logograms
    if s in SINGLE_LOGOGRAMS:
        return True
    # Split on hyphens and check if any part is a logogram
    parts = re.split(r'[+]', s)
    if any(p.strip() in LOGOGRAMS for p in parts):
        return True
    return False


def is_syllabographic(w):
    """True if the word is a syllabographic sequence (actual language words).

    Includes both multi-syllable (hyphenated) words AND single standalone
    signs that may be abbreviations.
    """
    s = w.strip()
    if not s:
        return False
    # Skip dividers, damage, punctuation
    if s in (WORD_DIVIDER, "\u2014", "None", "/", "?", "\u2248"):
        return False
    # Skip if all characters are non-Latin (damage markers, etc.)
    if not re.search(r'[A-Z]', s):
        return False
    # Skip numbers
    if is_number(s):
        return False
    # Skip logograms
    if is_logographic(s):
        return False
    # Must have at least one uppercase letter
    return True


def is_multisyllable_word(w):
    """True if the word is a multi-syllable (hyphenated) syllabographic word.

    These are the 'real' language words -- names, verbs, nouns, etc.
    Single unhyphenated signs (KU, KA, SI, etc.) are excluded here; they
    are typically sealing signs on nodules or abbreviations on tablets.
    """
    s = w.strip()
    if not is_syllabographic(s):
        return False
    # Must contain a hyphen (multi-syllable) OR be a known subscripted form
    if "-" in s:
        return True
    # Some single-sign forms with subscripts are variant readings of
    # two-sign words (e.g., PA3 = pa3, RA2 = ra2) -- still single signs
    return False


def is_single_sign(w):
    """True if the word is a standalone single syllabographic sign."""
    s = w.strip()
    if not is_syllabographic(s):
        return False
    return "-" not in s


def syllable_count(word):
    """Count syllables in a hyphenated word."""
    parts = word.strip().split("-")
    return len([p for p in parts if p.strip()])


def normalize_word(w):
    """Normalize variant subscript digits for comparison."""
    return w.strip()


def get_entry_words(words_list):
    """
    Get the 'entry' words from an inscription -- the first syllabographic
    word on each line/section. These are the heading positions where
    personal names and key terms typically appear.
    """
    entries = []
    at_line_start = True
    for w in words_list:
        if w == "\n":
            at_line_start = True
            continue
        s = w.strip()
        if not s or is_number(s) or s == WORD_DIVIDER:
            continue
        if at_line_start and is_syllabographic(s):
            entries.append(s)
            at_line_start = False
        elif is_syllabographic(s):
            at_line_start = False
    return entries


# ---------------------------------------------------------------------------
# Core vocabulary classification (manual, based on scholarship)
# ---------------------------------------------------------------------------
# These classifications draw on Younger, Davis, Schoep, Duhoux, and others.
# Categories: FUNC=function/grammatical, TRANS=transaction, NAME=place name,
#             PERS=personal name, CONTENT=content word, UNKNOWN=uncertain

CORE_CLASSIFICATIONS = {
    # Transaction / accounting terms
    "KI-RO": "TRANS",       # total, balance (cf. Linear B ki-ri-to)
    "KU-RO": "TRANS",       # grand total
    "KI-RE-TA": "TRANS",    # owed, obligation
    "KI-RE-TA-NA": "TRANS", # variant of KI-RE-TA
    "PO-TO-KU-RO": "TRANS", # sub-total?
    "KU-RA": "TRANS",       # fraction/portion
    "KU-NI-SU": "TRANS",    # total variant?

    # Likely function words / grammatical
    "A-DU": "FUNC",         # to/for? (dative marker?)
    "TE-KI": "FUNC",        # and/with?
    "JA": "FUNC",           # conjunction or relative?
    "I-NA": "FUNC",         # in/at? (locative?)

    # Place names
    "PA-I-TO": "NAME",      # Phaistos
    "KA-PA": "NAME",        # place name
    "SU-KI-RI-TA": "NAME",  # place name (Sybrita?)
    "DA-ME": "NAME",        # place name
    "TU-RU-SA": "NAME",     # place name
    "SE-TO-I-JA": "NAME",   # Setoia, place name
    "PA-JA-RE": "NAME",     # place name
    "U-MI-NA-SI": "NAME",   # Amnisos?

    # Libation formula words
    "A-TA-I-*301-WA-JA": "CONTENT",   # libation formula opening
    "JA-SA-SA-RA-ME": "CONTENT",      # deity? (Asasarame)
    "U-NA-KA-NA-SI": "CONTENT",       # libation formula element
    "I-PI-NA-MA": "CONTENT",          # libation formula element
    "SI-RU-TE": "CONTENT",            # libation formula verb?
    "A-SA-SA-RA": "CONTENT",          # deity stem
    "JA-DI-KI-TE-TE": "CONTENT",     # libation formula element
    "DU-PU2-RE": "CONTENT",           # to the lord? (cf. Hurrian)

    # Content words (nouns, verbs, likely meaningful terms)
    "QE-RA2-U": "CONTENT",  # appears in heading position, name/title?
    "A-KA-RU": "CONTENT",   # heading term
    "DA-I": "CONTENT",      # give? (cf. Semitic d-n?)
    "DA-QE-RA": "CONTENT",  # a type of goods?
    "QA-QA-RU": "CONTENT",  # term in lists
    "PI-TA-JA": "CONTENT",  # name or term
    "SA-RA2": "CONTENT",    # term in heading position
    "A-DI-KI-TE": "CONTENT",  # variant of JA-DI-KI-TE
    "A-RA-NA-RE": "CONTENT",  # appears in lists
    "DA-WA-*306": "CONTENT",  # heading term
}


# ---------------------------------------------------------------------------
# Main analysis
# ---------------------------------------------------------------------------

def load_corpus():
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    data = load_corpus()
    os.makedirs(PLOT_DIR, exist_ok=True)

    out = []   # accumulate output lines

    # -----------------------------------------------------------------------
    # 1. Extract ALL words, separate syllabographic from logographic/numeric
    # -----------------------------------------------------------------------
    all_sylla_tokens = []         # (word, inscription_id) -- ALL syllabographic
    all_multi_tokens = []         # (word, inscription_id) -- multi-syllable only
    all_single_tokens = []        # (word, inscription_id) -- single signs only
    all_logo_tokens = []          # (word, inscription_id)
    all_numeric_tokens = []       # (word, inscription_id)
    inscription_words = {}        # id -> list of multi-syllable words (in order)
    inscription_all_words = {}    # id -> list of ALL syllabographic words (in order)
    inscription_all_tokens = {}   # id -> list of all tokens in order
    entry_words_all = {}          # id -> entry-position words

    for insc_id, insc in sorted(data.items()):
        words = insc.get("transliteratedWords", [])
        multi_words = []
        all_words = []
        all_tokens = []
        for w in words:
            if w == "\n":
                all_tokens.append("\n")
                continue
            s = w.strip()
            if not s or s == "None":
                continue
            all_tokens.append(s)
            if is_syllabographic(s):
                all_sylla_tokens.append((s, insc_id))
                all_words.append(s)
                if is_multisyllable_word(s):
                    all_multi_tokens.append((s, insc_id))
                    multi_words.append(s)
                else:
                    all_single_tokens.append((s, insc_id))
            elif is_logographic(s):
                all_logo_tokens.append((s, insc_id))
            elif is_number(s):
                all_numeric_tokens.append((s, insc_id))
            # else: dividers, damage markers, punctuation -- skip

        inscription_words[insc_id] = multi_words
        inscription_all_words[insc_id] = all_words
        inscription_all_tokens[insc_id] = all_tokens
        entry_words_all[insc_id] = get_entry_words(words)

    total_sylla = len(all_sylla_tokens)
    total_multi = len(all_multi_tokens)
    total_single = len(all_single_tokens)
    total_logo = len(all_logo_tokens)
    total_numeric = len(all_numeric_tokens)

    out.append("=" * 90)
    out.append("COMPREHENSIVE WORD FREQUENCY ANALYSIS OF THE LINEAR A CORPUS")
    out.append("=" * 90)
    out.append("")
    out.append("SECTION 1: TOKEN EXTRACTION SUMMARY")
    out.append("-" * 90)
    out.append(f"  Total inscriptions in corpus:        {len(data):,}")
    out.append(f"  Syllabographic tokens (all):         {total_sylla:,}")
    out.append(f"    Multi-syllable words (hyphenated): {total_multi:,}")
    out.append(f"    Single standalone signs:           {total_single:,}")
    out.append(f"  Logographic/ideographic tokens:      {total_logo:,}")
    out.append(f"  Numeric tokens:                      {total_numeric:,}")
    out.append(f"  Total analysed tokens:               {total_sylla + total_logo + total_numeric:,}")
    out.append("")
    out.append("  NOTE: Single standalone signs (KU, KA, SI, RO, etc.) are mostly")
    out.append("  sealing signs on nodules or commodity abbreviations on tablets.")
    out.append("  The primary analysis below focuses on MULTI-SYLLABLE words,")
    out.append("  which represent actual language vocabulary. Single signs are")
    out.append("  analysed separately in Section 1b.")
    out.append("")

    # -----------------------------------------------------------------------
    # 2. Build complete frequency table of every MULTI-SYLLABLE word
    # -----------------------------------------------------------------------
    word_freq = Counter()
    word_sites = defaultdict(set)
    word_supports = defaultdict(set)
    word_inscriptions = defaultdict(set)

    for w, insc_id in all_multi_tokens:
        word_freq[w] += 1
        insc = data[insc_id]
        word_sites[w].add(insc.get("site", "unknown"))
        word_supports[w].add(insc.get("support", "unknown"))
        word_inscriptions[w].add(insc_id)

    vocab_size = len(word_freq)
    out.append(f"  Unique multi-syllable word types:    {vocab_size:,}")
    ttr = vocab_size / total_multi if total_multi > 0 else 0
    out.append(f"  Type-token ratio:                    {ttr:.4f}")
    out.append("")

    # Also build single-sign frequency for reference
    single_freq = Counter()
    single_sites = defaultdict(set)
    single_supports = defaultdict(set)
    for w, insc_id in all_single_tokens:
        single_freq[w] += 1
        insc = data[insc_id]
        single_sites[w].add(insc.get("site", "unknown"))
        single_supports[w].add(insc.get("support", "unknown"))

    # Frequency distribution of multi-syllable words
    freq_dist = Counter(word_freq.values())
    out.append("  Frequency distribution (multi-syllable words):")
    out.append(f"    {'Frequency':>10}  {'# Words':>8}  {'Cumul %':>8}")
    out.append(f"    {'----------':>10}  {'--------':>8}  {'--------':>8}")
    cumul = 0
    for f_val in sorted(freq_dist.keys()):
        count = freq_dist[f_val]
        cumul += count
        pct = cumul / vocab_size * 100
        if f_val <= 10 or f_val in (15, 20, 25, 30, 40, 50, 75, 100):
            out.append(f"    {f_val:>10}  {count:>8}  {pct:>7.1f}%")
    out.append("")

    hapax = [w for w, c in word_freq.items() if c == 1]
    dis_legomena = [w for w, c in word_freq.items() if c == 2]
    out.append(f"  Hapax legomena (freq=1):             {len(hapax)} ({len(hapax)/vocab_size*100:.1f}% of vocabulary)")
    out.append(f"  Dis legomena (freq=2):               {len(dis_legomena)} ({len(dis_legomena)/vocab_size*100:.1f}% of vocabulary)")
    out.append("")

    # -----------------------------------------------------------------------
    # 1b. SINGLE SIGN analysis
    # -----------------------------------------------------------------------
    out.append("")
    out.append("=" * 90)
    out.append("SECTION 1b: SINGLE STANDALONE SIGN ANALYSIS")
    out.append("=" * 90)
    out.append("")
    out.append("  These are single (unhyphenated) signs appearing as separate tokens.")
    out.append("  On nodules they are primarily sealing signs; on tablets they may be")
    out.append("  abbreviations, commodity notations, or isolated syllabograms.")
    out.append("")
    out.append(f"  Total single sign tokens: {total_single}")
    out.append(f"  Unique single signs: {len(single_freq)}")
    out.append("")
    out.append(f"  {'Sign':<10} {'Total':>6} {'Nodule':>7} {'Tablet':>7} {'Other':>6}  {'Likely function'}")
    out.append(f"  {'----------':<10} {'------':>6} {'-------':>7} {'-------':>7} {'------':>6}  {'---------------'}")

    # Count by support per single sign
    single_by_support = defaultdict(Counter)
    for w, insc_id in all_single_tokens:
        sup = data[insc_id].get("support", "other")
        single_by_support[w][sup] += 1

    for sign, freq in single_freq.most_common(30):
        nod = single_by_support[sign].get("Nodule", 0)
        tab = single_by_support[sign].get("Tablet", 0)
        oth = freq - nod - tab
        # Infer function
        if nod > freq * 0.7:
            func = "sealing sign"
        elif tab > freq * 0.7:
            func = "abbreviation / commodity?"
        else:
            func = "mixed"
        out.append(f"  {sign:<10} {freq:>6} {nod:>7} {tab:>7} {oth:>6}  {func}")
    out.append("")

    # -----------------------------------------------------------------------
    # 3. Top 100 multi-syllable words with frequency, sites, support types
    # -----------------------------------------------------------------------
    out.append("")
    out.append("=" * 90)
    out.append("SECTION 3: TOP 100 MOST FREQUENT MULTI-SYLLABLE WORDS")
    out.append("=" * 90)
    out.append("")
    out.append(f"{'Rank':>4}  {'Word':<25} {'Freq':>5} {'#Sites':>6} {'#Types':>6}  {'Sites (sample)':<30}")
    out.append(f"{'----':>4}  {'-------------------------':<25} {'-----':>5} {'------':>6} {'------':>6}  {'------------------------------':<30}")

    for rank, (w, freq) in enumerate(word_freq.most_common(100), 1):
        sites = word_sites[w]
        supports = word_supports[w]
        site_sample = ", ".join(sorted(sites)[:3])
        if len(sites) > 3:
            site_sample += "..."
        out.append(f"{rank:>4}  {w:<25} {freq:>5} {len(sites):>6} {len(supports):>6}  {site_sample:<30}")

    # -----------------------------------------------------------------------
    # 4. Zipf's law fit
    # -----------------------------------------------------------------------
    out.append("")
    out.append("")
    out.append("=" * 90)
    out.append("SECTION 4: ZIPF'S LAW ANALYSIS")
    out.append("=" * 90)
    out.append("")

    ranked = word_freq.most_common()
    ranks = []
    freqs = []
    log_ranks = []
    log_freqs = []
    for i, (w, f) in enumerate(ranked, 1):
        ranks.append(i)
        freqs.append(f)
        log_ranks.append(math.log10(i))
        log_freqs.append(math.log10(f) if f > 0 else 0)

    # Linear regression on log-log: log(f) = slope * log(r) + intercept
    n = len(log_ranks)
    if n > 1:
        sum_x = sum(log_ranks)
        sum_y = sum(log_freqs)
        sum_xy = sum(x * y for x, y in zip(log_ranks, log_freqs))
        sum_x2 = sum(x * x for x in log_ranks)
        sum_y2 = sum(y * y for y in log_freqs)

        denom = n * sum_x2 - sum_x * sum_x
        if denom != 0:
            slope = (n * sum_xy - sum_x * sum_y) / denom
            intercept = (sum_y - slope * sum_x) / n
        else:
            slope = 0
            intercept = 0

        # R-squared
        ss_res = sum((y - (slope * x + intercept)) ** 2
                      for x, y in zip(log_ranks, log_freqs))
        mean_y = sum_y / n
        ss_tot = sum((y - mean_y) ** 2 for y in log_freqs)
        r_squared = 1 - ss_res / ss_tot if ss_tot != 0 else 0
    else:
        slope = intercept = r_squared = 0

    out.append(f"  Zipf's law: log(frequency) = {slope:.4f} * log(rank) + {intercept:.4f}")
    out.append(f"  Slope (alpha):  {slope:.4f}   (ideal Zipf = -1.0)")
    out.append(f"  R-squared:      {r_squared:.4f}")
    out.append("")

    if abs(slope + 1.0) < 0.15:
        out.append("  INTERPRETATION: Slope is close to -1.0 => good Zipf fit.")
        out.append("  This is typical of natural language texts.")
    elif slope > -0.8:
        out.append(f"  INTERPRETATION: Slope ({slope:.2f}) is shallower than -1.0.")
        out.append("  Frequencies are more uniform than typical Zipf. This may reflect")
        out.append("  the administrative nature of the corpus (limited vocabulary domain).")
    else:
        out.append(f"  INTERPRETATION: Slope ({slope:.2f}) is steeper than -1.0.")
        out.append("  The most frequent words dominate more than in typical text.")
    out.append("")

    # Show a few sample points
    out.append("  Sample rank-frequency pairs:")
    out.append(f"    {'Rank':>6}  {'Word':<25} {'Frequency':>9}  {'log(rank)':>9}  {'log(freq)':>9}")
    for idx in [0, 1, 2, 4, 9, 19, 49, 99, min(199, n - 1), min(499, n - 1)]:
        if idx < n:
            w, f = ranked[idx]
            out.append(f"    {idx+1:>6}  {w:<25} {f:>9}  {log_ranks[idx]:>9.3f}  {log_freqs[idx]:>9.3f}")

    # Generate Zipf plot
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import numpy as np

        fig, ax = plt.subplots(1, 1, figsize=(10, 7))
        ax.scatter(log_ranks, log_freqs, s=8, alpha=0.6, color="steelblue",
                   label="Observed")
        # Fit line
        fit_x = [min(log_ranks), max(log_ranks)]
        fit_y = [slope * x + intercept for x in fit_x]
        ax.plot(fit_x, fit_y, "r--", linewidth=2,
                label=f"Zipf fit: slope={slope:.3f}, R2={r_squared:.3f}")
        # Ideal Zipf
        ideal_y = [-1.0 * x + intercept for x in fit_x]
        ax.plot(fit_x, ideal_y, "g:", linewidth=1.5,
                label="Ideal Zipf (slope=-1.0)")
        ax.set_xlabel("log10(rank)", fontsize=12)
        ax.set_ylabel("log10(frequency)", fontsize=12)
        ax.set_title("Zipf's Law: Linear A Syllabographic Words", fontsize=14)
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)
        plt.tight_layout()
        zipf_path = os.path.join(PLOT_DIR, "zipf_law.png")
        fig.savefig(zipf_path, dpi=150)
        plt.close(fig)
        out.append(f"\n  [Plot saved: {zipf_path}]")
    except ImportError:
        out.append("\n  [matplotlib not available -- plot skipped]")

    # -----------------------------------------------------------------------
    # 5. Vocabulary growth curve (type-token as function of corpus size)
    # -----------------------------------------------------------------------
    out.append("")
    out.append("")
    out.append("=" * 90)
    out.append("SECTION 5: VOCABULARY GROWTH CURVE")
    out.append("=" * 90)
    out.append("")

    # Process inscriptions in sorted order, track cumulative types and tokens
    seen_types = set()
    growth_points = []   # (tokens_so_far, types_so_far)
    tokens_so_far = 0

    # Sort inscriptions by site then name for a stable ordering
    sorted_ids = sorted(data.keys())
    for insc_id in sorted_ids:
        words = inscription_words.get(insc_id, [])
        for w in words:
            tokens_so_far += 1
            seen_types.add(w)
            # Sample at powers of 2 and every 100 tokens
            if (tokens_so_far & (tokens_so_far - 1)) == 0 or tokens_so_far % 100 == 0:
                growth_points.append((tokens_so_far, len(seen_types)))
    # Always include the final point
    if not growth_points or growth_points[-1][0] != tokens_so_far:
        growth_points.append((tokens_so_far, len(seen_types)))

    out.append("  Vocabulary growth (types as function of tokens processed):")
    out.append(f"    {'Tokens':>8}  {'Types':>8}  {'TTR':>8}  {'New types (last interval)':>25}")
    out.append(f"    {'--------':>8}  {'--------':>8}  {'--------':>8}  {'-------------------------':>25}")
    prev_types = 0
    for tok, typ in growth_points:
        ttr_val = typ / tok if tok > 0 else 0
        delta = typ - prev_types
        out.append(f"    {tok:>8}  {typ:>8}  {ttr_val:>8.4f}  {delta:>+25}")
        prev_types = typ

    out.append("")
    out.append(f"  Final: {tokens_so_far} tokens, {len(seen_types)} types")
    out.append(f"  Final TTR: {len(seen_types)/tokens_so_far:.4f}" if tokens_so_far > 0 else "")
    out.append("")

    # Heaps' law fit: V = K * N^beta
    # log(V) = log(K) + beta * log(N)
    growth_log = [(math.log10(t), math.log10(v)) for t, v in growth_points
                  if t > 0 and v > 0]
    if len(growth_log) > 2:
        gn = len(growth_log)
        sx = sum(x for x, y in growth_log)
        sy = sum(y for x, y in growth_log)
        sxy = sum(x * y for x, y in growth_log)
        sx2 = sum(x * x for x, y in growth_log)
        gdenom = gn * sx2 - sx * sx
        if gdenom != 0:
            beta = (gn * sxy - sx * sy) / gdenom
            log_k = (sy - beta * sx) / gn
            k_val = 10 ** log_k
        else:
            beta = log_k = k_val = 0
        out.append(f"  Heaps' law fit: V = {k_val:.2f} * N^{beta:.4f}")
        out.append(f"  beta = {beta:.4f}")
        if beta > 0.7:
            out.append("  INTERPRETATION: beta > 0.7 indicates vocabulary is still growing rapidly.")
            out.append("  The corpus is far from saturating its lexicon -- many words remain to be found.")
        elif beta > 0.5:
            out.append("  INTERPRETATION: beta ~ 0.5-0.7 indicates moderate vocabulary growth.")
        else:
            out.append("  INTERPRETATION: beta < 0.5 indicates vocabulary growth is slowing.")

    # Growth curve plot
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        toks = [t for t, v in growth_points]
        typs = [v for t, v in growth_points]

        # Linear scale
        ax1.plot(toks, typs, "b-", linewidth=1.5)
        ax1.set_xlabel("Tokens processed", fontsize=11)
        ax1.set_ylabel("Unique word types", fontsize=11)
        ax1.set_title("Vocabulary Growth Curve (Linear)", fontsize=13)
        ax1.grid(True, alpha=0.3)

        # Log-log scale
        ax2.plot([math.log10(t) for t in toks],
                 [math.log10(v) for v in typs],
                 "b-", linewidth=1.5, label="Observed")
        if len(growth_log) > 2 and gdenom != 0:
            fit_x2 = [growth_log[0][0], growth_log[-1][0]]
            fit_y2 = [log_k + beta * x for x in fit_x2]
            ax2.plot(fit_x2, fit_y2, "r--", linewidth=2,
                     label=f"Heaps fit: beta={beta:.3f}")
        ax2.set_xlabel("log10(tokens)", fontsize=11)
        ax2.set_ylabel("log10(types)", fontsize=11)
        ax2.set_title("Vocabulary Growth (Log-Log) / Heaps' Law", fontsize=13)
        ax2.legend(fontsize=10)
        ax2.grid(True, alpha=0.3)

        plt.tight_layout()
        growth_path = os.path.join(PLOT_DIR, "vocabulary_growth.png")
        fig.savefig(growth_path, dpi=150)
        plt.close(fig)
        out.append(f"\n  [Plot saved: {growth_path}]")
    except ImportError:
        out.append("\n  [matplotlib not available -- plot skipped]")

    # -----------------------------------------------------------------------
    # 6. HAPAX LEGOMENA analysis
    # -----------------------------------------------------------------------
    out.append("")
    out.append("")
    out.append("=" * 90)
    out.append("SECTION 6: HAPAX LEGOMENA ANALYSIS")
    out.append("=" * 90)
    out.append("")

    hapax_set = set(hapax)
    out.append(f"  Total hapax legomena: {len(hapax)}")
    out.append("")

    # 6a. Are hapax mostly personal names? (in entry position)
    all_entry_words = set()
    for insc_id, entries in entry_words_all.items():
        for e in entries:
            all_entry_words.add(e)

    hapax_in_entry = [w for w in hapax if w in all_entry_words]
    hapax_not_entry = [w for w in hapax if w not in all_entry_words]

    out.append("  6a. ENTRY-POSITION ANALYSIS (are hapax personal names?)")
    out.append(f"      Hapax in entry/heading position:     {len(hapax_in_entry)} ({len(hapax_in_entry)/len(hapax)*100:.1f}%)")
    out.append(f"      Hapax NOT in entry position:         {len(hapax_not_entry)} ({len(hapax_not_entry)/len(hapax)*100:.1f}%)")
    out.append("")
    out.append("      Words in entry/heading position on tablets are likely personal names")
    out.append("      or place names (onomastic terms). A high percentage here suggests")
    out.append("      that much of the hapax vocabulary consists of names, which is")
    out.append("      expected in administrative records with many unique individuals.")
    out.append("")

    # Check specifically how many hapax entry words are on tablets (admin)
    hapax_entry_on_tablet = 0
    for w in hapax_in_entry:
        for insc_id in word_inscriptions[w]:
            if data[insc_id].get("support", "") == "Tablet":
                hapax_entry_on_tablet += 1
                break
    out.append(f"      Of entry-position hapax, on Tablets: {hapax_entry_on_tablet} ({hapax_entry_on_tablet/max(1,len(hapax_in_entry))*100:.1f}%)")
    out.append("")

    # 6b. Hapax by tablet type
    out.append("  6b. HAPAX BY SUPPORT TYPE")
    hapax_by_support = Counter()
    total_by_support = Counter()
    for w in hapax:
        for insc_id in word_inscriptions[w]:
            hapax_by_support[data[insc_id].get("support", "unknown")] += 1
    for w, freq in word_freq.items():
        for insc_id in word_inscriptions[w]:
            total_by_support[data[insc_id].get("support", "unknown")] += 1

    out.append(f"      {'Support type':<30} {'# Hapax':>8} {'# Total words':>13} {'Hapax %':>8}")
    out.append(f"      {'------------------------------':<30} {'--------':>8} {'-------------':>13} {'--------':>8}")
    for sup, h_count in hapax_by_support.most_common():
        tot = total_by_support.get(sup, 0)
        pct = h_count / tot * 100 if tot > 0 else 0
        out.append(f"      {sup:<30} {h_count:>8} {tot:>13} {pct:>7.1f}%")
    out.append("")

    # 6c. Morphological complexity: are hapax longer?
    out.append("  6c. MORPHOLOGICAL COMPLEXITY (are hapax longer?)")
    hapax_lengths = [syllable_count(w) for w in hapax]
    non_hapax = [w for w, c in word_freq.items() if c > 1]
    non_hapax_lengths = [syllable_count(w) for w in non_hapax]

    avg_hapax_len = sum(hapax_lengths) / len(hapax_lengths) if hapax_lengths else 0
    avg_non_hapax_len = sum(non_hapax_lengths) / len(non_hapax_lengths) if non_hapax_lengths else 0
    avg_all_len = sum(syllable_count(w) for w in word_freq) / len(word_freq) if word_freq else 0

    out.append(f"      Average syllable count (all words):    {avg_all_len:.2f}")
    out.append(f"      Average syllable count (hapax):        {avg_hapax_len:.2f}")
    out.append(f"      Average syllable count (non-hapax):    {avg_non_hapax_len:.2f}")
    out.append(f"      Difference:                            {avg_hapax_len - avg_non_hapax_len:+.2f} syllables")
    out.append("")

    if avg_hapax_len > avg_non_hapax_len + 0.3:
        out.append("      FINDING: Hapax are significantly longer than average.")
        out.append("      This suggests they are morphologically complex forms --")
        out.append("      possibly inflected variants or compound personal names.")
    elif avg_hapax_len < avg_non_hapax_len - 0.1:
        out.append("      FINDING: Hapax are slightly shorter on average.")
        out.append("      This may indicate they are truncated or abbreviated forms.")
    else:
        out.append("      FINDING: Hapax are similar in length to other words.")
    out.append("")

    # Length distribution comparison
    out.append("      Length distribution (syllables):")
    out.append(f"      {'#Syl':>5}  {'Hapax':>8} {'%':>6}  {'Non-hap':>8} {'%':>6}")
    out.append(f"      {'-----':>5}  {'--------':>8} {'------':>6}  {'--------':>8} {'------':>6}")
    h_len_dist = Counter(hapax_lengths)
    nh_len_dist = Counter(non_hapax_lengths)
    for slen in range(1, 8):
        h_c = h_len_dist.get(slen, 0)
        h_p = h_c / len(hapax) * 100 if hapax else 0
        nh_c = nh_len_dist.get(slen, 0)
        nh_p = nh_c / len(non_hapax) * 100 if non_hapax else 0
        out.append(f"      {slen:>5}  {h_c:>8} {h_p:>5.1f}%  {nh_c:>8} {nh_p:>5.1f}%")
    out.append("")

    # List first 40 hapax as sample
    out.append("      Sample hapax legomena (first 40, alphabetical):")
    for i, w in enumerate(sorted(hapax)[:40]):
        insc_ids = sorted(word_inscriptions[w])
        sup = data[insc_ids[0]].get("support", "?") if insc_ids else "?"
        site = data[insc_ids[0]].get("site", "?") if insc_ids else "?"
        entry_mark = " [entry]" if w in all_entry_words else ""
        out.append(f"        {w:<30}  {insc_ids[0]:<12} {sup:<15} {site}{entry_mark}")

    # -----------------------------------------------------------------------
    # 7. Core vocabulary classification
    # -----------------------------------------------------------------------
    out.append("")
    out.append("")
    out.append("=" * 90)
    out.append("SECTION 7: CORE VOCABULARY CLASSIFICATION (Top ~50)")
    out.append("=" * 90)
    out.append("")
    out.append("  The most frequent ~50 words form the 'core' vocabulary of Linear A.")
    out.append("  Classification based on position analysis, comparative evidence, and")
    out.append("  contextual distribution (Younger, Davis, Schoep, Duhoux).")
    out.append("")

    top_50 = word_freq.most_common(50)
    # Classify
    cat_counts = Counter()
    out.append(f"  {'Rank':>4}  {'Word':<25} {'Freq':>5}  {'Category':<12}  {'Notes'}")
    out.append(f"  {'----':>4}  {'-------------------------':<25} {'-----':>5}  {'------------':<12}  {'-----'}")

    for rank, (w, freq) in enumerate(top_50, 1):
        cat = CORE_CLASSIFICATIONS.get(w, "UNKNOWN")
        cat_counts[cat] += 1
        # Add contextual notes
        notes = ""
        n_sites = len(word_sites[w])
        n_supports = len(word_supports[w])
        if n_sites > 5:
            notes += f"{n_sites} sites"
        elif n_sites > 1:
            notes += f"{n_sites} sites"
        else:
            notes += f"1 site ({list(word_sites[w])[0][:15]})"
        sup_list = sorted(word_supports[w])
        if "Stone vessel" in word_supports[w] and "Tablet" in word_supports[w]:
            notes += ", admin+ritual"
        elif "Tablet" in word_supports[w]:
            notes += ", admin"
        elif "Stone vessel" in word_supports[w]:
            notes += ", ritual"
        out.append(f"  {rank:>4}  {w:<25} {freq:>5}  {cat:<12}  {notes}")

    out.append("")
    out.append("  Category summary:")
    for cat, count in cat_counts.most_common():
        label = {
            "TRANS": "Transaction/accounting term",
            "FUNC": "Function/grammatical word",
            "NAME": "Place name",
            "PERS": "Personal name",
            "CONTENT": "Content word (noun/verb/adj)",
            "UNKNOWN": "Unclassified",
        }.get(cat, cat)
        out.append(f"    {label:<35} {count:>3}")

    # -----------------------------------------------------------------------
    # 8. Frequency by inscription TYPE
    # -----------------------------------------------------------------------
    out.append("")
    out.append("")
    out.append("=" * 90)
    out.append("SECTION 8: WORD FREQUENCY BY INSCRIPTION TYPE")
    out.append("=" * 90)
    out.append("")

    # Group inscriptions by support type
    support_groups = defaultdict(list)
    for insc_id, insc in data.items():
        sup = insc.get("support", "unknown")
        support_groups[sup].append(insc_id)

    # For each major support type, compute word frequencies
    major_supports = ["Tablet", "Nodule", "Roundel", "Stone vessel",
                      "Clay vessel", "Metal object", "Lames (short thin tablet)"]

    type_word_freqs = {}
    type_token_counts = {}
    for sup in major_supports:
        ids = support_groups.get(sup, [])
        wf = Counter()
        for insc_id in ids:
            for w in inscription_words.get(insc_id, []):
                wf[w] += 1
        type_word_freqs[sup] = wf
        type_token_counts[sup] = sum(wf.values())

    out.append(f"  {'Support type':<30} {'Inscriptions':>12} {'Tokens':>8} {'Types':>7} {'TTR':>8}")
    out.append(f"  {'------------------------------':<30} {'------------':>12} {'--------':>8} {'-------':>7} {'--------':>8}")
    for sup in major_supports:
        n_insc = len(support_groups.get(sup, []))
        n_tok = type_token_counts.get(sup, 0)
        n_typ = len(type_word_freqs.get(sup, {}))
        ttr_val = n_typ / n_tok if n_tok > 0 else 0
        out.append(f"  {sup:<30} {n_insc:>12} {n_tok:>8} {n_typ:>7} {ttr_val:>8.4f}")
    out.append("")

    # Compare top words across key types
    compare_types = ["Tablet", "Stone vessel", "Roundel", "Nodule"]
    out.append("  Top 15 words by support type:")
    out.append("")
    for sup in compare_types:
        wf = type_word_freqs.get(sup, Counter())
        n_tok = type_token_counts.get(sup, 0)
        if not wf:
            continue
        out.append(f"    {sup} ({n_tok} tokens, {len(wf)} types):")
        for rank, (w, freq) in enumerate(wf.most_common(15), 1):
            pct = freq / n_tok * 100
            out.append(f"      {rank:>2}. {w:<25} {freq:>4}  ({pct:>5.1f}%)")
        out.append("")

    # Words unique to each type
    out.append("  Words appearing ONLY in one support type (with freq >= 2):")
    out.append("")
    for sup in compare_types:
        wf = type_word_freqs.get(sup, Counter())
        unique_words = []
        for w, f in wf.most_common():
            if f < 2:
                break
            # Check if it appears in any other support type
            only_here = True
            for other_sup in major_supports:
                if other_sup == sup:
                    continue
                if w in type_word_freqs.get(other_sup, {}):
                    only_here = False
                    break
            if only_here:
                unique_words.append((w, f))
        if unique_words:
            out.append(f"    {sup}:")
            for w, f in unique_words[:10]:
                out.append(f"      {w:<25} freq={f}")
            out.append("")

    # Stone vessel vs Tablet comparison
    out.append("  RITUAL vs ADMINISTRATIVE vocabulary comparison:")
    out.append("  (Stone vessel = ritual context; Tablet = administrative context)")
    out.append("")
    tab_wf = type_word_freqs.get("Tablet", Counter())
    sv_wf = type_word_freqs.get("Stone vessel", Counter())
    tab_total = type_token_counts.get("Tablet", 1)
    sv_total = type_token_counts.get("Stone vessel", 1)

    # Words much more frequent in stone vessels than tablets (relative)
    enriched_ritual = []
    for w in sv_wf:
        sv_rel = sv_wf[w] / sv_total
        tab_rel = tab_wf.get(w, 0) / tab_total
        if sv_wf[w] >= 2 and (tab_rel == 0 or sv_rel / max(tab_rel, 0.0001) > 3):
            enriched_ritual.append((w, sv_wf[w], tab_wf.get(w, 0), sv_rel, tab_rel))
    enriched_ritual.sort(key=lambda x: -x[1])

    out.append("    Words enriched in RITUAL context (stone vessels):")
    out.append(f"    {'Word':<25} {'SV freq':>8} {'Tab freq':>9} {'SV rel%':>8} {'Tab rel%':>9}")
    for w, sv_f, tab_f, sv_r, tab_r in enriched_ritual[:15]:
        out.append(f"    {w:<25} {sv_f:>8} {tab_f:>9} {sv_r*100:>7.2f}% {tab_r*100:>8.2f}%")
    out.append("")

    enriched_admin = []
    for w in tab_wf:
        tab_rel = tab_wf[w] / tab_total
        sv_rel = sv_wf.get(w, 0) / sv_total
        if tab_wf[w] >= 3 and (sv_rel == 0 or tab_rel / max(sv_rel, 0.0001) > 3):
            enriched_admin.append((w, tab_wf[w], sv_wf.get(w, 0), tab_rel, sv_rel))
    enriched_admin.sort(key=lambda x: -x[1])

    out.append("    Words enriched in ADMINISTRATIVE context (tablets):")
    out.append(f"    {'Word':<25} {'Tab freq':>9} {'SV freq':>8} {'Tab rel%':>9} {'SV rel%':>8}")
    for w, tab_f, sv_f, tab_r, sv_r in enriched_admin[:15]:
        out.append(f"    {w:<25} {tab_f:>9} {sv_f:>8} {tab_r*100:>8.2f}% {sv_r*100:>7.2f}%")

    # -----------------------------------------------------------------------
    # 9. Most common BIGRAMS
    # -----------------------------------------------------------------------
    out.append("")
    out.append("")
    out.append("=" * 90)
    out.append("SECTION 9: BIGRAM ANALYSIS (Two-Word Sequences)")
    out.append("=" * 90)
    out.append("")

    bigram_freq = Counter()
    bigram_inscriptions = defaultdict(set)

    for insc_id, tokens in inscription_all_tokens.items():
        # Build sequences of multi-syllable words, breaking on newlines
        current_line = []
        for t in tokens:
            if t == "\n":
                # Process line
                for i in range(len(current_line) - 1):
                    bg = (current_line[i], current_line[i + 1])
                    bigram_freq[bg] += 1
                    bigram_inscriptions[bg].add(insc_id)
                current_line = []
            else:
                if is_multisyllable_word(t):
                    current_line.append(t)
        # Process last line
        for i in range(len(current_line) - 1):
            bg = (current_line[i], current_line[i + 1])
            bigram_freq[bg] += 1
            bigram_inscriptions[bg].add(insc_id)

    out.append(f"  Total unique bigrams: {len(bigram_freq)}")
    out.append(f"  Bigrams occurring 2+ times: {sum(1 for c in bigram_freq.values() if c >= 2)}")
    out.append(f"  Bigrams occurring 3+ times: {sum(1 for c in bigram_freq.values() if c >= 3)}")
    out.append("")

    out.append("  Top 50 most frequent bigrams:")
    out.append(f"  {'Rank':>4}  {'Bigram':<45} {'Freq':>5} {'#Insc':>6}")
    out.append(f"  {'----':>4}  {'---------------------------------------------':<45} {'-----':>5} {'------':>6}")
    for rank, (bg, freq) in enumerate(bigram_freq.most_common(50), 1):
        bg_str = f"{bg[0]}  ->  {bg[1]}"
        n_insc = len(bigram_inscriptions[bg])
        out.append(f"  {rank:>4}  {bg_str:<45} {freq:>5} {n_insc:>6}")

    # Compute pointwise mutual information for bigrams
    out.append("")
    out.append("  Bigrams with highest Pointwise Mutual Information (PMI):")
    out.append("  (PMI measures how much more likely two words co-occur than by chance)")
    out.append("")

    total_bigrams_count = sum(bigram_freq.values())
    pmi_list = []
    for bg, freq in bigram_freq.items():
        if freq < 2:
            continue
        w1, w2 = bg
        p_bg = freq / total_bigrams_count
        p_w1 = word_freq[w1] / total_multi
        p_w2 = word_freq[w2] / total_multi
        if p_w1 > 0 and p_w2 > 0:
            pmi = math.log2(p_bg / (p_w1 * p_w2))
            pmi_list.append((bg, freq, pmi))

    pmi_list.sort(key=lambda x: -x[2])
    out.append(f"  {'Rank':>4}  {'Bigram':<45} {'Freq':>5} {'PMI':>8}")
    out.append(f"  {'----':>4}  {'---------------------------------------------':<45} {'-----':>5} {'--------':>8}")
    for rank, (bg, freq, pmi) in enumerate(pmi_list[:30], 1):
        bg_str = f"{bg[0]}  ->  {bg[1]}"
        out.append(f"  {rank:>4}  {bg_str:<45} {freq:>5} {pmi:>8.2f}")

    # -----------------------------------------------------------------------
    # 10. Formula detection: sequences appearing 3+ times across inscriptions
    # -----------------------------------------------------------------------
    out.append("")
    out.append("")
    out.append("=" * 90)
    out.append("SECTION 10: FORMULAIC EXPRESSION DETECTION")
    out.append("=" * 90)
    out.append("")
    out.append("  Searching for word sequences (2-6 words) that appear 2+ times")
    out.append("  across DIFFERENT inscriptions. These are stock phrases / formulas.")
    out.append("")

    # Build per-inscription multi-syllable word sequences (per line)
    insc_lines = {}  # insc_id -> list of lines, each line a list of words
    for insc_id, tokens in inscription_all_tokens.items():
        lines = []
        current_line = []
        for t in tokens:
            if t == "\n":
                if current_line:
                    lines.append(current_line)
                current_line = []
            else:
                if is_multisyllable_word(t):
                    current_line.append(t)
        if current_line:
            lines.append(current_line)
        insc_lines[insc_id] = lines

    # Extract n-grams of length 2 to 6
    ngram_inscriptions = defaultdict(set)  # ngram_tuple -> set of inscription IDs
    ngram_freq = Counter()

    for insc_id, lines in insc_lines.items():
        for line in lines:
            for n in range(2, 7):
                for i in range(len(line) - n + 1):
                    ng = tuple(line[i:i + n])
                    ngram_freq[ng] += 1
                    ngram_inscriptions[ng].add(insc_id)

    # Filter: 2+ occurrences across 2+ different inscriptions
    formulas = []
    for ng, freq in ngram_freq.items():
        n_insc = len(ngram_inscriptions[ng])
        if freq >= 2 and n_insc >= 2:
            formulas.append((ng, freq, n_insc))

    # Remove sub-sequences that are fully contained in a longer formula
    # (keep the longest version)
    formulas.sort(key=lambda x: (-len(x[0]), -x[1]))

    # Filter out sub-sequences
    kept_formulas = []
    kept_set = set()
    for ng, freq, n_insc in formulas:
        # Check if this is a sub-sequence of something already kept
        is_sub = False
        for kept_ng in kept_set:
            if len(ng) < len(kept_ng):
                # Check if ng is a contiguous sub-sequence of kept_ng
                ng_str = " ".join(ng)
                kept_str = " ".join(kept_ng)
                if ng_str in kept_str:
                    is_sub = True
                    break
        if not is_sub:
            kept_formulas.append((ng, freq, n_insc))
            kept_set.add(ng)

    # Also keep shorter ones that appear much more frequently
    final_formulas = list(kept_formulas)
    for ng, freq, n_insc in formulas:
        if (ng, freq, n_insc) not in final_formulas:
            # Keep if frequency is >= 3 and at least 2 inscriptions
            if freq >= 3 and n_insc >= 2:
                final_formulas.append((ng, freq, n_insc))

    # Deduplicate and sort
    seen_ng = set()
    deduped = []
    for ng, freq, n_insc in final_formulas:
        if ng not in seen_ng:
            deduped.append((ng, freq, n_insc))
            seen_ng.add(ng)
    deduped.sort(key=lambda x: (-len(x[0]), -x[1]))

    out.append(f"  Total formulaic sequences found (2+ times, 2+ inscriptions): {len(deduped)}")
    out.append("")

    # Group by length
    by_length = defaultdict(list)
    for ng, freq, n_insc in deduped:
        by_length[len(ng)].append((ng, freq, n_insc))

    for ng_len in sorted(by_length.keys(), reverse=True):
        items = by_length[ng_len]
        out.append(f"  {ng_len}-word formulas ({len(items)} found):")
        out.append(f"    {'Sequence':<60} {'Freq':>5} {'#Insc':>6}  {'Inscriptions (sample)'}")
        out.append(f"    {'------------------------------------------------------------':<60} {'-----':>5} {'------':>6}  {'---------------------'}")
        items.sort(key=lambda x: -x[1])
        for ng, freq, n_insc in items[:20]:
            seq_str = " ".join(ng)
            insc_sample = ", ".join(sorted(ngram_inscriptions[ng])[:4])
            if n_insc > 4:
                insc_sample += "..."
            out.append(f"    {seq_str:<60} {freq:>5} {n_insc:>6}  {insc_sample}")
        out.append("")

    # Highlight the most significant formulas (combining length and frequency)
    out.append("  MOST SIGNIFICANT FORMULAIC EXPRESSIONS:")
    out.append("  (Ranked by length * log(frequency) * log(#inscriptions))")
    out.append("")
    scored = []
    for ng, freq, n_insc in deduped:
        score = len(ng) * math.log2(freq + 1) * math.log2(n_insc + 1)
        scored.append((ng, freq, n_insc, score))
    scored.sort(key=lambda x: -x[3])

    out.append(f"    {'Rank':>4}  {'Sequence':<60} {'Freq':>5} {'#Insc':>6} {'Score':>7}")
    out.append(f"    {'----':>4}  {'------------------------------------------------------------':<60} {'-----':>5} {'------':>6} {'-------':>7}")
    for rank, (ng, freq, n_insc, score) in enumerate(scored[:25], 1):
        seq_str = " ".join(ng)
        out.append(f"    {rank:>4}  {seq_str:<60} {freq:>5} {n_insc:>6} {score:>7.1f}")

    # -----------------------------------------------------------------------
    # Summary statistics for the full frequency table
    # -----------------------------------------------------------------------
    out.append("")
    out.append("")
    out.append("=" * 90)
    out.append("APPENDIX A: COMPLETE FREQUENCY TABLE (all words, freq >= 2)")
    out.append("=" * 90)
    out.append("")
    out.append(f"{'Word':<30} {'Freq':>5} {'#Insc':>6} {'#Sites':>6} {'Support types'}")
    out.append(f"{'------------------------------':<30} {'-----':>5} {'------':>6} {'------':>6} {'-------------'}")
    for w, freq in word_freq.most_common():
        if freq < 2:
            break
        n_insc = len(word_inscriptions[w])
        n_sites = len(word_sites[w])
        sups = ", ".join(sorted(word_supports[w]))
        out.append(f"{w:<30} {freq:>5} {n_insc:>6} {n_sites:>6} {sups}")

    # -----------------------------------------------------------------------
    # Write output
    # -----------------------------------------------------------------------
    output_text = "\n".join(out)
    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write(output_text)

    # Print confirmation (ASCII only for Windows console)
    print(f"Analysis complete. Results written to: {OUTPUT}")
    print(f"Total syllabographic tokens: {total_sylla}")
    print(f"Unique word types: {vocab_size}")
    print(f"Hapax legomena: {len(hapax)}")
    print(f"Zipf slope: {slope:.4f}, R2: {r_squared:.4f}")
    print(f"Formulaic sequences found: {len(deduped)}")


if __name__ == "__main__":
    main()
