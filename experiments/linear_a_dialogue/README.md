# Experiment — Linear-A-only model dialogue

**Status: firewalled pilot tooling.** Nothing here may promote a type, move a
coverage percentage, or enter `STATE.md`, `FINDINGS.md`, or the paper.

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
inside the dated run directory. Active prompt/key files are generated locally
and intentionally untracked.

The synthetic conditions D/D-r/E/F (fabricated tablets; invented operator
words) are ACTIVE and scored: see `PREREGISTRATION.md` (registered criteria +
the 2026-08-14 audit note conceding two nuisance cues in D, whose graded
passes rest on exact values the cues cannot produce) and the graded run
records under `runs/20260813/` and `runs/20260814/`. Headline results:
Stage 1 (arithmetic audit) passed by a clean-room Fable run and external
subject LA3; Stage 2 (ostensive acquisition of two invented words) passed by
LA1 and LA3. The registered instruments and keys live in `synthetic/`.

## Generate a future B stimulus

```bash
python experiments/linear_a_dialogue/build_prompt_corpus.py
```

Shuffling is the deterministic default. `--grouped` exists only to reproduce
the invalidated pilot layout. Before a future run:

1. hash-freeze the exact generated stimulus and key;
2. write a new preregistration against that hash;
3. verify the criterion does not exceed its eligible denominator;
4. run once, with no prompt tuning after inspecting output.

Condition C requires a separately generated closure-enriched selector; the
longest-text selector is unsuitable.

## Files

| path | role |
|---|---|
| `build_prompt_corpus.py` | safe deterministic launcher; shuffled by default |
| `build_prompt_corpus_grouped_pilot_source.txt` | preserved original generator source |
| `PREREGISTRATION.md` | post-audit status and future requirements |
| `runs/20260813/` | frozen raw pilot records, original preregistration and grouped reference surfaces |

## Interpretation firewall

Models have memorised Linear A literature. Fluent identification,
transliteration or speculative glosses are expected contamination, not
independent decipherment evidence. Only preregistered structural behavior
against an explicit null can be scored, and even then it measures the model,
not the script.
