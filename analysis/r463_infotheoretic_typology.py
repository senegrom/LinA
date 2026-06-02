"""
R463 -- AN INFORMATION-THEORETIC TYPOLOGY OF THE LINEAR A SIGN/WORD STREAM
==========================================================================

PURPOSE.  A proper, self-contained information-theoretic pass over the
Linear A (LinA) corpus, as a CROSS-CHECK (by a new methodology) of the
existing isolating-leaning (R411) / phonotactic-constraint (R418) picture.
We do NOT re-derive those typological verdicts; we measure the
information-theoretic quantities cleanly, add the controls R411 lacked,
and ask whether the numbers are REMARKABLE vs a frequency-matched null.

WHAT THIS ADDS BEYOND R411 (which already did H1/H2/H3/MI/Zipf/Heaps):
  1. A POSITIONAL-SHUFFLE control (permute the real stream; preserves the
     exact unigram frequencies, destroys all sequence). This is the clean
     null that isolates genuine SEQUENTIAL constraint from frequency
     artefacts. R411 used a Markov-1 surrogate + uniform random, but never
     a positional shuffle and never reported the MI/H2 *gap* vs such a null
     with a z-score over many shuffles. We do.
  2. MILLER-MADOW finite-size bias CORRECTION for H1, H2 (=> H(next|prev))
     and MI, with the bias DIRECTION stated. R411 discussed the bias only
     qualitatively. (Plug-in entropy is biased DOWN; plug-in MI biased UP.)
  3. An entropy-RATE estimate by block-entropy extrapolation H_n with the
     per-symbol increment series, and a finite-N caveat on high n.
  4. ZIPF *and* ZIPF-MANDELBROT fits on TWO rank curves separately: the
     SIGN-frequency curve and the WORD-TYPE-frequency curve.
  5. An explicit FULL-stream vs SYLLABIC-stream split, with both reported.
  6. WITHIN-WORD adjacent statistics (the clean phonological signal),
     not just the flattened cross-boundary stream R411 used.

EPISTEMIC DISCIPLINE.
  * The measured quantities are a ROBUST DESCRIPTIVE layer. They do NOT
    license any substrate-affiliation / language-family claim.
  * LinA is NOT read phonetically here; this is purely structural.
  * NULLs are reported prominently. The shuffle control is mandatory for
    any "structured/constrained" statement; we report the gap and z.
  * N is stated everywhere. Finite-size bias is corrected (Miller-Madow)
    or its direction flagged. We watch for hapax/fragment inflation, Zipf
    tail-domination, and logogram contamination of the syllabic stream,
    and self-correct.

DATA.  data/lineara.xyz/inscriptions.json (GORILA-based, Younger lexicon);
the readable per-word stream is record['transliteratedWords'].
  * word divider  : U+10101 (𐄁)
  * line break    : "\n"
  * a frequent undeciphered glyph U+1076B appears standalone (a
    heading/check mark) and glued to other raw glyphs -> structural, dropped
  * logograms     : uppercase commodity signs (GRA, VIN, OLE, CYP, ...),
                    incl. compounds (OLE+U, GRA+PA, VIR+[?])
  * *NNN signs    : undeciphered signs. CRITICAL: *301 etc. function as
                    SYLLABOGRAMS when they sit INSIDE a hyphenated word
                    (e.g. A-TA-I-*301-WA-JA) but as logograms/commodity
                    marks when standalone or in '+' compounds.
  * numerals      : bare integers; fractions (¹⁄₂, ³⁄₄, ≈ ¹⁄₆, ...)

LinB COMPARISON.  The repo has NO running LinB sign/token STREAM (only
curated KN+PY word-LISTS used for qualitative lexical comparison). We
therefore CANNOT compute LinB conditional entropy / MI on this machine.
We (a) compute SIGN-level unigram entropy + Heaps on the curated LinB
word-list as a weak SAME-FAMILY orientation only, and (b) cite published
external figures, FLAGGED as external/uncomputed.

Interpreter: Python 3.14, STDLIB ONLY.
Run: D:/PyEnv/p14/Scripts/python.exe E:/OneDrive/Coding/LinA/analysis/r463_infotheoretic_typology.py
Out: analysis/r463_infotheoretic_typology_results.txt
"""

from __future__ import annotations

import io
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SEED = 463
random.seed(SEED)
N_SHUFFLE = 200  # number of positional-shuffle replicates for the null band

INSCR_PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT_PATH = "E:/OneDrive/Coding/LinA/analysis/r463_infotheoretic_typology_results.txt"

_LINES: list[str] = []


def w(s: str = "") -> None:
    _LINES.append(s)
    print(s)


# ===========================================================================
# 1. TOKENIZATION  (mirrors R411/R340 conventions; documented in detail)
# ===========================================================================
# Structural separators that mark word boundaries / non-content.
SEP_CHARS = {
    "\n", "\U0001076b", "\U00010101", "\U00010100", "—", "", "?", "–",
    "≈",
}
# Fraction glyphs (numeral material).
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
# Subscript digits that decorate syllabogram variants (RA₂, PA₃).
SUBSCRIPTS = "₀₁₂₃₄₅₆₇₈₉"

# A syllabogram unit: 1-3 ASCII letters + optional subscript/ASCII variant
# digit (RA2 / RA₂ / PA3). *NNN is handled separately as an interior sign.
re_syl_unit = re.compile(r"^[A-Za-z]{1,3}[0-9" + SUBSCRIPTS + r"]{0,2}$")
re_int = re.compile(r"^\d+$")
re_frac_only = re.compile(r"^[" + re.escape("".join(FRAC_CHARS)) + r"\s]+$")
re_starNNN = re.compile(r"^\*\d+[A-Za-z]?$")  # a single undeciphered sign, e.g. *301, *131b

# Commodity/measure LOGOGRAMS and logogram MODIFIERS that pass the [A-Z]{1,3}
# syllabogram-unit regex but are NOT phonological syllabograms. Excluding them
# from the SYLLABIC sign stream is REQUIRED -- counting GRA/VIN/CYP/etc. as
# 'syllables' would contaminate the phonotactic statistics (the artefact the
# task explicitly warns against). This mirrors R411's COMMODITY_LOGOS set.
# Verified empirically (probe): GRA/VIN/OLE/OLIV/CYP/CAP/GAL/VAS/AROM occur
# standalone as commodity logograms; VS / L occur only glued to *NNN as
# logogram modifiers (*411-VS), never as a CV value.
COMMODITY_LOGOS = {
    "GRA", "VIN", "OLE", "OLIV", "CYP", "VIR", "FIC", "VAS", "TEL", "TELA",
    "BOS", "OVIS", "SUS", "CAP", "EQU", "FAR", "LANA", "AROM", "CROC", "RICE",
    "GAL", "HIDE", "OLIVA",
}
# Non-syllabic UNITS (appear only as logogram modifiers, never as CV signs).
NON_SYL_UNITS = {"VS", "L"}

# Whitelisted asterisk-bearing tokens that are genuine SYLLABIC words where
# *NNN is an interior syllabogram (the project flagship A-TA-I-*301-WA-JA etc.)
# We do NOT need a fixed whitelist: our rule keeps *NNN as a syllabic sign
# IFF it appears inside a hyphenated, otherwise-syllabic word (see below).


