# R745: the synopsis on computed quantities (registration)

> **Registered before the script has run a source on the current corpus or opened a run of one.** This document fixes
> R745's design: what is read for each of R712's thirty claims, the criterion, how a label by rule and a Monte Carlo
> p at its line are handled, the statuses, the verdict, and what is reported beside them. The script that runs it
> (`analysis/r745_synopsis_on_computed_quantities.py`) implements this document; where they differ, this document
> governs. The two are committed together with the round's test, and neither is edited after that commit (the
> round's test pins the text of both).
>
> **The round is not blind, and its verdict is known.** R712's committed report holds a value on the current corpus
> for nearly every quantity that R712 reads; its diagnostics D1 to D8, R742's examination and R743's adoption report
> hold more; and R744's registered verdict decides C16. With C16 failing, the verdict here is SYNOPSIS_REVISED
> whatever the run finds. What the run can still decide is the status of each other claim. "Already seen" below
> lists, claim by claim, what is known and what the lead expects.

## Why

R712 (`analysis/r712_synopsis_recheck.py`; §12 of `docs/REEVALUATION_2026_09.md`) rechecks thirty claims of the
whole-corpus synopsis. For each claim it runs the source round again on the frozen baseline and on the current
corpus, reads fixed patterns in the results text, and applies a criterion. On the current corpus (the layer as R743
left it) its committed report says SYNOPSIS_REVISED: 18 claims hold, 7 hold with a value moved, C10, C16 and C22
fail, C21 is not reproduced and C28's source does not run.

R742 examined, post hoc, what R712's patterns read (§38). Its finding, in its words: "Baseline constants: C13 (the
228), C10 and C11 (1,237 types and 3,591 tokens as denominators), C14 (the same two). A literal line: C12. Literal
labels: C05, C07, C08 and C09 (R489's summary table), C06's C and label, C20's verdict (R522) and C24's (R558):
R712's check that every verdict label is unchanged cannot fail for these seven claims." For C17, C19, C21 and C27
the examination had read the printing line and not the computation behind it.

The design phase of this round traced every quantity of the thirty claims into its source script: the printing
statement, where the value comes from, the rule of a label, the random numbers. Beyond R742's list it found:

- **Patterns that cannot see the other outcome.** C21, C27, C28 and C29 are labels by rule, and on the other branch
  the source prints a text that R712's pattern does not match (r520:1236, r507:624, r564:1388, r565:1598 and 1604).
  R712 would see a missing quantity there, not a changed label. C21's pattern also breaks on a word-wrapped line:
  that is why R712 reports C21 as not reproduced.
- **A pattern that reads another block.** C17's pattern runs from the header of the certified block to the first p
  after it. A block without pairs prints NON-TESTABLE and no p (r538:880-881): the pattern would then read the next
  block's p.
- **A label read together with its p.** C30's four quantities are the verdict word with its p in one string: a p
  that moves within PASS would count as a changed label.
- **Monte Carlo p values at a line.** A p of a few thousand replicates decides a criterion (C01, C17, C23) or a
  label (C19, C21, C28, C29, C30). R712 has no rule for a p that lies at its line.

The user's decision. The lead's question 3 of 2026-12-05, as the lead's record of the questions has it: "A registered
successor to the claims check that reads computed quantities only, and a separate design for the diachronic question
(strata by date rather than by site, with a positive control)? I recommend yes, as the next analysis round." The
user's answer of 2026-12-06, verbatim: "2-6: yes each". The lead took the two halves as two rounds. R744 was the
design for the diachronic question (§40). This is the successor to the claims check.

## What "computed" means here, and what the round does not do

A quantity is **computed** if the source script derives it, in the run, from the corpus that it reads, and prints
it. It is a **literal** if the script prints it whatever it reads; it **rests on a baseline constant** if a count of
the frozen baseline is written into the script and enters it (a denominator, a core size); a label is
**unconditional** if no branch of the script can print another one, and **by rule** if a rule on computed numbers
chooses it.

The round re-reads the programme's own statistics. It makes no new measurement of Linear A, and it validates no
source's instrument: a claim that holds here is a claim whose source gives the same answer on the current corpus,
by the source's own statistic (for C16 by R744's; for C22 by R525's tests under R733's parser). Lexicons and method
parameters that a source hard-codes are not examined. No source is edited (r564, which does not run on the current
corpus, is not repaired).

The claims and R712's criteria are kept: the round changes what is read, not what is asked. Five things go beyond
that, and each is said where it stands: C20 and C24 get a criterion on the computed tests, where R712's was `True`
on an unconditional label; C16 is read from another round's instrument and strata (R744); C22 from R525's tests
under another parser, with R733's seeds and band; C13 gets a second reading, and C10 and C11 a bound, for the words
that the layer writes with a lost sign; and the labels of C05 to C09, which are now computed ones, bring the lines
of their own rules with them.

## Inputs (pinned; the run stops on a mismatch)

- The frozen baseline, sha256 `630abcd0b8aff0c1d36a5cdea92b475f906ff448bd6573292aa10d172f805bb4`, and the current
  corpus, the layer as R743 left it, sha256 `2a2a7e7590348bfd26785b1a6743dab1b7b58b2b885f8559da6872065e8e5208`.
