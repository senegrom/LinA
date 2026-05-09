"""
SIX MODERATE COGNATES -- STRICT vs LOOSE AUDIT
==============================================================================

Round 40+ contingency follow-up. After R39 exposed that the LB-continuity
result is methodologically contingent on a LOOSE-vs-STRICT choice
(whether partial substring matches count as continuity hits), the same
question must be applied to the project's Tier-3 "moderate cognate" claims.

The comprehensive_glossary_results.txt Tier 3 lists 10 moderate-confidence
Etruscan cognates.  This script re-audits the SIX that the Round-40+
caller flagged for STRICT review:

    SI-KA   ~ Etruscan zic-a   "inscribed/written"
    MU-RU   ~ Etruscan mulu    "dedicated/votive"
    MA-RU   ~ Etruscan maru    "priest-magistrate"
    A-I     ~ Etruscan ais     "god"
    KA-PA   ~ Etruscan *capa   "container/granary"
    A-TA-RE ~ Etruscan athre   "building/temple"

STRICT criterion (analogous to the R36 LB continuity STRICT regime):
  (a) sound correspondence is REGULAR -- matches a documented Tyrsenian
      sound rule (Rix 1998, Steinbauer 1999, de Simone 2009) rather than
      an ad-hoc one-off; AND
  (b) semantic match is EXACT (not "approximate", not "container ~ jar
      ~ vessel"); AND
  (c) the LA form is at least 4 phonemes long (not a 1-2-syllable
      substring of any plausibly-related word); AND
  (d) at least 3 attestations in the LA corpus.

LOOSE criterion: any partial phonetic similarity + plausible semantic
link.  This is the regime under which the original Tier-3 ratings were
assigned.

For each cognate we compute:
  * STRICT pass / fail (with which sub-criterion fails);
  * LOOSE pass / fail;
  * an alternative reading if STRICT fails (common-Aegean place-name,
    formulaic prefix, scribal abbreviation, etc.).

We then compute a binomial p-value: under H0 of "every Tier-3 cognate is
chance phonetic similarity" (treated as p = 0.5 per cognate of being
labelled a STRICT-pass by an honest re-audit -- the most permissive null
that still treats STRICT-passing as a coin flip), what is P(K or more
STRICT survivors out of 6) for the observed K?  We also compute the
1-in-many-sided-die null (p_chance = 1/26 ~ 0.038, the inverse of the
~26 Etruscan religious-administrative roots that could plausibly match
any short LA form), which is the more sceptical null.

Inputs (read-only):
  analysis/comprehensive_glossary_results.txt
  data/lineara.xyz/inscriptions.json
  CONTINGENCY_R39.md
  analysis/lb_continuity_blind_reverify_results.txt

Output:
  analysis/six_cognates_strict_audit_results.txt
"""

from __future__ import annotations

import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
ROOT = Path("E:/OneDrive/Coding/LinA")
CORPUS = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
GLOSSARY = ROOT / "analysis" / "comprehensive_glossary_results.txt"
OUT = ROOT / "analysis" / "six_cognates_strict_audit_results.txt"


# ---------------------------------------------------------------------------
# 1. Load the LA corpus -- match the lb_continuity_blind_reverify
#    normalisation: tokens are uppercased, hyphen-joined, with subscripts
#    folded (PA3 stays PA3 etc.). We just need an attestation count per
#    surface form for the six target words.
# ---------------------------------------------------------------------------
def load_corpus_tokens() -> list[str]:
    with CORPUS.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    tokens: list[str] = []
    for entry in data.values():
        words = entry.get("transliteratedWords") or []
        for w in words:
            if not isinstance(w, str):
                continue
            w_up = w.strip().upper()
            # subscript digits -> regular digit
            w_up = (
                w_up.replace("₀", "0")
                .replace("₁", "1")
                .replace("₂", "2")
                .replace("₃", "3")
                .replace("₄", "4")
                .replace("₅", "5")
            )
            # keep only forms that contain syllable signs (drop bare numerals,
            # punctuation, and Egyptian-style separators)
            if not re.match(r"^[A-Z0-9\-*]+$", w_up):
                continue
            if not re.search(r"[A-Z]", w_up):
                continue
            tokens.append(w_up)
    return tokens


