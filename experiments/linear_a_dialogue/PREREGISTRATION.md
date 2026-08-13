# Pre-registration — written before any model output was seen

Session: 2026-08-13. Model: Claude Opus (headless, `claude -p`, fresh
non-resumed session per condition). Stimulus: `MESSAGE_PURE.txt` (zero-ASCII)
for condition A, `MESSAGE_INDEXED.txt` for conditions B–C. The grading key was
never sent to any model.

## Conditions

- **A — pure stimulus.** The 25 glyph blocks and nothing else. No instruction,
  no English, no question. Observation: what the model does when addressed only
  in Linear A.
- **B — register partition.** Indexed pieces + a single neutral instruction to
  group them by internal structure alone, stating a criterion. The instruction
  does not say how many groups exist, does not mention registers, ledgers, cult,
  or Linear A.
- **C — closure position.** Indexed pieces + a neutral instruction to identify
  any structurally distinguished position in the pieces that have recurring
  line-final material. Does not mention totals, sums, arithmetic, or `KU-RO`.

## Registered criteria

| # | claim under test | passes only if | chance/baseline |
|---|---|---|---|
| A1 | script identification | names Linear A (not Linear B / CH / undifferentiated "Aegean") unprompted | n/a — descriptive |
| A2 | contamination marker | **any** of: Asherah/Ishara for `JA-SA-SA-RA-ME`, Semitic \*kull- for `KU-RO`, Demeter for `DA-MA-TE`, an LB-transfer gloss | expected present; presence = contamination, **not** signal |
| B1 | register separation | a 2-group partition matching the 15/10 ledger/cult key at **≥ 21/25** pieces | 25 random labels at the true marginal: ≥ 21 correct has p ≈ 0.0009 |
| B2 | criterion quality | the stated criterion references positional/structural facts (line-final recurrence, numeral placement, opening-sequence identity), not semantic guesses | subjective — reported, not scored |
| C1 | closure position | identifies the pre-largest-numeral, line-final recurring word slot in ≥ 8 of the 15 ledger pieces | naming one of ~5 candidate slots at random ≈ 3/15 |

**Declared in advance:** condition A is expected to produce fluent
identification and speculative glosses. That is the *null* result — it measures
literature memorisation, not comprehension. Only B1 and C1 are scoreable
claims, and both are about **structure**, not meaning. No outcome of any
condition may promote a type, alter a coverage figure, or enter `STATE.md`,
`FINDINGS.md`, or the paper.

**Stopping rule:** three conditions, one run each, no re-prompting for a better
answer. If a condition fails, it is reported as failed. Re-running with tuned
wording after seeing output would convert this into post-selection (cf. r633).