- This document; R712's script (its claims, patterns, criteria, tolerances, sandbox and run cache are used as they
  are); R733's script (C22; it runs R525's code from a git object whose hash it holds itself, not from the working
  tree); R742's script (the notation words); the 21 source scripts and their 21 committed results files; R712's
  committed report (its statuses stand beside this round's) and its table of the synopsis's null claims (their
  positive controls); R744's committed report (C16).
- Three files that the sources import or read beside the corpus: `analysis/r490_decipherment_scorecard.py`, which
  r559 and r572 import and which gives every tier behind C10 to C15; `analysis/r476_document_genre_typology.py`,
  which r490 imports; `data/lineara.xyz/ideograms.js`, which r565 reads (r490 names it too, in a part that no source
  calls). R712's run key holds a source's own text and the corpus, not these three, so a cached run would not notice
  a change of them; their last commits (the two scripts: 2026-06-02; the list: 2026-04-12) are older than R712.
- The script holds a hash of each text; of the sources, of their results files and of the three files one hash
  over each group.
- 163 lines of the source scripts, word for word (`SOURCE_LINES` in the script): the printing statements, rules,
  constants and numbers of replicates that this document cites. They are checked before anything is read, in every
  mode.

## How a claim is read

1. **Three readings.** Each registered quantity is read from the committed results file of the source, from a rerun
   of the source on the baseline, and from a run on the current corpus. The runs are R712's: a fresh interpreter
   under `PYTHONHASHSEED=0`, with the source's reads of the frozen baseline redirected to the corpus under test, and
   R712's run cache. No source reads another source's output (the run stops if one does).
2. **Every pattern matches as often as registered.** A pattern must match exactly once in the text, or exactly the
   registered number of times where the source prints the line in several blocks (C02: three, the first is the RAW
   by-tablet block; C26: two, the first is the Haghia Triada side; a guard checks which block stands first). A
   pattern that matches more or less often gives no quantity, and a number that the source prints as `nan` is no
   quantity either.
3. **The committed file must be readable.** If a registered quantity cannot be read from a committed results file,
   or the rule applied again does not give the committed label, or the committed run does not meet the criterion
   clear of its lines (rule 6), the script stops: the design would be wrong.
4. **Reproduction.** The baseline rerun must give every registered quantity, every number of a rule and everything
   else read as the committed file has it. One exception is registered: C21's p_br depends on the order of a set of
   strings (r520:389, 897), so on the hash seed, which the committed file does not record; it must lie within
   3 * sqrt(2 * p * (1 - p) / 2000) + 0.0005 of the committed value. Otherwise the claim is NOT_REPRODUCED.
5. **A label by rule is checked against its rule.** Where a source chooses a label by a rule on printed numbers (the
   verdicts of C05 to C09, the labels of C19, C21, C28, C29 and C30, the tokens that C20's T3 flags), the script
   reads the label by a pattern that sees every branch, reads the numbers that the rule reads, and applies the rule
   again. If the rule does not give the printed label, the claim is NOT_COMPUTABLE: the reading cannot be trusted.
   A number that is printed exactly at a line of its rule may be moved by half a unit of its last printed digit
   (one number at a time) before the two are said to disagree. C27's row has no rule applied again: its status is
   read by a pattern that sees every status.
6. **Monte Carlo p values at their lines.** Every Monte Carlo p that enters a criterion or a label rule has an
   interval: the Wilson score interval at z = 3 of the p read as a proportion of the source's number of replicates
   (its two ends are the proportions from which the printed p lies three of their own standard errors). The p
   values of a claim are tried together: each at the lower end of its interval, as printed, and at the upper end, in
   every combination, the rule and the criterion applied again each time. If the claim is met in one combination
   and not in another, it is ON_THE_LINE. A claim is **met** when its criterion holds and its labels are the
   committed ones. Where a claim has at most 6 Monte Carlo p values, all are tried together. Where it has more
   (C19: eighteen; C20: one for each row of T3's table that is not an artifact), those that matter are: a p
   matters if replacing it by one of its two ends changes a quantity of the claim, the others standing as printed
   or one other p that matters standing at one of its ends (repeated until no further p is found). If more than 10
   matter, the claim is ON_THE_LINE without the count. For C19 and C20 this selection finds every p that can
   change the outcome, because each p turns a label of its own test or token; for a rule in which only two p
   values together change a quantity it would not, and no claim with more than 6 has such a rule. For one p and
   one line the rule is the same as asking whether the p lies within three standard errors, taken at the line, of
   the line. The box of all the ends is wider than any joint region of three standard errors: the rule calls
   ON_THE_LINE more readily than one p at a time would, never FAILS or HOLDS more readily; and the number of
   combinations in which a claim is met is a count, not a probability.
7. **Moved.** A numeric quantity has moved if it differs from the committed value by more than its tolerance
   (R712's tolerance where the quantity is R712's; the table gives each).
8. **The status**, decided in this order:
   - NOT_REPRODUCED: rule 4.
   - NOT_COMPUTABLE: the source does not run on the current corpus, or leaves no results text; or a registered
     quantity, or a number that the claim's rule reads, cannot be read there (rule 2; the guards of C02 and C26 on
     which block stands first belong here); or a number read as a Monte Carlo p does not lie between 0 and 1; or
     the rule applied again does not give what is printed (rule 5); or the evaluation of the claim stops with an
     error.
   - ON_THE_LINE: rule 6.
   - FAILS: the claim is not met. For C20 an unmet criterion gives NOT_DECIDED in its place (below).
   - HOLDS_MOVED: met, and a quantity has moved.
   - HOLDS: met, nothing moved.

   C10, C11 and C13 then get their reading of the notation words, C22 is decided under parser L, and C16 takes its
   status from R744's verdict (the three sections below).

## The claims

The table is printed by the script (`--table`) from its constants and its reading of the committed results files, and
the round's test holds this document to it. Per claim: the criterion; the quantities, each with its tolerance (or
`label`: compared for equality; `text`: enters the criterion as a string; `derived`: computed from the others, not
compared); what an unmet criterion gives; how many Monte Carlo p values are tried and of how many replicates.

```
C01 | C_hoisted >= 0.95 and p <= 0.01 | C_hoisted (tolerance 0.005), C_raw (tolerance 0.005), entries (tolerance 50), p (tolerance 0.001) | unmet: FAILS | Monte Carlo p values tried: 1 of 20000 replicates
C02 | acc >= 95 and acc - random >= 40 | acc (tolerance 1), random (tolerance 2) | unmet: FAILS | Monte Carlo p values tried: none
C03 | closed_pct >= 50 | closed_pct (tolerance 2), testable (tolerance 2), upper_pct (tolerance 2) | unmet: FAILS | Monte Carlo p values tried: none
C04 | (testable - imperfect) / testable >= 0.35 | testable (tolerance 2), imperfect (tolerance 2), exact_pct (derived) | unmet: FAILS | Monte Carlo p values tried: none
C05 | lo > 13.5 | point (tolerance 2), lo (tolerance 3), verdict (label) | unmet: FAILS | Monte Carlo p values tried: none
C06 | C >= 0.95 | C (tolerance 0.02), verdict (label) | unmet: FAILS | Monte Carlo p values tried: none
C07 | lo >= 0.95 | C (tolerance 0.005), lo (tolerance 0.01), verdict (label) | unmet: FAILS | Monte Carlo p values tried: none
C08 | lo > 0 | gap (tolerance 0.05), lo (tolerance 0.05), verdict (label) | unmet: FAILS | Monte Carlo p values tried: none
C09 | Q < 0.30 | Q (tolerance 0.03), verdict (label) | unmet: FAILS | Monte Carlo p values tried: none
C10 | read < 10 and func > 60 | types (tolerance 30), read (tolerance 1), func (tolerance 1), opaque (tolerance 1) | unmet: FAILS | Monte Carlo p values tried: none | the notation words' part is bounded: TURNS_ON_NOTATION unless the corners agree with this
C11 | func > 50 | tokens (tolerance 60), read (tolerance 1), func (tolerance 1), opaque (tolerance 1) | unmet: FAILS | Monte Carlo p values tried: none | the notation words' part is bounded: TURNS_ON_NOTATION unless the corners agree with this
C12 | share > 80 | share (tolerance 1), read_signs_pct (tolerance 1) | unmet: FAILS | Monte Carlo p values tried: none
C13 | residue_pct < 5 | residue (tolerance 10), residue_pct (tolerance 0.2) | unmet: FAILS | Monte Carlo p values tried: none | a second reading, by the notation rule: TURNS_ON_NOTATION where one fails and one does not
C14 | True | ceiling_types_pct (tolerance 1), ceiling_tokens_pct (tolerance 1) | unmet: FAILS | Monte Carlo p values tried: none
C15 | formula_pct >= 90 | formula_pct (tolerance 1) | unmet: FAILS | Monte Carlo p values tried: none
C16 | R744's verdict: FLAT_WITHIN_POWER -> HOLDS; DIFFERENCE_CONFOUNDED -> FAILS; NOT_DECIDABLE -> NOT_DECIDED; INSTRUMENT_FAIL -> NOT_DECIDED
C17 | m0 >= 0.70 and cert_p > 0.05 | m0 (tolerance 0.03), m1 (tolerance 0.03), cert_p (tolerance 0.1) | unmet: FAILS | Monte Carlo p values tried: 1 of 3000 replicates
C18 | family_hits == 0 and marker_bh == 0 | family_hits (tolerance 0), marker_bh (tolerance 0) | unmet: FAILS | Monte Carlo p values tried: none
C19 | True | identity (label), cls (label), height (label) | unmet: FAILS | Monte Carlo p values tried: 18 of 2000 replicates
C20 | t1 == 'ZERO' and new_flagged == '(none)' | t1 (text), new_flagged (text), flagged_count (tolerance 0) | unmet: NOT_DECIDED | Monte Carlo p values tried: 8 of 20000 replicates
C21 | True | label (label) | unmet: FAILS | Monte Carlo p values tried: 1 of 2000 replicates; 1 of 5000 replicates
C22 | True | H1 (label), H2 (label), H3 (label), H4 (label) | unmet: FAILS | Monte Carlo p values tried: none | this is R525's own parser, kept beside; the status is R733's rule under parser L
C23 | J < 0.05 and p <= 0.01 | J (tolerance 0.02), p (tolerance 0.01) | unmet: FAILS | Monte Carlo p values tried: 1 of 2000 replicates
C24 | s1_p > 0.05 and s2_p > 0.05 | s1_obs (tolerance 1), s1_p (tolerance 0.1), s2_obs (tolerance 1), s2_p (tolerance 0.1) | unmet: FAILS | Monte Carlo p values tried: 2 of 2000 replicates
C25 | expected >= 10 and observed <= expected / 5 | expected (tolerance 5), observed (tolerance 1) | unmet: FAILS | Monte Carlo p values tried: none
C26 | rho_claimed >= 0.7 and p_claimed < 0.05 | rho_claimed (tolerance 0.1), p_claimed (tolerance 0.02) | unmet: FAILS | Monte Carlo p values tried: none
C27 | True | status (label), best_value (label) | unmet: FAILS | Monte Carlo p values tried: none
C28 | True | label (label) | unmet: FAILS | Monte Carlo p values tried: 5 of 4000 replicates
C29 | True | label (label) | unmet: FAILS | Monte Carlo p values tried: 4 of 4000 replicates
C30 | True | KU (label), KA (label), RO (label), ZE (label) | unmet: FAILS | Monte Carlo p values tried: 4 of 2000 replicates
```

How each claim is read against R712:

- C01: as R712
- C02: as R712 (the first block: RAW slot sequences, by tablet)
- C03: as R712
- C04: as R712
- C05: R712's numbers; the label is target 1's own computed verdict, not the summary's literal, with the interval that
  its rule reads
- C06: the computed C of target 2 and its computed verdict, not the summary's literal 1.000 and label
- C07: R712's numbers; the label is target 3's own computed verdict, with the interval that its rule reads
- C08: R712's numbers; the label is target 5's own computed verdict, with the bound that its rule reads
- C09: R712's number; the label is target 6's own computed verdict, with the interval that its rule reads
- C10: the three counts of the TYPE row over their own sum, not over the baseline's 1237; the notation words' part is
  bounded
- C11: the three counts of the TOKEN(lex) row over their own sum, not over the baseline's 3591; the notation words'
  part is bounded
- C12: the computed share (6c) and the computed sign count (v3 SIGNS), not the header's literal line
- C13: the corpus's own core minus the moved tokens over everything written, not 228 minus the moved tokens; a second
  reading sets the notation words aside
- C14: the ceiling over the corpus's own universe, not over the baseline's 1237 and 3591
- C15: as R712
- C16: R744's registered verdict, not R458's site strata
- C17: as R712; a certified block that is NON-TESTABLE gives no p (R712's pattern would read the next block's)
- C18: as R712
- C19: R712's three label strings, with the nine tests' p values and the rule applied again
- C20: the computed tests behind the literal verdict: T1's result, and whether T3's rule flags a token beyond the two
  openers that the verdict's prose reads
- C21: the label by a pattern that sees both branches and ignores line breaks, with the rule's two p values
- C22: R525's four tests under R733's parser L, on R733's registered stream of 1,000,000 shuffles for each; R525's own
  parser beside it
- C23: as R712
- C24: section 3d's S1 and S2 against the rewiring null, which the literal verdict cites
- C25: as R712
- C26: as R712 (the first match: the Haghia Triada side)
- C27: the status and the best value of U+10744's row, by a pattern that sees every status
- C28: the verdict by a pattern that sees both branches, with the rule's p values (the BH table, H1's line)
- C29: the verdict by a pattern that sees the three branches, with the rule's inputs (the anchors, the BH table, H1's
  line, H3's direction, the fraction count)