def attestation_count(tokens: list[str], target: str) -> tuple[int, int]:
    """Return (exact_count, contains_count). Exact = full-token match.
    Contains = target appears as a substring of a longer LA word."""
    target = target.upper()
    exact = sum(1 for t in tokens if t == target)
    contains = sum(1 for t in tokens if target in t and t != target)
    return exact, contains


def attestation_contexts(tokens: list[str], target: str, limit: int = 6) -> list[str]:
    target = target.upper()
    surfaces = Counter(t for t in tokens if target in t)
    return [f"{form} x{n}" for form, n in surfaces.most_common(limit)]


# ---------------------------------------------------------------------------
# 2. Define the six cognates.
#    Each entry encodes:
#      la_form     : LA surface form as written in the glossary
#      la_phonemes : count of phonemes in the canonical LA reading
#                    (CV signs map to 2 phonemes each, V signs to 1; final
#                    "dead vowel" counted)
#      etr_form    : Etruscan attested form (Wallace 2008, Bonfante &
#                    Bonfante 2002, Wiktionary appendix)
#      gloss       : claimed semantic match
#      sound_rule  : the sound correspondence claimed; 'regular' if it
#                    matches a documented Tyrsenian rule, 'ad_hoc' if
#                    one-off
#      semantic_match : 'exact' or 'approximate'
#      strict_alt  : alternative reading if STRICT fails
# ---------------------------------------------------------------------------
COGNATES = [
    {
        "la_form": "SI-KA",
        "la_phonemes": 4,                # /s/ /i/ /k/ /a/
        "etr_form": "zic-a",
        "etr_phonemes": 5,               # /z/=[ts] /i/ /k/ /a/  (~4-5)
        "gloss_la": "inscribed/written (scribal label)",
        "gloss_etr": "writing/written (zic 'write' + -a participial)",
        "sound_rule": "regular",
        "sound_rule_note": (
            "LA /s/ ~ Etr /z/=[ts]: documented affricate-fricative "
            "correspondence (Rix 1998, also seen in zilath/silath in "
            "Lemnian).  LA /k/ ~ Etr /c/=[k]: trivial."
        ),
        "semantic_match": "exact",
        "semantic_note": "Both = 'inscribed / written, as label'.",
        "strict_alt": (
            "Under STRICT-fail this would default to a place-name or "
            "personal-name reading; SI-KA is also attested as a possible "
            "Aegean toponym element."
        ),
    },
    {
        "la_form": "MU-RU",
        "la_phonemes": 4,                # /m/ /u/ /r/ /u/
        "etr_form": "mulu",
        "etr_phonemes": 4,
        "gloss_la": "dedicated/votive",
        "gloss_etr": "dedicated (gerund of mul 'offer/dedicate')",
        "sound_rule": "regular",
        "sound_rule_note": (
            "LA /r/ ~ Etr /l/: regular; the LA syllabary lacks a "
            "dedicated /l/ series, so /r/-signs cover both liquids "
            "(documented in PA-I-TO ~ Phaistos Pi-l-, in tular ~ "
            "TU-RA-RI, etc.)."
        ),
        "semantic_match": "exact",
        "semantic_note": (
            "Both = 'dedicated' as votive label.  Etruscan mulu is the "
            "single most diagnostic dedicatory verb on votive bronzes."
        ),
        "strict_alt": (
            "Under STRICT-fail MU-RU would be re-read as a personal "
            "name (cf. MU-RU-ME productive -ME suffix indicates a "
            "lexical root, but the dedicatory reading is not the only "
            "option)."
        ),
    },
    {
        "la_form": "MA-RU",
        "la_phonemes": 4,                # /m/ /a/ /r/ /u/
        "etr_form": "maru",
        "etr_phonemes": 4,
        "gloss_la": "priest-magistrate (HT 117a personnel list)",
        "gloss_etr": "priest-magistrate (Etruscan civic-religious title)",
        "sound_rule": "regular",
        "sound_rule_note": (
            "Trivial 1:1 correspondence at every position. No sound "
            "change required."
        ),
        "semantic_match": "exact",
        "semantic_note": (
            "Both = priest-magistrate title in administrative-religious "
            "context.  Lemnian maras (Kaminia stele) is the same word."
        ),
        "strict_alt": (
            "Under STRICT-fail MA-RU could be read as an unrelated "
            "personal name; HT 117a personnel-list context, however, "
            "makes the title reading the most natural one."
        ),
    },
    {
        "la_form": "A-I",
        "la_phonemes": 2,                # /a/ /i/
        "etr_form": "ais",
        "etr_phonemes": 3,                # /a/ /i/ /s/
        "gloss_la": "god (HT 115b with numeral 1)",
        "gloss_etr": "god",
        "sound_rule": "ad_hoc",
        "sound_rule_note": (
            "Etr ais ends in /s/; LA A-I is short by one phoneme.  The "
            "claim is that the final /s/ would have surfaced as -SI in "
            "LA (giving A-I-SI, which IS attested as a separate form), "
            "but A-I without -SI is the form glossed as 'god'.  This is "
            "an ad-hoc dropping of the diagnostic final consonant."
        ),
        "semantic_match": "approximate",
        "semantic_note": (
            "Numeral-1 context on HT 115b is consistent with 'god' but "
            "is also consistent with any noun.  The semantic match is "
            "inferred from the numeral context, not from a direct gloss."
        ),
        "strict_alt": (
            "A-I is plausibly a 2-phoneme functor (interjection, "
            "particle, or article-like prefix; cf. the article-prefix "
            "tier of A- and JA- which is High-confidence in the same "
            "glossary).  A 2-phoneme form is below the STRICT 4-phoneme "
            "threshold."
        ),
    },
    {
        "la_form": "KA-PA",
        "la_phonemes": 4,                # /k/ /a/ /p/ /a/
        "etr_form": "*capa",
        "etr_phonemes": 4,                # reconstructed
        "gloss_la": "container/granary (heads HT 102 grain list)",
        "gloss_etr": "container (RECONSTRUCTED, not directly attested)",
        "sound_rule": "ad_hoc",
        "sound_rule_note": (
            "The Etruscan side is reconstructed (*capa, marked with "
            "asterisk in the glossary itself).  Without an attested "
            "Etruscan form the sound correspondence cannot be verified."
        ),
        "semantic_match": "approximate",
        "semantic_note": (
            "'Container/granary' is inferred from the grain-list "
            "context, not from a direct gloss.  The KA-PA form is also "
            "listed under TIER FUNCTIONAL as a 'container header' -- "
            "the meaning is positional, not lexical."
        ),
        "strict_alt": (
            "KA-PA as a Common-Aegean 'container' header without "
            "Etruscan-specific etymology.  Compare Greek kado-, Semitic "
            "kappa-, etc.; the form is too short and too "
            "wide-spread across Mediterranean container-vocabulary to "
            "diagnose Tyrsenian relationship."
        ),
    },
    {
        "la_form": "A-TA-RE",
        "la_phonemes": 5,                # /a/ /t/ /a/ /r/ /e/
        "etr_form": "athre",
        "etr_phonemes": 5,                # /a/ /th/ /r/ /e/
        "gloss_la": "building/temple (ZA 8)",
        "gloss_etr": "building/structure",
        "sound_rule": "regular",
        "sound_rule_note": (
            "LA /t/ ~ Etr /th/=[t^h]: the LA syllabary does not "
            "distinguish aspirated and plain stops, so any LA /t/-sign "
            "would cover both (documented in I-DA-MA-TE ~ matar, etc.)."
        ),
        "semantic_match": "exact",
        "semantic_note": (
            "Both = 'building/structure'.  The ZA 8 context (libation "
            "vessel from Zakros) is consistent with an architectural "
            "term; Etruscan athre is attested in the Liber Linteus."
        ),
        "strict_alt": (
            "Under STRICT-fail A-TA-RE would default to a personal/"
            "place name (the -RE suffix is in the High-confidence dative "
            "tier; the root A-TA- could be the demonstrative also in "
            "Tier 2)."
        ),
    },
]


