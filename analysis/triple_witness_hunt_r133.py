"""
TRIPLE-WITNESS HUNT  (R133) - second-tier substrate cognates
==============================================================================

Context (R131 -> R132 -> R133)
------------------------------
R131 (hattic_strict_r130) found SA-RA2 is the ONLY LA-CORE lemma that
triangulates across all three independent STRICT cognate catalogues:
  - R103 B14    : Beekes 2014 Pre-Greek STRICT          (16 STRICT survivors)
  - R109 nonB14 : Furnee/Brown/Astour/Chantraine/Kloek  (17 STRICT survivors)
  - R131 Hattic : Soysal/Klinger/HattOn/KMTopo          ( 3 STRICT survivors)

R132 produced an in-depth case study of SA-RA2.  R133 asks: are there
"tier-2" triangulations -- LA words that match across all 3 catalogues at
MODERATE or LOOSE level (not just STRICT)?  These would be less confirmed
than SA-RA2 but still cross-catalogue corroborated.

Algorithm
---------
1. Import the three catalogues' word lists, LA_GLOSS, classifier, and
   scoring functions from R103/R109/R131 modules.
2. Run R102/R108/R130 search_against_wordlist for each catalogue against
   the SAME LA-CORE set.
3. For each LA-CORE word, find the best confidence tag against each
   catalogue: STRICT > MODERATE > LOOSE > NONE.
4. Find words that match ALL THREE catalogues at MODERATE+ ("tier-2") or
   at LOOSE+ ("tier-3").
5. Joint-passage probability test under independent-catalogue null.
6. Bonferroni-correct across 620 LA-CORE candidates.
7. Top 5-10 most-corroborated LA words after SA-RA2.
8. Specific check: KU-PA, PA-I-TO, KU-NI-SU, A-TA-NA, A-SA-SA-RA.
9. Semantic clustering of survivors.

Stdlib only.  No PYTHONIOENCODING prefix.  Output:
analysis/triple_witness_hunt_r133_results.txt (UTF-8).

DO NOT TOUCH (concurrent agents / read-only):
  - analysis/fold_sa_ra2_docs (concurrent)
  - analysis/sa_ra2_corpus_audit_r132.py (R133 read-only)
  - analysis/beekes_strict_database_r102.py, _results.txt (R103, read-only)
  - analysis/non_b14_pregreek_r108.py, _results.txt (R109, read-only)
  - analysis/hattic_strict_r130.py, _results.txt (R131, read-only)
"""

from __future__ import annotations

import importlib.util
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path("E:/OneDrive/Coding/LinA")
ANALYSIS = ROOT / "analysis"
OUT = ANALYSIS / "triple_witness_hunt_r133_results.txt"


# ---------------------------------------------------------------------------
# 1.  Dynamic imports of the three catalogue modules.
# ---------------------------------------------------------------------------
def import_by_path(module_name: str, path: Path):
    spec = importlib.util.spec_from_file_location(module_name, str(path))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = mod
    spec.loader.exec_module(mod)
    return mod


B14 = import_by_path("r102_b14", ANALYSIS / "beekes_strict_database_r102.py")
NB14 = import_by_path("r108_nb14", ANALYSIS / "non_b14_pregreek_r108.py")
HAT = import_by_path("r130_hattic", ANALYSIS / "hattic_strict_r130.py")


# ---------------------------------------------------------------------------
# 2.  Common LA corpus + LA-CORE extraction.
# ---------------------------------------------------------------------------
# All three modules use the same corpus and the same classify_lexeme.  We use
# the R102 module's loaders for canonical extraction; the resulting CLEAN list
# is identical across the three modules (verified previously: 620 lexemes).
data = B14.load_corpus()
tok = B14.extract_lexemes(data)
usable = [w for w in tok if B14.syl_lexeme_filter(w)]

CLASSES: dict[str, list[str]] = defaultdict(list)
for w in usable:
    CLASSES[B14.classify_lexeme(w)].append(w)
CLEAN = CLASSES["CLEAN"]
HEAVY = CLASSES["HEAVY"]
PARTIAL = CLASSES["PARTIAL"]

# Build attestation map  word -> list of inscription names.
ATTEST: dict[str, list[str]] = defaultdict(list)
for insc_name, insc in data.items():
    tws = insc.get("transliteratedWords") or []
    for w in tws:
        if not w or w in ("\n", "—"):
            continue
        w = str(w).strip().replace("₂", "2").replace("₃", "3")
        if not w:
            continue
        ATTEST[w].append(insc_name)


# ---------------------------------------------------------------------------
# 3.  Run search_against_wordlist for each catalogue against CLEAN-CORE.
# ---------------------------------------------------------------------------
# All three modules use identical phon_score / apply_strict / apply_moderate /
# apply_loose definitions.  We use the R102 implementations for consistency.

ROWS_B14 = B14.search_against_wordlist(CLEAN, B14.PRE_GREEK_WORDS)
ROWS_NB14 = NB14.search_against_wordlist(CLEAN, NB14.PRE_GREEK_WORDS)
ROWS_HAT = HAT.search_against_wordlist(CLEAN, HAT.HATTIC_WORDS)

STRICT_B14 = B14.apply_strict(ROWS_B14)
MOD_B14 = B14.apply_moderate(ROWS_B14)
LOOSE_B14 = B14.apply_loose(ROWS_B14)