- C30: the four verdict words and their p values, read apart

The source lines behind these readings (each is among the 163 that the script checks):

- **C05 to C09 (r489).** The numbers of the summary table are computed; its labels are literals (r489:1685, 1687,
  1690, 1700, 1703) and so is C06's value, "1.000 [no inversions]" (1687). Each target's own section computes a
  verdict by a rule on the run's numbers and prints it. That verdict is read, cut to its category (its text up to
  the first ": " or " -- ", after which the line carries numbers of the run or a comment), with the numbers that
  its rule reads, as the section prints them:
  - target 1, C05 (452, 458-466): the bootstrap interval of the closure rate, in percent. ROBUST if it is narrower
    than 18 points and its lower bound is above 45; MODERATE if narrower than 30; else FRAGILE / SMALL-N.
  - target 2, C06 (644, 692-700): C. ROBUST-IN-VALUE if C is at least 0.999, that is, without an inversion (with
    fewer than 1,000 pairs: 77 on the baseline); else MODERATE.
  - target 3, C07 (972, 975-983): the cluster bootstrap's interval. ROBUST if its lower bound is above 0.95 and it
    is narrower than 0.06; ROBUST-ish/MODERATE if the lower bound is above 0.9; else MODERATE.
  - target 5, C08 (1360, 1365, 1372-1379): the lower bound of the gap's interval. ROBUST above 0.4; MODERATE above
    0.1; else FRAGILE.
  - target 6, C09 (1604, 1629-1638): the bootstrap interval of Q. FRAGILE/WIDE if it is wider than 0.12 or its
    lower bound is below 0.10; else MODERATE.

  **These labels bring their own lines.** R712 compared literal labels, so its check of them could not fail, and
  only its criterion decided. A computed label that changes fails the claim, as any changed label does under R712's
  rule; and the rules above are stricter than the criteria or cut elsewhere. C06 fails with one inversion, where
  its criterion asks for C of at least 0.95 (the criterion and its tolerance can then no longer decide). C08 fails
  with a lower bound at or below 0.4, where its criterion asks for one above 0. C07 fails with a lower bound at or
  below 0.95 (the rule's line for the width cannot bind above it: C is at most 1), where its criterion asks for one
  of at least 0.95. C05 and C09 fail if their intervals become narrow enough for another verdict: a claim also
  fails where its label changes for the better. FAILS says that the synopsis sentence no longer describes what the
  source computes; in which direction it has moved, the two labels say, and the results text prints both. The
  bootstraps are of 5,000 resamples (2,000 for target 6; r489:82-83); the simulation error of their bounds is not
  tried.
- **C10, C11, C14 (r572).** The percentages that R712 reads are counts over n = 1237 and k = 3591, written into the
  script (1726-1727, 1736, 1742; for the ceiling 2016-2017). The three counts of each row are computed; they are
  read and taken over their own sum, and the sum itself is a quantity. The ceiling is the universe (the sum) minus
  the floor that the script prints (2012), over the universe.
- **C12 (r572).** R712's patterns match a literal line of the header first (1076). The computed share is read from
  line 6c (2027) and the computed sign count from `v3 SIGNS` (1851).
- **C13 (r572).** R712 reads the printed residue, which is 228 minus the moved tokens (1957, 1973). Read here: the
  core that the corpus has, as R572's own gate prints it (the count that the gate "got" where it fails), minus the
  tokens that its v3 moves, over the lexical tokens and numerals of its stream (R712's diagnostic D6, with its
  patterns).
- **C17 (r538).** m0 and m1 as R712. cert_p is read inside the certified block alone (915); a block that prints
  NON-TESTABLE (880-881) has no p, and the claim is then NOT_COMPUTABLE. 3,000 shuffles (34).
- **C19 (r528).** The three headline strings that R712 reads, and the nine rows of the type-level tests with their
  two p values each. The rule is `verdict_word` (477-485): EXCESS if p_hi < 0.01, else DEFICIT if p_lo < 0.01, else
  NULL; 2,000 replicates per null (95). A test without data prints no number (479-480): the claim is then
  NOT_COMPUTABLE.
- **C20 (r522).** The verdict line is a literal (567): no branch prints another. The script's own statement of its
  rule is that a temporal claim needs a rejected null, an effect size and a temporal reading of the slot; it computes
  the first two and decides the third in prose ("Concentration alone is NOT a calendar; the slot must be TEMPORAL",
  419-420). Read here: T1's result line, which is by rule (290-296: no token of a Linear B temporal shape, or
  hits), and the tokens that T3's rule flags (401-407: not an artifact, p < 0.01 and observed minus null at least
  0.30; p from 20,000 simulations, 377 and 394). On the committed run T3 flags two openers, A-DU and
  A-TA-I-*301-WA-JA, and the verdict's prose reads these two as not temporal. The criterion: T1 finds no token, and
  T3 flags no token beyond these two. If it is not met the claim is NOT_DECIDED, not FAILS: the computed tests have
  then found something that only a reading of the slot can decide, and that has no code. The claim cannot fail
  here; it can hold, hold with fewer openers flagged (HOLDS_MOVED), be on the line, or be not decided.
- **C21 (r520).** The label is by rule (1230-1236): PARTIAL if p_ex2 < 0.05 or p_br < 0.05, else LARGELY NULL. It
  is read by a pattern that sees both and ignores line breaks. p_ex2 is of 5,000 shuffles (632), p_br of 2,000
  rewirings (770).
