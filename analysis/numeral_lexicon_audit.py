"""
NUMERAL LEXICON AUDIT (Round 35)

Question: Are any syllabographic Linear A sequences plausibly spelled-out
numerals ("one", "two", "ten", "hundred")? Linear A clearly uses Aegean
numerical notation (vertical strokes for units, horizontal strokes for tens,
circles for hundreds). The corpus has been stated to lack a confirmed
syllabographic numeral lexicon. This script performs a rigorous statistical
audit.

Method:
  1. Build (word, numeric_value) co-occurrence pairs from
     `transliteratedWords` lists. A word "co-occurs" with a numeric token if
     they sit in the same line (between newlines) AND the word immediately
     precedes the number, OR the word immediately follows the number, OR the
     word and number share a 3-token window with no intervening newline.
  2. Cluster numeric values into:
        small (1-3), medium (4-9), tens (10-90), hundreds (100+)
  3. For each candidate word, compute:
        - total corpus frequency f(w)
        - co-occurrence frequency with each cluster c: f(w, c)
        - PMI(w, c)  = log2  P(w, c) / (P(w) P(c))
        - chi-square test: observed cluster distribution for this word
          vs the marginal cluster distribution (df = 3).
  4. BH-FDR correct chi-square p-values across all candidate words.
  5. Cross-check top survivors against:
        - Tyrsenian / Etruscan numerals
          (thu 1, zal 2, ci 3, huth 4, mach 5, sa 6, semph 7, cezp 8,
           nurph 9, sar 10)
        - Anatolian (Hittite/Luwian) numerals
          (as-/anta- 1, da- 2, teri- 3, mau- 4, panta- 5)
        - Hurrian (control)
          (sukko 1, sini 2, kige 3, tumni 4, nariya 5, sese 6, sinti 7,
           kira 8, tamri 9, emani 10)
  6. Cross-check vs the existing comprehensive glossary: is the candidate
     already known to mean something else? If yes, that is evidence
     against a numeral reading.
  7. Look for "missing-numeral" slots: positions where logogram + number
     occurs but the number is unaccompanied by any phonetic word (i.e.
     the numeral lexicon would be silent in the surviving corpus).
  8. Honest verdict: do any candidate numerals survive at FDR-adjusted
     p < 0.05?

Output: E:/OneDrive/Coding/LinA/analysis/numeral_lexicon_audit_results.txt
"""

from __future__ import annotations

import json
import math
import re
from collections import Counter, defaultdict

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUTPUT = "E:/OneDrive/Coding/LinA/analysis/numeral_lexicon_audit_results.txt"

# ---------------------------------------------------------------------------
# Comparative numeral dictionaries
# ---------------------------------------------------------------------------

# Etruscan / Tyrsenian numerals (canonical reconstructions)
TYRSENIAN_NUMERALS = {
    1:  ["THU", "TU"],
    2:  ["ZAL", "SA-RA", "ZA-LA"],          # zal, sometimes sa-
    3:  ["CI", "KI"],
    4:  ["HU-TI", "HU-TU", "HU-DI"],         # huth ~ /huθ/
    5:  ["MA-KA", "MA-CHA", "MA-KE"],
    6:  ["SA"],                               # sa / huth contested
    7:  ["SE-PI", "SE-PU"],                   # semph
    8:  ["KE-PI", "CE-ZP", "KE-SU"],          # cezp
    9:  ["NU-PI", "NU-PU", "NU-RU"],          # nurph
    10: ["SA-RA", "SAR"],                    # sar
}

# Hittite/Luwian-shaped numerals (only first 5 securely reconstructed)
ANATOLIAN_NUMERALS = {
    1:  ["A-SA", "AN-TA", "A-NA"],
    2:  ["DA", "TA"],
    3:  ["TE-RI"],
    4:  ["MA-U", "MA-UJ"],
    5:  ["PA-TA", "PA-N-TA"],
}