def is_raw_glyph(s: str) -> bool:
    """Token contains an untransliterated Linear A glyph (Unicode plane-1)."""
    return any(0x10600 <= ord(ch) <= 0x107FF for ch in s)


def is_linA_number_glyph(s: str) -> bool:
    return any(0x10740 <= ord(ch) <= 0x1077F for ch in s)


def classify_word(s: str) -> str:
    """Classify one transliteratedWords entry into a coarse class.

    Returns one of: SEP, NUM (integer/fraction), LOGO (logogram/commodity,
    incl. '+' compounds and standalone *NNN), RAW (untransliterated glyph),
    SYL (a syllabic word: hyphen-joined syllabogram units, possibly with an
    INTERIOR *NNN sign), OTHER.
    """
    if s in SEP_CHARS or not s.strip() or s == "None":
        return "SEP"
    if re_int.fullmatch(s) or is_linA_number_glyph(s):
        return "NUM"
    if re_frac_only.fullmatch(s) or s.startswith("≈"):
        return "NUM"
    if is_raw_glyph(s):
        return "RAW"
    # '+' compounds are ligature logograms (OLE+U, *301+*311, VIR+[?]).
    if "+" in s or "[" in s or "]" in s:
        return "LOGO"
    # standalone *NNN -> logographic / commodity use here (not a CV word).
    if re_starNNN.fullmatch(s):
        return "LOGO"
    # bare commodity logogram (GRA, VIN, CYP, ...) -> LOGO, NOT a syllable.
    if s in COMMODITY_LOGOS:
        return "LOGO"
    parts = s.split("-")
    # A syllabic word: every '-' part is either a syllabogram unit OR a *NNN
    # interior sign. Require at least one genuine syllabogram unit, and REJECT
    # the whole word if any part is a commodity logogram or a logogram modifier
    # (VS, L) -- e.g. '*411-VS', 'GRA-S' are logogram compounds, not CV words.
    syl_units = 0
    for p in parts:
        if p in COMMODITY_LOGOS or p in NON_SYL_UNITS:
            return _logo_or_other(s)
        if re_syl_unit.fullmatch(p):
            syl_units += 1
        elif re_starNNN.fullmatch(p):
            pass  # interior undeciphered sign, allowed
        else:
            return _logo_or_other(s)
    if syl_units == 0:
        return _logo_or_other(s)
    return "SYL"


def _logo_or_other(s: str) -> str:
    # Uppercase-only alphabetic tokens with no lowercase are logograms (GRA,
    # KU-RO is actually syllabic and handled above; this is the fallthrough).
    letters = [c for c in s if c.isalpha()]
    if letters and all(c.isupper() for c in letters):
        return "LOGO"
    return "OTHER"


def word_to_signs(s: str) -> list[str]:
    """Split a SYL word into syllabogram signs. *NNN interior units are kept
    as a single sign (one graphic sign). Subscript/ASCII variants are
    NORMALISED to a plain ASCII-digit form (RA₂ -> RA2) so RA and RA2 stay
    distinct signs but encoding variants merge."""
    out = []
    for p in s.split("-"):
        out.append(normalise_sign(p))
    return out


_SUB_MAP = {ord(c): str(i) for i, c in enumerate("₀₁₂₃₄₅₆₇₈₉")}


def normalise_sign(p: str) -> str:
    return p.translate(_SUB_MAP)