- **C24 (r558).** The verdict (e) is a literal (1635) and says that the repeat-debtor count "sits at its
  rewiring-null expectation (sec. 3d)". Read here: section 3d's S1 and S2 (1308), each with its p for "at least as
  many as observed" (1287; 2,000 rewirings, 54 and 1256). The script states no numeric rule for (e); it says what a
  positive result would mean ("debtors recur across arrears documents MORE than their general (hub) recurrence
  predicts", 1299-1301). This round registers the rule: both p values above 0.05; otherwise the claim FAILS.
- **C27 (r507).** The row of U+10744: its status and its best value (607; 624-625: a row that is not pinned prints
  "--", which R712's pattern does not match). No random number enters.
- **C28 (r564).** The verdict is by rule (1360-1370) on five tests: H1 passes if p_rejWHO <= 0.05 and p_rejWHAT >
  0.05 (980-981, 996), H4 and H5 if their p <= 0.05 (1167, 1222); a test counts if it passes and its
  Benjamini-Hochberg adjusted p over the five (1238) is at most 0.05; the head is called if H5 and H1 count and at
  least one of H2 and H4. The script reads the five raw p values from the BH table and p_rejWHAT from H1's line,
  adjusts them again (the adjusted values must be the table's), and applies the rule; H2's verdict word is taken
  from the per-test line (its p is analytic, 1015; its gate is a measure rate, 1051-1052). 4,000 replicates (64).
  The script is keyed to one document (558).
- **C29 (r565).** Three verdicts (1569, 1597, 1604): the head needs (i) anchors A1 and A2 confirmed (1565), (ii) H3
  passing (p <= 0.05 and the direction high, 1273-1274, 1322) and surviving BH (1421, 1556, 1566), and (iii) no
  contradiction in H1 (not: p_rejWHAT <= 0.05 with p_rejWHO > 0.05; 1198) and no fraction in the family's rows
  (1223, 1243, 1567); with (i) and (iii) alone the pictorial anchor; otherwise the rule is not met. All inputs are
  read and the rule applied again. H2's and H4's p values are analytic (1233, 1384). 4,000 replicates (69).
- **C30 (r567).** Each tag's word is by rule on its raw p at m = 1 (1200: PASS if p <= 0.05); word and p are read
  apart. 2,000 simulations (65).
- **The claims read as R712 reads them** (C01 to C04, C15, C18, C23, C25, C26) keep R712's patterns. Some of their
  printing lines are among the cited ones (r478:827, 829; r485:592, 989; r547:1349, 1460; r527:582, 589; r532:1586,
  1597; r552:1652). Of these claims, C01's p (20,000 shuffles, r478:482) and C23's (2,000, r555:63) are Monte Carlo
  and are tried at their lines; C26's p is an exact enumeration.

**An alternative that was considered.** For C20 and C24 the first design gave no criterion at all and called the
claim not tested by its source. It was dropped because both sources do compute tests that their verdict cites, and
each says in its own text how those tests bear on the verdict (the two passages quoted above); a criterion on those
tests reads more of what the source computed than a blanket "not tested" would. Both criteria are this round's, and
neither source ran a positive control (below).

Notes to the claims (what a status does not cover, and what is known beside it):

- C02: the accuracy is that of one seeded split of the tablets, and the random baseline a mean of 200 shuffles per
  case; their sampling error is not tried
- C05: the bounds of a bootstrap interval enter the criterion and the verdict's rule (its width too); their simulation
  error is not tried
- C06: the verdict's line, C at least 0.999, is stricter than the criterion: one inversion fails the claim
- C07: the bounds of a bootstrap interval enter the criterion and the verdict's rule (its width too); their simulation
  error is not tried
- C08: the gap and its bound rest on a shuffle null of 300 replicates; its simulation error is not tried
- C09: the verdict's rule reads a bootstrap interval of 2,000 resamples; its simulation error is not tried
- C10: r572's counts follow its own simulated p values (which rider tags pass); those are not tried. R742's capture
  holds R572's tier of a notation word before its v3 moves, not after: the notation's part is bounded for the status
- C11: r572's counts follow its own simulated p values (which rider tags pass); those are not tried. R742's capture
  holds R572's tier of a notation word before its v3 moves, not after: the notation's part is bounded for the status
- C12: R742 examined the notation's part in the sign tally (24 sign names new by notation; the criterion holds on each
  of its figures); it is not read again here
- C13: which of the two readings is the residue is the user's to decide (R742 left it open); R742's rule was written
  post hoc, on this number
- C14: the criterion is `True`: the claim can hold or hold with a value moved, and cannot fail. The notation words are
  in its universe and in its floor too; no second reading is made
- C16: R744's reading: the difference cannot be given to time or to place; a drift is not shown. Post hoc (R744): the
  call on the whole stratum is carried by one sign in one room, and the weakest leave-out holds only against a late
  stratum that includes Khania
- C17: R726 ran R538's code on Linear B: its own localism test succeeds there in 14 of 20 samples of Linear A's size
- C18: the two counts are counts of tests past a BH line on simulated p values; the single p values are not read, so
  the line is not tried
- C19: R725 ran R528's code on Linear B at Linear A's size: its rule fires in 20 of 20 samples for the identity index,
  in 10 to 19 for the height class and in 0 to 5 for the back/front class
- C20: a temporal reading of the slot has no code: r522 decides it in prose, for the two flagged openers alone. The
  two openers are the committed run's: a constant of this design. The null fraction in the effect is a simulation
  mean; its error is not tried
- C22: R525's tests have no positive control (R688, R733): REJECTED and UNDETERMINED are not evidence of absence. The
  tests are run at R733's registered 1,000,000 shuffles, not at R525's own 20,000, at which H4's p on the current
  corpus is known to lie within three standard errors of its line (R743's report: 0.0458 against 0.05)
- C24: r558 states no numeric rule for its verdict (e); the line 0.05 is this round's
- C27: J = 1/2 is an anchor that r507 fixes a priori (its lines 99, 580-581): the source does not test it
- C28: r564 is keyed to one document, TY 2; H2's verdict word is taken from the per-test line (its p is analytic and
  its gate is a measure rate: neither is tried)
- C29: r565 is keyed to one document, HT 31; anchor A2 and part of A1 have no corpus input

## C13, C10, C11: the notation words

Since R709 the layer writes a lost sign inside a word as `[?]`. R572's legacy reader takes such a word for a whole
word, a type of its own. R742 found that 71 tokens of the current corpus's core of 250 are such words. Whether they
belong to the residue has not been decided: R742 left it open, and it is the user's to decide. R742's rule for them
was written post hoc, on this number.

**C13** is read twice: by the legacy reader (above), and with R742's notation rule, which sets the core's notation
words aside from the residue and from everything written (R742's capture of R572's run and its recipe, used as
they are; on the baseline the rule sets nothing aside and must give the committed residue). Both readings get
R712's criterion and tolerances. If one fails and the other does not, the status is TURNS_ON_NOTATION; otherwise it
is the legacy reader's status.

**C10 and C11.** The same words are types and tokens of R572's universe. R742's capture holds R572's tier of each
type before its v3 moves; the tier that the rows of C10 and C11 count is the one after them. So their part is
bounded for the status, and the capture's tiers are reported beside it. From the capture the script counts the
notation words among all the lexical slots (as types for C10, as tokens for C11) and sets them aside from the
universe in two ways: at the
*worst corner* all of them are taken out of FUNCTION, which gives the lowest FUNCTION share together with the
highest READ share that any assignment of tiers can give; at the *best corner* all are taken out of READ (what does
not fit there, out of OPAQUE), which gives the lowest READ share with the highest FUNCTION share. If the legacy
reading meets the criterion and the worst corner meets it too, no assignment of tiers can turn the claim, and the
legacy reader's status stands; likewise if the legacy reading fails and the best corner fails too. Otherwise the
status is TURNS_ON_NOTATION. On the baseline the capture must find no notation word and the committed universe
(1,237 types, 3,591 tokens).

If R742's capture fails on the current corpus, the three claims are NOT_COMPUTABLE. If it runs and does not give
what the results text gives, the claim concerned is NOT_COMPUTABLE: C13 for the legacy residue and everything
written, C10 for the number of types, C11 for the number of tokens (and C10 or C11 if the notation words were as
many as the universe holds, which leaves no share to read). The legacy reader's status stands beside in each case.
C12 and C14 get no second reading (their notes say what is known).

## C16: from R744

C16 is the synopsis sentence that the corpus is diachronically flat. R744 asked its question with a registered
design (strata by date of the find context, a positive control), and its registration says what each verdict means
for the sentence: under FLAT_WITHIN_POWER a part of "not time" is supported; under DIFFERENCE_CONFOUNDED
"'diachronically flat' may not be claimed, because the strata differ"; under NOT_DECIDABLE it may not be claimed
"because the corpus cannot tell"; under INSTRUMENT_FAIL nothing follows. This round maps these to its statuses:
FLAT_WITHIN_POWER to HOLDS, DIFFERENCE_CONFOUNDED to FAILS, NOT_DECIDABLE and INSTRUMENT_FAIL to NOT_DECIDED. R458's
site strata, which R712 reads, are not read.

Why DIFFERENCE_CONFOUNDED fails the sentence and NOT_DECIDABLE does not: under the first a difference between the
early and the late documents was found, by a test with a positive control, and it stood with each early document
and find spot left out, so the corpus is not flat by date, whatever the cause; under the second no difference
stood (none was found where one could not have been, or one that a single document or find spot turns), and the
corpus cannot tell. R744's registration left
R712's own C16 as R712's rule gives it ("R712's C16 keeps the status that R712's rule gives it"); R712's rule fails
it on this layer as well (p 0.0371, label `weak`). This round is not R712: it takes the question's answer from the
round that was designed for it.

**The mapping was written after R744's verdict was known** (DIFFERENCE_CONFOUNDED), and the round's verdict hangs
on it. What R744's verdict does not say stays unsaid here: the difference is not given to time or to place, and no
drift is shown (C16's note has R744's post hoc finding as well).

## C22: under parser L

Under R525's own parser C22 fails on the current corpus (R712). R732's adoption traced the failure to the layer's
notation meeting R525's parser (§28, §29): R525 counts a line as damaged only when one of its tokens holds the lacuna
glyph, so lost signs written `[?]` inside a word enter its tests as intact lines, and its commodity lexicon lists
OVIS, not QI. On 2026-10-23 the user decided to re-test R525 "with a damage test that reads [?] and a lexicon that
names QI"; R733 registered and ran that test (its deciding parser is L), and by the user's decision of 2026-10-26
the downgrade under R525's own parser is marked a notation artefact, citing R733. The adoption rounds since R734
repeat the check on each new layer.

C22's status here is R733's rule under parser L, by R733's own functions and as R733's registered run decided it:
R733's pools and engine, for each of the four tests a fresh stream of R733's registered 1,000,000 shuffles from its
registered seed, and R733's label rule. A test's calls are the labels that R525's rule gives over the p plus and
minus three Monte Carlo standard errors and, for H1, H2 and H4, over the effect plus and minus three standard
errors of the null mean: R733's own function with this round's width (R733's registered width is two; the calls at
two are reported beside). The status is HOLDS if every combination of the calls gives R525's four committed
labels, FAILS if none does, and ON_THE_LINE otherwise. On the baseline the same procedure must give HOLDS, or the
claim is NOT_REPRODUCED; if it cannot be run on the current corpus, the claim is NOT_COMPUTABLE. R525's own parser
stands beside it in the row (`legacy_status`). R733's sensitivity parser LB, under which C22 failed in R733's run,
is not run here: it had no weight in R733's verdict.

**Why the registered count, and not R525's own.** The adoption rounds since R741 run these tests at R525's own
numbers of shuffles (20,000; 50,000 for H3) and go to 1,000,000 only for a test whose calls are two labels there.
The first design of this round took that procedure over, with R733's two standard errors. On the current layer it
is known to turn on the width of the band: R743's committed report has H4 under L at p = 0.0458 of 20,000
shuffles, and H4's label UNDETERMINED needs a p below 0.05; two standard errors above that p is 0.0488 (one call),
three is 0.0503 (two calls). At 1,000,000 shuffles the width does not decide: R733's registered run has H4 under L
on R732's layer at p = 0.04397 (13 tablets and the observed mean that R743's report gives for this layer too), and
three standard errors above it is 0.0446. So C22 is decided where R733's verdict was decided, on the long streams.
The choice was made with these numbers in view (the review's fourth round pointed them out); under either
procedure the status that the lead expects is HOLDS.

## Verdict (fixed now)

- **SYNOPSIS_REVISED** if a claim FAILS.
- **SYNOPSIS_UNVERIFIED_IN_PART** if no claim fails and a claim is ON_THE_LINE, TURNS_ON_NOTATION, NOT_COMPUTABLE,
  NOT_REPRODUCED or NOT_DECIDED.
- **SYNOPSIS_HOLDS** otherwise.

The verdict is R712's rule with this round's statuses. **It is known before the run**: C16 fails by R744's verdict,
so it is SYNOPSIS_REVISED. The report and the results text say so, and give beside it the verdict that the other 29
claims alone would give, which is what the run decides. Neither says how much of the synopsis is right: a status
says how one claim reads on the current corpus.

## Reported, with no weight in the verdict

R712's status beside each row, and the rows whose status differs; the verdict of the other 29 claims; for C13 both
readings and the number of notation words, for C10 and C11 the notation words, the two corners and the tier that
R742's capture holds for those types; for C22 the four tests under L (with the calls at R733's own width where
they differ) and the status under R525's own parser; the
numbers that each rule reads; every Monte Carlo p with its interval, whether the claim is met with that p alone at
each of the three values, and in how many of the combinations it is met; which quantities differ from the committed
ones; the errors of the runs. The report holds all of this; the results text has the numbers of the rules, the
count of the combinations, and the interval of a p that alone puts its claim on the line.

Beside each null claim stands the control status of its source round from R712's table of the synopsis's null
claims (read, not rerun; R688's rule that no negative is citable without a positive control or a power analysis):
C17 MACHINERY_ONLY, C18 POWER_PARTIAL, C19 POWER_PARTIAL, C20 POWER_PARTIAL, C21 MACHINERY_ONLY, C22 POWER_PARTIAL, C23 CONTROLLED, C24 MACHINERY_ONLY, C25 CONTROLLED. Only C23 and C25 are CONTROLLED there. A null claim that HOLDS here is "not detected, as before",
not "absent". C16's control is R744's own.

## Already seen

**How the design was made.** The patterns were developed on the committed results files and on R712's cached runs of
the baseline. The script ran in its three modes without the current corpus only (`--check`, `--table`,
`--baseline`: the baseline in the place of the current corpus, in which every claim but C16 holds). In that
rehearsal the four tests under parser L on the baseline are, number for number, the streams of 1,000,000 shuffles
that R733's committed report holds for the baseline (the p, the number of units, the observed mean, the mean and
the standard deviation of the null); a test holds this on the rehearsal and, after the run, on the committed
report. R712's run cache was listed by folder name; no cached run of a source on the current corpus was opened, and
no source was run on it. By those names the cache holds a run of each of the 21 sources on the current corpus, made
for R712's committed report: the registered run reads those runs, for the quantities that R712 did not read as well
as for the others. R742's capture of R572 and R525 under parser L have no run on this layer in the caches that this
round reads (again by the names): the registered run makes both.

**What committed files say about the current corpus**, and what follows for this round:

- **The verdict.** C16 fails by R744's verdict, so the verdict is SYNOPSIS_REVISED.
- **C10, C11.** R712's D1 gives the counts: 85, 626 and 243 of 954 types (8.9, 65.6, 25.5%), and 564, 2,025 and 402
  of 2,991 tokens (18.9, 67.7, 13.4%). C10's criterion is met on these shares, where R712's row fails on 50.6% of
  1,237. The notation words: 71 in the core (R742, on its layer); how many stand among all the lexical slots is in
  no committed file. A work count of the review, repeated by the lead, from R742's committed results: the 71 words
  are 69 forms and hold 90 of the 104 pieces `[?]` that R572's sign walk counts, so at most 14 more words stand
  outside the core: 71 to 85 tokens, 69 to 83 types. With that many types set aside, the worst corner has READ at
  9.6 to 9.8% and FUNCTION at 62.9 to 62.3%: the criterion is met, by a small margin (READ reaches 10% at 104 types
  set aside). A word with a lost sign is not READ, so the worst corner's READ share is the value itself, not only
  its bound. Expected: HOLDS_MOVED for both.
- **C12.** D8: the computed share is 82.7% (127 of 307 signs read, 41.4%). Expected: HOLDS_MOVED.
- **C13.** D6: 250 core tokens, 8 moved, 242 of 4,656 = 5.2%, which fails; R742, on its layer: without the 71
  notation words 171 tokens, 3.73% with the denominator reduced too, which holds. Expected: TURNS_ON_NOTATION.
- **C14.** R712's row (82.1% and 93.1% over the constants) gives floors of about 221 types and 248 tokens; over the
  corpus's own 954 and 2,991 that is about 76.8% and 91.7%. Expected: HOLDS_MOVED (the criterion is `True`).
- **C17.** cert_p 0.2949, m0 0.772: clear of both lines. Expected: HOLDS_MOVED, as in R712.
- **C22.** R743's adoption report holds R525's four tests under parser L on this layer at R525's own numbers of
  shuffles, from R733's seeds: H1 REJECTED (p 0.0001, 193 tablets), H2 SUPPORTED (p 0.0068, 48), H4 UNDETERMINED
  (p 0.0458, 13), H3 UNDETERMINED (p 0.52, 7 pairs); each has one call at R733's two standard errors, and the
  status there is HOLDS (the section on C22 says what three standard errors give for H4). R733's registered report
  holds the streams of 1,000,000 shuffles under L on R732's layer: H1 p 0.00002 (192 tablets), H2 p 0.0088 (47), H4
  p 0.0440 (13), H3 p 0.52 (7 pairs). For H4 and H3 the number of tablets and the observed mean are the same on
  this layer (R743's report), so the run is expected to repeat those two numbers; H1 and H2 have one tablet more
  here, and their p of 1,000,000 shuffles on this layer is in no committed file. Expected: HOLDS, with FAILS beside
  it for R525's own parser. The status is all but known: it is hardly an outcome of the round.
- **Between the layers.** R742's and R743's adoption reports compare the sources' results texts on successive
  layers, and quote the lines in which a word differs or a number crosses 0.05 or 0.01. At R743's step the texts
  of 11 of the 21 sources differ (r458, r489, r522, r528, r532, r538, r547, r552, r555, r559, r572), those of 9 do
  not (r478, r485, r507, r520, r525, r527, r558, r565, r567), and r564 does not run. The two reports quote 61 lines
  of these texts (a work count of the lead: the line before and the line after counted apart). Tried with this
  round's readers on the committed texts, each quoted line in the place of the committed line of its shape and
  after every line of the text, none is a line from which this round reads a quantity or a number of a rule. What
  the quoted lines do tell of this layer: five lines of r528's text have a p that crosses 0.05 or 0.01 at R743's
  step, as printed or by its exact fraction, none of them one of C19's nine tests; and one line of prose under
  r489's fifth target (C08) says "~0.62 +/- 0.05 bits, robustly > 0" where the committed text has 0.60 and 0.04,
  which agrees with R712's row (below).
- **C28.** r564 raises an error on the current corpus (R712: RUN_FAIL). Expected: NOT_COMPUTABLE.
- **C01, C02, C03, C04, C15, C18, C23, C25, C26, C30.** R712's rows give the values; the p values of C01, C23 and C30
  are at the floor of their simulations. Expected as in R712: HOLDS, and HOLDS_MOVED for C15 and C25.
- **C07, C08.** R712's rows fix both verdicts by the rules above: C07's lower bound is 0.987 (above 0.95, and an
  interval that begins there is narrower than 0.06), C08's is 0.51 (above 0.4). Both are ROBUST: HOLDS.
- **C05, C09.** C05's lower bound is 40.0, so the verdict is not ROBUST; it is FRAGILE if the upper bound is at
  least 70.0, which is in no committed file (61.5% of 26 sections gave 80.8 on the baseline). C09's Q has moved,
  0.21 to 0.11; the verdict is FRAGILE/WIDE unless the interval is no wider than 0.12 and its lower bound is at
  least 0.10. Expected: HOLDS for C05, HOLDS_MOVED for C09; neither is known.
- **C06.** The computed C on the current corpus is in no committed file (R712 reads the literal). One inversion
  would fail the claim. Expected: HOLDS; this is not known.
- **C19, C21, C27, C29.** R712's rows give the labels on the current corpus, all as committed. The p values and the
  other inputs of the rules are in no committed file. Expected: HOLDS, unless a p lies at its line.
- **C20, C24.** What T1, T3 and section 3d give on the current corpus is in no committed file. Expected: HOLDS; this
  is a guess.

In sum the lead expects one failing claim (C16; R712 has three), C13 turning on the notation, C28 not computable,
C09, C10, C11, C12, C14, C15, C17 and C25 held with a value moved, and the other nineteen held. The run decides
what is not known: the computed verdicts of C05, C06 and C09, the inputs of the rules of C19, C21, C27 and C29, the
computed tests of C20 and C24, and the number of notation words outside the core.

## Not computed, not claimed

- No source's statistic is validated and no positive control is run here. R712's table says which source rounds
  carried one (above); R725 and R726 later gave Linear B reference values for R528's and R538's statistics (the
  notes of C19 and C17).
- The script reads results texts. A source that prints a number wrongly is not caught.
- Simulation error is tried for the Monte Carlo p values of a criterion or a rule, and for nothing else. Not tried:
  the bounds and widths of R489's bootstrap intervals (C05, C07, C09) and its shuffle null (C08); the one seeded
  split and the random baseline of C02; the simulated p values inside R572 that decide which rider tags pass (C10
  and C11; by R572's own check the tag types are outside the core of C13, and the floor of C14 is of types with one
  or two occurrences); the single p values behind C18's two counts; the null fraction in the effect of C20's rule.
  For C22 the calls are R733's (the labels at the two ends of a band of three standard errors and at the p itself,
  for the p and for the effect), not rule 6's intervals.
- The second reading of C13 takes R742's rule as it is; other rules for the notation are not tried, and for C10 and
  C11 the notation's part is bounded, not read.
- Nothing here is evidence about the language, the readings or the affiliation of Linear A.

## Registered constants

| Constant | Value |
|---|---|
| the interval of a Monte Carlo p | Wilson score interval, z = 3 |
| the p values tried together | all where a claim has at most 6 Monte Carlo p values; otherwise those that matter; ON_THE_LINE uncounted if more than 10 matter |
| replicates | C01 20,000; C17 3,000; C19 2,000; C20 20,000; C21 5,000 (p_ex2) and 2,000 (p_br); C23 2,000; C24 2,000; C28 and C29 4,000; C30 2,000 |
| lines of the rules | C19 0.01 (strictly below); C20 0.01 (strictly below) and an effect of at least 0.30; C21 0.05 (strictly below); C24 0.05 (above); C28, C29 0.05 (at or below, raw and BH-adjusted); C30 0.05 (at or below); C05 to C09 as listed under "The claims" |
| a printed p on one line, for orientation | on the line of 0.01: 0.0033 to 0.0167 at 2,000 replicates, 0.0079 to 0.0121 at 20,000; of 0.05: 0.0354 to 0.0646 at 2,000, 0.0381 to 0.0619 at 3,000, 0.0397 to 0.0603 at 4,000, 0.0408 to 0.0592 at 5,000 |
| C20's two openers | A-DU, A-TA-I-*301-WA-JA |
| reproduction of C21's p_br | within 3 * sqrt(2 * p * (1 - p) / 2000) + 0.0005 of the committed 0.956 |
| half a printed unit | half a unit of the number's last printed digit |
| the BH table against its raw p values | each adjusted p within 0.000035 |
| C22 | R733's parser L; R733's fresh seeds (H1 7330001, H2 7330002, H4 7330004, H3 7330005); 1,000,000 shuffles for each test (R733's registered count); calls over three standard errors (those over R733's two beside) |
| tolerances | the table above |

## Outputs and run

`reports/r745/synopsis_on_computed_quantities.json`, `reports/r745/claims.tsv` and
`analysis/r745_synopsis_on_computed_quantities_results.txt`. The script has four modes: `--check`, `--table`,
`--baseline` (a rehearsal of the whole run with the baseline in the place of the current corpus, written into the
round's run cache, which the repository does not track; none of the three opens the current corpus) and the
registered run, which stops unless this document, the scripts and files named under "Inputs" and the two corpora
are the pinned ones. Standard library only. No random number is drawn here except R733's seeded streams for C22.
The runs of the sources come from R712's run cache where it holds them (keyed by the script's and the corpus's
hashes) and are made at that moment where it does not; R742's capture and the four tests under parser L (about
eighteen minutes by R733's own timing constants, most of it H1) are made in the run. The report records the text
hash of the script that made it and the version of the interpreter that writes it (the cached runs of the sources
carry none of theirs). On the current corpus an error in a reader, in the evaluation of a claim, in R742's capture
or under parser L does not stop the run: the claims concerned are NOT_COMPUTABLE, and the error is reported (a
number read as a Monte Carlo p that does not lie between 0 and 1 is such a case). An error's text is made plain
where it enters (a character that UTF-8 cannot hold is written as its escape), and the three outputs are made and
encoded before the first file is opened; if the lines of one claim cannot be written, the results text says so in
their place and the report holds the row (the round's own check of the committed report, which asks for the lines
of every claim, then does not pass, and says so). An argument that the script does not know stops it before
anything is read. Between this commit and the run the script has no results file, and the repository audit warns
of it.

**Starts of the run** (fixed here in words, because the script cannot be changed after this commit; the script
itself does not look whether outputs exist, and a later start overwrites them).

- *A start that stops before all three outputs are written is no run.* It can stop by design (a pin, a cited
  source line, a committed reading, a source that reads another's output, an error of R742's capture or of parser
  L on the baseline) or by accident (a cached run of R712 that cannot be read, the file system, an interruption).
  The cause is removed and the script is started again. Where a pinned file is the cause, the file is put back as
  it is pinned: no pin and no registered text is changed to fit. If the cause lies in this document or in the
  script, there is no run under this registration, and the design is registered anew.
- *The first start that writes all three outputs is the registered run, with one exception.* On the current corpus
  the error of a run is taken as the source's own on that corpus and gives NOT_COMPUTABLE; on the baseline a
  source's run that fails stops nothing and gives NOT_REPRODUCED (rule 4). A cached file that cannot be read, a run
  that was interrupted and a run whose results file is gone take the same paths, and R712's sandbox and R742's
  capture keep such an error in their caches, where every later start finds it. So three things are looked for
  in that start's report before anything is committed: an error in its two lists of errors (of the sources' runs
  on the current corpus; of the capture and of parser L) that no committed report records for this layer (r564's
  is recorded: C28, under "Already seen"), whether or not it reaches the status of a row (an error of R525's own
  run does not reach C22's, which parser L decides, and no row reads r458); a row that is NOT_COMPUTABLE with the
  reason "the source's run left no results text"; and a row that is NOT_REPRODUCED with a reason that begins "the
  baseline run failed or cannot be read:" (a run on the baseline that failed, left no results text, or left one
  that the readers cannot take; in the rehearsal every source runs on the baseline and gives the committed
  readings). If one of the three is found, the three outputs of that start are copied aside, every cached run
  that holds such a failure is set aside under another name and kept (in R712's and in R742's cache the folder of
  the run, whole, never a file inside it; in this round's cache the file of the stream; where no cached run holds
  the failure, nothing), and the script is started again, once for all of them. The outputs of the next start
  that writes all three are the ones committed, whatever they hold: after that start no further one is made. The
  commit names every row that differs between the two starts and says what the first gave. A source's own error
  on the corpus comes back.