# Hurrian numerals (control group)
HURRIAN_NUMERALS = {
    1:  ["SU-KU", "SU-KI"],
    2:  ["SI-NI"],
    3:  ["KI-KE"],
    4:  ["TU-MI-NI"],
    5:  ["NA-RI-JA"],
    6:  ["SE-SE"],
    7:  ["SI-TI"],
    8:  ["KI-RI", "KI-RA"],
    9:  ["TA-MI-RI"],
    10: ["E-MA-NI"],
}

# Already-explained candidate words from comprehensive_glossary_results.txt
# A non-empty entry = "we already think this word means X (NOT a numeral)".
GLOSSARY_KNOWN = {
    "KU-RO": "total",
    "PO-TO-KU-RO": "grand total",
    "KI-RO": "deficit/owed",
    "PA-I-TO": "Phaistos (PN)",
    "KU-DO-NI": "Kydonia (PN)",
    "KU-NI-SU": "Knossos (PN)",
    "SU-KI-RI-TA": "Sybrita (PN)",
    "SE-TO-I-JA": "Seteia (PN)",
    "I-DA-MA-TE": "Mother Ida (theonym)",
    "DA-MA-TE": "Mother Goddess (theonym)",
    "I-DA": "Mt Ida",
    "DI-KI-TE": "Mt Dikte",
    "JA-SA-SA-RA-ME": "the Lady (theonym)",
    "A-TA": "demonstrative this/that",
    "TA-NA": "demonstrative variant",
    "SI-KA": "inscribed/written",
    "MU-RU": "dedicated/votive",
    "MA-RU": "priest-magistrate",
    "A-I": "god",
    "KA-PA": "container/granary",
    "A-TA-RE": "building/temple",
    "PA-RE": "offering",
    "TU-RU-SA": "gave",
    "MU-RU-ME": "dedicated-for",
    "KA-NA": "divine name / ritual object",
    "A-TA-NA": "Athena?",
    "KU-RU-KU": "crocus/saffron",
    "SA-SA-ME": "sesame?",
    "SI-KI-RA": "squill",
    "PA-TA-NE": "plate (patane)",
    "PU-KO": "tower (pyrgos)",
    "KO-RU": "helmet (korys)",
    "KA-RO-PA3": "pitcher",
    "SU-PA3-RA": "bowl",
    "QA-PA3": "container",
    "SA-RA2": "section marker",
    "A-DU": "transaction header",
    "JE-DI": "transaction header",
    "*21F-TU-NE": "transaction header",
    "MA-KA-RI-TE": "to the magistrate",
    "DA-QE-RA": "grain accounting header",
    "PI-TA-KA-SE": "header",
    "KA-U-DE-TA": "wine tablet header",
    "KI-DA-RO": "PN",
    "KU-PA3-NU": "clan/supplier",
    "DA-RE": "PN",
    "MA-DI": "PN",
    "SA-RU": "PN",
    "DA-RI-DA": "PN",
    "PA-JA-RE": "PN",
}

# ---------------------------------------------------------------------------
# Token classification
# ---------------------------------------------------------------------------

LOGOGRAM_PREFIXES = (
    "GRA", "OLE", "VIN", "CYP", "FIC", "TELA", "LANA", "AROM", "CROC",
    "VIR", "MUL", "BOS", "OVIS", "CAP", "EQU",
)

NUMERIC_NOTATION_RE = re.compile(r"^\d+(\s+[¼-¾⅐-⅞↉])?$")
PURE_INT_RE = re.compile(r"^\d+$")


def is_numeric_token(tok: str) -> bool:
    if not tok:
        return False
    t = tok.strip()
    if not t:
        return False
    if PURE_INT_RE.match(t):
        return True
    if NUMERIC_NOTATION_RE.match(t):
        return True
    # standalone unicode fraction
    if re.match(r"^[¼-¾⅐-⅞↉]+$", t):
        return True
    return False


def parse_int(tok: str) -> int | None:
    if not tok:
        return None
    m = PURE_INT_RE.match(tok.strip())
    return int(m.group(0)) if m else None