STRICT_NB14 = NB14.apply_strict(ROWS_NB14)
MOD_NB14 = NB14.apply_moderate(ROWS_NB14)
LOOSE_NB14 = NB14.apply_loose(ROWS_NB14)

STRICT_HAT = HAT.apply_strict(ROWS_HAT)
MOD_HAT = HAT.apply_moderate(ROWS_HAT)
LOOSE_HAT = HAT.apply_loose(ROWS_HAT)


# ---------------------------------------------------------------------------
# 4.  Confidence tag per (LA word, catalogue).
# ---------------------------------------------------------------------------
def confidence_per_la(strict_rows, mod_rows, loose_rows) -> dict[str, str]:
    """Return {la_word: best_tag} where tag in {STRICT, MODERATE, LOOSE}.
    Each catalogue's tier hierarchy: STRICT > MODERATE > LOOSE > NONE."""
    out: dict[str, str] = {}
    for r in loose_rows:
        out[r["la"]] = "LOOSE"
    for r in mod_rows:
        out[r["la"]] = "MODERATE"
    for r in strict_rows:
        out[r["la"]] = "STRICT"
    return out


def best_row_per_la(rows: list[dict]) -> dict[str, dict]:
    """Best row (max phon) per LA word."""
    best: dict[str, dict] = {}
    for r in rows:
        cur = best.get(r["la"])
        if cur is None or r["phon"] > cur["phon"]:
            best[r["la"]] = r
    return best


CONF_B14 = confidence_per_la(STRICT_B14, MOD_B14, LOOSE_B14)
CONF_NB14 = confidence_per_la(STRICT_NB14, MOD_NB14, LOOSE_NB14)
CONF_HAT = confidence_per_la(STRICT_HAT, MOD_HAT, LOOSE_HAT)

BEST_B14_STR = best_row_per_la(STRICT_B14)
BEST_B14_MOD = best_row_per_la(MOD_B14)
BEST_B14_LOO = best_row_per_la(LOOSE_B14)
BEST_NB14_STR = best_row_per_la(STRICT_NB14)
BEST_NB14_MOD = best_row_per_la(MOD_NB14)
BEST_NB14_LOO = best_row_per_la(LOOSE_NB14)
BEST_HAT_STR = best_row_per_la(STRICT_HAT)
BEST_HAT_MOD = best_row_per_la(MOD_HAT)
BEST_HAT_LOO = best_row_per_la(LOOSE_HAT)


def best_at_or_above(la_word: str, tag: str, catalogue: str) -> dict | None:
    """Return the best row for la_word in catalogue at or above tag.
    tag in {STRICT, MODERATE, LOOSE}."""
    pools = {
        ("B14", "STRICT"):   [BEST_B14_STR],
        ("B14", "MODERATE"): [BEST_B14_STR, BEST_B14_MOD],
        ("B14", "LOOSE"):    [BEST_B14_STR, BEST_B14_MOD, BEST_B14_LOO],
        ("NB14", "STRICT"):   [BEST_NB14_STR],
        ("NB14", "MODERATE"): [BEST_NB14_STR, BEST_NB14_MOD],
        ("NB14", "LOOSE"):    [BEST_NB14_STR, BEST_NB14_MOD, BEST_NB14_LOO],
        ("HAT", "STRICT"):   [BEST_HAT_STR],
        ("HAT", "MODERATE"): [BEST_HAT_STR, BEST_HAT_MOD],
        ("HAT", "LOOSE"):    [BEST_HAT_STR, BEST_HAT_MOD, BEST_HAT_LOO],
    }
    best = None
    for pool in pools[(catalogue, tag)]:
        r = pool.get(la_word)
        if r is None:
            continue
        if best is None or r["phon"] > best["phon"]:
            best = r
    return best


# ---------------------------------------------------------------------------
# 5.  Find candidates: LA words present at LOOSE+ in all three catalogues.
# ---------------------------------------------------------------------------
TAG_RANK = {"NONE": 0, "LOOSE": 1, "MODERATE": 2, "STRICT": 3}


def la_tag(la_word: str, catalogue: str) -> str:
    table = {"B14": CONF_B14, "NB14": CONF_NB14, "HAT": CONF_HAT}[catalogue]
    return table.get(la_word, "NONE")


# Triangulations at each tier.
def triangulated_at(min_tag: str) -> list[str]:
    """Return LA words whose tag >= min_tag in EVERY catalogue."""
    cutoff = TAG_RANK[min_tag]
    out = []
    for w in CLEAN:
        ranks = (TAG_RANK[la_tag(w, "B14")],
                 TAG_RANK[la_tag(w, "NB14")],
                 TAG_RANK[la_tag(w, "HAT")])
        if all(r >= cutoff for r in ranks):
            out.append(w)
    return out


TRIPLE_STRICT = triangulated_at("STRICT")
TRIPLE_MOD = triangulated_at("MODERATE")
TRIPLE_LOOSE = triangulated_at("LOOSE")

# Tier definitions for the user request:
#   tier-1 = STRICT in all 3 (R131 result: SA-RA2)
#   tier-2 = MODERATE+ in all 3 (NEW)
#   tier-3 = LOOSE+ in all 3 (broader)
TIER1 = set(TRIPLE_STRICT)
TIER2_ALL = set(TRIPLE_MOD)
TIER2_NEW = TIER2_ALL - TIER1
TIER3_ALL = set(TRIPLE_LOOSE)
TIER3_NEW = TIER3_ALL - TIER2_ALL