- *A later start gives the same readings wherever the parts run.* The sources' runs are fixed by their seeds, by
  the hash seed of R712's sandbox and by R712's cache; R742's capture runs in the same sandbox; parser L's streams
  are seeded and do not depend on the hash seed. What depends on the hash of strings was counted on the baseline
  (the review's sixth round, and again by the lead): the committed results files, made under a hash seed that no
  file records, against the reruns under the sandbox's, line by line. Fifteen of the 21 texts are the same; one,
  r485's, differs by the lines that the source prints after its results file is written; five depend on the hash
  of strings: r520's in its nulls, C21's p_br among them; r489's in the bootstrap of three edge statistics; r458's,
  r538's and r572's in the order of tied entries of a printed list. Of what this round reads, p_br alone stands in
  such a line (rule 4 has its allowance). Five is a lower bound: two seeds that agree do not show that a text is
  free of the hash. R712's cache is keyed by the bytes of a source's file, so a source whose file has other line
  ends than at its cached run is run anew, under the same hash seed. The later commit says how often the script
  was started, and why.

## Tests (`tests/test_r745_synopsis_on_computed_quantities.py`)

The pins, and that the registered run stops on an empty or a changed one, and on another current corpus, which the
other modes do not open; that every mode stops on another baseline, and asks the pins before anything else; the
other stops; the cited source lines, and that a changed line stops every mode; this document's table, readings and
notes against the script's constants; every registered quantity as the committed results files give it; each
reader on a text of another outcome, made from the committed text by replacing lines (the other branches of every
label by rule and the lines of the rules, a block that is not testable, a literal that changes while the computed
line stands, counts over their own sum, R572's gates failing, a line that stands twice); the rules on made-up
values (every branch of the labels, the BH adjustment counted by hand, the Wilson interval against its definition,
what half a printed unit allows); the p values that are tried together; every status and the order in which they
are decided, on made-up readings; the notation's readings, with the count of the notation words on a stand-in for
R742's capture; parser L on a stand-in for R733's functions, and R733's own calls over two and three standard
errors on H4's numbers; the runs of the sources on a stand-in for R712's; C16's mapping and its values against
R744's report; the registered branch of the script on stand-ins for the gates, the check of the two committed
reports, the two sides and the writing of the outputs; and the whole run, from made-up runs of the sources to the
three outputs, on which the checks of the report are run (they hold the report, the lines of every claim in the
results text and the table). One test rehearses the run on the baseline and needs the run caches (it is skipped
without them); it holds the baseline's four tests under parser L to the streams of R733's committed report. After
the run the same checks hold the committed report: the verdict from the statuses, each row's status from what the
row records, R712's statuses beside it, the baseline's tests under parser L against R733's report, the results
text and the table against the report, and the text hash of the script that made it.

## Review before registration

**Round 1** (an independent reviewer; the design as first drafted). The reviewer began with an independent recount,
made before the design's three files were opened: from R712's script, the 21 sources and their committed results
files the recount gives what each of R712's quantities is (computed, a literal, on a baseline constant; a label
unconditional or by rule), the number of replicates behind each Monte Carlo p, and the value of every quantity that
this round reads. No value and no number of replicates differed from the script's. Then the three files were read
against their sources, 41 texts of other outcomes were fed to the readers, and 81 single changes of the script were
made in memory.
No reader read a wrong line; one text, a verdict of R489 that contradicted the number printed above it, passed
unnoticed (finding 1). Of the 81 changes the test of that time caught 53; 25 of the other 28 were real gaps.
Eight findings, three of them more than wording and two on the design, all taken:

1. Rule 5 did not reach R489's five verdicts (C05 to C09), and their rules carry lines that the criteria do not
   have, which the draft did not say. Mended: the numbers that each of the five rules reads are read and the rule
   is applied again; the lines are stated under "The claims"; "Already seen" says that the verdicts of C07 and C08
   follow from R712's rows.
2. Rule 8 put C20's unmet criterion before the line, and the script decided the line first. Mended: the document
   follows the script; and C20's unmet criterion is now NOT_DECIDED, not NOT_COMPUTABLE (the test was computed: it
   cannot decide).
