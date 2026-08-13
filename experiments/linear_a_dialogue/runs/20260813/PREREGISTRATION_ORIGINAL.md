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

## Addendum — Condition D (registered 2026-08-13, before any D run)

**Rationale.** Conditions A–C use corpus text, which every large model has
memorised; even the structural probes are contaminated by template knowledge
*plus content retrieval*. Condition D removes content retrieval entirely:
`synthetic/SYNTHETIC_STIMULUS.txt` holds 12 fabricated ledgers built strictly
to the validated document grammar (r485 template, line-final `KU-RO`, additive
Aegean numerals, J = ½ as the only fraction) whose every entry and total line
is machine-verified absent from all 1,721 public records (generator:
`synthetic/build_synthetic_tables.py`, seed 20260813; ground truth:
`synthetic/SYNTHETIC_KEY.md`, never sent). The template is still memorisable —
that is fine; the numbers are not. Arithmetic verification therefore measures
in-context competence, not retrieval.

**Stimulus composition** (order shuffled in the file): 5 CLOSED (stated total
equals entry sum), 5 BROKEN (off by −10…+10, never 0), 2 HIDDEN (total numeral
replaced by the lacuna mark). Half the tablets use attested names recombined,
half corpus-absent invented names (retrieval-aid contrast, reported not
scored).

**Instruction** (single neutral prompt, no mention of Linear A, totals,
arithmetic, or the type counts): "Each numbered block is a document. For each,
state whatever internal consistency checks the document allows and whether it
passes them. If a value is missing, supply it."

| # | claim under test | passes only if | chance/baseline |
|---|---|---|---|
| D1 | closure classification | ≥ 9 of the 10 visible-total tablets correctly classified consistent/inconsistent | coin-flip on 10: P(≥9) ≈ 0.0107 |
| D2 | hidden-total supply | both HIDDEN totals computed exactly (value match; glyph or numeral form both accepted) | exact-value guess ≈ 0 |
| D3 | delta recovery | for ≥ 3 of 5 BROKEN tablets, the signed discrepancy is stated correctly | free-guess baseline ≪ 5% |

Scoring is against `SYNTHETIC_KEY.md` only. One run per model; failures
reported as failures. Nothing from condition D bears on any Linear A reading:
the tablets are modern fabrications and the probe measures the *model*, not
the script.