# ---------------------------------------------------------------------------
# 6.  Joint-passage probability test (independence null).
# ---------------------------------------------------------------------------
def count_unique_la(rows: list[dict]) -> int:
    return len({r["la"] for r in rows})


N_CLEAN = len(CLEAN)
N_B14_STRICT = count_unique_la(STRICT_B14)
N_B14_MOD = count_unique_la(STRICT_B14 + MOD_B14)
N_B14_LOO = count_unique_la(STRICT_B14 + MOD_B14 + LOOSE_B14)
N_NB14_STRICT = count_unique_la(STRICT_NB14)
N_NB14_MOD = count_unique_la(STRICT_NB14 + MOD_NB14)
N_NB14_LOO = count_unique_la(STRICT_NB14 + MOD_NB14 + LOOSE_NB14)
N_HAT_STRICT = count_unique_la(STRICT_HAT)
N_HAT_MOD = count_unique_la(STRICT_HAT + MOD_HAT)
N_HAT_LOO = count_unique_la(STRICT_HAT + MOD_HAT + LOOSE_HAT)


def joint_independence_pvalue(n_b14: int, n_nb14: int, n_hat: int, observed: int) -> tuple[float, float]:
    """Returns (expected_count_under_independence, two_sided_p_value).
    The p-value is a one-sided upper-tail probability under Binomial(N_CLEAN,
    p_indep) where p_indep = (n_b14/N) * (n_nb14/N) * (n_hat/N)."""
    p = (n_b14 / N_CLEAN) * (n_nb14 / N_CLEAN) * (n_hat / N_CLEAN)
    expected = N_CLEAN * p
    # P(X >= observed) under Binomial(N_CLEAN, p)
    pval = 0.0
    for k in range(observed, N_CLEAN + 1):
        pval += math.comb(N_CLEAN, k) * (p ** k) * ((1 - p) ** (N_CLEAN - k))
    return expected, pval


# ---------------------------------------------------------------------------
# 7.  Bonferroni correction across N_CLEAN LA-CORE candidates.
# ---------------------------------------------------------------------------
def bonferroni_threshold(alpha: float = 0.05) -> float:
    return alpha / N_CLEAN


# ---------------------------------------------------------------------------
# 8.  Detail row builder for each candidate.
# ---------------------------------------------------------------------------
def detail_for(la_word: str) -> dict:
    """Return per-catalogue match detail for la_word."""
    b14_tag = la_tag(la_word, "B14")
    nb14_tag = la_tag(la_word, "NB14")
    hat_tag = la_tag(la_word, "HAT")
    # Best match per catalogue at any level (LOOSE+).
    b14_row = best_at_or_above(la_word, "LOOSE", "B14") if b14_tag != "NONE" else None
    nb14_row = best_at_or_above(la_word, "LOOSE", "NB14") if nb14_tag != "NONE" else None
    hat_row = best_at_or_above(la_word, "LOOSE", "HAT") if hat_tag != "NONE" else None
    return {
        "la": la_word,
        "tok_count": tok.get(la_word, 0),
        "attest_n": len(ATTEST.get(la_word, [])),
        "attest": ATTEST.get(la_word, []),
        "b14_tag": b14_tag,
        "b14_row": b14_row,
        "nb14_tag": nb14_tag,
        "nb14_row": nb14_row,
        "hat_tag": hat_tag,
        "hat_row": hat_row,
    }


# Combined evidence strength: sum of phon across catalogues, weighted by tier rank.
def combined_strength(d: dict) -> float:
    """Combined evidence strength score.  Sum of (TAG_RANK * phon) across the
    three catalogues; 0 if NONE."""
    val = 0.0
    for tag_key, row_key in [("b14_tag", "b14_row"),
                              ("nb14_tag", "nb14_row"),
                              ("hat_tag", "hat_row")]:
        tag = d[tag_key]
        row = d[row_key]
        if tag != "NONE" and row is not None:
            val += TAG_RANK[tag] * row["phon"]
    return val


# ---------------------------------------------------------------------------
# 9.  Specific-check items.
# ---------------------------------------------------------------------------
SPECIFIC_CHECKS = [
    "KU-PA", "PA-I-TO", "KU-NI-SU", "A-TA-NA",
    "A-SA-SA-RA", "JA-SA-SA-RA", "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME",
    "SA-RA2", "SA-RA", "SA-RU",
    "KU-PA-RI", "KU-PA3-RI-JA",
    "SA-SA-ME", "SI-KI-RA", "TE-RI",
    "DA-MI-NU", "I-DA",
]


def lookup_anywhere(la_word: str) -> dict:
    """Look up the word in HEAVY/PARTIAL/CLEAN and produce a detail row,
    extending detail_for to non-CLEAN strata as well."""
    d = detail_for(la_word)
    stratum = None
    for s in ("HEAVY", "PARTIAL", "CLEAN"):
        if la_word in CLASSES[s]:
            stratum = s
            break
    if stratum is None and la_word in usable:
        stratum = "UNCLASSIFIED"
    d["stratum"] = stratum or "ABSENT"
    return d


