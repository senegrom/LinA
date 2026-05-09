# Round 40: Methodological Contingency

The R39-aware Bayesian synthesis (`analysis/bayesian_synthesis_r39.py`,
`analysis/bayesian_synthesis_r39_results.txt`) folds the Round 28 LA->LB
continuity finding (Bayes factor 274,770) directly into the 25-evidence
formal ledger and re-audits it under the Round 36 strict-vs-loose
re-verification (`analysis/lb_continuity_blind_reverify.py`). The headline
of the project is now **methodologically contingent** on a single
adjudication that was not previously disclosed: what counts as a "continuity
hit" in the LA->LB sign-form audit.

## Summary

Under **LOOSE continuity** (the Round 28 default; counts DIRECT, DRIFT, and
PARTIAL substring matches, e.g. accepting "U-PA-RA-KI-RI-JO" -> "U-PA"):

  P(H_NEO | E) = 99.99%, modal H_NEO.

Under **STRICT continuity** (DIRECT + DRIFT only; drops noisy partial
substring matches): the lower-bound LB Bayes factor flips direction. The
adjusted ledger reads:

  P(H_NEO | E) = 8.12%, modal H_TYR (Tyrsenian-areal) at 91.64%.

The choice between H_NEO and H_TYR therefore depends on a methodological
judgment about what counts as a continuity hit. This is not a parametric
uncertainty; it is a hypothesis-decisive bifurcation at the level of
input coding.

## The matrix

| Scenario                           | P(H_NEO) | P(H_TYR) | LB log-LR (nats) | Modal |
|------------------------------------|----------|----------|------------------|-------|
| R31 ORIGINAL (no LB folded)        | 99.09%   | 0.91%    | 0.0              | H_NEO |
| R39 LOOSE WEAKEST  (LB BF=100)     | 99.98%   | 0.01%    | +4.6             | H_NEO |
| R39 LOOSE MIDLINE  (LB BF=1000)    | 99.99%   | 0.00%    | +6.9             | H_NEO |
| R39 LOOSE STRONGEST (LB BF=10000)  | 99.99%   | 0.00%    | +9.2             | H_NEO |
| **R39 STRICT-FLIP (LB BF=1/1000)** | **8.12%**| **91.64%**| **-6.7**        | **H_TYR** |

The four LOOSE rows saturate near 100% and are insensitive to the chosen
LB magnitude in the empirical range [10^2, 10^4]. The single STRICT row
collapses the H_NEO posterior by an order of magnitude.

## What survives under both regimes

These results are unaffected by the LOOSE / STRICT choice:

- Hurrian REJECTED (P approximately 0% under either regime).
- Semitic REJECTED.
- Indo-European / Anatolian REJECTED.
- Genetic Tyrsenian REJECTED (sound-correspondence test fails under both).
- Hattic-genetic REJECTED on WALS Feature 26A.
- The administrative-arithmetic decipherment (KU-RO, KI-RO,
  PO-TO-KU-RO, tablet template, decimal+sexagesimal metrology).
- The 7-method ML phonotactic placement (Etruscan rank-1 mean rank 3.29
  across 7 methods).
- Place-name identifications confirmed by Egyptian Keftiu sources
  (Knossos = KU-NI-SU, Phaistos = PA-I-TO, Setoia = SE-TO-I-JA).
- The "preserve names, replace administration" structural pattern
  (toponyms 46%, theonyms 47%, admin 12%) is a corpus fact regardless
  of which Bayesian framing is correct.
- aDNA continuity from Anatolian Neolithic farmers to Bronze Age
  Cretans (Hofmanova 2016, Lazaridis 2017, Mathieson 2018).

The credible set across the LOOSE/STRICT regimes is therefore
**{H_NEO, H_TYR}**, both Tyrsenian-flavoured at the type level, both
non-IE / non-Semitic / non-Hurrian.

## What changes under each regime

**Under LOOSE.** The deeper-time H_NEO framing wins decisively. Linear A
is read as the last direct epigraphic witness of an Anatolian-Aegean
Neolithic substrate language family, with Tyrsenian, Pre-Greek,
Pre-Hattic, Old European, and Vasconic as collateral branches at
sub-diagnostic depth. The LA->LB continuity is treated as a
morphology-and-onomastics signal preserved across the Mycenaean takeover.

**Under STRICT.** The Bronze-Age areal-Sprachbund H_TYR framing wins.
Linear A participates in a Mediterranean Bronze-Age Sprachbund of
Tyrsenian phonotactic and morphological type, but the deeper-time
substrate framing is not supported once partial-match noise is removed
from the LB continuity ledger. The "preserve names, replace admin"
pattern still holds as a corpus fact, but its Bayesian weight against
the Mycenaean-replacement alternative collapses, and the typological
case for H_TYR no longer needs the Neolithic-substrate framing to
explain the residue.

## The credible set, now

Until the LOOSE/STRICT adjudication is itself adjudicated by an
independent epigraphic standard, the project's honest credible set is:

  P(H_NEO | E) in [8%, 100%], headline-undefined.
  P(H_TYR | E) in [0%, 92%].
  Credible-set modal hypotheses: **{H_NEO, H_TYR}**.

This is wider than any single-number headline can carry. The previous
project headlines — Round 31's 99.09%, Round 35's 90-95% conservative,
Round 39's 99.99% midline — were all conditioned implicitly on LOOSE
continuity coding. None survives the disclosure of the STRICT
alternative as a principled methodological choice.

## Recommendations going forward

1. **Drop the single-number headline.** The H_NEO 99.99% / 8.12% range
   cannot be honestly compressed to a one-figure summary. Report the
   matrix.

2. **Disclose the LOOSE/STRICT choice explicitly** wherever the
   posterior is cited. This includes README.md, FINDINGS.md,
   PEER_REVIEW_BRIEF.md, MONOGRAPH.md, WHITE_PAPER_v3.md, and the
   dashboard.

3. **Frame the headline as a credible set, not a point estimate.**
   "H_NEO is the favoured hypothesis under LOOSE continuity (P=99.99%);
   H_TYR under STRICT (P=91.64%); the credible set is {H_NEO, H_TYR}."

4. **Treat the LOOSE/STRICT adjudication as a future work item.** It
   should be answered by an external epigraphic standard, not by the
   project's own discretion. The most natural test would be to apply
   both regimes to a known-control case (e.g. Linear B -> Iron Age
   Greek toponym retention) and see which regime better recovers the
   ground truth. Until that test is run, both regimes are admissible.

5. **Preserve the type-level claim.** Under either regime, Linear A is
   not Indo-European, Semitic, or Hurrian; it is Tyrsenian-typed at
   high confidence; the administrative-arithmetic content is
   substantially deciphered. The contingency is over the deep-time
   framing, not over the type-level reading.

## Files added / modified this round

- `analysis/bayesian_synthesis_r39.py` (R39-aware sensitivity matrix).
- `analysis/bayesian_synthesis_r39_results.txt`.
- `analysis/lb_continuity_blind_reverify.py` (R36 strict re-verification).
- `analysis/lb_continuity_blind_reverify_results.txt`.
- `CONTINGENCY_R39.md` (this file).
- Round 40 caveat paragraphs added to FINDINGS.md, PEER_REVIEW_BRIEF.md,
  MONOGRAPH.md, WHITE_PAPER_v3.md, README.md, and dashboard_v3.html.
