"""
sign_polyvalence_audit.py
=========================
Corpus-wide audit of sign polyvalence in Linear A.

In Round 33 we observed that *118 appears in BOTH metrological-weight contexts
AND in ritual signgroups (e.g. KN Za 19 *118-MI-NA). This script tests
whether *118 is special, or whether such polyvalence is a corpus-wide property
of the syllabary.

Method (per the brief):
  1. Enumerate every sign (syllabogram + logogram) in the corpus.
  2. For signs with >= 5 attestations, classify each occurrence into one of
     seven context categories:
         metro     - weight/measure unit (standalone with numeral/fraction)
         commod    - commodity logogram (GRA, OLE, VIN, OVIS, etc.)
         syllab    - syllabic word-element inside a CV signgroup
         ritual    - inside a ritual formula (JA-SA-SA-RA-ME, U-NA-KA-NA-SI,
                     A-TA-I-*301-WA-JA, etc.) on a stone vessel/altar
         onomast   - in an anthroponym/toponym (place/person name list)
         scribal   - scribal mark (divider, vacat, single-letter mark)
         unknown   - all other contexts
  3. Compute Shannon entropy H per sign.
  4. BH-FDR correction across signs.
  5. Top-5 polyvalent signs: 10 example attestations each.
  6. Cross-check sign *118 against the rest.
  7. Hypothesis tests: polyvalence vs frequency, structural position,
     GORILA classification.
  8. Honest verdict re Round 33 *118 finding.

Run:
  source /d/PyEnv/312/Scripts/activate
  python E:/OneDrive/Coding/LinA/analysis/sign_polyvalence_audit.py

Output: E:/OneDrive/Coding/LinA/analysis/sign_polyvalence_audit_results.txt
"""
from __future__ import annotations

import io
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median, stdev

# ---- IO setup -----------------------------------------------------------

ROOT = Path("E:/OneDrive/Coding/LinA")
INS_PATH = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
IDEO_PATH = ROOT / "data" / "lineara.xyz" / "ideograms.js"
OUT_PATH = ROOT / "analysis" / "sign_polyvalence_audit_results.txt"

# Force UTF-8 on Windows console (safety only - we avoid printing unicode glyphs)
try:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
except Exception:
    pass

# ---- corpus reference data ---------------------------------------------

# Commodity / non-syllabic logogram tags (after transliteration).
COMMODITY_TAGS = {
    "GRA", "OLIV", "OLE", "VIN", "AROM", "CYP", "NI",
    "TELA", "CAP", "OVIS", "BOS", "GAL", "AU", "VIR",
    "OLE+DI", "OLE+KI", "OLE+U", "OLE+RA", "TELA+KU", "TELA+*312",
    "CYP+E", "MA+RU", "MA+RU+ME", "MA+RU+RU",
    "*301", "*304", "*305", "*306", "*307", "*308",
    "*309", "*309B", "*309C", "*310", "*311", "*312", "*313",
    "*131B", "*131C", "*120B", "*164", "*171", "*180", "*188",
    "*539", "*554", "*556", "*560", "*403-VS",
    "OLE+TI", "OLE+SE", "OLE+RU", "AROM+KO",
}

# Single-letter logograms that double as logograms in admin context
SINGLE_LOGOGRAMS = {
    "GRA", "OLE", "VIN", "OLIV", "CYP", "AROM", "NI",
    "TELA", "CAP", "OVIS", "BOS", "VIR", "GAL", "AU",
}

# Known fraction glyphs in lineara.xyz transliterations (sub/superscript ratio)
FRACTION_PATTERN = re.compile(r"[¹²³⁰-⁹]+⁄[₀-₉]+")

# Word divider and vacat
DIVIDER = "\U00010101"  # 𐄁
VACAT = "\U0001076b"    # 𐝫 (paragraph rule glyph)

# Ritual formula ingredients from MINOAN_GRAMMAR.md / c_libation_formula.py
# Any signgroup that CONTAINS one of these as a substring or whose word IS
# in this set is treated as a "ritual" context.
RITUAL_FORMULA_WORDS = {
    "JA-SA-SA-RA-ME", "JA-SA-SA-RA", "JA-SA-SA-RA-MA-NA",
    "U-NA-KA-NA-SI", "U-NA-RU-KA-NA-TI", "U-NA-RU-KA-NA-A-SI",
    "A-TA-I-*301-WA-JA", "A-TA-I-*301-WA-E", "A-TA-I-*301-DE-KA",
    "TA-NA-I-*301-TI", "TA-NA-RA-TE-U-TI-NU",
    "I-PI-NA-MA", "I-NA-JA-PA-QA",
    "I-DA-MA-TE", "I-DA-MA-TI",
    "ME-TA-RU", "PA-DE", "DA-WA",
    "*301-WA-JA", "*301-DE-KA",
    "JA-DI-KI-TU", "JA-DI-KI-TE-TE", "JA-DI-KI-TI-TI-DI",
    "(JA-)SA-SA-RA-ME",
}