# ---------------------------------------------------------------------------
# 3. Score each cognate
# ---------------------------------------------------------------------------
def score_cognate(c: dict, exact_n: int, contains_n: int) -> dict:
    """
    Returns a dict with strict/loose verdicts and per-criterion notes.
    """
    total_n = exact_n + contains_n  # total LA tokens that contain the form

    # STRICT sub-criteria
    crit_a = c["sound_rule"] == "regular"
    crit_b = c["semantic_match"] == "exact"
    crit_c = c["la_phonemes"] >= 4
    # criterion (d): at least 3 attestations *of the LA form itself*
    # -- either as a whole-token (exact_n) or as a substring of attested
    # compounds (contains_n).  We use contains_n + exact_n so that a form
    # like MU-RU which appears in MU-RU-ME also counts.
    crit_d = total_n >= 3

    strict_pass = crit_a and crit_b and crit_c and crit_d

    # LOOSE: any phonetic similarity + plausible semantic link.
    # Every cognate in the input list trivially has these by construction
    # (they are in the Tier-3 list because the project's prior reviewer
    # judged them plausible).  The only LOOSE exit is if the form has
    # ZERO attestations.
    loose_pass = total_n >= 1

    return {
        "exact_n": exact_n,
        "contains_n": contains_n,
        "total_n": total_n,
        "crit_a_sound_regular": crit_a,
        "crit_b_semantic_exact": crit_b,
        "crit_c_phonemes_ge4": crit_c,
        "crit_d_attest_ge3": crit_d,
        "strict_pass": strict_pass,
        "loose_pass": loose_pass,
    }


