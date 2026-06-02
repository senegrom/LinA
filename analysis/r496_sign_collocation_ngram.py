"""
R496 -- SIGN-COLLOCATION n-GRAM NETWORK (recurrent substrings / candidate morphemes)
=====================================================================================

GOAL.  Find the POSITIVE syntagmatic inventory of Linear A: the specific sign
bigrams and trigrams (syllabogram sequences) that recur FAR BEYOND chance.
These are the data-driven candidate bound morphemes / formulaic substrings --
the high-LIFT sequences themselves, not an aggregate scalar.

DISTINCT FROM:
  * R418 (within-token adjacency CONSTRAINT / structural-gap grammar): R418 asked
    which ordered pairs are ADMITTED vs FORBIDDEN (the holes).  Here we rank the
    PRESENT pairs/triples by association strength -- the opposite face.
  * R463 (global mutual-information / entropy typology): R463 reported one MI
    number for the whole stream.  Here we report the individual collocations.

METHOD (stdlib only; no numpy; hand-rolled PMI/LLR/shuffle).
  1. Tokenize transliteratedWords into the SYLLABIC sign-stream (R418/R411 idiom).
     Logograms, *NNN, ligatures (+), numerals, fractions, separators are EXCLUDED
     from the n-gram stream (reported separately).  R464 numeral pitfall guarded:
     subscript syllables (RA2, PA3) are SYLLABLES not numerals.
  2. TWO adjacency regimes, BOTH documented and reported:
       (A) WITHIN-WORD : sign pairs/triples inside one token (hyphen parts).
           This is the primary regime (morpheme candidates live inside words).
       (B) ACROSS-WORD : also the boundary pair (last sign of token_i, first sign
           of token_{i+1}) when two syllabic tokens are directly adjacent in the
           same inscription SECTION (a section is broken by any separator or by a
           logogram/numeral/fraction -- i.e. only token|token adjacency counts).
     We build the within-word stream as the union of per-token sign lists; for
     trigrams we DO NOT cross token boundaries (a within-word trigram needs 3
     signs in one token).  Across-word is reported as a separate ranked table.
  3. ASSOCIATION STRENGTH.  For each n-gram we compute, against a unigram-frequency
     null:
        - LIFT      = observed / expected      (expected from independence)
        - PMI (log2)= log2(lift)
        - LLR (G^2) = signed log-likelihood ratio for the 2x2 table (bigram only;
          Dunning), the standard collocation statistic.
     EXPECTED is taken two ways and BOTH reported:
        (i) analytic independence (product of unigram probabilities x #positions);
        (ii) a SHUFFLE NULL: permute the within-token sign multiset N times
            preserving (a) the exact unigram frequencies and (b) every token's
            LENGTH, randomising only sign ORDER; recompute each target n-gram's
            count; the null mean/sd give z and an empirical p.  This is the R416
            within-data-baseline discipline (rare signs trivially fail/meet
            neighbours by chance; only a count above the shuffled band is signal).
  4. MIN-COUNT GATE.  Hapax/low-count n-grams are NOT reported as collocations
     (the program has been bitten by hapax inflation).  MIN_COUNT documented below.
     A separate "high-lift but small-N" watch-list is shown but explicitly hedged.
  5. NETWORK.  Signs = nodes; a strong collocation (gate: count>=MIN_COUNT AND
     z>=Z_GATE vs shuffle) = a directed edge.  Report degree, components, and any
     recurrent multi-sign MODULES (chains of strong edges / frequent whole tokens)
     that look like fixed morphemes/formulae.
  6. REGISTER.  Tag every token ADMIN vs CULT (support/series); recompute the top
     collocations per register; do the modules cluster by register?
  7. RECOVERY CHECK.  Without re-deriving them, do the data-driven top collocations
     recover the known fixed strings (libation formula, chancery operators KU-RO/
     KI-RO/PO-TO-KU-RO, the R461 name-affix families A-/-RE/-TE/-NE)?

DISCIPLINE.  Descriptive only.  NO phonetic value is assigned to any collocation
(these are SIGN-sequences, not morphemes-with-meaning).  Separate from the ~16%
substrate-affiliation question.  Mandatory shuffle null + min-count; nulls
reported; small-N hedged.

Output : analysis/r496_sign_collocation_ngram_results.txt
"""
from __future__ import annotations

import json
import math
import random
import re
import sys
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding="utf-8")
random.seed(496)

INSCR_PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT_PATH = "E:/OneDrive/Coding/LinA/analysis/r496_sign_collocation_ngram_results.txt"

# ----- tunables (DOCUMENTED) ------------------------------------------------
N_SHUFFLE = 2000      # within-data permutation replicates
MIN_COUNT = 5         # hapax/low-N guard: an n-gram must occur >= this to be a
                      # reported collocation (watch-list down to 3 shown, hedged)
WATCH_MIN = 3         # small-N watch-list floor (explicitly hedged, not claimed)
Z_GATE = 3.0          # shuffle-null z required for a NETWORK edge
TOP_N = 30            # rows printed per ranked table