# Anthroponym / toponym lists (single-token pure-syllabic forms used as labels).
# We treat any signgroup that begins an entry on a tablet AND is followed by
# a commodity logogram or a numeral as anthroponym; toponym detection is
# rougher (signgroup ending in -SO, -PO, -TO with a known place-name shape).
KNOWN_TOPONYMS = {
    "PA-I-TO", "SE-TO-I-JA", "KU-DO-NI-A", "KU-DO-NI",
    "DI-NA-RO", "DA-WO", "DA-*22", "MI-NU-TE", "PE-*301-DI", "*301-MA-NU",
    "WI-NA-DO", "PU-NA", "PA-JA-RE", "RA-RU-DI",
    "QE-RA2-U",  # Phaistos? (debated)
}

# A small set of classic syllabogram tokens (used as a hint to call something
# "in a CV signgroup"). We rebuild a fuller list from the ideograms map.

# ---- script-meta data --------------------------------------------------

# Which signs are syllabogram-only (S), logogram-only (L), or both (B)?
# Source: GORILA / Salgarella 2020 / Younger 2020. Where unclear we mark "?".
GORILA_CLASS = {
    # Syllabograms (Class S) - pure CV signs
    "DA": "S", "RO": "S", "PA": "S", "TE": "S", "TO": "S", "NA": "S",
    "DI": "S", "A": "S", "SE": "S", "U": "S", "PO": "S", "ME": "S",
    "QA": "S", "ZA": "S", "ZO": "S", "QI": "S", "MU": "S", "NE": "S",
    "RU": "S", "RE": "S", "I": "S", "PU2": "S", "NI": "S", "SA": "S",
    "TI": "S", "E": "S", "PI": "S", "WI": "S", "SI": "S", "KE": "S",
    "DE": "S", "JE": "S", "NWA": "S", "PU": "S", "DU": "S", "RI": "S",
    "WA": "S", "NU": "S", "PA3": "S", "JA": "S", "SU": "S", "TA": "S",
    "RA": "S", "O": "S", "JU": "S", "TA2": "S", "KI": "S", "TU": "S",
    "KO": "S", "MI": "S", "ZE": "S", "RA2": "S", "KA": "S", "QE": "S",
    "ZU": "S", "MA": "S", "KU": "S", "AU": "S", "TWE": "S",
    # Pure logograms (commodities / ideograms)
    "GRA": "L", "OLIV": "L", "OLE": "L", "VIN": "L", "AROM": "L",
    "CYP": "L", "TELA": "L", "CAP": "L", "OVIS": "L", "BOS": "L",
    "VIR": "L", "GAL": "L", "AU": "L",
    # Numeric metrograms ("both" - debated, includes *118)
    "*118": "B", "*120B": "B", "*164": "B", "*171": "B", "*180": "B",
    "*188": "B",
    # Other "complex" or unclear signs
    "*301": "B", "*304": "B", "*305": "B", "*306": "B", "*307": "B",
    "*308": "B", "*309": "B", "*310": "B", "*311": "B", "*312": "B",
    "*313": "B",
    "*21F": "?", "*21M": "?", "*22F": "?", "*22M": "?", "*23M": "?",
    "*28B": "?", "*34": "?", "*47": "?", "*49": "?", "*82": "?",
    "*86": "?", "*100-102": "?",
}

# ---- helpers -----------------------------------------------------------


def load_ideogram_inventory(path: Path) -> set[str]:
    """Parse ideograms.js for the full set of canonical sign tokens."""
    text = path.read_text(encoding="utf-8")
    out: set[str] = set()
    for m in re.finditer(r'"([^"]+)"\s*\]', text):
        # second capture in each ["glyph","TAG"] pair
        pass
    # Simpler: pull every quoted string after the comma
    for m in re.finditer(r'\["[^"]+"\s*,\s*"([^"]+)"\s*\]', text):
        out.add(m.group(1))
    return out


def is_number_token(tok: str) -> bool:
    return bool(re.fullmatch(r"\d+", tok or ""))


def is_fraction_token(tok: str) -> bool:
    return bool(FRACTION_PATTERN.fullmatch(tok or ""))


def is_quantity(tok: str) -> bool:
    return is_number_token(tok) or is_fraction_token(tok)


def split_signgroup(token: str) -> list[str]:
    """
    Break a transliterated signgroup like 'A-TA-I-*301-WA-JA' or 'SI+ME-KI'
    into individual sign tokens. Returns a list of signs (or numbers/fractions
    if the token is non-syllabic).
    """
    if not token or token == DIVIDER or token.strip() == "":
        return []
    # Strip surrounding quotes / brackets
    t = token.strip()
    # Tokens that ARE pure numbers or fractions return as themselves
    if is_quantity(t):
        return [t]
    # Split on - and +; both are sign-internal separators
    parts = re.split(r"[-+]", t)
    return [p for p in parts if p]