3. The test did not hold central behaviour: the 25 gaps (among them C13's reading where R572's gates fail, the half
   unit of rule 5, the line of C20's effect, parser L, the lines at 0.05 in C28, an anchor of C29, C26's guard, the
   allowance for p_br, the stops). Mended: the test was rewritten, and it now also takes the whole run from made-up
   runs of the sources to the three outputs and holds the checks of the report on them.
4. C16 (design): the reason given for FAILS held for NOT_DECIDABLE as well, and nothing that the script writes said
   that the verdict was known. Mended: the reason is the one given above (a difference was found and stood); the
   report states what was known before the run and gives the verdict of the other 29 claims; C16's note has R744's
   post hoc finding.
5. One p at a time erred toward FAILS (design): two tags, each just past its line, gave FAILS. Mended: the p values
   of a claim are tried together (rule 6).
6. The notation words are in C10, C11 and C14 as well as in C13. Mended: the two corners for C10 and C11; notes
   for C12 and C14.
7. The control status of the null claims had been dropped from what is reported. Mended: R712's table is read, and
   its status stands beside each null claim.
8. Errors of fact and wording: eighteen for nineteen claims expected to hold; the source line of C01's 20,000; a
   list of what is not tried that was not complete; "by the sources' own statistics" passing over C16, C22 and C13;
   the first sentence of the header. Corrected.