def is_logogram(tok: str) -> bool:
    if not tok:
        return False
    t = tok.strip().upper()
    if not t:
        return False
    if t.startswith("*") and re.match(r"^\*\d", t):
        return True
    for pref in LOGOGRAM_PREFIXES:
        if t == pref or t.startswith(pref + "+") or t.startswith(pref + "_") \
           or t.startswith(pref + "-") and t[len(pref) + 1].isdigit():
            return True
    if "+" in t and any(p in t.split("+")[0] for p in LOGOGRAM_PREFIXES):
        return True
    if t in {"OLE+U", "OLE+A", "OLE+E", "OLE+KI", "OLE+MI", "OLE+RI", "OLE+DI",
             "GRA+KU", "GRA+PA", "GRA+A", "VIN+A", "VIN+U"}:
        return True
    return False


SYLL_RE = re.compile(r"^[A-Z][A-Z0-9₂₃]*(-[A-Z][A-Z0-9₂₃]*)*$")


def is_syllabographic(tok: str) -> bool:
    if not tok:
        return False
    t = tok.strip()
    if not t or t == "\n":
        return False
    if is_numeric_token(t):
        return False
    if is_logogram(t):
        return False
    if t.startswith("—") or t in ("|", "---"):
        return False
    if t == "\U00010DAB":
        return False
    if SYLL_RE.match(t):
        # at least 2 chars, at least one CV / two letters
        return True
    return False


def normalise(tok: str) -> str:
    if not tok:
        return ""
    return tok.strip().replace("₂", "2").replace("₃", "3").upper()


# ---------------------------------------------------------------------------
# Numeric clustering
# ---------------------------------------------------------------------------

def cluster_for(n: int) -> str:
    if n <= 3:
        return "small_1_3"
    if n <= 9:
        return "med_4_9"
    if n <= 99:
        return "tens_10_99"
    return "hund_100p"


CLUSTERS = ["small_1_3", "med_4_9", "tens_10_99", "hund_100p"]


# ---------------------------------------------------------------------------
# Statistics
# ---------------------------------------------------------------------------

def chi_square_pvalue(observed: list[float], expected: list[float]) -> float:
    """Chi-square test, returns p-value via incomplete-gamma series.

    df = len(observed) - 1. Returns 1.0 if any expected count is 0 and the
    corresponding observed is 0; returns 1.0 if the test is undefined.
    """
    if len(observed) != len(expected):
        return 1.0
    chi2 = 0.0
    df = 0
    for o, e in zip(observed, expected):
        if e <= 0:
            if o > 0:
                return 0.0  # impossible under H0
            continue
        chi2 += (o - e) ** 2 / e
        df += 1
    df -= 1
    if df < 1:
        return 1.0
    # P(X^2 >= chi2 | df) = 1 - P(chi2/2, df/2) (regularised lower gamma)
    # Use series for upper-tail incomplete gamma.
    return 1.0 - regularized_lower_gamma(df / 2.0, chi2 / 2.0)


def regularized_lower_gamma(a: float, x: float) -> float:
    """P(a, x). Use series for x < a+1, continued fraction otherwise."""
    if x < 0 or a <= 0:
        return 0.0
    if x == 0:
        return 0.0
    if x < a + 1.0:
        # series
        ap = a
        s = 1.0 / a
        d = s
        for _ in range(200):
            ap += 1.0
            d *= x / ap
            s += d
            if abs(d) < abs(s) * 1e-12:
                break
        return s * math.exp(-x + a * math.log(x) - math.lgamma(a))
    else:
        # continued fraction for Q(a, x) = 1 - P(a, x)
        b = x + 1.0 - a
        c = 1e30
        d = 1.0 / b
        h = d
        for i in range(1, 200):
            an = -i * (i - a)
            b += 2.0
            d = an * d + b
            if abs(d) < 1e-30:
                d = 1e-30
            c = b + an / c
            if abs(c) < 1e-30:
                c = 1e-30
            d = 1.0 / d
            delta = d * c
            h *= delta
            if abs(delta - 1.0) < 1e-12:
                break
        q = math.exp(-x + a * math.log(x) - math.lgamma(a)) * h
        return 1.0 - q