def is_syllabogram_sign(s: str) -> bool:
    """True if `s` matches a canonical CV syllabogram label."""
    if not s:
        return False
    return GORILA_CLASS.get(s) == "S"


def is_logogram_sign(s: str) -> bool:
    return GORILA_CLASS.get(s) == "L" or s in COMMODITY_TAGS


def in_ritual_word(token: str) -> bool:
    if token in RITUAL_FORMULA_WORDS:
        return True
    # Sub-formula match: A-TA-I-*301-WA-JA can vary; check any ritual key as
    # a substring of the token
    for w in RITUAL_FORMULA_WORDS:
        if w in token:
            return True
    return False


def looks_like_anthroponym(token: str) -> bool:
    """Crude heuristic: pure CV signgroup with 2-5 sign elements, no commodity
    / numeric piece, used in admin tablets as the leading word of an entry."""
    if not token or "-" not in token:
        return False
    parts = split_signgroup(token)
    if not (2 <= len(parts) <= 5):
        return False
    # All parts must be syllabograms (no commodities, no asterisk-numerics
    # except possibly *301 etc. which are theonyms)
    for p in parts:
        if is_logogram_sign(p):
            return False
        if p.startswith("*") and p not in {"*301", "*22"}:
            return False
    return True


def looks_like_toponym(token: str) -> bool:
    return token in KNOWN_TOPONYMS


# ---- per-occurrence classification --------------------------------------


def classify_occurrence(
    sign: str,
    in_token: str,
    role_in_token: str,
    site: str,
    support: str,
    left_tokens: list[str],
    right_tokens: list[str],
) -> str:
    """
    Return one of:
       metro, commod, syllab, ritual, onomast, scribal, unknown.
    """
    # 1. Scribal mark - if sign IS the divider/vacat
    if sign == DIVIDER or sign == VACAT:
        return "scribal"

    # 2. Standalone occurrence (the in_token equals the sign itself)
    if in_token == sign or (
        not "-" in in_token and not "+" in in_token and in_token == sign
    ):
        # Standalone use - check what's right of it
        # If a quantity follows, it's metrological (or commodity if a known
        # commodity logogram).
        for t in right_tokens:
            if t.strip() and t != DIVIDER:
                if is_quantity(t):
                    if sign in SINGLE_LOGOGRAMS or sign in COMMODITY_TAGS:
                        return "commod"
                    # Else it's standalone-with-numeral, which is metrological
                    return "metro"
                break
        # Standalone with no quantity - could still be a logogram column header
        if sign in SINGLE_LOGOGRAMS or sign in COMMODITY_TAGS:
            return "commod"
        # Otherwise scribal (a stray standalone CV sign with no number is
        # most likely an abbreviation/scribal note)
        return "scribal"

    # 3. Inside a signgroup (compound) - examine the host token
    # 3a. Ritual formula?
    if support in {"Stone vessel", "Stone tablet", "Stone altar"} and in_ritual_word(in_token):
        return "ritual"
    if in_ritual_word(in_token):
        # Ritual formula even on a tablet (rare but happens at e.g. PK Za)
        return "ritual"

    # 3b. Toponym?
    if looks_like_toponym(in_token):
        return "onomast"

    # 3c. Anthroponym (admin tablet, leading word, looks CV)?
    if support == "Tablet" and looks_like_anthroponym(in_token):
        # Confirm: is the in_token at the start of the entry (i.e. preceded
        # by a divider, newline, or nothing)?
        # We treat ANY admin-tablet anthroponym-shaped token as onomast.
        # This is liberal but avoids false positives in ritual contexts.
        # To trim: also require that a number/commodity follows soon after.
        for t in right_tokens:
            if t.strip() == "":
                continue
            if t in COMMODITY_TAGS or t in SINGLE_LOGOGRAMS or is_quantity(t):
                return "onomast"
            break
        # No commodity/numeric follow-up: still likely an onomast row but we
        # downgrade to syllabic if the signgroup is long
        if len(split_signgroup(in_token)) <= 4:
            return "onomast"

    # 3d. Default for a sign appearing inside a multi-sign token: it is being
    # used SYLLABICALLY (regardless of the host word's overall semantic role).
    return "syllab"


# ---- entropy & FDR utilities -------------------------------------------


def shannon_entropy(counts: dict[str, int]) -> float:
    total = sum(counts.values())
    if total == 0:
        return 0.0
    H = 0.0
    for c in counts.values():
        if c > 0:
            p = c / total
            H -= p * math.log2(p)
    return H


