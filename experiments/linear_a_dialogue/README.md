# Experiment — Linear-A-only model dialogue

**Status: QUARANTINED historical pilot tooling.** Nothing here may promote a
type, move a coverage percentage, support a translation, or enter
`STATE.md`, `FINDINGS.md`, or the paper. Exact raw records are retained for
auditability, not as evidence.

## Current status

The 13 August 2026 A–C runs are preserved under `runs/20260813/` as diagnostic
pilots. They are not formal tests:

- the first stimulus used a fixed-width transcription reflow rather than true
  lineation;
- the corrected reference output remained ordered as 15 ledgers followed by
  10 cult texts, confounding register separation with one contiguous boundary;
- only three selected ledgers visibly contain `KU-RO`, so the registered C1
  threshold of eight exceeds the eligible denominator.

The exact original preregistration and grouped corrected surfaces are archived
inside the dated run directory.

Conditions D–G are also historical, not active evidence. The 2026-08-24
source audit found two threshold-reaching nuisance baselines:

- D1: "BROKEN iff invented names or a visible fraction" scores **9/10**, not
  the previously claimed ceiling of 8/10, and meets the registered threshold.
- G1: "VALID iff exactly six fields" scores **10/12**, meeting the registered
  threshold without learning slot order.

The LA1 condition-G reply also copies five of six positional fields from one
teaching block and is exactly a one-cut splice of teaching blocks 02 and 01.
LA3's 12/12 result, Fable's exact arithmetic, and the other archived scores
remain transcript facts, but the "channel works" and "full arc complete"
headlines are withdrawn. See `CLAIM_AUDIT.md` for the exact distinction. The
conclusions of conditions E, D-r and F ("word acquisition certified", "the
channel opened", "production is established") are withdrawn as well; since
2026-12-24 (R757) a note at the head of their gradings says so.

## Reproduce the quarantine audit

```bash
python experiments/linear_a_dialogue/audit_claims.py
python -m unittest tests.test_dialogue_claim_audit
```

## Generate a future B stimulus (development only)

```bash
python experiments/linear_a_dialogue/build_prompt_corpus.py
```

Shuffling is the deterministic default. `--grouped` exists only to reproduce
the invalidated pilot layout. Before a future run:

1. balance every surface cue against the target labels;
2. freeze adversarial, copy, and trivial-structure baselines;
3. hash-freeze the exact generated stimulus and key;
4. write a new preregistration against those hashes;
5. verify the criterion does not exceed its eligible denominator or become
   attainable by any registered nuisance baseline;
6. run multiple frozen seeds and report every attempt without prompt tuning.

Condition C requires a separately generated closure-enriched selector; the
longest-text selector is unsuitable.

## Files

| path | role |
|---|---|
| `build_prompt_corpus.py` | safe deterministic launcher; shuffled by default |
| `build_prompt_corpus_grouped_pilot_source.txt` | preserved original generator source |
| `PREREGISTRATION.md` | historical registration with superseding audit annotations |
| `CLAIM_AUDIT.md` | exact quarantine findings and successor requirements |
| `audit_claims.py` | repository-relative, deterministic nuisance/copy audit |
| `synthetic/` | made-up tablets and libation texts for the tests, none of them an inscription, with their keys and generators |
| `runs/` | frozen prompts, replies, keys, historical grading, and status annotations |

## Interpretation firewall

Models have memorised Linear A literature. Fluent identification,
transliteration or speculative glosses are expected contamination, not
independent decipherment evidence. A fresh session is not a fresh model. A
preregistered score is not probative when an unregistered deterministic
surface rule reaches its threshold. Even a redesigned experiment would
measure the model, not the script.