# ============================================================================
# 0. output buffer
# ============================================================================
_LINES: list[str] = []
def w(s: str = "") -> None:
    _LINES.append(s)
    print(s)

# ============================================================================
# 1. TOKEN CLASSIFICATION  (R418 / R411 idiom; R464 numeral pitfall guarded)
# ============================================================================
SEP_CHARS = {"\n", "\U0001076b", "\U00010101", "\U00010100", "—", "", "?", "–"}
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗⅔¼¾≈")
COMMODITY_LOGOS = {
    "GRA", "VIN", "OLE", "CYP", "OLIV", "VIR", "FIC", "VAS", "TEL", "BOS",
    "OVIS", "SUS", "CAP", "EQU", "FAR", "LANA", "AROM", "CROC", "RICE",
    "GRA-S", "HIDE", "MUL",
}
# a syllabogram unit: 1-3 uppercase letters + optional subscript OR trailing ASCII
# digit (PA2, PA3, RA2 ...).  ASCII-digit variant added (e.g. TO-PA3-DI) so those
# are NOT lost to OTHER; they are SYLLABLES, never numerals (R464).
re_syl = re.compile(r"^[A-Z]{1,3}(?:[₀-₉]|[2-6])?$")
re_int = re.compile(r"^\d+$")
re_frac_only = re.compile(r"^[" + re.escape("".join(FRAC_CHARS)) + r"\s,]+$")

TOKEN_WHITELIST_WITH_ASTERISK = {
    "A-TA-I-*301-WA-JA", "TA-NA-I-*301-U-TI-NU", "A-NA-TI-*301-WA-JA",
    "*301-WA", "*28B-NU-MA-RE",
}

def is_linA_number_char(s: str) -> bool:
    return any(0x10740 <= ord(ch) <= 0x1077F for ch in s)

def is_logogram(s: str) -> bool:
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
    if "[" in s or "]" in s:
        return True
    if "AROM" in s and "-" in s:
        return True
    return False

def looks_like_token(s: str) -> bool:
    if s in TOKEN_WHITELIST_WITH_ASTERISK:
        return True
    if is_logogram(s):
        return False
    if "-" in s:
        parts = s.split("-")
        return all(re_syl.fullmatch(p) for p in parts)
    return bool(re_syl.fullmatch(s))

def classify_entry(s: str) -> str:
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

def norm_sign(s: str) -> str:
    """Normalise subscript -> ASCII digit so RA2/RA₂ collapse to one sign."""
    out = s.replace("₀", "0").replace("₁", "1").replace("₂", "2").replace("₃", "3")
    out = out.replace("₄", "4").replace("₅", "5").replace("₆", "6")
    out = out.replace("₇", "7").replace("₈", "8").replace("₉", "9")
    return out

def token_to_signs(tok: str) -> list[str]:
    if tok in TOKEN_WHITELIST_WITH_ASTERISK:
        # keep only the pure-syllabic parts; *NNN parts are NOT syllabic signs
        return [norm_sign(p) for p in tok.split("-") if not p.startswith("*")]
    return [norm_sign(p) for p in tok.split("-")]

# ============================================================================
# 2. REGISTER TAG  (admin vs cult) -- documented mapping
# ============================================================================
# CULT = religious/votive "Z" series (stone/clay/metal vessels, inked, etc.) --
#   the libation register.  ADMIN = the ledger register (tablets, nodules,
#   roundels, sealings, bars, labels).  Tag is by SUPPORT first; the GORILA 'Z'
#   id-infix is a secondary signal.  Records that fit neither cleanly -> OTHER
#   (kept in the global stream, excluded from the register split).
CULT_SUPPORTS = {
    "stone vessel", "clay vessel", "metal object", "stone object",
    "inked inscription", "ivory object", "triton", "architecture", "graffito",
}
ADMIN_SUPPORTS = {
    "tablet", "nodule", "roundel", "sealing", "lames (short thin tablet)",
    "3-sided bar", "4-sided bar", "label", "loom weight",
}
Z_INFIX = re.compile(r"Z[a-g]", re.IGNORECASE)

def register_of(rec_id: str, rec: dict) -> str:
    sup = (rec.get("support") or "").strip().lower()
    if Z_INFIX.search(rec_id):
        return "CULT"
    if sup in CULT_SUPPORTS:
        return "CULT"
    if sup in ADMIN_SUPPORTS:
        return "ADMIN"
    return "OTHER"