def chi2_uniform(counts: dict[str, int], k: int) -> tuple[float, float]:
    """
    Pearson chi-square test against the uniform distribution over k categories.
    Returns (chi2, p-value approx).
    P-value computed via Wilson-Hilferty approximation since scipy may not
    be present (we keep the script standalone).
    """
    total = sum(counts.values())
    if total == 0 or k <= 1:
        return 0.0, 1.0
    expected = total / k
    chi2 = 0.0
    # Iterate over k categories - missing categories have observed=0
    cats = list(counts.keys())
    # Pad with zero-cells so we have k categories
    while len(cats) < k:
        cats.append(f"_pad{len(cats)}")
    for c in cats:
        obs = counts.get(c, 0)
        chi2 += (obs - expected) ** 2 / expected
    df = k - 1
    # Wilson-Hilferty: ((chi2/df)^(1/3) - (1-2/(9df))) / sqrt(2/(9df)) ~ N(0,1)
    if df <= 0:
        return chi2, 1.0
    z = ((chi2 / df) ** (1.0 / 3.0) - (1 - 2.0 / (9.0 * df))) / math.sqrt(
        2.0 / (9.0 * df)
    )
    # p = 1 - Phi(z)
    p = 0.5 * math.erfc(z / math.sqrt(2.0))
    return chi2, max(min(p, 1.0), 0.0)


def benjamini_hochberg(pvals: list[float], q: float = 0.05) -> list[bool]:
    """Return a boolean mask: True for hypotheses rejected at FDR <= q."""
    n = len(pvals)
    if n == 0:
        return []
    order = sorted(range(n), key=lambda i: pvals[i])
    rejected = [False] * n
    threshold_k = -1
    for rank, i in enumerate(order, start=1):
        if pvals[i] <= (rank / n) * q:
            threshold_k = rank
    if threshold_k > 0:
        for rank, i in enumerate(order, start=1):
            if rank <= threshold_k:
                rejected[i] = True
    return rejected


# ---- main --------------------------------------------------------------


