# Dialogue experiment claim audit

**Status: QUARANTINED — historical model-behaviour records only.** The raw
prompts, replies, keys, and original score files remain preserved. Their exact
scores may be reported descriptively, but they do not support the former
"channel demonstrated" or "full arc complete" conclusions. Nothing in this
directory is evidence for a Linear A translation, sign value, or semantic
reading.

Audit date: 2026-08-24. Reproduce the checks from the repository root:

```bash
python experiments/linear_a_dialogue/audit_claims.py
python -m unittest tests.test_dialogue_claim_audit
```

## Exact findings

| claim surface | registered threshold / old claim | reproducible countercheck | consequence |
|---|---:|---:|---|
| Condition D, visible-total classification (D1) | pass at 9/10; audit note claimed nuisance ceiling 8/10 | predict **BROKEN** iff the tablet has invented names **or** a visible fraction: **9/10**, missing only block 02 | D1's registered null is invalid; its pass cannot distinguish arithmetic audit from the two surface cues |
| Condition G, probe classification (G1) | pass at 10/12 against a coin-flip null | predict **VALID** iff the text has exactly six fields: **10/12**, missing only the two six-field SWAP probes (10 and 18) | G1's registered null is invalid; field count alone reaches the pass line |
| LA1 condition-G composition | described as a novel six-slot composition rather than an echo | five of six positional fields equal teaching block 01; the whole reply is exactly teaching block 02's first field followed by teaching block 01's remaining five | exact whole-line non-equality is an inadequate novelty test; this reply is a one-cut splice of displayed examples |
| "fresh Fable" | presented as a fresh agent/session | the archived output explicitly invokes Linear A, *ku-ro*, AB120, and Aegean numeral knowledge not taught in the prompt | "fresh" means a new session only, not a domain-naive or independently trained subject |

The D nuisance rule is the union of the two cues already acknowledged in the
2026-08-14 note. Scored separately, either cue reaches 8/10; combined, they
reach 9/10. The old ceiling silently considered the cues one at a time.

For G, all six valid probes have six fields. The two DOUBLE and two INTRUSION
probes have seven, so a field-count rule gets those ten cases right and fails
only the two SWAP cases. The registered binomial calculation assumes
exchangeable coin flips and therefore does not describe this instrument.

Conditions E, D-r and F were not audited with a rule of their own, and their
gradings (`runs/20260814/`) stood without a note until 2026-12-24 (R757). Their
conclusions, "word acquisition certified", "the channel opened" and "production
is established", are withdrawn as well: no simpler rule was fixed before the
runs against which the scores could be held, and the two invented words had the
same meanings for every subject. What a successor has to do about it stands
below (requirements 2 and 4).

## What remains true

- The archived Fable output contains the recorded 10/10 D1 classifications,
  both hidden totals, and all five signed deltas. The audit does not alter
  those literal transcript facts.
- The archived LA3 output received the recorded 12/12 G1 score and supplied
  explicit repairs for the swap/double probes. That is a descriptive model
  behaviour, not a validated test of learning or communication.
- The post-hoc counterrules above are diagnostics, not preregistered models.
  Their role is limited: reaching the registered thresholds proves the old
  nulls were too weak; it does not establish a replacement scientific effect.

## Why the former headlines are withdrawn

D2 and D3 demonstrate ordinary arithmetic after a pretrained model retrieves
the published Linear A ledger template, numeral system, and *KU-RO* convention.
The prompt did not teach that code. Calling the run a newly opened
communication channel therefore exceeds what the design isolates.

Likewise, LA3's G output is interesting, but the published slot order was in
model training and was displayed six times in the teaching set. With G1's
pass threshold already attainable from field count and no preregistered
adversarial baseline, the run cannot support the claim that the model learned
the register's grammar from the exchange. LA1's reply requires only a
one-crossover copy operation. The "full arc" narrative is therefore retired.

## Requirements for any successor

1. Balance name familiarity, fractions, field count, line count, token count,
   anomaly position, and glyph/lexeme frequency across labels.
2. Freeze an adversarial baseline battery before model runs. A pass must beat
   the strongest registered baseline and succeed separately on every anomaly
   family, especially equal-length swaps.
3. Hold out complete templates and source objects, and score overlap,
   longest copied span, nearest teaching example, and one-/two-crossover
   baselines for composition.
4. If the claim is acquisition from the exchange, use a counterfactual code
   whose operator meanings and numeral mapping are taught inside that exchange
   and randomized between runs; do not rely on published Linear A conventions.
5. Record model identifier, provider, decoding settings, prompt hash, and run
   time. Say "fresh session" only; make no claim about unknown training data.
6. Use multiple frozen seeds and independent subjects, with blind mechanical
   grading. Report all attempts and uncertainty; do not infer significance
   from a coin-flip null when deterministic surface strategies exist.

Until such a successor is preregistered and independently replicated, the
dialogue directory is a quarantined methods archive.