def benjamini_hochberg(pvals: list[float]) -> list[float]:
    """Return BH-FDR-adjusted q-values for a list of raw p-values."""
    n = len(pvals)
    if n == 0:
        return []
    ranked = sorted(range(n), key=lambda i: pvals[i])
    q = [0.0] * n
    prev = 1.0
    for rank_pos in range(n - 1, -1, -1):
        i = ranked[rank_pos]
        adj = pvals[i] * n / (rank_pos + 1)
        prev = min(prev, adj)
        q[i] = min(prev, 1.0)
    return q


# ---------------------------------------------------------------------------
# Corpus walking
# ---------------------------------------------------------------------------

def split_lines(words: list[str]) -> list[list[str]]:
    """Split a transliteratedWords list at \n tokens into line groups."""
    lines: list[list[str]] = []
    cur: list[str] = []
    for w in words:
        if w == "\n":
            if cur:
                lines.append(cur)
                cur = []
            continue
        if not w or not w.strip():
            continue
        cur.append(w)
    if cur:
        lines.append(cur)
    return lines


def collect_pairs(data: dict, max_window: int = 2):
    """Build statistics:

    Returns dict with:
      word_freq: total token frequency of each syll word
      cluster_marg: cluster -> marginal count of (word slot, number) pairs
      pair_count: (word, cluster) -> count
      coexists_with_logo_in_line: tracks lines with logogram + numeric only
      lines_with_number: total number of (line, number) instances
    """
    word_freq: Counter = Counter()
    pair_count: defaultdict = defaultdict(Counter)  # word -> Counter(cluster)
    cluster_marg: Counter = Counter()
    line_inscr: list[tuple[str, list[str]]] = []
    total_word_slots = 0  # for total syll word tokens

    for name, insc in data.items():
        words = insc.get("transliteratedWords", [])
        for line in split_lines(words):
            line_inscr.append((name, line))
            # count word frequency (all syll tokens in this line; entire corpus)
            for tok in line:
                if is_syllabographic(tok):
                    word_freq[normalise(tok)] += 1
                    total_word_slots += 1
            # find numeric tokens; for each, look for syll word in window
            n = len(line)
            for i, tok in enumerate(line):
                num = parse_int(tok)
                if num is None:
                    continue
                cluster = cluster_for(num)
                cluster_marg[cluster] += 1
                seen = set()
                # window: max_window tokens before and after, not crossing line bounds
                for j in range(max(0, i - max_window), min(n, i + max_window + 1)):
                    if j == i:
                        continue
                    cand = line[j]
                    if not is_syllabographic(cand):
                        continue
                    w = normalise(cand)
                    if w in seen:
                        continue
                    seen.add(w)
                    pair_count[w][cluster] += 1

    return {
        "word_freq": word_freq,
        "pair_count": pair_count,
        "cluster_marg": cluster_marg,
        "line_inscr": line_inscr,
        "total_syll_tokens": total_word_slots,
    }


# ---------------------------------------------------------------------------
# Candidate scoring
# ---------------------------------------------------------------------------

def score_candidates(stats: dict, min_pair_count: int = 3,
                     min_word_freq: int = 3) -> list[dict]:
    """For each syllabographic word with sufficient evidence, compute:

      - PMI per cluster
      - chi-square p-value (cluster distribution vs marginal)
      - dominant cluster
      - skew metric: (P(c|w) - P(c)) / P(c)  (max over clusters)
    """
    word_freq = stats["word_freq"]
    pair_count = stats["pair_count"]
    cluster_marg = stats["cluster_marg"]

    # Marginal: total number of (word, number) pairs
    total_pairs = sum(sum(c.values()) for c in pair_count.values())
    marg_total = sum(cluster_marg.values()) or 1
    p_cluster = {c: cluster_marg.get(c, 0) / marg_total for c in CLUSTERS}

    candidates = []

    for w, freq in word_freq.items():
        if freq < min_word_freq:
            continue
        cc = pair_count.get(w, Counter())
        total_w = sum(cc.values())
        if total_w < min_pair_count:
            continue

        # observed counts per cluster
        obs = [cc.get(c, 0) for c in CLUSTERS]
        # expected under marginal
        exp = [total_w * p_cluster[c] for c in CLUSTERS]
        chi2_p = chi_square_pvalue(obs, exp)

        # PMI per cluster: log2 P(w,c) / (P(w) P(c)). We use the (word, number)
        # pair distribution as the joint sample space, with P(w) = total_w /
        # total_pairs.
        pmi = {}
        for idx, c in enumerate(CLUSTERS):
            pwc = obs[idx] / max(total_pairs, 1)
            pw = total_w / max(total_pairs, 1)
            pc = p_cluster[c]
            if pwc > 0 and pw > 0 and pc > 0:
                pmi[c] = math.log2(pwc / (pw * pc))
            else:
                pmi[c] = float("-inf")

        # dominant cluster
        dom_idx = max(range(4), key=lambda i: obs[i])
        dom_cluster = CLUSTERS[dom_idx]
        dom_share = obs[dom_idx] / total_w
        dom_pmi = pmi[dom_cluster]

        candidates.append({
            "word": w,
            "freq": freq,
            "pair_count": total_w,
            "obs": obs,
            "exp": exp,
            "p": chi2_p,
            "dom_cluster": dom_cluster,
            "dom_share": dom_share,
            "dom_pmi": dom_pmi,
            "pmi": pmi,
        })

    # BH-FDR
    pvals = [c["p"] for c in candidates]
    qvals = benjamini_hochberg(pvals)
    for c, q in zip(candidates, qvals):
        c["q"] = q

    return candidates