def main() -> None:
    with open(INS_PATH, encoding="utf-8") as f:
        data = json.load(f)

    # ---- 1. enumerate every sign occurrence with rich context -----------

    # sign_occurrences[sign] = list of dicts {insc, support, host_token,
    #                                          context_category, role}
    sign_occurrences: dict[str, list[dict]] = defaultdict(list)
    sign_freq: Counter = Counter()
    sign_host_words: dict[str, Counter] = defaultdict(Counter)  # for examples
    sign_position_counts: dict[str, Counter] = defaultdict(Counter)
    # position categories: initial, medial, final, standalone

    for insc_id, e in data.items():
        tokens = e.get("transliteratedWords") or []
        site = (e.get("site") or "").strip() or "?"
        support = (e.get("support") or "").strip() or "?"

        # Index tokens (skipping pure newlines for the left/right window) but
        # we need positions in the original list to grab neighbours.
        for i, tok in enumerate(tokens):
            if not tok or not tok.strip():
                continue

            # Skip pure number / fraction tokens at the inscription level
            # (we never count "5" as a sign).
            if is_quantity(tok) and tok.strip() not in {DIVIDER, VACAT}:
                continue

            host_token = tok
            parts = split_signgroup(host_token)
            if not parts:
                continue

            # Determine left/right context (3 non-blank, non-divider tokens)
            left = []
            j = i - 1
            while j >= 0 and len(left) < 4:
                t = tokens[j]
                if t and t.strip() and t != "\n":
                    left.append(t)
                j -= 1
            left.reverse()
            right = []
            j = i + 1
            while j < len(tokens) and len(right) < 4:
                t = tokens[j]
                if t and t.strip() and t != "\n":
                    right.append(t)
                j += 1

            # For a standalone sign (single-piece token), record it directly
            if len(parts) == 1:
                sign = parts[0]
                # Skip pure numbers, divider/vacat
                if is_quantity(sign):
                    continue
                if sign in (DIVIDER, VACAT):
                    sign_freq[sign] += 1
                    sign_occurrences[sign].append({
                        "insc": insc_id,
                        "site": site,
                        "support": support,
                        "host": host_token,
                        "ctx": "scribal",
                        "pos": "standalone",
                        "left": left,
                        "right": right,
                    })
                    sign_host_words[sign][host_token] += 1
                    sign_position_counts[sign]["standalone"] += 1
                    continue

                ctx = classify_occurrence(
                    sign, host_token, "standalone", site, support, left, right,
                )
                sign_freq[sign] += 1
                sign_occurrences[sign].append({
                    "insc": insc_id,
                    "site": site,
                    "support": support,
                    "host": host_token,
                    "ctx": ctx,
                    "pos": "standalone",
                    "left": left,
                    "right": right,
                })
                sign_host_words[sign][host_token] += 1
                sign_position_counts[sign]["standalone"] += 1
                continue

            # Multi-sign signgroup: every part is a sign occurrence
            n_parts = len(parts)
            for k_idx, p in enumerate(parts):
                if not p or is_quantity(p):
                    continue
                if k_idx == 0:
                    pos = "initial"
                elif k_idx == n_parts - 1:
                    pos = "final"
                else:
                    pos = "medial"

                ctx = classify_occurrence(
                    p, host_token, pos, site, support, left, right,
                )
                sign_freq[p] += 1
                sign_occurrences[p].append({
                    "insc": insc_id,
                    "site": site,
                    "support": support,
                    "host": host_token,
                    "ctx": ctx,
                    "pos": pos,
                    "left": left,
                    "right": right,
                })
                sign_host_words[p][host_token] += 1
                sign_position_counts[p][pos] += 1

    # ---- 2. per-sign context distribution -------------------------------

    # Restrict to signs with >= 5 attestations
    eligible_signs = sorted(
        [s for s, c in sign_freq.items() if c >= 5 and s not in {DIVIDER, VACAT}],
        key=lambda s: -sign_freq[s],
    )

    # Compute distribution per sign
    sign_ctx_dist: dict[str, Counter] = {}
    for s in eligible_signs:
        c = Counter()
        for occ in sign_occurrences[s]:
            c[occ["ctx"]] += 1
        sign_ctx_dist[s] = c

    # ---- 3. Shannon entropy + chi-square + FDR --------------------------

    # 7 categories (defined above)
    K = 7
    cat_keys = ["metro", "commod", "syllab", "ritual", "onomast", "scribal", "unknown"]

    sign_H: dict[str, float] = {}
    sign_chi2: dict[str, tuple[float, float]] = {}  # (chi2, p)
    for s in eligible_signs:
        d = {k: sign_ctx_dist[s].get(k, 0) for k in cat_keys}
        sign_H[s] = shannon_entropy(d)
        sign_chi2[s] = chi2_uniform(d, K)

    pvals = [sign_chi2[s][1] for s in eligible_signs]
    rejected = benjamini_hochberg(pvals, q=0.05)
    sign_rejected: dict[str, bool] = dict(zip(eligible_signs, rejected))

    # FOR HIGH ENTROPY (POLYVALENT) signs we use BOTH chi2-significance
    # against uniform AND a high observed entropy - rank by entropy among
    # the chi2-significant cases.
    # Polyvalent = entropy > 1.5 bits AND BH-rejected (chi2 indicates the
    # context distribution is not flat OR not single-category dominant).
    # Actually: chi2-vs-uniform test PUNISHES uniformity. We want signs whose
    # distribution differs from a UNIFORM 1/K spread. Hmm.
    #
    # Rethink: the polyvalent sign has a distribution closer to UNIFORM than
    # to a delta. So we should test the OPPOSITE: chi2 against a single-
    # category-concentration hypothesis. Equivalently we test whether the
    # entropy is significantly HIGHER than chance.
    #
    # We adopt: H is "high" if H > 1.5 bits (out of max log2(7) ~ 2.81).
    # For statistical sig: bootstrap a null distribution where each token is
    # categorised at random with weights matching the corpus marginals.
    # Then test H >= H_obs.

    # Compute corpus marginal over the eligible sample
    marg = Counter()
    for s in eligible_signs:
        for k in cat_keys:
            marg[k] += sign_ctx_dist[s].get(k, 0)
    total_marg = sum(marg.values())
    p_marg = [marg[k] / total_marg for k in cat_keys] if total_marg else [1.0 / K] * K

    # Bootstrap null entropy distribution per sample size
    import random
    random.seed(0xC0DE)
    n_iter = 500

    # Cache null H by sample size
    null_H_cache: dict[int, list[float]] = {}

    def null_entropy_for_n(n: int) -> list[float]:
        if n in null_H_cache:
            return null_H_cache[n]
        Hs = []
        for _ in range(n_iter):
            # Sample n categories from the marginal
            counts = Counter()
            for _ in range(n):
                r = random.random()
                acc = 0.0
                for ki, p in zip(cat_keys, p_marg):
                    acc += p
                    if r <= acc:
                        counts[ki] += 1
                        break
                else:
                    counts[cat_keys[-1]] += 1
            Hs.append(shannon_entropy(counts))
        null_H_cache[n] = Hs
        return Hs

    sign_H_p: dict[str, float] = {}
    for s in eligible_signs:
        n = sign_freq[s]
        Hs = null_entropy_for_n(n)
        # one-sided p: P(H_null >= H_obs)
        p = sum(1 for h in Hs if h >= sign_H[s]) / len(Hs)
        sign_H_p[s] = max(p, 1.0 / n_iter)  # floor

    pvals_H = [sign_H_p[s] for s in eligible_signs]
    rejected_H = benjamini_hochberg(pvals_H, q=0.05)
    sign_H_rejected = dict(zip(eligible_signs, rejected_H))

    # ---- 4. Top-5 polyvalent signs (highest entropy among rejected) -----

    polyvalent = [s for s in eligible_signs if sign_H_rejected[s]]
    top5 = sorted(polyvalent, key=lambda s: -sign_H[s])[:5]

    # ---- 5. correlation: H vs frequency, position, GORILA class ---------

    def pearson(xs: list[float], ys: list[float]) -> float:
        if len(xs) < 2:
            return 0.0
        mx, my = mean(xs), mean(ys)
        num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
        dy = math.sqrt(sum((y - my) ** 2 for y in ys))
        return num / (dx * dy) if dx and dy else 0.0

    Hvals = [sign_H[s] for s in eligible_signs]
    freqs = [float(sign_freq[s]) for s in eligible_signs]
    log_freqs = [math.log10(f) for f in freqs]
    r_freq = pearson(Hvals, freqs)
    r_logfreq = pearson(Hvals, log_freqs)

    # Position bias - fraction of occurrences in non-standalone positions
    pos_share = []
    for s in eligible_signs:
        pc = sign_position_counts[s]
        tot = sum(pc.values())
        comp = pc.get("initial", 0) + pc.get("medial", 0) + pc.get("final", 0)
        pos_share.append((comp / tot) if tot else 0.0)
    r_pos = pearson(Hvals, pos_share)

    # GORILA class - for each class compute mean H
    class_groups: dict[str, list[float]] = defaultdict(list)
    for s in eligible_signs:
        cls = GORILA_CLASS.get(s, "?")
        class_groups[cls].append(sign_H[s])

    # ---- 6. Generate report ---------------------------------------------

    lines: list[str] = []
    P = lines.append

    P("=" * 78)
    P("LINEAR A SIGN POLYVALENCE AUDIT  (Round 34, follow-up to *118 finding)")
    P("=" * 78)
    P("")
    P(f"Source corpus  : data/lineara.xyz/inscriptions.json (1721 inscriptions)")
    P(f"Eligible signs : {len(eligible_signs)} signs with >= 5 attestations")
    P(f"Total tokens   : {sum(sign_freq.values())} (incl. non-eligible)")
    P(f"Categories (K) : {K}  (metro, commod, syllab, ritual, onomast, scribal, unknown)")
    P(f"Max entropy    : log2({K}) = {math.log2(K):.3f} bits")
    P(f"Bootstrap iter : {n_iter} (null distribution per sample size)")
    P("")

    # ---- corpus marginal ------------------------------------------------
    P("-" * 78)
    P("0. CORPUS MARGINAL (eligible sample)")
    P("-" * 78)
    P("")
    for k in cat_keys:
        share = marg[k] / total_marg if total_marg else 0.0
        P(f"  {k:<10s} {marg[k]:>6d}   ({share*100:5.1f} %)")
    P(f"  TOTAL      {total_marg:>6d}")
    P("")

    # ---- per-sign entropy table ----------------------------------------
    P("-" * 78)
    P("1. PER-SIGN ENTROPY (sorted by H descending)")
    P("-" * 78)
    P("")
    P("Columns: sign  | n  | H (bits) | p_null | BH-sig | "
      "metro/commod/syllab/ritual/onomast/scribal/unknown")
    P("-" * 78)
    for s in sorted(eligible_signs, key=lambda x: -sign_H[x]):
        d = sign_ctx_dist[s]
        bh_sig = "*" if sign_H_rejected.get(s) else " "
        ctx_str = " / ".join(f"{d.get(k,0):>3d}" for k in cat_keys)
        cls = GORILA_CLASS.get(s, "?")
        P(f"  {s:<8s} {cls}  n={sign_freq[s]:>4d}  H={sign_H[s]:5.3f}  "
          f"p={sign_H_p[s]:.3f}  {bh_sig}   {ctx_str}")
    P("")

    # ---- 2. summary stats ----------------------------------------------
    P("-" * 78)
    P("2. SUMMARY: How polyvalent is the syllabary?")
    P("-" * 78)
    P("")
    H_mean = mean(Hvals) if Hvals else 0.0
    H_med = median(Hvals) if Hvals else 0.0
    H_std = stdev(Hvals) if len(Hvals) > 1 else 0.0
    P(f"Eligible signs        : {len(eligible_signs)}")
    P(f"BH-significant (q<.05): {sum(rejected_H)}")
    P(f"Mean H                : {H_mean:.3f} bits")
    P(f"Median H              : {H_med:.3f} bits")
    P(f"SD H                  : {H_std:.3f} bits")
    P(f"Max H seen            : {max(Hvals):.3f} bits  "
      f"({eligible_signs[Hvals.index(max(Hvals))] if Hvals else '-'})")
    P(f"Min H seen            : {min(Hvals):.3f} bits  "
      f"({eligible_signs[Hvals.index(min(Hvals))] if Hvals else '-'})")
    P("")

    pct_lo = sum(1 for h in Hvals if h < 0.5) / len(Hvals) * 100 if Hvals else 0
    pct_mi = sum(1 for h in Hvals if 0.5 <= h < 1.5) / len(Hvals) * 100 if Hvals else 0
    pct_hi = sum(1 for h in Hvals if h >= 1.5) / len(Hvals) * 100 if Hvals else 0
    P("Distribution buckets:")
    P(f"  H < 0.5  (single-purpose)         : {pct_lo:5.1f} %")
    P(f"  0.5..1.5 (mildly polyvalent)      : {pct_mi:5.1f} %")
    P(f"  H >= 1.5 (strongly polyvalent)    : {pct_hi:5.1f} %")
    P("")

    # ---- 3. Top-5 polyvalent signs with examples -----------------------
    P("-" * 78)
    P("3. TOP-5 POLYVALENT SIGNS (BH-rejected at q<0.05, ranked by H)")
    P("-" * 78)
    P("")
    if not top5:
        P("(no signs cleared BH q<0.05)")
    for s in top5:
        P(f"--- Sign {s}  (GORILA class {GORILA_CLASS.get(s, '?')}, "
          f"n={sign_freq[s]}, H={sign_H[s]:.3f} bits, "
          f"p_null={sign_H_p[s]:.4f}) ---")
        d = sign_ctx_dist[s]
        for k in cat_keys:
            v = d.get(k, 0)
            if v:
                P(f"    {k:<8s} {v:>3d}  ({v/sign_freq[s]*100:4.1f} %)")
        P("")
        P("    Example attestations (up to 10):")
        # Show a balanced sample: at least one from each populated category
        examples = []
        seen_cats = Counter()
        for occ in sign_occurrences[s]:
            if seen_cats[occ["ctx"]] >= 3:
                continue
            examples.append(occ)
            seen_cats[occ["ctx"]] += 1
            if len(examples) >= 10:
                break
        # Pad with extras if we got fewer than 10
        if len(examples) < 10:
            extra_seen = {id(o) for o in examples}
            for occ in sign_occurrences[s]:
                if id(occ) in extra_seen:
                    continue
                examples.append(occ)
                if len(examples) >= 10:
                    break
        for occ in examples[:10]:
            left_str = " ".join(occ["left"][-2:]) if occ["left"] else "0"
            right_str = " ".join(occ["right"][:2]) if occ["right"] else "0"
            P(f"      [{occ['insc']:<8s}] {occ['support'][:14]:<14s} "
              f"ctx={occ['ctx']:<7s} pos={occ['pos']:<10s} "
              f"host={occ['host'][:18]:<18s}  L:{left_str[:18]:<18s} "
              f"R:{right_str[:18]:<18s}")
        P("")

    # ---- 4. Cross-check sign *118 --------------------------------------
    P("-" * 78)
    P("4. CROSS-CHECK: Is sign *118 unusual?")
    P("-" * 78)
    P("")
    if "*118" not in eligible_signs:
        P("Sign *118 is not eligible (n < 5 in this audit's counting). The")
        P("Round 33 deep-dive counted *118 occurrences inside signgroups (each")
        P("compound contributes one *118 occurrence). In this audit each")
        P(f"piece of a signgroup is counted, so *118 has n={sign_freq.get('*118',0)}.")
        if "*118" in sign_freq:
            P(f"Showing *118 stats anyway:")
            d = sign_ctx_dist.get("*118", Counter()) if "*118" in sign_ctx_dist else Counter()
            for occ in sign_occurrences["*118"]:
                d[occ["ctx"]] += 1 if "*118" not in sign_ctx_dist else 0
            d = Counter()
            for occ in sign_occurrences["*118"]:
                d[occ["ctx"]] += 1
            n118 = sum(d.values())
            H118 = shannon_entropy(d)
            P(f"  n = {n118}, H = {H118:.3f} bits")
            for k in cat_keys:
                if d.get(k, 0):
                    P(f"    {k:<8s} {d[k]:>3d}")
    else:
        n118 = sign_freq["*118"]
        H118 = sign_H["*118"]
        rank = sorted(eligible_signs, key=lambda x: -sign_H[x]).index("*118") + 1
        P(f"Sign *118  n={n118}  H={H118:.3f} bits  "
          f"rank {rank}/{len(eligible_signs)} by entropy")
        P(f"BH-significant?     : {'YES' if sign_H_rejected['*118'] else 'NO'}")
        P(f"Null-bootstrap p    : {sign_H_p['*118']:.4f}")
        P(f"Percentile of H_118 : top {rank/len(eligible_signs)*100:.1f} %")
        d = sign_ctx_dist["*118"]
        for k in cat_keys:
            if d.get(k, 0):
                P(f"    {k:<8s} {d[k]:>3d}  ({d[k]/n118*100:4.1f} %)")
        P("")
        # Compare *118 H to peers in its GORILA class
        cls = GORILA_CLASS.get("*118", "?")
        peers = [s for s in eligible_signs if GORILA_CLASS.get(s, "?") == cls and s != "*118"]
        peer_Hs = [sign_H[s] for s in peers]
        if peer_Hs:
            P(f"Peer mean H (class {cls}): {mean(peer_Hs):.3f}")
            P(f"Peer median H           : {median(peer_Hs):.3f}")
            P(f"Difference (*118 - peer mean): {H118 - mean(peer_Hs):+.3f}")
    P("")

    # ---- 5. Hypothesis tests --------------------------------------------
    P("-" * 78)
    P("5. HYPOTHESIS TESTS: what predicts polyvalence?")
    P("-" * 78)
    P("")
    P(f"(a) H vs raw frequency        : Pearson r = {r_freq:+.3f}")
    P(f"    H vs log10(frequency)    : Pearson r = {r_logfreq:+.3f}")
    P(f"      Interpretation: positive r means more frequent signs are also")
    P(f"      more polyvalent. Negative r would mean rare signs are diffuse.")
    P("")
    P(f"(b) H vs compound-position share : Pearson r = {r_pos:+.3f}")
    P(f"      (compound-position share = fraction of occurrences NOT")
    P(f"       standalone, i.e. inside multi-sign signgroups)")
    P("")
    P(f"(c) H by GORILA class:")
    for cls in sorted(class_groups.keys()):
        Hs = class_groups[cls]
        if not Hs:
            continue
        label = {"S": "Syllabogram", "L": "Logogram", "B": "Both",
                 "?": "Unclassified"}.get(cls, cls)
        P(f"      {cls} ({label:<13s})  n={len(Hs):>3d}  "
          f"meanH={mean(Hs):.3f}  medH={median(Hs):.3f}  "
          f"maxH={max(Hs):.3f}")
    P("")

    # ---- 6. Conclusion -------------------------------------------------
    P("-" * 78)
    P("6. CONCLUSIONS")
    P("-" * 78)
    P("")
    P(f"Of {len(eligible_signs)} signs with n>=5, {sum(rejected_H)} are statistically")
    P(f"polyvalent at FDR q<0.05 (entropy significantly above the null drawn")
    P(f"from corpus marginals).")
    P("")

    # Decide where *118 sits
    if "*118" in eligible_signs:
        n118 = sign_freq["*118"]
        H118 = sign_H["*118"]
        rank = sorted(eligible_signs, key=lambda x: -sign_H[x]).index("*118") + 1
        is_top = rank <= 10
        is_sig = sign_H_rejected.get("*118", False)
        if is_top and is_sig:
            P("Re Round 33: the *118 finding is REINFORCED but generalises -")
            P("polyvalence is a real corpus-wide signal, AND *118 is among")
            P("the most extreme cases. The metrological interpretation must")
            P("compete with rich syllabic / ritual usage.")
        elif is_sig:
            P("Re Round 33: *118 IS polyvalent statistically, but is NOT")
            P("uniquely so - the syllabary as a whole shows substantial")
            P("category-mixing. The Round 33 finding is unchanged in")
            P("substance but loses some of its uniqueness.")
        else:
            P("Re Round 33: *118 does NOT clear the FDR threshold - its")
            P("apparent polyvalence is consistent with the bootstrap null")
            P("at this sample size. The Round 33 finding is WEAKENED.")
    else:
        P("Re Round 33: *118 has too few attestations in this counting")
        P("scheme (n < 5 individual sign occurrences) to be tested at")
        P("FDR q<0.05. The Round 33 finding therefore stands as a")
        P("descriptive observation about a low-frequency sign and is not")
        P("contradicted by this audit.")
    P("")

    # New suspicious signs
    new_targets = [s for s in top5 if s != "*118"]
    if new_targets:
        P("Newly identified targets for follow-up audits (top BH-significant")
        P("polyvalent signs other than *118):")
        for s in new_targets:
            P(f"  {s:<8s}  H={sign_H[s]:.3f} bits  n={sign_freq[s]}  "
              f"class={GORILA_CLASS.get(s,'?')}")
        P("")

    P("=" * 78)
    P("END")
    P("=" * 78)

    OUT_PATH.write_text("\n".join(lines), encoding="utf-8")
    # Console output is plain ASCII to stay safe on Windows cp1252 consoles
    print(f"Wrote {OUT_PATH} ({OUT_PATH.stat().st_size} bytes)")
    print(f"Eligible signs (n>=5): {len(eligible_signs)}")
    print(f"BH-significant polyvalent: {sum(rejected_H)}")
    if eligible_signs:
        print(f"Mean entropy: {mean(Hvals):.3f} bits (max possible {math.log2(K):.3f})")


if __name__ == "__main__":
    main()
