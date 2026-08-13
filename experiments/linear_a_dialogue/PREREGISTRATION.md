# Linear-A-only dialogue experiment — post-audit status

The exact preregistration written before the 13 August 2026 A–C runs is
preserved at:

```text
runs/20260813/PREREGISTRATION_ORIGINAL.md
```

## Adjudication

The A–C material is **pilot-only and not formally scored**.

- **A:** descriptive raw record only.
- **B:** invalidated because the corrected committed surface was one contiguous
  15-ledger/10-cult block. The task could be solved by boundary finding rather
  than 25-piece classification.
- **C:** invalidated because only three selected ledger pieces visibly contain
  `KU-RO`, while the registered pass threshold required eight successes.

The fixed-marginal null quoted for B was also mismatched. For a uniformly
random fixed 15/10 partition with exchangeable group labels:

```text
P(at least 21 correct) = 4,876 / 3,268,760 = 0.001491697...
```

The earlier `≈0.0009` figure corresponds to a different independent-label
binomial null.

## Condition D

The synthetic D draft was removed before any scored run. Its design audit found
that nuisance variables alone could meet the D1 passing threshold, and its
hidden `KU-RO + lacuna` line was not corpus-novel. The deleted draft remains
recoverable from Git history but is not an active preregistration.

## Requirements for any replacement

A future B or C run requires a new preregistration tied to the exact stimulus
hash. B must use the shuffled generator output. C requires a separately selected
closure-bearing corpus whose eligible denominator is frozen before output is
seen. Any synthetic replacement must balance class against familiarity and
fraction presence, pin the exact numeral-conflict set, and define discrepancy
sign convention explicitly.