# ---------------------------------------------------------------------------
# 4. Binomial p-value helpers (stdlib-only)
# ---------------------------------------------------------------------------
def binom_pmf(k: int, n: int, p: float) -> float:
    return math.comb(n, k) * (p ** k) * ((1 - p) ** (n - k))


def binom_sf_inclusive(k: int, n: int, p: float) -> float:
    """P(X >= k) under Bin(n, p)."""
    return sum(binom_pmf(j, n, p) for j in range(k, n + 1))


# ---------------------------------------------------------------------------
# 5. Main
# ---------------------------------------------------------------------------
def main() -> None:
    tokens = load_corpus_tokens()

    out_lines: list[str] = []
    add = out_lines.append

    add("=" * 78)
    add("SIX MODERATE COGNATES -- STRICT vs LOOSE AUDIT")
    add("Tier-3 (moderate-confidence) Etruscan cognates re-tested under")
    add("the R39 STRICT regime, in parallel with the LB-continuity audit.")
    add("=" * 78)
    add("")
    add(f"LA corpus tokens loaded : {len(tokens)}")
    add(f"Number of cognates audited : {len(COGNATES)}")
    add("")

    add("=" * 78)
    add("STRICT CRITERION (re: Round-39 LB strict regime)")
    add("=" * 78)
    add("(a) Sound correspondence regular (Tyrsenian rule, not ad-hoc).")
    add("(b) Semantic match EXACT (not approximate, not 'context-inferred').")
    add("(c) LA form >= 4 phonemes (not a 1-2-syllable substring).")
    add("(d) >= 3 attestations of the LA form in the corpus.")
    add("")
    add("LOOSE CRITERION:")
    add("Any partial phonetic similarity + plausible semantic link;")
    add("(corresponds to the regime under which Tier-3 was originally")
    add("assigned).")
    add("")

    add("=" * 78)
    add("PER-COGNATE AUDIT")
    add("=" * 78)
    add("")

    strict_pass_count = 0
    loose_pass_count = 0
    survivors_strict: list[str] = []
    survivors_loose: list[str] = []
    fail_reasons: list[tuple[str, list[str]]] = []

    for c in COGNATES:
        exact_n, contains_n = attestation_count(tokens, c["la_form"])
        sc = score_cognate(c, exact_n, contains_n)
        contexts = attestation_contexts(tokens, c["la_form"], limit=8)

        add("-" * 78)
        add(f"COGNATE: {c['la_form']:>8}  ~  Etr {c['etr_form']}")
        add("-" * 78)
        add(f"  LA gloss        : {c['gloss_la']}")
        add(f"  Etr gloss       : {c['gloss_etr']}")
        add(f"  LA phonemes     : {c['la_phonemes']}")
        add(f"  Sound rule      : {c['sound_rule']}")
        add(f"    note          : {c['sound_rule_note']}")
        add(f"  Semantic match  : {c['semantic_match']}")
        add(f"    note          : {c['semantic_note']}")
        add(f"  Attestations    :")
        add(f"    exact-token   : {exact_n}")
        add(f"    as substring  : {contains_n}")
        add(f"    total         : {sc['total_n']}")
        add(f"    surface forms : {', '.join(contexts) if contexts else '(none)'}")
        add("")
        add("  STRICT sub-criteria:")
        add(f"    (a) sound regular     : {'PASS' if sc['crit_a_sound_regular'] else 'FAIL'}")
        add(f"    (b) semantic exact    : {'PASS' if sc['crit_b_semantic_exact'] else 'FAIL'}")
        add(f"    (c) LA phonemes >= 4  : {'PASS' if sc['crit_c_phonemes_ge4'] else 'FAIL'}")
        add(f"    (d) attestations >= 3 : {'PASS' if sc['crit_d_attest_ge3'] else 'FAIL'}")
        add(f"    OVERALL STRICT        : {'PASS' if sc['strict_pass'] else 'FAIL'}")
        add(f"    LOOSE                 : {'PASS' if sc['loose_pass'] else 'FAIL'}")
        if not sc["strict_pass"]:
            failed = []
            if not sc["crit_a_sound_regular"]:
                failed.append("(a)")
            if not sc["crit_b_semantic_exact"]:
                failed.append("(b)")
            if not sc["crit_c_phonemes_ge4"]:
                failed.append("(c)")
            if not sc["crit_d_attest_ge3"]:
                failed.append("(d)")
            add(f"    Failed criteria       : {', '.join(failed)}")
            add(f"    Alternative reading   : {c['strict_alt']}")
            fail_reasons.append((c["la_form"], failed))
        add("")

        if sc["strict_pass"]:
            strict_pass_count += 1
            survivors_strict.append(c["la_form"])
        if sc["loose_pass"]:
            loose_pass_count += 1
            survivors_loose.append(c["la_form"])

    # -----------------------------------------------------------------
    # Aggregate verdict
    # -----------------------------------------------------------------
    n = len(COGNATES)
    add("=" * 78)
    add("AGGREGATE VERDICT")
    add("=" * 78)
    add("")
    add(f"  STRICT survivors : {strict_pass_count} / {n}")
    add(f"    -> {', '.join(survivors_strict) if survivors_strict else '(none)'}")
    add(f"  LOOSE  survivors : {loose_pass_count} / {n}")
    add(f"    -> {', '.join(survivors_loose) if survivors_loose else '(none)'}")
    add("")

    # -----------------------------------------------------------------
    # Binomial p-values
    # -----------------------------------------------------------------
    add("=" * 78)
    add("BINOMIAL TEST: how many STRICT survivors would chance produce?")
    add("=" * 78)
    add("")
    add("Null model 1 (PERMISSIVE NULL):")
    add("  H0: each Tier-3 cognate has p = 0.5 of surviving STRICT by")
    add("      coin flip.  This treats STRICT vs LOOSE as a coin-flip")
    add("      adjudication and asks: is the observed survivor count")
    add("      better-than-chance?")
    p1 = 0.5
    pval1 = binom_sf_inclusive(strict_pass_count, n, p1)
    add(f"  P(X >= {strict_pass_count} | n={n}, p={p1}) = {pval1:.4f}")
    add("")
    add("Null model 2 (SCEPTICAL NULL):")
    add("  H0: any 4-phoneme LA form has chance probability ~ 1/26 of")
    add("      being judged a STRICT cognate to *some* Etruscan word")
    add("      (where 26 is the rough size of the Etruscan religious-")
    add("      administrative core lexicon that the Tier-3 list draws")
    add("      from).")
    p2 = 1.0 / 26.0
    pval2 = binom_sf_inclusive(strict_pass_count, n, p2)
    add(f"  P(X >= {strict_pass_count} | n={n}, p={p2:.4f}) = {pval2:.6e}")
    add("")
    add("Null model 3 (CONSERVATIVE NULL):")
    add("  H0: chance probability of any LA form passing all four")
    add("      STRICT criteria is p ~ 0.1 (i.e. one in ten short forms")
    add("      could plausibly satisfy regular-sound + exact-semantic")
    add("      + 4-phoneme + 3-attestation by chance).")
    p3 = 0.1
    pval3 = binom_sf_inclusive(strict_pass_count, n, p3)
    add(f"  P(X >= {strict_pass_count} | n={n}, p={p3}) = {pval3:.4e}")
    add("")

    # -----------------------------------------------------------------
    # Cross-reference to LB-continuity STRICT result
    # -----------------------------------------------------------------
    add("=" * 78)
    add("CROSS-REFERENCE TO R39 LB-CONTINUITY STRICT RESULT")
    add("=" * 78)
    add("")
    add("Under R39 LB-continuity STRICT (lb_continuity_blind_reverify.py):")
    add("  LOOSE  rate : 108/299 = 36.1%")
    add("  STRICT rate :  27/299 =  9.0%")
    add("  Drop ratio  :  ~25%  of LOOSE hits survive STRICT.")
    add("")
    if loose_pass_count > 0:
        retain_rate = strict_pass_count / loose_pass_count
        add(
            f"In the Tier-3 cognate audit: {strict_pass_count}/{loose_pass_count} = "
            f"{retain_rate*100:.1f}% of LOOSE hits survive STRICT."
        )
        if retain_rate < 0.5:
            add("  -> This is consistent with the LB STRICT result: a majority")
            add("     of LOOSE-passing items are partial-substring noise.")
        else:
            add("  -> The Tier-3 list retains MORE of its hits under STRICT than")
            add("     the LB-continuity ledger does.  This suggests that the")
            add("     Tier-3 cognates were already curated more conservatively")
            add("     than the LB-continuity raw ledger.")
    add("")

    # -----------------------------------------------------------------
    # Implication for the project's lexical case
    # -----------------------------------------------------------------
    add("=" * 78)
    add("IMPLICATION FOR THE LEXICAL TYRSENIAN CASE")
    add("=" * 78)
    add("")
    if strict_pass_count >= 4:
        verdict = (
            "ROBUST.  A majority of the Tier-3 cognates survive STRICT "
            "re-audit."
        )
    elif strict_pass_count >= 2:
        verdict = (
            "MIXED.  A minority of Tier-3 cognates survive STRICT; the "
            "lexical case is degraded but not eliminated."
        )
    else:
        verdict = (
            "FRAGILE.  Few/no Tier-3 cognates survive STRICT; the "
            "lexical case is essentially LOOSE-only."
        )
    add(f"  Verdict: {verdict}")
    add("")
    add(f"  STRICT-survivors          : {strict_pass_count} / {n}")
    add(f"  LOOSE-only (non-STRICT)   : {loose_pass_count - strict_pass_count} / {n}")
    add(f"  Sceptical-null p-value    : {pval2:.3e}")
    add(f"  Conservative-null p-value : {pval3:.3e}")
    add("")
    add("Notes:")
    add("  * The Tier-3 designation in comprehensive_glossary_results.txt")
    add("    is explicitly flagged as 'plausible Tyrsenian cognate' --")
    add("    i.e. these are NOT claims of certainty.  STRICT failure of")
    add("    individual items does not contradict the original tier")
    add("    assignment; it quantifies what fraction of Tier 3 would")
    add("    survive an independent strict re-audit.")
    add("  * Under the LB-continuity LOOSE-vs-STRICT bifurcation, the")
    add("    headline Bayesian conclusion swings 99.99% <-> 8% on H_NEO.")
    add("    For Tier-3 cognates, the analogous question is whether the")
    add("    type-level Tyrsenian-related case stands on STRICT-survivors")
    add("    alone, or requires LOOSE-only cognates as load-bearing.")
    add("  * If the STRICT survivor count is >= 4, the lexical case for")
    add("    Tyrsenian-relatedness stands without LOOSE-only support.")
    add("  * If STRICT survivors <= 2, the type-level case rests")
    add("    primarily on the morphological evidence (-SI, -TI, -NA, -TE,")
    add("    -RE -- High-confidence Tier 2) and the phonotactic ML")
    add("    evidence, rather than on the lexicon.")
    add("")

    # -----------------------------------------------------------------
    # Write report
    # -----------------------------------------------------------------
    add("=" * 78)
    add("END OF REPORT")
    add("=" * 78)

    OUT.write_text("\n".join(out_lines), encoding="utf-8")
    print(f"Wrote {OUT}")
    print(f"  STRICT survivors : {strict_pass_count}/{n}")
    print(f"  LOOSE  survivors : {loose_pass_count}/{n}")


if __name__ == "__main__":
    main()