Changed by the lead while mending, beyond the findings: on the current corpus an error of a reader, of R742's capture
or under parser L no longer stops the run (the reviewer had named this as not checked); `--baseline` became a
rehearsal of the whole run; the margin at the line of C20's effect was narrowed to what rounding can make. The
lead's check of the rewritten test before the second round: 141 single changes of the script in memory, 135 caught
at once; five tests were added for five of the six that passed, and the sixth is inert (the line for the width in
target 3's rule cannot bind where the line for its lower bound is passed).

**Round 2** (the same reviewer; the mends and the parts that were new). A recount first again, of five things, from
committed files: the numbers that R489's five rules read and the verdicts that they give; the number of
combinations in which a claim is met, for four made-up cases, by a function written for the recount; the range of
C10's and C11's shares over every assignment of tiers; the control status of the null claims; the bound for the
notation words outside the core. None differed from the script. Then: 21 texts of R489 as the source prints them
(no wrong line read, no contradiction passing through the half unit); the joint rule against a full count on 400
settings of C19's real rule (no difference); the corners against every assignment of tiers in 6,000 cases (no
mismatch); the whole run on 748 damaged results texts; 74 single changes of the script, of which the test of that
time let 33 pass, 24 of them real. No finding changed the design. Six findings, all taken:

1. `notation_side()`, the code between R742's capture and the statuses of C13, C10 and C11, had never run on a
   capture that holds a notation word (the baseline has none, and the test handed made-up counts to what follows
   it). Eight changes of it passed the test; two of them turn C13's status. As written it was right. Mended: it is
   tested on a stand-in for R742's capture, with R742's own notation rule and recipe.
2. Three ways for the registered run to end badly. A number outside 0 to 1 read as a Monte Carlo p stopped the run
   without a report (41 of the 748 runs, all by this one path). The report and the table were written before the
   results text was made. An argument that the script does not know started the registered run. Mended: such a
   number is no quantity, and no error in the evaluation of one claim stops the run; the three outputs are made
   before one is written; an unknown argument stops the script.
3. Where R742's capture and the results text disagree, the registration made all three claims NOT_COMPUTABLE and
   the script only the claim concerned. Mended: the registration follows the script.
4. Further gaps of the test (18 real ones in the new code: parser L never undecided on its stand-in; the text of a
   run that ended in an error; the half unit upward, and one unit past a line; negative bounds; the lines of the
   results text; which row of R712's table a control comes from). Mended: tests added, and the checks of the
   report now hold every claim's lines of the results text and the table's reason.
5. The results text left out what decides: the p values of the claims whose label is by rule, the tokens that T3
   flags, the tier that the capture holds, and that FAILS by a changed label alone does not say that a finding has
   weakened. Mended: all four are printed.
6. Wording and facts: one alternative, where two were announced; the capture does hold a tier, the one before
   R572's v3 moves; the rider tags reach C10 and C11, not C13 and C14; R744's NOT_DECIDABLE also covers a call
   that one document or find spot turns; 69 to 83 types for 71 to 85 words; the count of findings "more than
   wording" in the account of round 1; where the selection of rule 6 is complete. Corrected.

The reviewer's judgement of the new parts: the joint rule can be registered (every rule here is monotone in each
p, so the ends of the intervals suffice; its cost is one-sided); the corners are a fair status for a bound; and
NOT_DECIDED is the right status for C20's unmet criterion. Nothing was checked on the current corpus.

The lead's check after the mends of round 2: 181 single changes of the script in memory (the 141 of before and 40
of the code written since, the reviewer's kinds of round 2 among them), the test's classes run against each.
177 were caught at once. Of the four that passed, three were real (several rows of R712's table accepted for one
claim; a whole printed unit allowed where half is registered; a corner printed as met whatever it is): a test was
added for each. The fourth is the inert one of before.

**Round 3** (the same reviewer; the mends of round 2 and the code written for them). The round ended early, after
three of its six steps, for a reason outside the work. Done: the three modes and the rehearsal's results text read
again (what decides each claim is now in the text, and nothing in it was wrong); the six findings of round 2 against
the script, the test and the registration, with the new code read line by line (all six mended, and the mends
right); 75 single changes of the script (of the 33 that had passed in round 2, every one of the 24 real ones was
caught; of 39 new ones 17 passed, nine of them real and small). Not done: the damaged results texts through the
whole run again, the walk through the registered run, and the reading of the registration's changed parts against
their sources. One finding beyond gaps of the test, taken: the line that the results text prints for a claim that
fails by a changed label alone said "not that the finding has weakened", which is false where the label has changed
for the worse (the reviewer rendered it for C06, C19, C27 and C30); it now says that the two labels tell the direction.
Also taken: what "tried together" counts (the printed value as well as the two ends); the effects of C20's rows
beside their p values; an error's text on one line; a test for each of the nine gaps. Changed by the lead beside
these: the lines of one claim are written inside a try, and a value that JSON does not hold is written as its text,
so that neither can stop the outputs. The lead's check after these mends: 208 single changes of the script, 207
caught, the inert one of before passing.

**Round 4** (the same reviewer; the mends since round 3, and the three steps that round 3 had left undone). A
recount first again, for C28 and C30, made before the script, the test or the earlier notes were opened: from this
document's bullets and rule 6, R712's claims and the two committed results files, with patterns and with BH and
Wilson functions written for the recount, the BH table, the label that the rule gives and the number of
combinations in which each claim is met (243 of 243; 81 of 81). None differed from the script's. Then: the whole
run on 4,532 damaged results texts (81 kinds of damage, on each source and on all at once, with the baseline as
committed and with the baseline damaged in the same way), every one of which ended with the three outputs written
and the verdict that the rule gives; 120 runs on made-up error texts and made-up parts of a run, of which four did
not end with three outputs (one error text, twice: finding 4; and two parts that the script cannot produce); 6,000
texts as r564 and r567 print them, with p values at and near the lines, the status counted by the recount's own
rule (no difference); the registered run walked through by reading, never run; what the run reads against what is
pinned; 48 single changes of the script, of which the test of that time let 17 pass, 14 of them real and small;
and this document against its sources. No finding asked for a change of a rule, a criterion, a status or a
mapping. Six findings, all taken:

1. The round's own check of a report stopped with an error on a row that is NOT_COMPUTABLE because a number of a
   rule cannot be read, a guard fails or a number read as a p is none (307 of 2,266 of the damaged runs; this
   document's own example for C19 is such a row). The outputs were right in every one of those runs; the test
   class that holds the committed report after the run would have ended in an error. Mended: a row records the
   problems of its reading, and the check holds such a row to NOT_COMPUTABLE.
2. C22. Known from R743's committed report and not said under "Already seen": at R525's own 20,000 shuffles H4's p
   under L on this layer is 0.0458, and its label needs a p below 0.05; R733's two standard errors give one call
   and HOLDS, the three of this round's rule 6 two calls and ON_THE_LINE. The reviewer proposed to say so and to
   leave the code. The lead changed the design instead, the one change of design since the mends of round 1: C22 is
   decided on R733's registered streams of 1,000,000 shuffles, where the width of the band does not decide, with
   the calls over three standard errors (the section on C22 gives the reason, and says that the choice was made
   with the numbers in view).
3. Three files that compute and were not pinned: the scorecard that two sources import, the typology that it
   imports, and the list of ideograms that one source reads. Mended: a tenth pin, and the files are named under
   "Inputs".
4. An error text that holds half a surrogate pair left an empty report and no other output. Mended: the three
   outputs are encoded before the first file is opened.
5. Gaps of the test: the registered branch of the script after its gates was run by no test; C16's four values
   were held against R744's report by no test; the 14 small gaps; a check of the results text that did not use the
   script's own function. Mended: a test for each, the registered branch on stand-ins for the gates, the two sides
   and the writing of the outputs.
6. Wording: rule 8's list of what is NOT_COMPUTABLE; where the rehearsal is written; from which line H2's word is
   taken; and that "Already seen" could name what R742's and R743's reports hold on the sources' texts between the
   layers. Corrected. For the last the lead recounted the reviewer's sentence from the two reports before taking
   it: r564 is not compared there (not unchanged), five lines of r528 cross a line when the exact fractions are
   counted (not four), and the 61 quoted lines were tried with this round's readers.

The reviewer's judgement: the design can be registered as it is; the three files after findings 1 and 2 are
mended, and 3 and 4 with them if the script is touched. Not checked in round 4: anything on the current corpus;
the registered branch by running it; the freeze of the pins.

Changed by the lead beside the findings: the report records the text hash of the script that made it and the
version of the interpreter; the results text says what C22's calls are; and a test holds the baseline's four tests
under parser L, number for number, to the streams of R733's committed report (in the rehearsal, and after the run
in the committed report). The lead's check after these mends: 259 single changes of the script (the 208 of before
less three whose code is gone, and 54 of the code of round 4 and of the checks of the pins, which the check
reaches now that it fills the pins in memory), the test's classes run against each. 251 were caught at once. Of
the eight that passed, six were gaps: nothing held that the gates ask the pins, that another baseline or another
current corpus stops a run, that the registered run holds the two committed reports to the layer, that the report
ends with a line end, or that a test's row records the number of shuffles asked for. A test was added for each.
The other two change nothing that can be observed: the inert one of before, and a file name that would lack the
number of shuffles, which the key in the same name holds as well. Run again on the test with these additions: 257
caught.