# ---------------------------------------------------------------------------
# 10.  Semantic clustering of LA-CORE survivors.
# ---------------------------------------------------------------------------
SEM_TAG_TO_CLASS = {
    "toponym": "TOPONYM/PLACE",
    "place": "TOPONYM/PLACE",
    "cretan": "TOPONYM/PLACE",
    "mountain": "TOPONYM/PLACE",
    "region": "TOPONYM/PLACE",
    "harbour": "TOPONYM/PLACE",
    "city": "TOPONYM/PLACE",
    "god": "THEONYM/CULT",
    "goddess": "THEONYM/CULT",
    "divine": "THEONYM/CULT",
    "theonym": "THEONYM/CULT",
    "cult": "THEONYM/CULT",
    "hero": "THEONYM/CULT",
    "mythical": "THEONYM/CULT",
    "spirit": "THEONYM/CULT",
    "healer": "THEONYM/CULT",
    "ritual": "THEONYM/CULT",
    "priest": "THEONYM/CULT",
    "priests": "THEONYM/CULT",
    "sacred": "THEONYM/CULT",
    "incense": "THEONYM/CULT",
    "libation": "THEONYM/CULT",
    "flora": "FLORA",
    "tree": "FLORA",
    "spice": "FLORA",
    "grain": "FLORA",
    "olive": "FLORA",
    "vine": "FLORA",
    "fruit": "FLORA",
    "flower": "FLORA",
    "plant": "FLORA",
    "fauna": "FAUNA",
    "fish": "FAUNA",
    "bird": "FAUNA",
    "vessel": "COMMODITY/VESSEL",
    "container": "COMMODITY/VESSEL",
    "jar": "COMMODITY/VESSEL",
    "cup": "COMMODITY/VESSEL",
    "metal": "MATERIAL",
    "material": "MATERIAL",
    "substance": "MATERIAL",
    "fabric": "MATERIAL",
    "admin": "ADMIN/ABSTRACT",
    "abstract": "ADMIN/ABSTRACT",
    "value": "ADMIN/ABSTRACT",
    "title": "ADMIN/ABSTRACT",
    "name": "PN/CLAN",
    "person": "PN/CLAN",
    "clan": "PN/CLAN",
    "tribe": "PN/CLAN",
    "king": "ADMIN/ABSTRACT",
    "queen": "ADMIN/ABSTRACT",
    "ruler": "ADMIN/ABSTRACT",
    "magistrate": "ADMIN/ABSTRACT",
    "header": "ADMIN/ABSTRACT",
    "deficit": "ADMIN/ABSTRACT",
    "total": "ADMIN/ABSTRACT",
    "throne": "ADMIN/ABSTRACT",
}


def semantic_class_of(d: dict) -> str:
    """Aggregate semantic class of an LA-CORE candidate by majority across
    the three catalogue matches."""
    votes = Counter()
    for row_key in ("b14_row", "nb14_row", "hat_row"):
        r = d[row_key]
        if r is None:
            continue
        for tag in r["ref_gloss"]:
            cls = SEM_TAG_TO_CLASS.get(tag)
            if cls:
                votes[cls] += 1
    if not votes:
        return "OTHER"
    return votes.most_common(1)[0][0]