# ============================================================================
# 3. LOAD  -> per-inscription token-sign sequences + register
# ============================================================================
def load() -> tuple[list[dict], int, Counter]:
    with open(INSCR_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    records: list[dict] = []
    n_records = 0
    cls_counter: Counter = Counter()
    for rid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        n_records += 1
        reg = register_of(rid, rec)
        # build SECTIONS: lists of consecutive TOKEN sign-lists; a section breaks
        # at any non-TOKEN entry (separator / logogram / numeral / fraction).
        sections: list[list[list[str]]] = []
        cur: list[list[str]] = []
        for word in rec.get("transliteratedWords") or []:
            s = str(word).strip()
            c = classify_entry(s)
            cls_counter[c] += 1
            if c == "TOKEN":
                cur.append(token_to_signs(s))
            else:
                if cur:
                    sections.append(cur)
                    cur = []
        if cur:
            sections.append(cur)
        if sections:
            records.append({"id": rid, "reg": reg, "sections": sections})
    return records, n_records, cls_counter

# ============================================================================
# 4. n-GRAM EXTRACTION
# ============================================================================
def within_word_unigrams(records, reg=None) -> Counter:
    uni: Counter = Counter()
    for r in records:
        if reg and r["reg"] != reg:
            continue
        for sec in r["sections"]:
            for tok in sec:
                for sg in tok:
                    uni[sg] += 1
    return uni

def within_word_bigrams(records, reg=None) -> Counter:
    bg: Counter = Counter()
    for r in records:
        if reg and r["reg"] != reg:
            continue
        for sec in r["sections"]:
            for tok in sec:
                for a, b in zip(tok, tok[1:]):
                    bg[(a, b)] += 1
    return bg

def within_word_trigrams(records, reg=None) -> Counter:
    tg: Counter = Counter()
    for r in records:
        if reg and r["reg"] != reg:
            continue
        for sec in r["sections"]:
            for tok in sec:
                for a, b, c in zip(tok, tok[1:], tok[2:]):
                    tg[(a, b, c)] += 1
    return tg

def across_word_bigrams(records, reg=None) -> Counter:
    """Boundary pair: last sign of token_i + first sign of token_{i+1}, only when
    the two tokens are directly adjacent inside one section."""
    bg: Counter = Counter()
    for r in records:
        if reg and r["reg"] != reg:
            continue
        for sec in r["sections"]:
            for t1, t2 in zip(sec, sec[1:]):
                if t1 and t2:
                    bg[(t1[-1], t2[0])] += 1
    return bg

# ============================================================================
# 5. ASSOCIATION STATISTICS  (analytic; hand-rolled)
# ============================================================================
def analytic_bigram_stats(bg: Counter, uni: Counter):
    """Return dict pair -> (count, expected, lift, pmi, llr)."""
    N = sum(bg.values())            # number of bigram positions
    U = sum(uni.values())           # number of unigram positions
    out = {}
    for (a, b), c in bg.items():
        # expected count under independence over N bigram slots
        pa = uni[a] / U
        pb = uni[b] / U
        exp = pa * pb * N
        lift = c / exp if exp > 0 else float("inf")
        pmi = math.log2(lift) if lift > 0 else float("-inf")
        out[(a, b)] = (c, exp, lift, pmi, dunning_llr(c, uni[a], uni[b], N, U))
    return out

def dunning_llr(c_ab, c_a, c_b, N_bg, U_uni):
    """Signed Dunning log-likelihood (G^2) for bigram (a,b).
    Use the bigram-slot total N_bg as the sample size and marginal probabilities
    from the unigram distribution.  Sign = +1 if observed>expected else -1."""
    pa = c_a / U_uni
    pb = c_b / U_uni
    exp = pa * pb * N_bg
    # 2x2: a-then-b vs not; approximate with Poisson/G^2 single-cell form
    # G2 = 2 * sum o*ln(o/e) over {observed, complement}
    o1, e1 = c_ab, exp
    o2, e2 = N_bg - c_ab, N_bg - exp
    g = 0.0
    if o1 > 0 and e1 > 0:
        g += o1 * math.log(o1 / e1)
    if o2 > 0 and e2 > 0:
        g += o2 * math.log(o2 / e2)
    g *= 2.0
    return g if c_ab >= exp else -g

def analytic_trigram_stats(tg: Counter, uni: Counter):
    N = sum(tg.values())
    U = sum(uni.values())
    out = {}
    for (a, b, c), n in tg.items():
        exp = (uni[a] / U) * (uni[b] / U) * (uni[c] / U) * N
        lift = n / exp if exp > 0 else float("inf")
        pmi = math.log2(lift) if lift > 0 else float("-inf")
        out[(a, b, c)] = (n, exp, lift, pmi)
    return out

# ============================================================================
# 6. SHUFFLE NULL  (within-data; preserve unigram freqs + token lengths)
# ============================================================================
def shuffle_null(records, targets_bg, targets_tg, n_shuffle=N_SHUFFLE):
    """Permute signs WITHIN the global multiset, re-segmented into tokens of the
    SAME lengths, randomising only ORDER.  For each target n-gram accumulate the
    null counts.  Returns (bg_null, tg_null) dict ngram -> list[counts]."""
    # collect the flat sign pool and the token-length template (within-word only)
    pool: list[str] = []
    lengths: list[int] = []
    for r in records:
        for sec in r["sections"]:
            for tok in sec:
                lengths.append(len(tok))
                pool.extend(tok)
    bg_null = {k: [] for k in targets_bg}
    tg_null = {k: [] for k in targets_tg}
    for _ in range(n_shuffle):
        random.shuffle(pool)
        # re-segment into tokens of the recorded lengths
        bgc: Counter = Counter()
        tgc: Counter = Counter()
        idx = 0
        for ln in lengths:
            tok = pool[idx:idx + ln]
            idx += ln
            for a, b in zip(tok, tok[1:]):
                if (a, b) in bg_null:
                    bgc[(a, b)] += 1
            for a, b, c in zip(tok, tok[1:], tok[2:]):
                if (a, b, c) in tg_null:
                    tgc[(a, b, c)] += 1
        for k in bg_null:
            bg_null[k].append(bgc.get(k, 0))
        for k in tg_null:
            tg_null[k].append(tgc.get(k, 0))
    return bg_null, tg_null

def zscore_emp(obs, null_list):
    n = len(null_list)
    mu = sum(null_list) / n
    var = sum((x - mu) ** 2 for x in null_list) / n
    sd = math.sqrt(var)
    z = (obs - mu) / sd if sd > 0 else float("inf") if obs > mu else 0.0
    # empirical one-sided p (>= obs) with +1 smoothing
    ge = sum(1 for x in null_list if x >= obs)
    p = (ge + 1) / (n + 1)
    return mu, sd, z, p

# ============================================================================
# 7. KNOWN FIXED STRINGS  (for the RECOVERY CHECK, NOT re-derived)
# ============================================================================
CHANCERY = {"KU-RO", "KI-RO", "PO-TO-KU-RO", "PO-TO", "SA-RA2", "A-DU"}
LIBATION_MARKERS = [
    "A-TA-I", "TA-NA-I", "JA-SA-SA-RA", "A-SA-SA-RA", "SA-SA-RA",
    "U-NA-KA-NA", "U-NA-RU-KA", "I-PI-NA-MA", "SI-RU-TE", "A-DI-KI-TE",
    "DU-PU2-RE", "I-DA-MA-TE", "DA-MA-TE", "TA-NA-SU-TE",
]
NAME_AFFIX_PREFIX = ["A", "I"]            # R461: A- prefix z=+9.86; I- z=+2.72
NAME_AFFIX_SUFFIX = ["RE", "TE", "NE"]    # R461: -RE/-TE/-NE enriched suffixes

# ============================================================================
# MAIN
# ============================================================================
def fmt_ng(ng) -> str:
    return "-".join(ng)

def main() -> None:
    records, n_records, cls_counter = load()

    w("=" * 78)
    w("R496 -- SIGN-COLLOCATION n-GRAM NETWORK (recurrent substrings / morphemes)")
    w("=" * 78)
    w("")
    w("Descriptive only.  NO phonetic value is assigned to any collocation; these")
    w("are SIGN-sequences, not morphemes-with-meaning.  Separate from the ~16%")
    w("substrate-affiliation question.  Distinct from R418 (forbidden-adjacency")
    w("grammar) and R463 (global MI/entropy): here we rank the PRESENT sequences")
    w("by association strength and name the high-lift collocations themselves.")
    w("")
    w("-" * 78)
    w("0. STREAM CONSTRUCTION  (tokenizer; R418/R411 idiom; R464 pitfall guarded)")
    w("-" * 78)
    w(f"  inscription records (dict)              : {n_records}")
    w(f"  records contributing >=1 token section  : {len(records)}")
    w(f"  entry classification (all fields)        : {dict(cls_counter.most_common())}")
    w("")
    w("  EXCLUDED from the syllabic n-gram stream (reported separately, not as")
    w("  collocations): LOGO (commodity logograms, *NNN, +-ligatures, []),")
    w("  INT (integers / Linear-A number glyphs), FRAC (fraction glyphs),")
    w("  SEP (separators / word-dividers / newlines).")
    w("  R464 GUARD: subscript syllables (RA2, PA3, PU2 ...) are SYLLABLES, kept;")
    w("  ASCII-digit variants (TO-PA3-DI) also kept as syllables, never numerals.")
    w("  Subscripts normalised to ASCII so RA2 and RA₂ are ONE sign.")

    uni = within_word_unigrams(records)
    U = sum(uni.values())
    w("")
    w(f"  within-token sign positions (unigram stream length) : {U}")
    w(f"  distinct signs                                       : {len(uni)}")
    w(f"  top 12 signs : {[f'{s}:{c}' for s,c in uni.most_common(12)]}")

    # adjacency budgets
    bg_ww = within_word_bigrams(records)
    tg_ww = within_word_trigrams(records)
    bg_aw = across_word_bigrams(records)
    # section-length profile (explains the across-word sparsity)
    sec_len = Counter()
    for r in records:
        for sec in r["sections"]:
            sec_len[len(sec)] += 1
    n_sec = sum(sec_len.values())
    single = sec_len.get(1, 0)
    w("")
    w("  ADJACENCY REGIMES (both reported):")
    w(f"    (A) WITHIN-WORD bigram positions  : {sum(bg_ww.values())}  "
      f"(distinct types {len(bg_ww)})")
    w(f"        WITHIN-WORD trigram positions : {sum(tg_ww.values())}  "
      f"(distinct types {len(tg_ww)})")
    w(f"    (B) ACROSS-WORD boundary bigrams  : {sum(bg_aw.values())}  "
      f"(distinct types {len(bg_aw)})  [token|token only, breaks at sep/logo/num]")
    w(f"        token-sections total {n_sec}; SINGLE-token sections {single} "
      f"({100*single/n_sec:.1f}%) -- section-length dist {dict(sorted(sec_len.items()))}")
    w("        => across-word adjacency is INTRINSICALLY rare: the tabular ledger")
    w("        puts ~1 syllabic word per cell (word then numeral/logogram, which")
    w("        breaks the section).  The multi-token runs are mostly CULT libation")
    w("        inscriptions where formula words run consecutively (a register tell).")
    w("")
    w(f"  MIN_COUNT (collocation gate) = {MIN_COUNT}   "
      f"WATCH_MIN (hedged watch-list) = {WATCH_MIN}")
    w(f"  Z_GATE (network edge, vs shuffle) = {Z_GATE}   N_SHUFFLE = {N_SHUFFLE}")

    # ---- analytic stats --------------------------------------------------
    bg_stat = analytic_bigram_stats(bg_ww, uni)
    tg_stat = analytic_trigram_stats(tg_ww, uni)
    aw_stat = analytic_bigram_stats(bg_aw, uni)

    # ---- choose shuffle-null targets: all bigrams/trigrams with count>=WATCH_MIN
    targ_bg = {k for k, c in bg_ww.items() if c >= WATCH_MIN}
    targ_tg = {k for k, c in tg_ww.items() if c >= WATCH_MIN}
    w("")
    w(f"  shuffle-null targets: {len(targ_bg)} bigrams + {len(targ_tg)} trigrams "
      f"(count >= {WATCH_MIN})")
    bg_null, tg_null = shuffle_null(records, targ_bg, targ_tg)

    # attach shuffle z/p to each target
    bg_z = {}
    for k in targ_bg:
        c = bg_ww[k]
        mu, sd, z, p = zscore_emp(c, bg_null[k])
        bg_z[k] = (mu, sd, z, p)
    tg_z = {}
    for k in targ_tg:
        c = tg_ww[k]
        mu, sd, z, p = zscore_emp(c, tg_null[k])
        tg_z[k] = (mu, sd, z, p)

    # ====================================================================
    w("")
    w("=" * 78)
    w("1. TOP WITHIN-WORD SIGN BIGRAMS  (count >= MIN_COUNT; ranked by LIFT)")
    w("=" * 78)
    w("   lift   = obs/expected (independence);  PMI = log2(lift)")
    w("   LLR    = signed Dunning G^2;  shuffle: null mean/sd, z, emp p (>=obs)")
    w("   [collocation = count>=%d AND shuffle z>=%.1f]" % (MIN_COUNT, Z_GATE))
    w("")
    rows = [(k, *bg_stat[k]) for k in bg_ww if bg_ww[k] >= MIN_COUNT]
    rows.sort(key=lambda r: r[3], reverse=True)   # by lift
    hdr = f"  {'bigram':<10}{'cnt':>4}{'exp':>8}{'lift':>8}{'PMI':>7}{'LLR':>9}{'null_mu':>9}{'z':>8}{'emp_p':>9}"
    w(hdr)
    w("  " + "-" * (len(hdr) - 2))
    for k, c, exp, lift, pmi, llr in rows[:TOP_N]:
        mu, sd, z, p = bg_z.get(k, (float("nan"),) * 4)
        flag = "  <-EDGE" if (c >= MIN_COUNT and z >= Z_GATE) else ""
        w(f"  {fmt_ng(k):<10}{c:>4}{exp:>8.2f}{lift:>8.2f}{pmi:>7.2f}"
          f"{llr:>9.1f}{mu:>9.2f}{z:>8.2f}{p:>9.4f}{flag}")

    # ====================================================================
    w("")
    w("=" * 78)
    w("2. TOP WITHIN-WORD SIGN BIGRAMS  (count >= MIN_COUNT; ranked by shuffle z)")
    w("=" * 78)
    rows2 = sorted(
        ((k, *bg_stat[k]) for k in bg_ww if bg_ww[k] >= MIN_COUNT and k in bg_z),
        key=lambda r: bg_z[r[0]][2], reverse=True,
    )
    w(hdr)
    w("  " + "-" * (len(hdr) - 2))
    for k, c, exp, lift, pmi, llr in rows2[:TOP_N]:
        mu, sd, z, p = bg_z[k]
        flag = "  <-EDGE" if (c >= MIN_COUNT and z >= Z_GATE) else ""
        w(f"  {fmt_ng(k):<10}{c:>4}{exp:>8.2f}{lift:>8.2f}{pmi:>7.2f}"
          f"{llr:>9.1f}{mu:>9.2f}{z:>8.2f}{p:>9.4f}{flag}")

    # ====================================================================
    w("")
    w("=" * 78)
    w("3. TOP WITHIN-WORD SIGN TRIGRAMS  (count >= MIN_COUNT; ranked by LIFT)")
    w("=" * 78)
    w("   (trigram lift vs full independence; shuffle z/p preserve unigram+lengths)")
    w("")
    trows = [(k, *tg_stat[k]) for k in tg_ww if tg_ww[k] >= MIN_COUNT]
    trows.sort(key=lambda r: r[3], reverse=True)
    thdr = f"  {'trigram':<14}{'cnt':>4}{'exp':>8}{'lift':>9}{'PMI':>7}{'null_mu':>9}{'z':>8}{'emp_p':>9}"
    w(thdr)
    w("  " + "-" * (len(thdr) - 2))
    if not trows:
        w("  (none reach MIN_COUNT -- trigrams are sparse; see watch-list Sec. 4)")
    for k, c, exp, lift, pmi in trows[:TOP_N]:
        mu, sd, z, p = tg_z.get(k, (float("nan"),) * 4)
        flag = "  <-MODULE" if (c >= MIN_COUNT and z >= Z_GATE) else ""
        w(f"  {fmt_ng(k):<14}{c:>4}{exp:>8.3f}{lift:>9.2f}{pmi:>7.2f}"
          f"{mu:>9.3f}{z:>8.2f}{p:>9.4f}{flag}")

    # ====================================================================
    w("")
    w("=" * 78)
    w("4. SMALL-N WATCH-LIST  (WATCH_MIN <= count < MIN_COUNT)  -- HEDGED")
    w("=" * 78)
    w("   These do NOT clear the hapax-inflation guard and are NOT claimed as")
    w("   collocations.  Shown only so the reader sees what the gate excludes.")
    w("   High lift here is EXPECTED for rare signs and is NOT evidence.")
    w("")
    watch_bg = sorted(
        ((k, *bg_stat[k]) for k in bg_ww if WATCH_MIN <= bg_ww[k] < MIN_COUNT and k in bg_z),
        key=lambda r: bg_z[r[0]][2], reverse=True,
    )[:12]
    w("  BIGRAMS:")
    w(hdr)
    for k, c, exp, lift, pmi, llr in watch_bg:
        mu, sd, z, p = bg_z[k]
        w(f"  {fmt_ng(k):<10}{c:>4}{exp:>8.2f}{lift:>8.2f}{pmi:>7.2f}"
          f"{llr:>9.1f}{mu:>9.2f}{z:>8.2f}{p:>9.4f}")
    watch_tg = sorted(
        ((k, *tg_stat[k]) for k in tg_ww if WATCH_MIN <= tg_ww[k] < MIN_COUNT and k in tg_z),
        key=lambda r: tg_z[r[0]][2], reverse=True,
    )[:15]
    w("")
    w("  TRIGRAMS:")
    w(thdr)
    for k, c, exp, lift, pmi in watch_tg:
        mu, sd, z, p = tg_z[k]
        w(f"  {fmt_ng(k):<14}{c:>4}{exp:>8.3f}{lift:>9.2f}{pmi:>7.2f}"
          f"{mu:>9.3f}{z:>8.2f}{p:>9.4f}")

    # ====================================================================
    w("")
    w("=" * 78)
    w("5. ACROSS-WORD BOUNDARY BIGRAMS  (last sign of tok_i + first of tok_i+1)")
    w("=" * 78)
    w("   Separate regime: only token|token adjacency (breaks at sep/logo/num).")
    w("   These are NOT morpheme-internal; high lift here = formulaic word ORDER")
    w("   (e.g. a fixed sequence of whole words), not a bound morpheme.")
    w("")
    arows = [(k, *aw_stat[k]) for k in bg_aw if bg_aw[k] >= MIN_COUNT]
    arows.sort(key=lambda r: r[3], reverse=True)
    ahdr = f"  {'bnd-bigram':<10}{'cnt':>4}{'exp':>8}{'lift':>8}{'PMI':>7}{'LLR':>9}"
    w(ahdr)
    w("  " + "-" * (len(ahdr) - 2))
    if not arows:
        w("  (none reach MIN_COUNT)")
    for k, c, exp, lift, pmi, llr in arows[:TOP_N]:
        w(f"  {fmt_ng(k):<10}{c:>4}{exp:>8.2f}{lift:>8.2f}{pmi:>7.2f}{llr:>9.1f}")

    # ====================================================================
    w("")
    w("=" * 78)
    w("6. COLLOCATION NETWORK  (signs=nodes; strong within-word bigram=edge)")
    w("=" * 78)
    w(f"   edge gate: count>=%d AND shuffle z>=%.1f" % (MIN_COUNT, Z_GATE))
    w("")
    edges = [(k, bg_ww[k], bg_z[k][2]) for k in bg_ww
             if bg_ww[k] >= MIN_COUNT and k in bg_z and bg_z[k][2] >= Z_GATE]
    edges.sort(key=lambda e: e[2], reverse=True)
    w(f"  total strong directed edges: {len(edges)}")
    outdeg: Counter = Counter()
    indeg: Counter = Counter()
    adj = defaultdict(set)
    undirected = set()
    for (a, b), c, z in edges:
        outdeg[a] += 1
        indeg[b] += 1
        adj[a].add(b)
        undirected.add(frozenset((a, b)) if a != b else (a,))
    w("")
    w("  edges (a -> b), ranked by z:")
    for (a, b), c, z in edges:
        w(f"    {a:>4} -> {b:<4}  count={c:>3}  z={z:6.2f}")
    # node degree summary
    nodes = set(outdeg) | set(indeg)
    w("")
    w(f"  nodes participating in >=1 strong edge: {len(nodes)}")
    deg = Counter()
    for n in nodes:
        deg[n] = outdeg[n] + indeg[n]
    w("  highest-degree HUB signs (out+in):")
    for n, d in deg.most_common(10):
        w(f"    {n:>4}  total_deg={d}  (out={outdeg[n]}, in={indeg[n]})")

    # connected components (undirected) -> MODULES
    parent = {n: n for n in nodes}
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    def union(x, y):
        parent[find(x)] = find(y)
    for (a, b), c, z in edges:
        if a in parent and b in parent:
            union(a, b)
    comps = defaultdict(set)
    for n in nodes:
        comps[find(n)].add(n)
    comp_list = sorted(comps.values(), key=len, reverse=True)
    w("")
    w(f"  connected components (undirected) over strong edges: {len(comp_list)}")
    for i, comp in enumerate(comp_list[:8], 1):
        w(f"    component {i} (size {len(comp)}): {sorted(comp)}")

    # directed 3-chains a->b->c that are themselves attested trigrams -> MODULES
    w("")
    w("  RECURRENT MULTI-SIGN MODULES (a->b->c chains of strong edges that ALSO")
    w("  occur as an attested within-word trigram, count>=%d):" % WATCH_MIN)
    edgeset = {(a, b) for (a, b), _, _ in edges}
    found_mod = 0
    for (a, b) in sorted(edgeset):
        for c in sorted(adj.get(b, ())):
            tri = (a, b, c)
            if tg_ww.get(tri, 0) >= WATCH_MIN:
                cc = tg_ww[tri]
                lift = tg_stat[tri][2]
                w(f"    {a}-{b}-{c}   trigram count={cc}  trigram lift={lift:.1f}")
                found_mod += 1
    if not found_mod:
        w("    (no strong-edge chain reaches an attested trigram at WATCH_MIN --")
        w("     modules are predominantly 2-sign; consistent with isolating-leaning")
        w("     typology + short morphemes, R411/R418.)")

    # frequent WHOLE tokens (>=MIN_COUNT) as the empirical fixed-string inventory
    w("")
    w("  FREQUENT WHOLE SYLLABIC TOKENS (count>=%d) -- the empirical fixed-string" % MIN_COUNT)
    w("  inventory the n-gram modules are drawn from (token = a full word):")
    whole = Counter()
    for r in records:
        for sec in r["sections"]:
            for tok in sec:
                if len(tok) >= 2:
                    whole["-".join(tok)] += 1
    for t, c in whole.most_common(25):
        w(f"    {t:<18} {c}")

    # ====================================================================
    w("")
    w("=" * 78)
    w("7. REGISTER SPLIT  (ADMIN vs CULT)  -- do modules cluster by register?")
    w("=" * 78)
    reg_counts = Counter(r["reg"] for r in records)
    w(f"  records by register (token-bearing): {dict(reg_counts)}")
    for reg in ("ADMIN", "CULT"):
        runi = within_word_unigrams(records, reg)
        rbg = within_word_bigrams(records, reg)
        rstat = analytic_bigram_stats(rbg, runi) if runi else {}
        w("")
        w(f"  --- {reg}: {sum(runi.values())} sign positions, "
          f"{sum(rbg.values())} bigram positions ---")
        rr = sorted(
            ((k, *rstat[k]) for k in rbg if rbg[k] >= MIN_COUNT),
            key=lambda r: r[3], reverse=True,
        )[:15]
        w(f"    top bigrams (count>=%d, by lift):" % MIN_COUNT)
        if not rr:
            w("      (none reach MIN_COUNT in this register)")
        for k, c, exp, lift, pmi, llr in rr:
            w(f"      {fmt_ng(k):<10} count={c:>3}  lift={lift:>6.2f}  PMI={pmi:>5.2f}")

    # ====================================================================
    w("")
    w("=" * 78)
    w("8. RECOVERY CHECK  (do data-driven top collocations recover known strings?)")
    w("=" * 78)
    w("   NOT re-derived: we only ASK whether the unsupervised high-lift inventory")
    w("   contains the bigrams that make up the known fixed strings.  Phonetic")
    w("   values are NOT used or claimed.")
    w("")
    def bg_report(label, pairs):
        w(f"  {label}:")
        for (a, b) in pairs:
            c = bg_ww.get((a, b), 0)
            if c == 0:
                w(f"    {a}-{b:<6} : ABSENT within-word")
                continue
            stt = bg_stat[(a, b)]
            zt = bg_z.get((a, b))
            ztxt = f"z={zt[2]:+.2f} p={zt[3]:.4f}" if zt else "z=n/a (count<WATCH_MIN)"
            gate = ("PASS" if (c >= MIN_COUNT and zt and zt[2] >= Z_GATE)
                    else "below-gate")
            w(f"    {a}-{b:<6} : count={c:>3} lift={stt[2]:>6.2f} PMI={stt[3]:>5.2f} "
              f"{ztxt}  [{gate}]")

    # chancery operators decomposed to their bigrams
    w("  CHANCERY OPERATORS (decomposed to constituent within-word bigrams):")
    for op in sorted(CHANCERY):
        signs = token_to_signs(op)
        pairs = list(zip(signs, signs[1:]))
        whole_c = whole.get("-".join(signs), 0)
        w(f"    [{op}] whole-token count={whole_c}")
        bg_report("      bigrams", pairs)

    # libation markers
    w("")
    w("  LIBATION-FORMULA MARKERS (constituent within-word bigrams):")
    for m in LIBATION_MARKERS:
        signs = token_to_signs(m)
        if len(signs) < 2:
            continue
        pairs = list(zip(signs, signs[1:]))
        # report only the marker name + how many of its bigrams clear the gate
        passes = 0
        present = 0
        for (a, b) in pairs:
            c = bg_ww.get((a, b), 0)
            if c > 0:
                present += 1
            zt = bg_z.get((a, b))
            if c >= MIN_COUNT and zt and zt[2] >= Z_GATE:
                passes += 1
        w(f"    {m:<14} : {present}/{len(pairs)} constituent bigrams attested, "
          f"{passes} clear the collocation gate")

    # name-affix families
    w("")
    w("  R461 NAME-AFFIX FAMILIES (do their edge signs appear in high-lift pairs?):")
    w("    prefix family A-/I- and suffix family -RE/-TE/-NE are POSITIONAL edge")
    w("    effects (R461), not necessarily high-LIFT adjacencies; we report the")
    w("    strongest within-word bigram each affix sign participates in.")
    for sg in NAME_AFFIX_PREFIX + NAME_AFFIX_SUFFIX:
        # best bigram (by lift, count>=MIN_COUNT) starting or ending with sg
        cand = [(k, bg_stat[k]) for k in bg_ww
                if bg_ww[k] >= MIN_COUNT and sg in k]
        cand.sort(key=lambda r: r[1][2], reverse=True)
        if cand:
            k, st = cand[0]
            w(f"    {sg:<4}: best pair {fmt_ng(k):<8} count={st[0]} lift={st[2]:.2f} "
              f"PMI={st[3]:.2f}  (n pairs>=MIN with {sg}: {len(cand)})")
        else:
            w(f"    {sg:<4}: no within-word bigram with {sg} reaches MIN_COUNT")

    # ====================================================================
    w("")
    w("=" * 78)
    w("9. SELF-CORRECTION / CAVEATS")
    w("=" * 78)
    w("  * HAPAX INFLATION guarded: MIN_COUNT=%d gate on every reported" % MIN_COUNT)
    w("    collocation; the small-N watch-list (Sec.4) is shown but NOT claimed.")
    w("    High lift at count<MIN is expected for rare signs and is not evidence.")
    w("  * R464 numeral pitfall guarded: subscript/ASCII-digit syllables kept as")
    w("    signs; *NNN / +-ligatures / number glyphs / fractions EXCLUDED from the")
    w("    syllabic stream (logogram leakage checked -- see entry classification).")
    w("  * SHUFFLE NULL preserves exact unigram frequencies AND token lengths,")
    w("    randomising only order (R416 within-data discipline): only counts above")
    w("    the shuffled band (z>=%.1f) become network edges.  Nulls reported per" % Z_GATE)
    w("    row (null_mu / z / emp_p).")
    w("  * WITHIN-WORD vs ACROSS-WORD reported SEPARATELY (Sec.1-4 vs Sec.5):")
    w("    within-word pairs are morpheme-candidate adjacencies; across-word pairs")
    w("    are word-ORDER formulae, a different object.")
    w("  * Trigram sparsity is real (small corpus): few clear MIN_COUNT; the")
    w("    network is predominantly 2-sign modules.  Small-N hedged throughout.")
    w("  * DESCRIPTIVE: no phonetic value assigned to any collocation; separate")
    w("    from the ~16% affiliation hypothesis.")

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(_LINES))
    print(f"\nwrote {len(_LINES)} lines -> {OUT_PATH}")


if __name__ == "__main__":
    main()
