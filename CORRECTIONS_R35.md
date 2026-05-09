# Round 35 Corrections

This round audited three load-bearing claims with adversarial rigour. Two
were refuted, one remains an open weakness, and one verb-paradigm reading
required a typological correction. All four results have been folded back
into the project's calibrated state.

## 1. Sign *118 polyvalence claim — REFUTED

**Round 33 claim:** Sign *118 was unusually polyvalent across metrological
and ritual contexts in a way that current syllabary readings could not
explain.

**Round 35 audit (`analysis/sign_polyvalence_audit.py`):** Of 113 signs
attested >= 5 times, *zero* are statistically polyvalent at BH-FDR q < 0.05.
Sign *118 itself ranks 87 out of 113 by Shannon entropy (H = 0.516 bits;
mean across all signs = 0.990; max possible = 2.807). Bootstrap-null
p = 1.000. Sign *118 is *more specific* than the typical syllabogram, not
less.

**Implication:** The Round 33 *118 paragraph in MONOGRAPH.md must be read
as a hypothesis that did not survive its own follow-up audit. Removed
from active claim list.

## 2. Pre-Greek phonotactic substrate signal — ABSENT at corpus scale

**Predicted by H_NEO:** If H_NEO (Anatolian-Aegean Neolithic substrate) is
correct, Linear A vocabulary should carry Beekes' Pre-Greek phonotactic
markers above chance.

**Round 35 blind test (`analysis/pregreek_blind_test.py`):** 12 markers
encoded from Beekes 2014. Two null distributions, 10,000 permutations
each. Aggregate per-word marker test:

| Threshold | Random-string null p | Shuffled-corpus null p |
|---|---|---|
| >= 1 marker | 1.000 | 1.000 |
| >= 2 markers | 0.588 | 0.927 |
| >= 3 markers | 0.134 | 0.261 |
| Mean #markers | 0.332 | 0.328 |

**Implication:** No statistically significant Pre-Greek phonotactic signal
in Linear A at p < 0.05 over either null. The lexical lever predicted by
H_NEO is not cashing out at corpus scale.

**Honest weakening of H_NEO:** the morphological/typological case (Round 29
ML revalidation, Etruscan rank-1 across 7 methods) is unaffected. But the
*lexical* prediction failed. The Round 31 final Bayesian (P(H_NEO) = 99.09%)
was conditioned on a Pre-Greek prior that this test now refutes. A
conservative posterior, with Pre-Greek lexical evidence dropped, falls into
the 90-95% range rather than 99%. Updated in FINDINGS.md.

The Tyrsenian-typological / Pre-Greek-lexical combination remains the
working hypothesis, but it stands now on the typological evidence alone.

## 3. Numeral lexicon weakness — CONFIRMED, cannot be downgraded

**Round 35 audit (`analysis/numeral_lexicon_audit.py`):** 47 candidate
words tested. Triple filter: (a) BH-FDR q < 0.05 in numeric-cluster
co-occurrence chi-square, (b) not previously explained as commodity / place
/ name, (c) match Tyrsenian / Anatolian / Hurrian numeral phonological
template. Survivors: **0**.

**Conclusion:** Either Linear A scribes never spelled out integers in the
preserved administrative corpus (parallel to Linear B practice), or
numeral words exist but are too rare/obscured to surface above multiple-
testing noise, or the comparative templates we tested are wrong for
Minoan. The weakness stays on the list.

## 4. Verb paradigm reading — REFINED

**Round 26 claim:** U-NA-(RU-)KA-NA- is a verb root with 9 inflected
forms.

**Round 35 audit (`analysis/verb_paradigm_full.py`):** Bare `KA-NA`
appears on Hagia Triada admin tablets (HT 23a, HT 123+124b) next to
`CYP` (cyperus) and `KU-RO 20` totals — i.e. as a *noun* in inventory
context. The libation-formula occurrences are deverbal-nominal predicates,
not finite verbs. The "verb paradigm" framing was partly historiographical;
the stem is fundamentally nominal ("offering / rite / sacred-portion")
with predicative use in formulae.

**Implication:** MINOAN_GRAMMAR.md and FINDINGS.md updated to describe
KA-NA as a nominal stem with predicative function rather than a finite
verb with 9 inflected forms.

## Net effect on the case

The three lossy revisions move the project's posterior in the conservative
direction without flipping the modal hypothesis. Tyrsenian-typological
similarity, Anatolian-Aegean Neolithic substrate plausibility, aDNA
continuity, Eteocretan as sister-not-descendant, and Linear A -> Linear B
sign continuity (BF = 274,770) are all undisturbed. What is removed is
one over-confident sign-polyvalence claim and one too-strong lexical
sub-prediction.

This is the correct direction of revision: every project that runs long
enough accumulates a debt of half-tested claims; rounds like this one
exist to pay that debt down before peer review.

## Files added / modified this round

- `analysis/sign_polyvalence_audit.py` + `_results.txt`
- `analysis/pregreek_blind_test.py` + `_results.txt`
- `analysis/numeral_lexicon_audit.py` + `_results.txt`
- `analysis/verb_paradigm_full.py` + `_results.txt`
- `analysis/build_publication_figures.py` + `_results.txt`
- `figures/fig_posterior.png`, `fig_bayes_factors.png`,
  `fig_lb_continuity.png`, `fig_ml_methods.png`,
  `fig_corpus_distribution.png`, `fig_falsifiability.png`,
  `fig_glossary_confidence.png`, `fig_evidence_summary.png`
- `CORRECTIONS_R35.md` (this file)