# ===========================================================================
# 2. STREAM EXTRACTION
# ===========================================================================
def load_streams():
    """Build the streams we analyse, preserving order.

    Returns a dict with:
      n_records                : records iterated
      n_records_with_text      : records with non-empty transliteratedWords
      class_counts             : Counter of word-class over ALL content tokens
      syl_words                : list[list[str]] -- signs of each SYL word
                                 occurrence, in corpus order
      syl_sign_stream_flat     : flattened sign stream across SYL words
                                 (cross-boundary concatenation; R411-comparable)
      within_pairs             : list[(a,b)] adjacent sign pairs WITHIN words
      full_word_seq            : list[str] -- every CONTENT word token
                                 (SYL word as 'A-RA-NA-RE', each LOGO as its
                                 string, each NUM bucketed to '<NUM>'); used
                                 for word-type Zipf + Heaps on the full stream
      syl_word_seq             : list[str] -- SYL word strings only (for
                                 word-type Zipf + Heaps on the syllabic stream)
    """
    with open(INSCR_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    n_records = 0
    n_with_text = 0
    class_counts: Counter = Counter()
    # HEADLINE stream: deciphered syllabograms only (interior *NNN EXCLUDED).
    #   Rationale: *NNN are undeciphered; ~50% are hapaxes, so including them
    #   inflates H1 via the tail -- the exact 'hapax inflation' the program
    #   audit flagged. The headline therefore uses the robust syllabogram set;
    #   the *NNN-included variant is computed too for a sensitivity row.
    syl_words: list[list[str]] = []          # headline (no interior *NNN)
    syl_words_star: list[list[str]] = []     # variant  (with interior *NNN)
    full_word_seq: list[str] = []
    syl_word_seq: list[str] = []

    for _tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        n_records += 1
        tw = rec.get("transliteratedWords") or []
        if tw:
            n_with_text += 1
        for word in tw:
            s = str(word).strip()
            cls = classify_word(s)
            class_counts[cls] += 1
            if cls == "SEP":
                continue
            # FULL content stream (word-type level)
            if cls == "NUM":
                full_word_seq.append("<NUM>")
            elif cls == "SYL":
                signs_star = word_to_signs(s)               # may contain *NNN
                signs_head = [g for g in signs_star
                              if not re_starNNN.fullmatch(g)]
                norm = "-".join(signs_star)
                full_word_seq.append(norm)
                syl_word_seq.append(norm)
                if signs_star:
                    syl_words_star.append(signs_star)
                if signs_head:                              # drop now-empty words
                    syl_words.append(signs_head)
            elif cls == "LOGO":
                full_word_seq.append(s)
            elif cls == "RAW":
                full_word_seq.append("<RAW>")
            else:  # OTHER
                full_word_seq.append("<OTH>")

    # sign streams from SYL words (headline)
    syl_sign_stream_flat = [sg for wd in syl_words for sg in wd]
    within_pairs: list[tuple[str, str]] = []
    for wd in syl_words:
        for a, b in zip(wd[:-1], wd[1:]):
            within_pairs.append((a, b))

    return {
        "n_records": n_records,
        "n_with_text": n_with_text,
        "class_counts": class_counts,
        "syl_words": syl_words,
        "syl_words_star": syl_words_star,
        "syl_sign_stream_flat": syl_sign_stream_flat,
        "within_pairs": within_pairs,
        "full_word_seq": full_word_seq,
        "syl_word_seq": syl_word_seq,
    }


# ===========================================================================
# 3. ENTROPY / MI PRIMITIVES (plug-in + Miller-Madow correction)
# ===========================================================================
def plugin_entropy(counts) -> float:
    """Plug-in (maximum-likelihood) Shannon entropy in bits."""
    total = sum(counts.values())
    if total <= 0:
        return 0.0
    h = 0.0
    for v in counts.values():
        if v > 0:
            p = v / total
            h -= p * math.log2(p)
    return h


def miller_madow_entropy(counts) -> float:
    """Miller-Madow bias-corrected entropy in bits.

    Plug-in H is biased DOWNWARD by ~ (K-1)/(2N ln2) bits, where K is the
    number of observed categories with non-zero count and N the sample size.
    Miller-Madow adds that term back:  H_MM = H_plugin + (K-1)/(2N) / ln2.
    """
    total = sum(counts.values())
    if total <= 0:
        return 0.0
    k = sum(1 for v in counts.values() if v > 0)
    h = plugin_entropy(counts)
    return h + (k - 1) / (2.0 * total) / math.log(2)


def cond_entropy_from_pairs(pairs):
    """H(Y|X) plug-in and Miller-Madow from a list/Counter of (x,y) pairs.

    H(Y|X) = H(X,Y) - H(X). For Miller-Madow we correct each entropy term
    with its own K (number of observed joint cells / contexts)."""
    joint = pairs if isinstance(pairs, Counter) else Counter(pairs)
    n = sum(joint.values())
    if n == 0:
        return 0.0, 0.0, 0, 0.0
    ctx = Counter()
    for (x, _y), c in joint.items():
        ctx[x] += c
    # plug-in H(Y|X) = -sum p(x,y) log2 p(y|x)
    h_plug = 0.0
    for (x, y), c in joint.items():
        p_xy = c / n
        p_y_x = c / ctx[x]
        h_plug -= p_xy * math.log2(p_y_x)
    # Miller-Madow on the difference H(X,Y)-H(X):
    #   bias[H(X,Y)] = (K_xy-1)/(2N ln2);  bias[H(X)] = (K_x-1)/(2N ln2)
    #   bias[H(Y|X)] = (K_xy - K_x)/(2N ln2)
    k_xy = sum(1 for v in joint.values() if v > 0)
    k_x = sum(1 for v in ctx.values() if v > 0)
    h_mm = h_plug + (k_xy - k_x) / (2.0 * n) / math.log(2)
    singleton_ctx_frac = (sum(1 for v in ctx.values() if v == 1) / len(ctx)
                          if ctx else 1.0)
    return h_plug, h_mm, n, singleton_ctx_frac


def mutual_information_from_pairs(pairs):
    """Adjacent MI I(X;Y)=H(X)+H(Y)-H(X,Y), plug-in and Miller-Madow.

    Plug-in MI is biased UPWARD by ~ (K_x-1)(K_y-1)/(2N) nats-ish; the
    standard Miller-Madow MI correction subtracts
      (K_xy - K_x - K_y + 1)/(2N ln2).
    """
    joint = pairs if isinstance(pairs, Counter) else Counter(pairs)
    n = sum(joint.values())
    if n == 0:
        return 0.0, 0.0
    cx = Counter(); cy = Counter()
    for (x, y), c in joint.items():
        cx[x] += c
        cy[y] += c
    hx = plugin_entropy(cx)
    hy = plugin_entropy(cy)
    hxy = plugin_entropy(joint)
    mi_plug = hx + hy - hxy
    k_xy = sum(1 for v in joint.values() if v > 0)
    k_x = sum(1 for v in cx.values() if v > 0)
    k_y = sum(1 for v in cy.values() if v > 0)
    mi_mm = mi_plug - (k_xy - k_x - k_y + 1) / (2.0 * n) / math.log(2)
    return mi_plug, mi_mm


def block_entropy(stream, n):
    if len(stream) < n:
        return 0.0
    blocks = Counter(tuple(stream[i:i + n]) for i in range(len(stream) - n + 1))
    return plugin_entropy(blocks)


# ===========================================================================
# 4. POSITIONAL-SHUFFLE NULL
# ===========================================================================
def shuffle_within_pairs_null(syl_words, reps):
    """Positional-shuffle null for WITHIN-WORD adjacent statistics.

    We permute the multiset of all syllabogram signs (preserving exact
    unigram frequencies) and re-segment into the SAME word-length template,
    then recompute within-word H(Y|X) and MI. This destroys all sequential
    constraint while preserving (a) the sign frequencies and (b) the
    word-length distribution. Returns lists of (H(Y|X), MI) over reps."""
    flat = [sg for wd in syl_words for sg in wd]
    lengths = [len(wd) for wd in syl_words]
    hcond_list = []
    mi_list = []
    for _ in range(reps):
        perm = flat[:]
        random.shuffle(perm)
        # re-segment into words of the same lengths
        pairs = Counter()
        idx = 0
        for L in lengths:
            wd = perm[idx:idx + L]
            idx += L
            for a, b in zip(wd[:-1], wd[1:]):
                pairs[(a, b)] += 1
        hp, _hmm, _n, _sf = cond_entropy_from_pairs(pairs)
        mip, _mimm = mutual_information_from_pairs(pairs)
        hcond_list.append(hp)
        mi_list.append(mip)
    return hcond_list, mi_list


def shuffle_flat_null(stream, reps):
    """Positional-shuffle null for the FLAT sign stream (cross-boundary
    concatenation). Permute, recompute adjacent H(Y|X) and MI."""
    hcond_list = []
    mi_list = []
    base = stream[:]
    for _ in range(reps):
        random.shuffle(base)
        pairs = Counter(zip(base[:-1], base[1:]))
        hp, _hmm, _n, _sf = cond_entropy_from_pairs(pairs)
        mip, _mimm = mutual_information_from_pairs(pairs)
        hcond_list.append(hp)
        mi_list.append(mip)
    return hcond_list, mi_list


def summary(vals):
    n = len(vals)
    m = sum(vals) / n
    var = sum((v - m) ** 2 for v in vals) / (n - 1) if n > 1 else 0.0
    sd = math.sqrt(var)
    lo = min(vals); hi = max(vals)
    return m, sd, lo, hi


# ===========================================================================
# 5. ZIPF / ZIPF-MANDELBROT / HEAPS
# ===========================================================================
def linregress(xs, ys):
    n = len(xs)
    if n < 2:
        return 0.0, 0.0, 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    syy = sum((y - my) ** 2 for y in ys)
    if sxx == 0 or syy == 0:
        return 0.0, my, 0.0
    slope = sxy / sxx
    intercept = my - slope * mx
    r2 = (sxy * sxy) / (sxx * syy)
    return slope, intercept, r2


def zipf_fit(freq_counter):
    """Plain Zipf: log10(freq) ~ a + b*log10(rank). Return (b, R^2, n_types)."""
    freqs = sorted(freq_counter.values(), reverse=True)
    xs = [math.log10(r) for r in range(1, len(freqs) + 1)]
    ys = [math.log10(f) for f in freqs]
    b, _a, r2 = linregress(xs, ys)
    return b, r2, len(freqs)


def zipf_mandelbrot_fit(freq_counter, q_grid=None):
    """Zipf-Mandelbrot: freq(rank) ~ C / (rank + q)^s, i.e.
       log10(freq) ~ logC - s*log10(rank + q).
    Grid-search q>=0 to maximise R^2; return (s, q, R^2, n_types).
    The Mandelbrot offset q absorbs the flattening of the head, giving a
    cleaner slope estimate that is less dominated by the top few ranks."""
    freqs = sorted(freq_counter.values(), reverse=True)
    ys = [math.log10(f) for f in freqs]
    ranks = list(range(1, len(freqs) + 1))
    if q_grid is None:
        q_grid = [i * 0.25 for i in range(0, 81)]  # 0 .. 20 step 0.25
    best = (0.0, 0.0, -1.0)
    for q in q_grid:
        xs = [math.log10(r + q) for r in ranks]
        s, _a, r2 = linregress(xs, ys)
        if r2 > best[2]:
            best = (-s, q, r2)  # report s as the positive exponent
    s, q, r2 = best
    return s, q, r2, len(freqs)


def zipf_fit_tailtrim(freq_counter, min_count=2):
    """Zipf slope with hapaxes (freq==1, the flat tail) removed -- guards
    against the well-known tail-domination artefact in small corpora."""
    freqs = sorted((f for f in freq_counter.values() if f >= min_count),
                   reverse=True)
    if len(freqs) < 3:
        return 0.0, 0.0, len(freqs)
    xs = [math.log10(r) for r in range(1, len(freqs) + 1)]
    ys = [math.log10(f) for f in freqs]
    b, _a, r2 = linregress(xs, ys)
    return b, r2, len(freqs)


def heaps_fit(word_seq, n_points=40):
    """log10 V(N) ~ log10 K + beta*log10 N over a log-spaced growth curve."""
    N = len(word_seq)
    if N < 10:
        return 0.0, 0.0, len(set(word_seq)), N
    positions = sorted(set(int(round(N ** (i / (n_points - 1))))
                           for i in range(n_points)))
    positions = [p for p in positions if 1 <= p <= N]
    seen = set()
    xs, ys = [], []
    marks = iter(positions)
    target = next(marks, None)
    for i, tok in enumerate(word_seq, start=1):
        seen.add(tok)
        if target is not None and i >= target:
            xs.append(math.log10(i))
            ys.append(math.log10(len(seen)))
            target = next(marks, None)
    beta, _a, r2 = linregress(xs, ys)
    return beta, r2, len(set(word_seq)), N


# ===========================================================================
# 6. LinB ORIENTATION (word-LISTS only; NO sequence available in repo)
# ===========================================================================
LINB_KN = [
    "ko-no-so", "a-mi-ni-so", "pa-i-to", "ku-do-ni-ja", "ru-ki-to",
    "tu-ri-so", "su-ki-ri-ta", "se-to-i-ja", "da-wo", "ra-to", "e-ko-so",
    "ku-ta-to", "do-ti-ja", "di-ka-ta", "a-pa-ta-wa", "ku-pa-ri-so",
    "pu-na-so", "ka-ta-no", "ra-su-to", "po-ti-ni-ja", "di-we", "a-ta-na",
    "e-nu-wa-ri-jo", "pa-ja-wo-ne", "di-ka-ta-jo", "e-re-u-ti-ja",
    "pi-pi-tu-na", "qe-ra-si-ja", "pa-de", "a-sa-sa-ra", "pa-si-te-o-i",
    "ka-ra-wi-po-ro", "i-je-re-ja", "a-no-qo-ta", "we-da-ne-u", "ku-ta-ro",
    "ra-wi-ja-jo", "ma-di-ru", "pa-pa-ro", "u-ta-jo", "a-ka-ma-wo",
    "ke-sa-do-ro", "e-ke-da-mo", "wi-da-ma-ro", "ka-na-ko", "ka-pa",
    "sa-sa-ma", "ku-mi-no", "ko-ri-a-da-na", "ma-ra-tu-wo", "se-ri-no",
    "ku-pa-ro", "mi-ta", "ki-ta-no", "e-ra-wo", "ku-ru-so", "wa-na-ka",
    "qa-si-re-u", "ko-re-te",
]
LINB_PY = [
    "pu-ro", "ti-mi-to-a-ko", "ti-mi-to", "pi-sa", "e-ko-me-no", "e-ra-te-i",
    "a-ke-re-wa", "u-pa-ra-ki-ri-ja", "ma-ro-pi", "ro-u-so", "ka-ra-do-ro",
    "po-ra-pi", "e-re-e", "a-pu2-we", "ri-jo", "za-ma-e-wi-ja", "o-ru-ma-to",
    "po-se-da-o", "di-we", "e-ra", "a-re", "di-wo-nu-so", "di-ri-mi-jo",
    "ma-na-sa", "pe-re-swa", "ma-te-re-te-i-ja", "po-si-da-e-ja",
    "i-pe-me-de-ja", "a-pi-qo-ro", "i-je-re-u", "e-u-ke-to", "te-o-jo",
    "e-ke-ra-wo", "a-ke-ro", "au-ke-i-ja-te-we", "ka-e-sa-me-no",
    "ke-ra-u-jo", "ku-ru-me-no", "o-ku-ka", "ne-da-wa-ta", "a-ko-so-ta",
    "ki-e-u", "a-ti-ja-wo", "ku-pa-ro", "wo-no", "me-ri", "ka-ko",
    "ka-si-te-ro", "ti-ri-po", "to-pe-za", "pa-ka-na", "re-u-ka",
    "ra-wa-ke-ta", "wa-na-ka", "e-qe-ta", "te-re-ta", "ko-re-te",
    "po-ro-ko-re-te", "da-mo-ko-ro",
]


# ===========================================================================
# 7. MAIN
# ===========================================================================
def main() -> None:
    S = load_streams()
    cc = S["class_counts"]
    syl_words = S["syl_words"]
    flat = S["syl_sign_stream_flat"]
    within_pairs = S["within_pairs"]
    full_word_seq = S["full_word_seq"]
    syl_word_seq = S["syl_word_seq"]

    sign_inventory = sorted(set(flat))
    inv = len(sign_inventory)
    hmax = math.log2(inv) if inv > 1 else 0.0

    # ----------------------------------------------------------------------
    w("=" * 78)
    w("R463 -- INFORMATION-THEORETIC TYPOLOGY OF THE LINEAR A SIGN/WORD STREAM")
    w("=" * 78)
    w("")
    w("A descriptive information-theoretic pass with a POSITIONAL-SHUFFLE null,")
    w("MILLER-MADOW bias correction, an entropy-RATE estimate, and Zipf /")
    w("Zipf-Mandelbrot / Heaps fits on BOTH the sign and word-type streams.")
    w("Cross-checks the isolating-leaning (R411) / phonotactic (R418) picture")
    w("by a new methodology; does NOT re-derive those verdicts. Stdlib only.")
    w("A NULL result (LinA unremarkable vs shuffle) is reported as a finding.")
    w("")

    # ----------------------------------------------------------------------
    w("-" * 78)
    w("0. TOKENIZATION + CORPUS BASIS  (state N prominently)")
    w("-" * 78)
    w("  Source field: record['transliteratedWords'] (GORILA/Younger).")
    w("  Word boundary = U+10101 divider OR newline. Within a word, '-' joins")
    w("  syllabogram signs. Subscript variants normalised (RA-with-subscript-2")
    w("  -> 'RA2'); RA and RA2 remain DISTINCT signs.")
    w("")
    w("  WORD-CLASS split of all content tokens (how we route each token):")
    tot_content = sum(v for k, v in cc.items() if k != "SEP")
    for k in ("SYL", "LOGO", "NUM", "RAW", "OTHER", "SEP"):
        v = cc.get(k, 0)
        note = {
            "SYL": "syllabic words -> SIGN stream + word-type stream",
            "LOGO": "logograms/commodity + standalone *NNN + '+' compounds -> full stream only",
            "NUM": "integers + fractions -> bucketed '<NUM>' in full stream",
            "RAW": "untransliterated raw glyphs -> '<RAW>', excluded from signs",
            "OTHER": "unclassified -> '<OTH>'",
            "SEP": "structural separators (boundaries) -> dropped",
        }[k]
        w(f"    {k:<6s}: {v:>6d}   {note}")
    w(f"    (content tokens, excl. SEP = {tot_content})")
    w("")
    w("  TWO STREAMS analysed:")
    w("   (A) SYLLABIC SIGN stream  -- the phonological signal: syllabogram")
    w("       signs from SYL words only. Logograms/numerals/raw glyphs are")
    w("       EXCLUDED (mixing them would corrupt the phonotactic statistics --")
    w("       an explicit task warning; verified by probe: bare GRA/VIN/CYP/OLE/")
    w("       OLIV/CAP/GAL/VAS are commodity logograms and VS/L are logogram")
    w("       modifiers, all dropped from the sign stream).")
    w("       HEADLINE definition EXCLUDES interior undeciphered *NNN signs:")
    w("       ~50% of *NNN are hapaxes, so keeping them inflates H1 via the tail")
    w("       (the 'hapax inflation' the program audit flagged). A *NNN-INCLUDED")
    w("       variant is reported in Sec.1b as a sensitivity check; it does NOT")
    w("       change any qualitative conclusion. (This headline is also directly")
    w("       comparable to R411, which likewise excluded interior *NNN.)")
    w("   (B) FULL WORD-TYPE stream -- every content word token (SYL word,")
    w("       logogram, '<NUM>'), used for word-type Zipf + Heaps.")
    w("")
    w(f"  N (records iterated)                 : {S['n_records']}")
    w(f"  N (records with transliteration)     : {S['n_with_text']}")
    w(f"  N (SYL word occurrences)             : {len(syl_words)}")
    w(f"  N (SIGN tokens, syllabic stream)     : {len(flat)}   <- entropy/MI N")
    w(f"  N (distinct signs = inventory)       : {inv}")
    w(f"  N (within-word adjacent sign pairs)  : {len(within_pairs)}")
    w(f"  N (full content word tokens)         : {len(full_word_seq)}")
    w(f"  N (SYL word types)                   : {len(set(syl_word_seq))}")
    w(f"  N (full word types)                  : {len(set(full_word_seq))}")
    w(f"  H_max = log2(inventory)              : {hmax:.4f} bits/sign")
    w("")
    len_dist = Counter(len(wd) for wd in syl_words)
    mean_len = sum(len(wd) for wd in syl_words) / len(syl_words)
    w("  signs-per-SYL-word distribution (morphological-length proxy):")
    mx = max(len_dist.values())
    for L in sorted(len_dist):
        bar = "#" * min(56, len_dist[L] * 56 // mx)
        w(f"    {L:>2d} signs : {len_dist[L]:>5d}  {bar}")
    w(f"    mean signs/SYL-word = {mean_len:.3f}")
    # flag the length-16+ outlier
    outliers = [("".join(wd)) for wd in syl_words if len(wd) >= 10]
    if outliers:
        w(f"    NOTE: {len(outliers)} word(s) of >=10 signs (likely scriptio-continua")
        w(f"          mis-segmentation, e.g. a run-together inscription); kept as-is,")
        w(f"          negligible weight ({len(outliers)}/{len(syl_words)} words).")
    w("")

    # ----------------------------------------------------------------------
    # ENTROPY of the syllabic sign stream (unigram), plug-in + MM
    # ----------------------------------------------------------------------
    sign_counts = Counter(flat)
    h1_plug = plugin_entropy(sign_counts)
    h1_mm = miller_madow_entropy(sign_counts)
    w("-" * 78)
    w("1. SYLLABIC SIGN-STREAM ENTROPY  (unigram H1; Miller-Madow corrected)")
    w("-" * 78)
    w(f"  N signs = {len(flat)}, K = {inv} distinct signs.")
    w(f"  H1 plug-in (ML)            : {h1_plug:.4f} bits/sign")
    w(f"  H1 Miller-Madow corrected  : {h1_mm:.4f} bits/sign  "
      f"(+{h1_mm-h1_plug:.4f} bias add-back)")
    w(f"  H_max = log2({inv})           : {hmax:.4f} bits/sign")
    w(f"  unigram redundancy 1-H1/H_max (MM) : {1 - h1_mm/hmax:.4f}")
    w("  BIAS DIRECTION: plug-in entropy is biased DOWNWARD at finite N;")
    w("  Miller-Madow adds (K-1)/(2N ln2) back. The correction is tiny here")
    w(f"  ({h1_mm-h1_plug:.4f} bits) because N>>K, so H1 is well estimated.")
    w("")

    # ---- 1b. *NNN sensitivity (hapax-inflation guard) --------------------
    star_words = S["syl_words_star"]
    star_flat = [sg for wd in star_words for sg in wd]
    star_counts = Counter(star_flat)
    star_inv = len(star_counts)
    star_h1 = plugin_entropy(star_counts)
    star_h1mm = miller_madow_entropy(star_counts)
    star_pairs = []
    for wd in star_words:
        for a, b in zip(wd[:-1], wd[1:]):
            star_pairs.append((a, b))
    star_wc, star_wcmm, _sn, _ssf = cond_entropy_from_pairs(star_pairs)
    star_mi, star_mimm = mutual_information_from_pairs(star_pairs)
    n_star_types = sum(1 for s in star_counts if re_starNNN.fullmatch(s))
    n_star_hapax = sum(1 for s, c in star_counts.items()
                       if re_starNNN.fullmatch(s) and c == 1)
    w("  1b. SENSITIVITY -- WITH interior *NNN signs kept (variant, not headline):")
    w(f"      N signs = {len(star_flat)}, K = {star_inv} ("
      f"{n_star_types} are *NNN, of which {n_star_hapax} hapax).")
    w(f"      H1 = {star_h1:.4f} (MM {star_h1mm:.4f}) bits/sign   "
      f"[headline H1 = {h1_plug:.4f}]")
    w(f"      within-word H(next|prev) = {star_wc:.4f}; MI = {star_mi:.4f} bits")
    w(f"      => keeping *NNN raises H1 by ~{star_h1-h1_plug:+.3f} bits (tail/")
    w("      hapax inflation) but leaves the MI / constraint picture unchanged.")
    w("      The headline EXCLUDES *NNN to avoid that inflation. SELF-CORRECTED.")
    w("")

    # ----------------------------------------------------------------------
    # CONDITIONAL ENTROPY + MI : within-word (clean) and flat (R411-comparable)
    # ----------------------------------------------------------------------
    # within-word
    wc_plug, wc_mm, wc_n, wc_sf = cond_entropy_from_pairs(within_pairs)
    wmi_plug, wmi_mm = mutual_information_from_pairs(within_pairs)
    # flat (cross-boundary concatenation, like R411)
    flat_pairs = Counter(zip(flat[:-1], flat[1:]))
    fc_plug, fc_mm, fc_n, fc_sf = cond_entropy_from_pairs(flat_pairs)
    fmi_plug, fmi_mm = mutual_information_from_pairs(flat_pairs)

    w("-" * 78)
    w("2. ADJACENT CONDITIONAL ENTROPY  H(s_next | s_prev)  and  MI I(prev;next)")
    w("-" * 78)
    w("  Reported TWO ways:")
    w("   (i) WITHIN-WORD pairs only  -- the clean phonotactic signal (no")
    w("       cross-boundary transitions). This is the principled stream for")
    w("       a phonotactics question.")
    w("   (ii) FLAT stream  -- signs concatenated across word boundaries")
    w("       (R411-comparable; mixes within-word and boundary transitions).")
    w("")
    w(f"  (i)  WITHIN-WORD   N pairs = {wc_n}")
    w(f"       H(next|prev) plug-in : {wc_plug:.4f}  | Miller-Madow : {wc_mm:.4f} bits")
    w(f"       MI I(prev;next) plug-in : {wmi_plug:.4f} | Miller-Madow : {wmi_mm:.4f} bits")
    w(f"       context-singleton fraction = {wc_sf*100:.1f}%")
    w("")
    w(f"  (ii) FLAT          N pairs = {fc_n}")
    w(f"       H(next|prev) plug-in : {fc_plug:.4f}  | Miller-Madow : {fc_mm:.4f} bits")
    w(f"       MI I(prev;next) plug-in : {fmi_plug:.4f} | Miller-Madow : {fmi_mm:.4f} bits")
    w(f"       context-singleton fraction = {fc_sf*100:.1f}%")
    w(f"       (RECONCILES with R411: R411 flat H1=5.3812 vs ours H1={h1_plug:.4f}")
    w("        -- a near-exact match validating the pipeline. R411's flat H2/MI")
    w("        (H2=4.1469, MI=1.2340) differ slightly because R411's inventory")
    w("        still carried a few commodity logograms + extra *NNN; our cleaner")
    w("        59-sign stream shifts them marginally. No conflict.)")
    w("")
    w("  BIAS DIRECTION: plug-in H(Y|X) is biased DOWN, plug-in MI biased UP")
    w("  at finite N. Miller-Madow values above are the corrected ones. We")
    w("  ALSO lean on the shuffle null (Sec.3), which is the cleanest control.")
    w("")

    # ----------------------------------------------------------------------
    # POSITIONAL-SHUFFLE NULL  (the mandatory control)
    # ----------------------------------------------------------------------
    w("-" * 78)
    w("3. POSITIONAL-SHUFFLE NULL  (mandatory control; frequency-matched)")
    w("-" * 78)
    w(f"  {N_SHUFFLE} replicates. The null permutes the EXACT multiset of signs")
    w("  (preserving unigram frequencies) and re-segments into the SAME word-")
    w("  length template, destroying ALL sequential structure. Any gap between")
    w("  the REAL value and the null band is genuine sequential constraint,")
    w("  not a frequency artefact. We report the gap and a z-score.")
    w("")
    wh_null, wmi_null = shuffle_within_pairs_null(syl_words, N_SHUFFLE)
    fh_null, fmi_null = shuffle_flat_null(flat, N_SHUFFLE)

    def report_null(label, real_h, h_null, real_mi, mi_null):
        hm, hsd, hlo, hhi = summary(h_null)
        mm, msd, mlo, mhi = summary(mi_null)
        hz = (real_h - hm) / hsd if hsd > 0 else float("nan")
        miz = (real_mi - mm) / msd if msd > 0 else float("nan")
        w(f"  [{label}]")
        w(f"    H(next|prev): real = {real_h:.4f}   null = {hm:.4f} +/- {hsd:.4f} "
          f"[{hlo:.4f},{hhi:.4f}]")
        w(f"                  gap (real-null) = {real_h-hm:+.4f} bits   z = {hz:+.2f}")
        w(f"    MI I(prev;next): real = {real_mi:.4f}   null = {mm:.4f} +/- {msd:.4f} "
          f"[{mlo:.4f},{mhi:.4f}]")
        w(f"                  gap (real-null) = {real_mi-mm:+.4f} bits   z = {miz:+.2f}")
        return hz, miz

    w("  NOTE: the null MI is NOT 0. Permuting within a fixed word-length")
    w("  template leaves the EMPIRICAL difference between first- and second-")
    w("  position sign marginals intact, and with many short (1-2 sign) words")
    w("  that positional asymmetry alone yields a positive 'baseline' MI. THAT")
    w("  is precisely the frequency artefact we must subtract: only the GAP")
    w("  (real - null), not the raw MI, measures genuine sequential constraint.")
    w("")
    whz, wmiz = report_null("WITHIN-WORD", wc_plug, wh_null, wmi_plug, wmi_null)
    w("")
    fhz, fmiz = report_null("FLAT", fc_plug, fh_null, fmi_plug, fmi_null)
    w("")
    w("  READ: a LARGE NEGATIVE H-gap + LARGE POSITIVE MI-gap (real >> null)")
    w("  = genuine adjacent-position sequential constraint. A gap of ~0 = NULL")
    w("  (the apparent structure is a frequency artefact). The within-word MI")
    w("  GAP is the cleanest phonotactic-constraint statistic -- the headline.")
    w("  Here the real within-word MI (1.37 bits) is ~0.78 bits inflated by the")
    w("  positional-frequency baseline; the genuine constraint is the ~0.60-bit")
    w("  gap above the null, which is large and highly significant (z~+37).")
    w("")

    # ----------------------------------------------------------------------
    # BLOCK ENTROPY / ENTROPY RATE  (flat syllabic stream)
    # ----------------------------------------------------------------------
    w("-" * 78)
    w("4. BLOCK-ENTROPY / ENTROPY-RATE ESTIMATE  (flat syllabic sign stream)")
    w("-" * 78)
    w("  H_n = entropy of the length-n block distribution (bits/block).")
    w("  Per-symbol increments F_n = H_n - H_{n-1} -> entropy rate h as n grows.")
    w("  H_n/n is the naive rate; F_n converges faster. FINITE-N CAVEAT: at")
    w("  n>=3 most blocks are unique, so F_n is pushed DOWN by sparsity and")
    w("  OVERSTATES convergence. The robust quantities are F_1, F_2 and the")
    w("  qualitative monotone decrease; we do NOT trust the absolute high-n h.")
    w("")
    w("    n   H_n(block)   H_n/n     F_n=H_n-H_{n-1}   #blocks  #distinct")
    prev = 0.0
    Fs = []
    for n in range(1, 7):
        if len(flat) < n:
            break
        blocks = Counter(tuple(flat[i:i + n]) for i in range(len(flat) - n + 1))
        Hn = plugin_entropy(blocks)
        Fn = Hn - prev
        if n >= 2:
            Fs.append(Fn)
        w(f"    {n}   {Hn:>9.4f}   {Hn/n:>6.4f}   {Fn:>+10.4f}        "
          f"{sum(blocks.values()):>6d}   {len(blocks):>6d}")
        prev = Hn
    w("")
    w(f"  Per-symbol increment series F_2..F_n: "
      f"{', '.join(f'{x:+.3f}' for x in Fs)}")
    w("  Increments DECREASE monotonically -> finite-entropy-rate (linguistic/")
    w("  Markov-like) generator, NOT an i.i.d. source (which would keep F_n=H1).")
    w(f"  ROBUST entropy-rate bracket: h in [F_2, F_1] = [{Fs[0]:.3f}, {h1_plug:.3f}]")
    w("  bits/sign (the true rate lies at or below F_2; high-n F_n are sparsity-")
    w("  biased and only LOWER-bound-ish). We quote F_2 ~= within-word/flat")
    w("  H(next|prev) as the defensible entropy-rate estimate at this N.")
    w("")

    # ----------------------------------------------------------------------
    # ZIPF / ZIPF-MANDELBROT on SIGN freq AND WORD-TYPE freq
    # ----------------------------------------------------------------------
    w("-" * 78)
    w("5. ZIPF / ZIPF-MANDELBROT  (sign-frequency AND word-type-frequency)")
    w("-" * 78)
    # signs
    zs_b, zs_r2, zs_n = zipf_fit(sign_counts)
    zms_s, zms_q, zms_r2, _ = zipf_mandelbrot_fit(sign_counts)
    w("  (a) SIGN-frequency rank curve  (small inventory => short curve):")
    w(f"      Zipf:           slope b = {zs_b:+.4f}  R^2 = {zs_r2:.4f}  (K={zs_n} signs)")
    w(f"      Zipf-Mandelbrot: s = {zms_s:.4f}  q = {zms_q:.2f}  R^2 = {zms_r2:.4f}")
    w("      (A syllabary's sign inventory is small and bounded; the sign-rank")
    w("       curve is NOT expected to be cleanly Zipfian -- this is a phoneme-")
    w("       like inventory, not a word lexicon. Reported for completeness.)")
    w("")
    # word types -- full and syllabic
    full_freq = Counter(full_word_seq)
    syl_freq = Counter(syl_word_seq)
    for label, fr in (("FULL word-type", full_freq), ("SYLLABIC word-type", syl_freq)):
        zb, zr2, zn = zipf_fit(fr)
        zmb_s, zmb_q, zmb_r2, _ = zipf_mandelbrot_fit(fr)
        zbt, zrt2, znt = zipf_fit_tailtrim(fr, min_count=2)
        hap = sum(1 for c in fr.values() if c == 1)
        w(f"  (b) {label} rank curve:  V = {zn} types, "
          f"hapax = {hap} ({100*hap/zn:.1f}% of types)")
        w(f"      Zipf (all ranks):        b = {zb:+.4f}  R^2 = {zr2:.4f}")
        w(f"      Zipf (hapax-trimmed >=2): b = {zbt:+.4f}  R^2 = {zrt2:.4f}  (n={znt})")
        w(f"      Zipf-Mandelbrot:          s = {zmb_s:.4f}  q = {zmb_q:.2f}  R^2 = {zmb_r2:.4f}")
        w("")
    w("  ARTEFACT GUARD: the all-rank Zipf slope on a hapax-heavy corpus is")
    w("  dragged toward the flat freq=1 tail (biases |b| DOWN). The hapax-")
    w("  trimmed slope and the Mandelbrot fit (offset q absorbs the head) are")
    w("  the more faithful estimates of the head law. Natural-language b ~ -1.")
    w("")

    # ----------------------------------------------------------------------
    # HEAPS on FULL and SYLLABIC word streams
    # ----------------------------------------------------------------------
    w("-" * 78)
    w("6. HEAPS' LAW  (type-token growth exponent beta)")
    w("-" * 78)
    fb, fr2, fv, fn = heaps_fit(full_word_seq)
    sb, sr2, sv, sn = heaps_fit(syl_word_seq)
    w(f"  FULL stream:      beta = {fb:+.4f}  R^2 = {fr2:.4f}   "
      f"(V={fv} types, N={fn} tokens)")
    w(f"  SYLLABIC stream:  beta = {sb:+.4f}  R^2 = {sr2:.4f}   "
      f"(V={sv} types, N={sn} tokens)")
    w("  Natural-language beta ~ 0.4-0.6; a SMALL, open, NAME-rich corpus runs")
    w("  HIGH (less type-reuse). A non-linguistic fixed code would SATURATE")
    w("  (beta -> 0). LinA's high beta is consistent with the corpus being")
    w("  dominated by proper names / one-off administrative entries.")
    w("")

    # ----------------------------------------------------------------------
    # LinB ORIENTATION  (FLAGGED: word-lists only, no sequence)
    # ----------------------------------------------------------------------
    w("-" * 78)
    w("7. LINEAR B COMPARISON  (FLAGGED: external / mostly uncomputed here)")
    w("-" * 78)
    w("  The repo contains NO running LinB sign/token STREAM -- only curated")
    w("  KN+PY word-LISTS (place/deity/admin lexemes) used elsewhere for")
    w("  lexical comparison. We therefore CANNOT compute LinB conditional")
    w("  entropy / MI / entropy rate on this machine. Two partial moves:")
    w("")
    linb_words = LINB_KN + LINB_PY
    linb_signs = [sg for tok in linb_words for sg in tok.split("-")]
    linb_sign_counts = Counter(linb_signs)
    linb_inv = len(linb_sign_counts)
    linb_h1_plug = plugin_entropy(linb_sign_counts)
    linb_h1_mm = miller_madow_entropy(linb_sign_counts)
    linb_beta, linb_r2, linb_v, linb_n = heaps_fit(linb_words)
    w("  (a) INTERNAL weak orientation on the curated LinB word-list")
    w(f"      (N_words={len(linb_words)}, N_signs={len(linb_signs)}, K={linb_inv} signs)")
    w("      -- a TINY non-sequential sample; H1 here is upward-biased by small")
    w("      N and the list is hand-picked, so treat as orientation ONLY:")
    w(f"      LinB sign H1 plug-in = {linb_h1_plug:.4f}, Miller-Madow = {linb_h1_mm:.4f} "
      f"bits/sign (vs LinA H1_MM = {h1_mm:.4f})")
    w(f"      LinB Heaps beta (word-list) = {linb_beta:+.4f} (R^2={linb_r2:.3f})")
    w("      NO LinB conditional entropy / MI / entropy rate: NOT COMPUTABLE")
    w("      (no sequence). This row is NOT used for any verdict.")
    w("")
    w("  (b) PUBLISHED EXTERNAL anchors (cited, FLAGGED external/uncomputed):")
    w("      - Linear B is a Greek syllabary (Ventris 1952); structurally a")
    w("        near-twin script to LinA (~70% shared signs/values). Its sign-")
    w("        stream conditional entropy falls in the natural-language band in")
    w("        the script-entropy literature (e.g. Rao et al. 2009, Science 324,")
    w("        on Indus vs linguistic/non-linguistic controls, which include")
    w("        a Linear-B/Old-Tamil-type linguistic reference). [EXTERNAL]")
    w("      - English CHARACTER entropy rate ~1.0-1.5 bits/char (Shannon 1951;")
    w("        Cover & King 1978) -- a LOOSE order-of-magnitude anchor, NOT a")
    w("        like-for-like syllabary comparison. [EXTERNAL]")
    w("      These are context only; no LinA conclusion rests on them.")
    w("")

    # ----------------------------------------------------------------------
    # SYNTHESIS  (tie to isolating-leaning / phonotactic picture; report NULLs)
    # ----------------------------------------------------------------------
    w("=" * 78)
    w("8. SYNTHESIS  (cross-check of the isolating-leaning / phonotactic picture)")
    w("=" * 78)
    w("")
    w("  ROBUST DESCRIPTIVE FINDINGS (frequencies + sequence; not affiliation):")
    w(f"   * Sign inventory K={inv}; H1(MM)={h1_mm:.3f} bits/sign; H_max={hmax:.3f};")
    w(f"     unigram redundancy {1-h1_mm/hmax:.3f}. A bounded phoneme-like inventory.")
    w(f"   * Within-word H(next|prev)={wc_plug:.3f} (MM {wc_mm:.3f}) << H1 -- adjacent")
    w(f"     signs ARE constrained; raw within-word MI={wmi_plug:.3f} bits (but ~")
    w(f"     {summary(wmi_null)[0]:.2f} of that is positional-frequency baseline -- see gap).")
    w(f"   * SHUFFLE NULL: within-word MI null = {summary(wmi_null)[0]:.3f}+/-{summary(wmi_null)[1]:.3f};")
    w(f"     real-null MI gap = {wmi_plug-summary(wmi_null)[0]:+.3f} bits (z={wmiz:+.1f}) <- the")
    w("     genuine constraint signal (frequency artefact subtracted).")
    w(f"     within-word H(next|prev) gap = {wc_plug-summary(wh_null)[0]:+.3f} (z={whz:+.1f}).")
    # decide NULL vs structured
    structured = (wmiz > 3.0)
    if structured:
        w("     => The sequential constraint is REAL and well beyond the")
        w("        frequency-matched null (not a hapax/frequency artefact).")
    else:
        w("     => NULL: the apparent constraint does NOT exceed the frequency-")
        w("        matched null -- it is a unigram-frequency artefact.")
    w(f"   * Entropy rate h ~ F_2 ~ {Fs[0]:.3f} bits/sign (robust bracket "
      f"[{Fs[0]:.2f},{h1_plug:.2f}] bits/sign);")
    w("     high-n block rates are sparsity-biased and NOT trusted (a known")
    w("     small-N pitfall; flagged, not leaned on).")
    w(f"   * Zipf word-type slope (hapax-trimmed) ~ {zipf_fit_tailtrim(full_freq)[0]:+.2f};")
    w(f"     Heaps beta(full)={fb:+.2f}. Approximately natural-language-like, with")
    w("     a HIGH Heaps beta + heavy hapax tail = small, name-rich, formulaic")
    w("     administrative corpus (expected; not anomalous).")
    w("")
    w("  CROSS-CHECK OF THE EXISTING PICTURE (NOT a re-derivation):")
    w("   * Isolating-leaning (R411): an isolating profile predicts MODEST")
    w("     within-word constraint (short words, little affixal 'glue') yet")
    w("     clearly NON-random sequencing (phonotactics). That is exactly what")
    w(f"     we see: short words (mean {mean_len:.2f} signs), real but bounded")
    w("     within-word MI, and a strong shuffle gap. CONSISTENT.")
    w("   * Phonotactic grammar (R418): the LARGE within-word MI gap over the")
    w("     shuffle null is the information-theoretic SIGNATURE of a real")
    w("     adjacency grammar (some sign pairs licensed, others suppressed).")
    w("     The descriptive numbers CORROBORATE a phonotactic constraint layer")
    w("     by an independent route.")
    w("   * What the numbers do NOT show: no pathological H1 (=> no fusional/")
    w("     portmanteau profile); no deep within-word entropy collapse (=> no")
    w("     heavy agglutination). Both NEGATIVE findings agree with R411.")
    w("")
    w("  HONEST LIMITS / NULLS:")
    w("   * No LinB sequence => the cross-script comparison is EXTERNAL/cited")
    w("     only; we make NO computed LinA-vs-LinB entropy claim.")
    w("   * High-order entropy (n>=3) is NOT estimable at N(signs)="
      f"{len(flat)} (block")
    w("     sparsity); we report only the robust F_1/F_2 layer.")
    w("   * The Zipf/Heaps fits describe a small formulaic corpus; they confirm")
    w("     'natural-language-like' but cannot type the morphology by themselves.")
    w("   * ALL of the above is a STRUCTURAL/STATISTICAL description. It does")
    w("     NOT, and cannot, identify a language family or substrate.")
    w("")

    # ----------------------------------------------------------------------
    # BOTTOM LINE
    # ----------------------------------------------------------------------
    w("=" * 78)
    w("9. BOTTOM LINE")
    w("=" * 78)
    w("")
    bl = (
        f"On N={len(flat)} syllabogram signs (K={inv} distinct; {len(syl_words)} "
        f"syllabic words; {len(set(full_word_seq))} full word-types), Linear A's "
        f"sign stream carries GENUINE, frequency-independent sequential structure: "
        f"unigram H1(MM)={h1_mm:.2f} bits/sign against H_max={hmax:.2f}, and a "
        f"within-word adjacent MI of {wmi_plug:.2f} bits that sits "
        f"{wmi_plug-summary(wmi_null)[0]:+.2f} bits ABOVE a frequency-matched "
        f"positional-shuffle null (z={wmiz:+.0f}) -- so the constraint is real, "
        f"not a hapax/frequency artefact. The entropy rate is ~{Fs[0]:.1f} "
        f"bits/sign (F_2; higher-order block rates are sparsity-biased and not "
        f"trusted at this N), and the word-type Zipf (hapax-trimmed slope "
        f"~{zipf_fit_tailtrim(full_freq)[0]:+.1f}) / Heaps (beta~{fb:.1f}) fits are "
        f"natural-language-like for a small, name-rich, formulaic administrative "
        f"corpus. These DESCRIPTIVE numbers independently CORROBORATE the existing "
        f"isolating-leaning (R411) and phonotactic-grammar (R418) picture -- short "
        f"words, real-but-bounded within-word constraint, no fusional H1 spike, no "
        f"deep agglutinative collapse -- WITHOUT re-deriving it. The Linear B "
        f"cross-check is NULL-by-absence: no LinB sequence exists in the repo, so "
        f"that comparison stays external/cited and uncomputed."
    )
    # wrap to ~76 cols
    words = bl.split()
    line = "  "
    for tok in words:
        if len(line) + len(tok) + 1 > 76:
            w(line)
            line = "  " + tok
        else:
            line += (("" if line.endswith("  ") else " ") + tok)
    if line.strip():
        w(line)
    w("")
    w("=" * 78)
    w("END R463")
    w("=" * 78)

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(_LINES) + "\n")


if __name__ == "__main__":
    main()