# ---------------------------------------------------------------------------
# Comparative cross-check
# ---------------------------------------------------------------------------

def comparative_match(word: str) -> list[str]:
    """Return list of comparative matches like 'Etruscan thu (1)'."""
    hits = []
    for n, forms in TYRSENIAN_NUMERALS.items():
        for f in forms:
            if normalise(f) == word:
                hits.append(f"Etruscan/Tyrsenian \"{f.lower()}\" = {n}")
    for n, forms in ANATOLIAN_NUMERALS.items():
        for f in forms:
            if normalise(f) == word:
                hits.append(f"Anatolian \"{f.lower()}\" = {n}")
    for n, forms in HURRIAN_NUMERALS.items():
        for f in forms:
            if normalise(f) == word:
                hits.append(f"Hurrian \"{f.lower()}\" = {n}")
    return hits


# ---------------------------------------------------------------------------
# Missing-numeral slot analysis
# ---------------------------------------------------------------------------

def detect_missing_numeral_slots(data: dict) -> dict:
    """How many lines have LOGO + INT (or NAME + LOGO + INT) but no second
    syllabographic word adjacent to the integer? That measures how often a
    numeral word would be 'expected' but is silent.
    """
    n_lines = 0
    n_logo_num = 0
    n_logo_num_no_word = 0
    n_logo_word_num = 0  # logo + word + number
    examples_no_word = []
    examples_with_word = []

    for name, insc in data.items():
        words = insc.get("transliteratedWords", [])
        for line in split_lines(words):
            n_lines += 1
            # iterate scan: any (logo, int) with optional word between
            for i in range(len(line)):
                if not is_logogram(line[i]):
                    continue
                # find next int within next 3 tokens
                for j in range(i + 1, min(i + 4, len(line))):
                    if parse_int(line[j]) is not None:
                        # is there a syll word strictly between i and j?
                        between = [t for t in line[i + 1:j]
                                   if is_syllabographic(t)]
                        n_logo_num += 1
                        if between:
                            n_logo_word_num += 1
                            if len(examples_with_word) < 5:
                                examples_with_word.append(
                                    (name, line[i], between, line[j]))
                        else:
                            n_logo_num_no_word += 1
                            if len(examples_no_word) < 5:
                                examples_no_word.append(
                                    (name, line[i], line[j]))
                        break
    return {
        "n_lines": n_lines,
        "n_logo_num": n_logo_num,
        "n_logo_num_no_word": n_logo_num_no_word,
        "n_logo_word_num": n_logo_word_num,
        "examples_no_word": examples_no_word,
        "examples_with_word": examples_with_word,
    }


# ---------------------------------------------------------------------------
# Search comparative numerals as actual words in corpus
# ---------------------------------------------------------------------------