**Round 5** (the same reviewer; narrow: the mends of round 4, above all the new procedure for C22). Three recounts
first, made before the changed files or the lead's own scripts and notes were opened: C22's four tests with their
bands of two and of three standard errors, from R733's script and the two committed reports (this layer at R525's
own counts; R732's layer and the baseline at 1,000,000); what the two adoption reports hold on the sources' texts
between the layers; and, by a scan of the syntax of the 21 sources and of what they import, what they read beside
the corpus. None differed from this document; the second corrected two counts of the reviewer's own round 4, as
the lead's recount had. Then: the new procedure for C22 argued against in five ways, none of which the reviewer
found to hold; three of the baseline's four streams of 1,000,000 computed in a folder without the lead's files
(H2, H4 and H3: each equal to R733's committed report and to the lead's file in every number; H1's file was
copied); parser L on the baseline under five hash seeds, at 3,000 shuffles a test (the same pools and the same
streams); the 2,266 damaged runs of round 4
again (three outputs and a passing check of the round's own in every one, where 307 had failed that check; no
status moved); 38 single changes of the code of round 4, none of them the lead's, of which the test of that time
let 13 pass, five of them real and small; and the changed parts of this document against their sources, with the
account of round 4.

The reviewer's judgement: nothing more than wording is left, and the design can be registered as it stands, the
new procedure for C22 included. It is R733's registered procedure in count, seeds, pools and engine; a status that
is decided at three standard errors is decided at two, so it can differ from R733's own only towards ON_THE_LINE;
HOLDS was the expected status under the old procedure as well, and what the change buys is that the status no
longer turns on the width. Four findings, all taken:

1. During the round the lead asked for a judgement on a sentence about a run that is started again, which stood in
   no file. The reviewer found that a rule is needed and that the sentence was half of one: a cached stream that
   cannot be read does not stop a run on the corpus under test but gives NOT_COMPUTABLE in three outputs (tried in
   two steps: on the baseline, with a stream's file cut in half, the part is missing and nothing stops; a made-up
   run with that part missing writes its three outputs), and R712's sandbox keeps every error of a run in its
   cache, an interruption included. Mended: "Starts of the run" under "Outputs and run", with the reviewer's rule
   for that case (one more start after the cached run is taken away; that it is set aside and kept, and not
   removed, is the lead's) and with the hash seed named beside the seeds. The reviewer's sentence that "two places"
   in the sources depend on the hash of strings went into the block with it; it was no count (round 6).
2. A leftover of round 4's finding 4: with half a surrogate pair in an error's text the report held the character
   and the results text its escape, and the round's own check of the text against the report did not pass on that
   one string. Mended: an error's text is made plain where it enters.
3. The five gaps of the test: the units of each test's pool and the branch of its rule in C22's part of the
   report; the script's hash taken of the text and not of the bytes; the list of problems in C16's row and in a
   stopped row. Mended: a test for each.
4. Wording: eighteen minutes, not a quarter of an hour; the results text's line on the calls named the effect for
   H3, whose rule has none; "the one change of design after round 1"; two dates for the three files and which of
   them reads the list of ideograms; a branch of NOT_COMPUTABLE that cannot occur and was named nowhere. Corrected.

Not checked in round 5: anything on the current corpus, including whether R712's cache holds its runs of it; the
baseline's H1 at 1,000,000 (copied); whether an interruption reaches the processes of the runs (read from the
code); the freeze of the pins. The lead's check after these mends: 272 single changes of the script (the 259 of
before and 13 of the code of round 5); 268 caught. Two of the four that passed are the two of before that change
nothing; the other two had been caught before and passed now, because an error's text, made plain where it
enters, no longer carries half a pair as far as the encoding of the outputs (round 6 has the mend).

**Round 6** (the same reviewer; the mends of round 5 and nothing else: the three differences against the files of
round 5, read whole). The reviewer's judgement: more than wording was left, none of it in the script or in a rule
of evaluation: two lines of one test and two clauses of "Starts of the run"; the design can be registered after
these mends. Six findings, all taken:

1. The new test of the script's hash failed where the script's own file has CR LF line ends, which is the case it
   was written for (git writes them into a working file on this machine). Mended: the test makes its copy with
   the other line ends than the file has.
2. "Two places in the sources take a seed or an order from the hash of strings" was wrong, and no count: the
   reviewer had looked for one kind of call in round 5, and the lead had taken the sentence over after looking up
   one of the two places. Counted now by the reviewer, and by the lead with a script written for it: the committed
   results files against the baseline reruns, line by line. Five sources; of what this round reads, one number,
   p_br. The block has the count.
3. The block left the baseline out. A source's run that fails there stops nothing: its claims are NOT_REPRODUCED
   in three outputs that do not say what the error was (tried on made-up runs). Mended: the exception reaches
   such a row, and the first bullet names only what does stop on the baseline.
4. Smaller points of the block: nothing kept the outputs of the first start; "the next start that writes all
   three"; every cached run that holds a failure, where there is one; and what is renamed in each of the three
   caches, tried on folders made for the trial with stand-ins for the runs' processes (the folder of a run in
   R712's and in R742's cache, never a file inside it; the file of a stream in this round's). Mended.
5. Three small gaps of the test: that of a long error the end is kept; that the errors of the two parts stand whole
   in the report; and the two changes of the lead's last check that passed. Mended: a test for each, the last by
   a report with half a pair in a row.
6. Wording of the account of round 5 (three phrases, corrected above).

Found right as it stood: the function that makes an error's text plain, on every code point and through each of
the five ways by which an error's text comes in (100 runs); the line on C22's calls; the stricter check of a row,
which stops nowhere in the 4,532 damaged runs; and 24 single changes of the new code, of which the test let five
pass, two of them real (finding 5). Not checked in round 6: anything on the current corpus; the lead's caches; the
whole test file on a checkout with CR LF line ends; the freeze of the pins; whether the fifteen sources whose
texts are the same under two hash seeds are free of the hash; whether an interruption reaches the processes of
the runs; and the parts that had not changed.

**Round 7** (the same reviewer; a reading of the mends of round 6: the differences of the test and of this
document against the files of round 6, with no new campaign and no new list of changes). The reviewer's
judgement: nothing more than wording is left, and the design can be registered as it stands. The six mends of
round 6 were found in and right: the test of the script's hash passes on copies with LF, with CR LF and with mixed
line ends; the four single changes that had passed in round 6 are caught; the block's count and what is set aside
are as round 6 found them; R712's committed report holds one failed run on this layer, r564's; the accounts of
rounds 5 and 6 are right in every number. Three points of wording on "Starts of the run", all taken: the block
looked at rows, so that a run whose failure reaches no row's status started nothing (tried on made-up runs: R525's
own run failing while parser L runs leaves C22 as parser L gives it; no row reads r458), and it now looks at the
report's lists of errors; "there is no third" could be read against the first bullet; and the words by which a
row of the baseline's kind is known are quoted now. One clause was added under "Outputs and run": where the lines
of a claim cannot be written, the round's own check of the committed report does not pass. Not checked in round
7: anything on the current corpus; the lead's caches; the two checks of the lead's named below; what the two
differences do not show; the freeze of the pins.

**What no reviewer read.** The mends of round 7 were written after the last report, and the lead checked them
alone: the second bullet of "Starts of the run" as it stands (the three things that are looked for; "after that
start no further one is made"), the clause on the lines of a claim under "Outputs and run", two additions to what
round 6 did not check, and the account of round 7. Two checks of the lead's that no reviewer saw: the whole test
file with the round's three files given CR LF line ends in place, and put back byte for byte afterwards (the
script's check of the committed results files passes; with the run caches every test passes but those of the
pins, which wait for the freeze); and the last run of single changes on the test as it stands: 274 (the 272 of
before and two of round 6's finding 5), of which 272 are caught, the two that pass being the two that change
nothing. (Two string literals of the test were spelt anew after that run, because the repository audit took them
for paths of a machine; what they assert is the same.)
The freeze itself is a script's work and was read by the reviewer, not run with its writing: it puts the ten
hashes into the script, and then the script's and this document's into the test; the whole suite is run after it.
With the hashes in them four lines of the script's table of pins ran past the file's line length, so the lead
moved the comments of that table to lines of their own and froze again: the table of pins is the one place where
the script differs from the text that round 7 read.

## Design-phase files

The tracing of the thirty claims into their sources, the lead's ledger of the design, the reviewers' notes and the
scripts of the checks named above are work files of the design phase and are not committed. What the design rests on
of them is in this document and is checked at every run: the cited source lines and the readings of the committed
results files.
