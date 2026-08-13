# Experiment — headless Claude, addressed only in Linear A

**Status: EXPERIMENT TOOLING. Firewalled from the evidence chain.** Nothing
produced here may promote a type, move a coverage percentage, enter
`STATE.md` / `FINDINGS.md` / `PAPER_admin_system.md`, or be cited as evidence
about Linear A. See *What this cannot show*, below — it is the whole reason
this directory has a README.

## Files

| file | role |
|---|---|
| `build_prompt_corpus.py` | deterministic, stdlib-only generator |
| `PROMPT_CORPUS.md` | **what the model sees** — 25 pieces, Unicode Linear A glyph streams only |
| `KEY_DO_NOT_SHOW.md` | grading key — index → siglum, metadata, transliteration |

Selection: the 15 longest ledger texts (the corpus's richest structure) and the
10 longest cult/libation texts (its only genuinely connected-text register, the
r462 pericope), ranked by sign glyphs excluding numerals, fractions and
dividers — 1,039 sign glyphs in total.

> **If you modify the selector, gate the register split by ID series, never by
> the support field.** All 44 Zakros tablet-series records (ZA 1–33) are
> mistagged `Stone vessel` in this edition — the standing ZA support-tag guard
> (r529). A support-based test files six Zakros *ledgers* as cult objects, which
> would silently corrupt the ground truth for the register-separation probe
> below. This bug was present in the first draft of this script and is exactly
> the failure mode the guard exists to catch.

Two deliberate choices in what is withheld:

- **Glyphs, not transliteration.** `KU-RO` in Latin letters is a direct
  retrieval handle into the memorised literature. The Unicode stream is the
  least contaminated stimulus this corpus can offer.
- **No sigla.** "HT 13" identifies the tablet to any model that has read the
  field; pieces are indexed `01`–`25` instead, with the mapping in the key.

## What this cannot show

Claude has read the Linear A literature — Younger's sign tables, GORILA
transliterations, the sign-value conventions, and every published speculative
decipherment. Therefore:

**Fluent, confident "understanding" is the expected null result, and it is
evidence about the training corpus, not about Linear A.**

Expect specifically these, and treat every one as contamination:

| likely model output | status in this programme |
|---|---|
| `JA-SA-SA-RA-ME` = Asherah / Ishara | fails strict correspondence (r518, 0/25) |
| `KU-RO` = Semitic \*kull- "all" | at chance for a disyllable (r519, 0/18) |
| `A-TA-I-*301-WA-JA` = "gives/dedicates" | legacy gloss, removed from our own interpretive layer |
| `DA-MA-TE` = Demeter | circular LA-derived self-match (r518) |
| any Linear B transfer reading | fails the skeleton-match null (r508, 0/26) |

This is the **r642 circularity in a new guise**: homomorphic lookup dressed as
comprehension. The model can recover our *transliteration* from glyphs and then
recite the literature; that chain produces confident prose and zero information.
A model asserting a meaning is not evidence that the meaning is right — it is
evidence that somebody published it.

## What this *can* legitimately test

The defensible version treats the model as a **blind structure detector** and
scores it against structures this programme has already validated, with a null.
All of these are answerable from glyphs alone, and all are falsifiable:

1. **Register separation.** The 25 pieces are 15 ledger / 10 cult. Can the model
   partition them without being told the split exists? Chance-corrected against
   a random partition of the same sizes.
2. **Entry template.** Does it induce `PN < CLASSIFIER < COMMODITY < NUMERAL`
   (held-out accuracy 99.3%, r485) — i.e. does it predict where a numeral falls?
3. **Closure operator.** Does it flag the recurring final-position word before
   the largest number (our `KU-RO`) as structurally special, *without* being
   told it is a total? A positional claim, not a semantic one.
4. **Formula slot order.** Does the cult set yield a rigid recurring sequence
   (the r462 pericope, order-consistency C = 1.0)?
5. **Support-conditioned repeats.** Given only glyph streams, does it group the
   r657 repeat pairs the way support class does?

Each has a computable baseline, so each can *fail*. "Does it understand Linear
A" cannot fail and is therefore not a test.

**Pre-register the success criterion before running** — this repository's
standing discipline. A structure the model finds after you have seen its output
is a post-selected lead, not a result (cf. r633's roundel `A-` lesson).

## Running it headless

Fresh session per condition; no leading questions; never paste the key.

```bash
# one-shot: hand it the pieces and nothing else
claude -p --model opus "$(cat experiments/linear_a_dialogue/PROMPT_CORPUS.md)"

# structure probe (example condition 1), output captured for grading
claude -p --model opus \
  "$(cat experiments/linear_a_dialogue/PROMPT_CORPUS.md)

Partition these 25 pieces into groups by internal structure alone. Give the groups and your criterion." \
  > experiments/linear_a_dialogue/run_$(date +%Y%m%d)_partition.txt
```

For a genuinely Linear-A-only dialogue, send glyph strings as the entire user
turn and log what comes back; the model will answer in English regardless, which
is itself the first observation worth recording.

## Recording results

Keep transcripts in this directory as `run_<date>_<condition>.txt`, uncommitted
or committed as raw records only. If a result looks striking, the question to
ask first is always: *is this recoverable from the published literature?* If
yes, it is contamination. If no, it is a hypothesis to hand back to the
numbered programme, where it gets a null test like everything else.