def search_comparative_in_corpus(stats: dict) -> list[dict]:
    """Look up every comparative numeral form in word_freq, see if it occurs
    and what its dominant cluster is."""
    word_freq = stats["word_freq"]
    pair_count = stats["pair_count"]
    rows = []
    for label, table in [("Tyrsenian", TYRSENIAN_NUMERALS),
                         ("Anatolian", ANATOLIAN_NUMERALS),
                         ("Hurrian", HURRIAN_NUMERALS)]:
        for n, forms in sorted(table.items()):
            for f in forms:
                w = normalise(f)
                freq = word_freq.get(w, 0)
                cc = pair_count.get(w, Counter())
                total = sum(cc.values())
                dom = ""
                share = 0.0
                if total > 0:
                    dom_c = max(cc, key=cc.get)
                    dom = dom_c
                    share = cc[dom_c] / total
                rows.append({
                    "family": label,
                    "value": n,
                    "form": f,
                    "freq": freq,
                    "near_num_count": total,
                    "dom_cluster": dom,
                    "dom_share": share,
                    "expected_cluster": cluster_for(n),
                    "match": dom == cluster_for(n) and total >= 2,
                })
    return rows


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    with open(CORPUS, "r", encoding="utf-8") as f:
        data = json.load(f)

    stats = collect_pairs(data, max_window=2)
    candidates = score_candidates(stats, min_pair_count=3, min_word_freq=3)
    candidates.sort(key=lambda c: (c["q"], -c["pair_count"]))

    miss = detect_missing_numeral_slots(data)
    comp_rows = search_comparative_in_corpus(stats)

    out = []
    out.append("=" * 80)
    out.append("LINEAR A NUMERAL LEXICON AUDIT (Round 35)")
    out.append("=" * 80)
    out.append("")
    out.append("Corpus: {} inscriptions".format(len(data)))
    out.append("Total syllabographic word tokens: {}".format(
        stats["total_syll_tokens"]))
    out.append("Total numeric tokens (integers): {}".format(
        sum(stats["cluster_marg"].values())))
    out.append("")
    out.append("Numeric cluster marginal distribution:")
    total = sum(stats["cluster_marg"].values()) or 1
    for c in CLUSTERS:
        n = stats["cluster_marg"].get(c, 0)
        out.append("  {:14s}  {:5d}  ({:.1%})".format(c, n, n / total))
    out.append("")

    out.append("=" * 80)
    out.append("SECTION 1: TOP CANDIDATE NUMERAL WORDS")
    out.append("Ranked by BH-FDR-adjusted chi-square p-value (cluster skew)")
    out.append("=" * 80)
    out.append("")
    header = ("{:18s}  {:>5s}  {:>5s}  {:>9s}  {:>9s}  {:14s}  "
              "{:>6s}  {:>6s}  {}")
    out.append(header.format(
        "WORD", "freq", "near", "p", "q(FDR)", "dom_cluster",
        "dom%", "PMI", "in_glossary?"))
    out.append("-" * 110)
    n_top = min(40, len(candidates))
    for c in candidates[:n_top]:
        gloss = GLOSSARY_KNOWN.get(c["word"], "")
        gloss_short = gloss[:30] if gloss else "-"
        out.append(header.format(
            c["word"][:18],
            str(c["freq"]),
            str(c["pair_count"]),
            "{:.2e}".format(c["p"]),
            "{:.2e}".format(c["q"]),
            c["dom_cluster"],
            "{:.0%}".format(c["dom_share"]),
            "{:+.2f}".format(c["dom_pmi"]) if c["dom_pmi"] != float("-inf") else "-inf",
            gloss_short,
        ))
    out.append("")

    out.append("=" * 80)
    out.append("SECTION 2: SURVIVORS at FDR-adjusted q < 0.05")
    out.append("=" * 80)
    out.append("")
    survivors = [c for c in candidates if c["q"] < 0.05]
    if survivors:
        out.append("{} candidate(s) survive FDR correction.".format(
            len(survivors)))
        out.append("")
        for c in survivors:
            gloss = GLOSSARY_KNOWN.get(c["word"], "")
            comp = comparative_match(c["word"])
            out.append("  {} (freq={}, near-num={}, q={:.2e})".format(
                c["word"], c["freq"], c["pair_count"], c["q"]))
            out.append("    obs counts (small,med,tens,hund) = {}".format(
                c["obs"]))
            out.append("    exp counts under marginal       = {}".format(
                ["{:.1f}".format(e) for e in c["exp"]]))
            out.append("    dominant: {} ({:.0%}, PMI={:+.2f})".format(
                c["dom_cluster"], c["dom_share"], c["dom_pmi"]))
            if gloss:
                out.append("    GLOSSARY: already explained as '{}' "
                           "-- evidence AGAINST numeral reading".format(gloss))
            else:
                out.append("    GLOSSARY: not previously explained")
            if comp:
                out.append("    COMPARATIVE matches:")
                for cm in comp:
                    out.append("      - " + cm)
            else:
                out.append("    COMPARATIVE: no Tyrsenian/Anatolian/Hurrian match")
            out.append("")
    else:
        out.append("ZERO candidates survive BH-FDR correction at q < 0.05.")
        out.append("")

    out.append("=" * 80)
    out.append("SECTION 3: COMPARATIVE NUMERALS LOOKUP")
    out.append("Are there ANY syllabographic forms in the corpus matching the")
    out.append("expected spelling of Tyrsenian / Anatolian / Hurrian numerals,")
    out.append("AND clustering with the *correct* numeric value?")
    out.append("=" * 80)
    out.append("")
    out.append("{:11s}  {:>4s}  {:18s}  {:>4s}  {:>4s}  {:14s}  {:14s}  {:>6s}".format(
        "FAMILY", "val", "form", "freq", "near", "expected", "dominant", "share"))
    out.append("-" * 100)
    for r in comp_rows:
        if r["freq"] == 0:
            continue
        marker = "  <-- MATCH" if r["match"] else ""
        out.append("{:11s}  {:>4d}  {:18s}  {:>4d}  {:>4d}  {:14s}  {:14s}  {:>6.0%}{}".format(
            r["family"], r["value"], r["form"][:18], r["freq"],
            r["near_num_count"], r["expected_cluster"], r["dom_cluster"] or "-",
            r["dom_share"], marker))
    out.append("")
    matches = [r for r in comp_rows if r["match"]]
    out.append("Comparative forms with cluster-MATCH: {}".format(len(matches)))
    if matches:
        for m in matches:
            out.append("  {} {}={} -> dominant cluster {} ({:.0%}, n={})".format(
                m["family"], m["form"], m["value"], m["dom_cluster"],
                m["dom_share"], m["near_num_count"]))
    out.append("")

    out.append("=" * 80)
    out.append("SECTION 4: 'MISSING NUMERAL SLOT' ANALYSIS")
    out.append("How often does a logogram appear with a number, with or")
    out.append("without an intervening syllabographic word?")
    out.append("=" * 80)
    out.append("")
    out.append("Total lines scanned:                          {}".format(
        miss["n_lines"]))
    out.append("Lines with LOGO ... INT pattern (any):        {}".format(
        miss["n_logo_num"]))
    out.append("  ... LOGO + INT directly (no word between):  {}".format(
        miss["n_logo_num_no_word"]))
    out.append("  ... LOGO + WORD + INT (word between):       {}".format(
        miss["n_logo_word_num"]))
    if miss["n_logo_num"] > 0:
        share_silent = miss["n_logo_num_no_word"] / miss["n_logo_num"]
        out.append("Share of LOGO+INT slots without phonetic word: {:.1%}".format(
            share_silent))
    out.append("")
    out.append("Examples of LOGO+INT slots WITHOUT phonetic word:")
    for ex in miss["examples_no_word"][:5]:
        out.append("  {} : {} -> {}".format(*ex))
    out.append("")
    out.append("Examples of LOGO+WORD+INT slots:")
    for ex in miss["examples_with_word"][:5]:
        out.append("  {} : {} -> {} -> {}".format(
            ex[0], ex[1], "/".join(ex[2]), ex[3]))
    out.append("")

    out.append("=" * 80)
    out.append("SECTION 5: GLOSSARY-CLEAN CANDIDATES")
    out.append("Top candidates that are NOT already explained as something")
    out.append("else in the comprehensive glossary.")
    out.append("=" * 80)
    out.append("")
    clean = [c for c in candidates if c["word"] not in GLOSSARY_KNOWN]
    out.append("Top 20 glossary-clean candidates:")
    out.append("")
    out.append(header.format(
        "WORD", "freq", "near", "p", "q(FDR)", "dom_cluster",
        "dom%", "PMI", "comparative"))
    out.append("-" * 110)
    for c in clean[:20]:
        comp = comparative_match(c["word"])
        comp_str = comp[0] if comp else ""
        out.append(header.format(
            c["word"][:18],
            str(c["freq"]),
            str(c["pair_count"]),
            "{:.2e}".format(c["p"]),
            "{:.2e}".format(c["q"]),
            c["dom_cluster"],
            "{:.0%}".format(c["dom_share"]),
            "{:+.2f}".format(c["dom_pmi"]) if c["dom_pmi"] != float("-inf") else "-inf",
            comp_str[:25],
        ))
    out.append("")

    out.append("=" * 80)
    out.append("SECTION 6: VERDICT")
    out.append("=" * 80)
    out.append("")
    out.append("Total candidate words tested (freq>=3, near-num>=3): {}".format(
        len(candidates)))
    out.append("Survivors at BH-FDR q<0.05:                            {}".format(
        len([c for c in candidates if c["q"] < 0.05])))
    out.append("Survivors at q<0.05 NOT in existing glossary:          {}".format(
        len([c for c in candidates if c["q"] < 0.05
             and c["word"] not in GLOSSARY_KNOWN])))
    out.append("Comparative numeral spellings with cluster-MATCH:      {}".format(
        len(matches)))
    out.append("")
    survivors_clean_with_match = [
        c for c in candidates
        if c["q"] < 0.05 and c["word"] not in GLOSSARY_KNOWN
        and comparative_match(c["word"])
    ]
    out.append("Survivors that are simultaneously: (a) FDR-significant,")
    out.append("(b) NOT previously explained, (c) match a known Tyrsenian/")
    out.append("Anatolian/Hurrian numeral form: {}".format(
        len(survivors_clean_with_match)))
    out.append("")
    if not survivors_clean_with_match:
        out.append("CONCLUSION: NO syllabographic word in the Linear A corpus")
        out.append("simultaneously satisfies all three filters. This is the")
        out.append("rigorous statistical test; under it, the *numeral lexicon")
        out.append("weakness REMAINS UNRESOLVED*. Either:")
        out.append("  (i) Linear A scribes never spelled out integers in the")
        out.append("      preserved (administrative) corpus, OR")
        out.append("  (ii) The numeral words exist but are too rare/obscured")
        out.append("       to surface above multiple-testing noise, OR")
        out.append("  (iii) The Tyrsenian/Anatolian/Hurrian sound-shape")
        out.append("        templates we tested are wrong for Minoan.")
        out.append("")
        out.append("Result: this top-stated weakness CANNOT be downgraded")
        out.append("with the current corpus and method.")
    else:
        out.append("CONCLUSION: There ARE survivors. Manual inspection required:")
        out.append("")
        for c in survivors_clean_with_match:
            comp = comparative_match(c["word"])
            out.append("  {} (q={:.2e}, dominant {} {:.0%}): {}".format(
                c["word"], c["q"], c["dom_cluster"], c["dom_share"],
                "; ".join(comp)))
        out.append("")
        out.append("These should be examined manually for spurious causes")
        out.append("(small-N, fixed phrase, ration label, etc.) before being")
        out.append("promoted to T3 'numeral' status.")

    out.append("")
    out.append("=" * 80)
    out.append("END")
    out.append("=" * 80)

    txt = "\n".join(out)
    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write(txt)

    # console summary (ASCII safe)
    print("Numeral lexicon audit complete.")
    print("Candidates tested:", len(candidates))
    print("Survivors q<0.05:",
          len([c for c in candidates if c["q"] < 0.05]))
    print("Survivors clean+match:", len(survivors_clean_with_match))
    print("Output:", OUTPUT)


if __name__ == "__main__":
    main()