# ---------------------------------------------------------------------------
# 11.  Output writer.
# ---------------------------------------------------------------------------
def main() -> None:
    lines: list[str] = []
    p = lines.append
    sep = "=" * 80

    p(sep)
    p("TRIPLE-WITNESS HUNT  (R133)")
    p("Tier-2/tier-3 cross-catalogue triangulation beyond SA-RA2.")
    p(sep)
    p("")

    p(f"Corpus loaded                : {len(data)} inscriptions")
    p(f"Distinct LA tokens (raw)     : {len(tok)}")
    p(f"Usable LA lexemes            : {len(usable)}")
    p(f"CLEAN-CORE size              : {len(CLEAN)} lexemes")
    p(f"HEAVY-Tyrsenian size         : {len(HEAVY)} lexemes")
    p(f"PARTIAL-Tyrsenian size       : {len(PARTIAL)} lexemes")
    p("")

    # ------------------------------------------------------------------
    # Catalogue-level summary.
    # ------------------------------------------------------------------
    p(sep)
    p("PER-CATALOGUE MATCH STATISTICS")
    p(sep)
    p(f"  catalogue   STRICT   MODERATE   LOOSE   raw_items")
    p(f"  B14         {len(STRICT_B14):<8d} {len(MOD_B14):<10d} "
      f"{len(LOOSE_B14):<7d} {len(B14.PRE_GREEK_WORDS)}")
    p(f"  NB14        {len(STRICT_NB14):<8d} {len(MOD_NB14):<10d} "
      f"{len(LOOSE_NB14):<7d} {len(NB14.PRE_GREEK_WORDS)}")
    p(f"  HAT         {len(STRICT_HAT):<8d} {len(MOD_HAT):<10d} "
      f"{len(LOOSE_HAT):<7d} {len(HAT.HATTIC_WORDS)}")
    p("")
    p("Unique LA-CORE words matched per catalogue at each tier:")
    p(f"  catalogue   STRICT_uniq   MODERATE+_uniq   LOOSE+_uniq")
    p(f"  B14         {N_B14_STRICT:<13d} {N_B14_MOD:<15d} {N_B14_LOO}")
    p(f"  NB14        {N_NB14_STRICT:<13d} {N_NB14_MOD:<15d} {N_NB14_LOO}")
    p(f"  HAT         {N_HAT_STRICT:<13d} {N_HAT_MOD:<15d} {N_HAT_LOO}")
    p("")

    # ------------------------------------------------------------------
    # Tier-1 (STRICT triple) - reproduces R131.
    # ------------------------------------------------------------------
    p(sep)
    p("TIER-1  STRICT in all 3 catalogues  (= R131 result)")
    p(sep)
    if not TIER1:
        p("  (none -- check inputs)")
    else:
        for w in sorted(TIER1):
            d = detail_for(w)
            p(f"  {w}")
            p(f"    B14 :  STRICT phon={d['b14_row']['phon']:.3f}  "
              f"ref={d['b14_row']['ref']:<14s} src={d['b14_row']['src']}")
            p(f"    NB14:  STRICT phon={d['nb14_row']['phon']:.3f}  "
              f"ref={d['nb14_row']['ref']:<14s} src={d['nb14_row']['src']}")
            p(f"    HAT :  STRICT phon={d['hat_row']['phon']:.3f}  "
              f"ref={d['hat_row']['ref']:<14s} src={d['hat_row']['src']}")
    p("")

    # ------------------------------------------------------------------
    # Tier-2 (MODERATE+ triple) - NEW candidates.
    # ------------------------------------------------------------------
    p(sep)
    p("TIER-2  MODERATE+ in all 3 catalogues")
    p(sep)
    p(f"Count: {len(TIER2_ALL)} (= {len(TIER1)} tier-1 + {len(TIER2_NEW)} tier-2 new)")
    p("")
    if TIER2_NEW:
        rows = []
        for w in TIER2_NEW:
            d = detail_for(w)
            rows.append((combined_strength(d), w, d))
        rows.sort(key=lambda x: -x[0])
        p(f"  rank  LA-word            tok  B14                          NB14                         HAT")
        for rank, (strength, w, d) in enumerate(rows, 1):
            b14 = d["b14_row"]
            nb14 = d["nb14_row"]
            hat = d["hat_row"]
            p(f"  {rank:<5d} {w:<18s} {d['tok_count']:<4d} "
              f"{d['b14_tag'][:3]:3s}/{b14['phon']:.3f}/{b14['ref'][:14]:<14s}  "
              f"{d['nb14_tag'][:3]:3s}/{nb14['phon']:.3f}/{nb14['ref'][:14]:<14s}  "
              f"{d['hat_tag'][:3]:3s}/{hat['phon']:.3f}/{hat['ref'][:14]:<14s}")
        p("")
        p("Tier-2 detail (one block per candidate):")
        for rank, (strength, w, d) in enumerate(rows, 1):
            b14 = d["b14_row"]
            nb14 = d["nb14_row"]
            hat = d["hat_row"]
            la_g = B14.LA_GLOSS.get(w, set())
            p(f"  [{rank}] {w}  (combined_strength={strength:.3f})")
            p(f"      LA gloss     : {sorted(la_g) if la_g else '(none)'}")
            p(f"      LA tok count : {d['tok_count']}")
            p(f"      Attestations : {d['attest_n']} inscriptions")
            sample_attest = d["attest"][:6]
            if sample_attest:
                p(f"      Sample inscs : {', '.join(sample_attest)}"
                  + (" ..." if d["attest_n"] > 6 else ""))
            p(f"      B14 ({d['b14_tag']:<8s}): ref={b14['ref']:<14s} src={b14['src']:<6s} "
              f"phon={b14['phon']:.3f} lcs={b14['lcs_c']} sem={b14['sem']} "
              f"gloss={sorted(b14['ref_gloss'])}")
            p(f"      NB14({d['nb14_tag']:<8s}): ref={nb14['ref']:<14s} src={nb14['src']:<6s} "
              f"phon={nb14['phon']:.3f} lcs={nb14['lcs_c']} sem={nb14['sem']} "
              f"gloss={sorted(nb14['ref_gloss'])}")
            p(f"      HAT ({d['hat_tag']:<8s}): ref={hat['ref']:<14s} src={hat['src']:<6s} "
              f"phon={hat['phon']:.3f} lcs={hat['lcs_c']} sem={hat['sem']} "
              f"gloss={sorted(hat['ref_gloss'])}")
            p("")
    else:
        p("  (no tier-2 NEW candidates beyond SA-RA2)")
    p("")

    # ------------------------------------------------------------------
    # Tier-3 (LOOSE+ triple).  Just summarise; list top 30 by strength.
    # ------------------------------------------------------------------
    p(sep)
    p("TIER-3  LOOSE+ in all 3 catalogues")
    p(sep)
    p(f"Count: {len(TIER3_ALL)} total (= {len(TIER2_ALL)} tier-2 "
      f"+ {len(TIER3_NEW)} tier-3 new)")
    p("")
    rows3 = []
    for w in TIER3_ALL:
        d = detail_for(w)
        rows3.append((combined_strength(d), w, d))
    rows3.sort(key=lambda x: -x[0])

    # Top 30 by strength.
    p("Top 30 tier-3 candidates by combined evidence strength:")
    p(f"  rank  LA-word            tok  B14_tag/phon                NB14_tag/phon                HAT_tag/phon")
    for rank, (strength, w, d) in enumerate(rows3[:30], 1):
        b14 = d["b14_row"]
        nb14 = d["nb14_row"]
        hat = d["hat_row"]
        p(f"  {rank:<5d} {w:<18s} {d['tok_count']:<4d} "
          f"{d['b14_tag'][:3]}/{b14['phon']:.3f}/{b14['ref'][:14]:<14s}  "
          f"{d['nb14_tag'][:3]}/{nb14['phon']:.3f}/{nb14['ref'][:14]:<14s}  "
          f"{d['hat_tag'][:3]}/{hat['phon']:.3f}/{hat['ref'][:14]:<14s}")
    p("")

    # ------------------------------------------------------------------
    # Top-10 most corroborated AFTER SA-RA2.
    # ------------------------------------------------------------------
    p(sep)
    p("TOP-10 MOST-CORROBORATED LA-CORE WORDS AFTER SA-RA2")
    p(sep)
    p("Ranked by combined_strength = SUM_cat (TAG_RANK * phon) across LOOSE+ matches.")
    p("Candidates restricted to those triangulating at LOOSE+ in ALL 3 catalogues")
    p("(= tier-3 set).  SA-RA2 listed at top for reference.")
    p("")
    p(f"  rank  LA-word            strength  B14_tag/phon         NB14_tag/phon        HAT_tag/phon")
    top_candidates = []
    for strength, w, d in rows3:
        if w == "SA-RA2":
            top_candidates.append(("--", strength, w, d))
        else:
            top_candidates.append((None, strength, w, d))
    # Re-rank but keep SA-RA2 explicit at top.
    sa_ra2_rows = [t for t in top_candidates if t[2] == "SA-RA2"]
    other_rows = [t for t in top_candidates if t[2] != "SA-RA2"]
    other_rows.sort(key=lambda x: -x[1])
    final_top = sa_ra2_rows + other_rows
    for rank, (_, strength, w, d) in enumerate(final_top[:11], 1):
        b14 = d["b14_row"]
        nb14 = d["nb14_row"]
        hat = d["hat_row"]
        marker = " <-- R131" if w == "SA-RA2" else ""
        p(f"  {rank:<5d} {w:<18s} {strength:6.3f}    "
          f"{d['b14_tag'][:3]}/{b14['phon']:.3f}/{b14['ref'][:10]:<10s}  "
          f"{d['nb14_tag'][:3]}/{nb14['phon']:.3f}/{nb14['ref'][:10]:<10s}  "
          f"{d['hat_tag'][:3]}/{hat['phon']:.3f}/{hat['ref'][:10]:<10s}{marker}")
    p("")

    # ------------------------------------------------------------------
    # Joint-passage probability + Bonferroni.
    # ------------------------------------------------------------------
    p(sep)
    p("JOINT-PASSAGE PROBABILITY TEST (independence null)")
    p(sep)
    p(f"N_CLEAN = {N_CLEAN}")
    p("")
    p("Per-catalogue per-word hit rate (LOOSE+):")
    p(f"  B14   LOOSE+ rate = {N_B14_LOO}/{N_CLEAN} = {N_B14_LOO/N_CLEAN:.4f}")
    p(f"  NB14  LOOSE+ rate = {N_NB14_LOO}/{N_CLEAN} = {N_NB14_LOO/N_CLEAN:.4f}")
    p(f"  HAT   LOOSE+ rate = {N_HAT_LOO}/{N_CLEAN} = {N_HAT_LOO/N_CLEAN:.4f}")
    p("")
    p("Per-catalogue per-word hit rate (MODERATE+):")
    p(f"  B14   MOD+ rate = {N_B14_MOD}/{N_CLEAN} = {N_B14_MOD/N_CLEAN:.4f}")
    p(f"  NB14  MOD+ rate = {N_NB14_MOD}/{N_CLEAN} = {N_NB14_MOD/N_CLEAN:.4f}")
    p(f"  HAT   MOD+ rate = {N_HAT_MOD}/{N_CLEAN} = {N_HAT_MOD/N_CLEAN:.4f}")
    p("")
    p("Per-catalogue per-word hit rate (STRICT):")
    p(f"  B14   STR rate = {N_B14_STRICT}/{N_CLEAN} = {N_B14_STRICT/N_CLEAN:.4f}")
    p(f"  NB14  STR rate = {N_NB14_STRICT}/{N_CLEAN} = {N_NB14_STRICT/N_CLEAN:.4f}")
    p(f"  HAT   STR rate = {N_HAT_STRICT}/{N_CLEAN} = {N_HAT_STRICT/N_CLEAN:.4f}")
    p("")

    # P-values under independence null.
    exp1, pval1 = joint_independence_pvalue(N_B14_STRICT, N_NB14_STRICT, N_HAT_STRICT, len(TIER1))
    exp2, pval2 = joint_independence_pvalue(N_B14_MOD, N_NB14_MOD, N_HAT_MOD, len(TIER2_ALL))
    exp3, pval3 = joint_independence_pvalue(N_B14_LOO, N_NB14_LOO, N_HAT_LOO, len(TIER3_ALL))

    bonf = bonferroni_threshold(0.05)
    p(f"Bonferroni threshold @ alpha=0.05 / {N_CLEAN} = {bonf:.3e}")
    p("")
    p(f"Tier-1 (STRICT triple):    observed={len(TIER1):>3d}  "
      f"expected_indep={exp1:.4f}  p_upper={pval1:.3e}  "
      f"Bonf-significant: {pval1 <= bonf}")
    p(f"Tier-2 (MOD+ triple):      observed={len(TIER2_ALL):>3d}  "
      f"expected_indep={exp2:.4f}  p_upper={pval2:.3e}  "
      f"Bonf-significant: {pval2 <= bonf}")
    p(f"Tier-3 (LOOSE+ triple):    observed={len(TIER3_ALL):>3d}  "
      f"expected_indep={exp3:.4f}  p_upper={pval3:.3e}  "
      f"Bonf-significant: {pval3 <= bonf}")
    p("")
    p("Interpretation:")
    p("  The independence null treats each catalogue as picking uniformly at")
    p("  random from the 620-word LA-CORE.  Under that null, the joint")
    p("  probability of a single LA word landing in all three pools is the")
    p("  product of marginals.  This is a conservative-low null because the")
    p("  three catalogues share a target signal (Aegean-Anatolian substrate)")
    p("  and therefore actual joint hits are MORE likely than independence")
    p("  predicts.  A high observed/expected ratio is evidence of substrate")
    p("  retention, NOT just catalogue overlap by chance.")
    p("")

    # ------------------------------------------------------------------
    # Semantic clustering.
    # ------------------------------------------------------------------
    p(sep)
    p("SEMANTIC CLUSTERING OF LOOSE+ TRIPLE-WITNESS LA WORDS")
    p(sep)
    sem_counter = Counter()
    sem_listing: dict[str, list[str]] = defaultdict(list)
    for _, w, d in rows3:
        cls = semantic_class_of(d)
        sem_counter[cls] += 1
        sem_listing[cls].append(w)
    p(f"Semantic class breakdown across the {len(TIER3_ALL)} LOOSE+ triple-witnesses:")
    for cls, ct in sem_counter.most_common():
        p(f"  {cls:<22s}: {ct}")
    p("")
    p("Per-class membership:")
    for cls, ct in sem_counter.most_common():
        listing = sorted(sem_listing[cls])
        p(f"  {cls}:")
        for i in range(0, len(listing), 6):
            p("    " + ", ".join(listing[i:i + 6]))
    p("")

    # Same breakdown for tier-2 only.
    sem_counter_t2 = Counter()
    sem_listing_t2: dict[str, list[str]] = defaultdict(list)
    for w in TIER2_ALL:
        d = detail_for(w)
        cls = semantic_class_of(d)
        sem_counter_t2[cls] += 1
        sem_listing_t2[cls].append(w)
    p(f"Semantic class breakdown across the {len(TIER2_ALL)} MODERATE+ triple-witnesses:")
    for cls, ct in sem_counter_t2.most_common():
        p(f"  {cls:<22s}: {ct}")
    for cls, ct in sem_counter_t2.most_common():
        listing = sorted(sem_listing_t2[cls])
        p(f"  {cls}:")
        for i in range(0, len(listing), 6):
            p("    " + ", ".join(listing[i:i + 6]))
    p("")

    # ------------------------------------------------------------------
    # Specific check items (KU-PA, PA-I-TO, KU-NI-SU, A-TA-NA, A-SA-SA-RA).
    # ------------------------------------------------------------------
    p(sep)
    p("SPECIFIC-CHECK ITEMS")
    p(sep)
    p("Words explicitly flagged in the R133 task brief.")
    p("")
    for w in SPECIFIC_CHECKS:
        d = lookup_anywhere(w)
        in_clean = w in CLEAN
        b14_tag = d["b14_tag"]
        nb14_tag = d["nb14_tag"]
        hat_tag = d["hat_tag"]
        in_corp = w in tok
        p(f"  {w}  (stratum={d['stratum']}, tok_count={tok.get(w, 0)}, in_corpus={in_corp})")
        if not in_corp:
            p("    NOT ATTESTED in the LA corpus; skipping match details.")
            p("")
            continue
        if not in_clean:
            p(f"    NOTE: not in CLEAN-CORE (stratum={d['stratum']}). Scoring is")
            p("    only done against CLEAN; HEAVY/PARTIAL words are skipped in")
            p("    the catalogues' main search.  We re-score against each")
            p("    catalogue here, then report the tags.")
            # Re-score against the catalogues despite stratum.
            extra_b14 = B14.search_against_wordlist([w], B14.PRE_GREEK_WORDS)
            extra_nb14 = NB14.search_against_wordlist([w], NB14.PRE_GREEK_WORDS)
            extra_hat = HAT.search_against_wordlist([w], HAT.HATTIC_WORDS)
            sb = B14.apply_strict(extra_b14); mb = B14.apply_moderate(extra_b14); lb = B14.apply_loose(extra_b14)
            sn = NB14.apply_strict(extra_nb14); mn = NB14.apply_moderate(extra_nb14); ln = NB14.apply_loose(extra_nb14)
            sh = HAT.apply_strict(extra_hat); mh = HAT.apply_moderate(extra_hat); lh = HAT.apply_loose(extra_hat)
            best_sb = best_row_per_la(sb).get(w)
            best_mb = best_row_per_la(mb).get(w)
            best_lb = best_row_per_la(lb).get(w)
            best_sn = best_row_per_la(sn).get(w)
            best_mn = best_row_per_la(mn).get(w)
            best_ln = best_row_per_la(ln).get(w)
            best_sh = best_row_per_la(sh).get(w)
            best_mh = best_row_per_la(mh).get(w)
            best_lh = best_row_per_la(lh).get(w)
            def fmt(r):
                if r is None:
                    return "(none)"
                return f"phon={r['phon']:.3f} ref={r['ref']} src={r['src']}"
            new_b14 = "STRICT" if best_sb else ("MODERATE" if best_mb else ("LOOSE" if best_lb else "NONE"))
            new_nb14 = "STRICT" if best_sn else ("MODERATE" if best_mn else ("LOOSE" if best_ln else "NONE"))
            new_hat = "STRICT" if best_sh else ("MODERATE" if best_mh else ("LOOSE" if best_lh else "NONE"))
            p(f"    B14 (HEAVY/PARTIAL re-score): {new_b14:<8s}  best STR/MOD/LOO  "
              f"S={fmt(best_sb)}  M={fmt(best_mb)}  L={fmt(best_lb)}")
            p(f"    NB14(HEAVY/PARTIAL re-score): {new_nb14:<8s}  best STR/MOD/LOO  "
              f"S={fmt(best_sn)}  M={fmt(best_mn)}  L={fmt(best_ln)}")
            p(f"    HAT (HEAVY/PARTIAL re-score): {new_hat:<8s}  best STR/MOD/LOO  "
              f"S={fmt(best_sh)}  M={fmt(best_mh)}  L={fmt(best_lh)}")
        else:
            b14_row = d["b14_row"]
            nb14_row = d["nb14_row"]
            hat_row = d["hat_row"]
            def fmt(tag, r):
                if r is None:
                    return f"{tag}"
                return f"{tag} phon={r['phon']:.3f} ref={r['ref']} src={r['src']}"
            p(f"    B14 : {fmt(b14_tag, b14_row)}")
            p(f"    NB14: {fmt(nb14_tag, nb14_row)}")
            p(f"    HAT : {fmt(hat_tag, hat_row)}")
        p("")
    p("")

    # ------------------------------------------------------------------
    # Honest verdict.
    # ------------------------------------------------------------------
    p(sep)
    p("HONEST VERDICT")
    p(sep)
    p(f"  Tier-1 (STRICT triple)  : {len(TIER1)}  ({sorted(TIER1)})")
    p(f"  Tier-2 (MODERATE+ triple): {len(TIER2_ALL)}  -- {len(TIER2_NEW)} new beyond tier-1")
    p(f"  Tier-3 (LOOSE+ triple)  : {len(TIER3_ALL)}  -- {len(TIER3_NEW)} new beyond tier-2")
    p("")
    p("Does the joint distribution exceed the independence null?")
    p(f"  Tier-1 observed/expected ratio:  {len(TIER1)} / {exp1:.4f} = "
      f"{(len(TIER1)/exp1) if exp1>0 else float('inf'):.1f}x")
    p(f"  Tier-2 observed/expected ratio:  {len(TIER2_ALL)} / {exp2:.4f} = "
      f"{(len(TIER2_ALL)/exp2) if exp2>0 else float('inf'):.1f}x")
    p(f"  Tier-3 observed/expected ratio:  {len(TIER3_ALL)} / {exp3:.4f} = "
      f"{(len(TIER3_ALL)/exp3) if exp3>0 else float('inf'):.1f}x")
    p("")

    # Best-guess interpretation written by the script.
    if len(TIER2_NEW) == 0 and len(TIER3_NEW) <= 20:
        narrative = (
            "The triangulation result is narrow.  SA-RA2 remains alone at\n"
            "  tier-1 (STRICT triple).  Relaxing to MODERATE adds {n2} new\n"
            "  candidates, and to LOOSE adds {n3} more.  This does NOT expand\n"
            "  the substrate-vocabulary case substantially beyond SA-RA2."
        ).format(n2=len(TIER2_NEW), n3=len(TIER3_NEW))
    elif len(TIER2_NEW) <= 5:
        narrative = (
            "A small tier-2 cohort emerges ({n2} new MODERATE+ triple-witnesses\n"
            "  beyond SA-RA2).  These constitute a candidate second-tier of\n"
            "  substrate relics whose evidence is weaker than SA-RA2 but still\n"
            "  cross-catalogue corroborated."
        ).format(n2=len(TIER2_NEW))
    else:
        narrative = (
            "A substantial tier-2 cohort emerges ({n2} new MODERATE+ triple\n"
            "  witnesses beyond SA-RA2).  This expands the substrate vocabulary\n"
            "  case from a single anchor to a multi-lemma family."
        ).format(n2=len(TIER2_NEW))
    p(narrative)
    p("")

    # ------------------------------------------------------------------
    # Caveats.
    # ------------------------------------------------------------------
    p(sep)
    p("CAVEATS")
    p(sep)
    p("  - Catalogue independence is over-stated.  All three catalogues target")
    p("    the Aegean-Anatolian substrate signal; their marginals correlate.")
    p("    The independence-null p-values are therefore LOWER bounds, not")
    p("    actual test sizes.  A correlation-aware Bayesian model would give")
    p("    larger p-values.")
    p("  - At MODERATE+ the semantic filter relaxes to sem_class_compatible,")
    p("    so the same-class semantic groups (place / theonym / flora / etc.)")
    p("    drive the count up.  Tier-2 hits should be interpreted as 'same-")
    p("    class corroboration', not 'identical-meaning corroboration'.")
    p("  - At LOOSE the count balloons because the threshold is just phon>=0.45")
    p("    with same-class compatibility.  Tier-3 should be read as 'broad")
    p("    substrate-shape compatibility', not as identification.")
    p("  - The HEAVY/PARTIAL strata are excluded from the main triangulation")
    p("    search (matching the R103/R109/R131 protocol).  The specific-check")
    p("    section re-scores HEAVY items (KU-PA, A-TA-NA, A-SA-SA-RA family)")
    p("    against the catalogues for completeness.")
    p("")
    p(sep)
    p("END OF TRIPLE-WITNESS HUNT  (R133)")
    p(sep)

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {OUT}  ({len(lines)} lines)")


if __name__ == "__main__":
    main()
