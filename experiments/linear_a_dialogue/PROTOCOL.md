# First-contact protocol — Linear A as an alien civilisation's language

> **QUARANTINED (2026-08-24).** This is a preserved historical protocol, not
> an active evidentiary programme. A source-level audit found that post-hoc
> nuisance-only rules reach the registered pass thresholds in conditions D
> and G. The literal transcripts and scores remain archived, but the former
> "channel demonstrated" and "full arc complete" interpretations are
> withdrawn. See `CLAIM_AUDIT.md` and `audit_claims.py`. Two sentences on the
> corpus were corrected on 2026-12-24 (R757): what most of it is, and what the
> tests of the formula words have shown.

**Framing.** Treat the script as the language of an alien civilisation: no
shared vocabulary, no informant, no bilingual. Establish communication where
verification is possible — **accounting** — and only then climb toward
registers where it is not — **poetry**. This is the Lincos/CETI ordering
(mathematics first, because arithmetic is the one channel where both parties
can *check* each other), and it happens to match the corpus itself, most of
which comes from administration; the libation pericope is the only
connected-text "poetry" the civilisation left us.

**The governing caveat.** The civilisation is not answering; the
corpus is frozen, and our interlocutors are models trained on human literature
*about* it. Two firewalls follow. (1) Corpus stimuli measure retrieval, not
communication — so every scoreable exchange uses **synthetic documents whose
content exists in no publication** (machine-verified), built strictly to
validated document grammar. (2) Nothing any model says in this protocol bears
on any Linear A reading, value, or coverage figure — the protocol measures the
models, never the script. Novel quantities do not make the decoding convention
novel: the models may already know the published template, numerals, and
formulae used to read those quantities.

## Stage 1 — accounting (historical; inference quarantined)

The historical criterion exchanged ledgers whose internal arithmetic was the
shared ground truth. It treated auditing an unseen ledger, flagging broken
ones with signed discrepancies, and supplying missing totals **in the script's
own numeral system** as communication at the accounting level. The audit below
shows that the instrument did not isolate that inference.

- Instrument: `synthetic/SYNTHETIC_STIMULUS.txt` (12 tablets: 5 closed /
  5 broken / 2 hidden totals; condition D, pre-registered).
- Archived result: a **fresh session** of Fable received 10/10 + 2/2 + 5/5
  (`runs/20260813/condD_fable_grading.md`). "Fresh" never meant an untrained
  or domain-naive model; the reply explicitly used prior Linear A catalogue,
  *KU-RO*, and numeral knowledge.
- Audit result: the rule "BROKEN iff invented-name cue OR visible-fraction
  cue" scores **9/10**, exactly the registered D1 threshold. The previous
  note's claimed 8/10 cue ceiling considered the cues separately and was
  wrong. D1 is not a valid test against nuisance structure.
- The exact D2 totals and D3 deltas remain transcript facts and demonstrate
  arithmetic once the pretrained convention is retrieved. They do not, by
  themselves, establish a newly opened communication channel.

## Stage 2 — extend the channel: teach new words ostensively

With arithmetic established, *define new vocabulary through it*. Introduce
**invented operator words** — sign strings that exist nowhere in the corpus or
literature — whose meaning is fixed only by a verifiable relation in the
documents we send (e.g. a line whose value is always the entry count; another
always the largest entry). Supplying hidden values is the intended acquisition
probe. In this archived suite it is a model-behaviour observation, not a
certified language event; any successor must randomise the code between runs
and beat frozen surface/copy baselines. This is condition E
(`synthetic/build_stage2_operators.py`), as historically registered.

Later stage-2 extensions, same pattern: the corpus's own KI-RO / PO-TO-KU-RO
machinery applied to novel numbers (known-word application, weaker claim);
role reversal (the interlocutor composes tablets with a planted error for us
to find — command, not just comprehension); multi-tablet bookkeeping
(a quantity carried from one document into the next).

## Stage 3 — poetry (historical; inference quarantined)

The libation pericope is the corpus's only connected-text register, and it has
one testable property: a rigid slot order (r462; order-consistency C = 1.0 on
16 inscriptions). Its meaning is not known: no semantic reading of the formula
words has passed a test (most could not have: R688, R724). So the *only* honest
probe is **grammaticality, not translation**: synthetic pericopes built from
attested slot-fillers, half respecting the slot order, half violating it
(swapped slots, doubled slots, register-mixed intrusions), judged
valid/invalid blind. A valid design would need to distinguish order learning
from simpler surface rules. This instrument does not: "VALID iff exactly six
fields" scores **10/12**, the registered G1 pass threshold, because only the
two SWAP probes preserve field count. The coin-flip null is therefore
inadequate.

LA3's archived 12/12 score and explicit repairs remain descriptive facts, but
they were not tested against a preregistered adversarial baseline. LA1's
six-field reply is not an exact full-line echo, yet five of six positional
fields copy teaching block 01 and the whole line is a one-cut splice of
teaching blocks 02 and 01. It is not evidence of generative grammar. The
former full-arc conclusion is withdrawn.

## Standing rules

1. The archived exchanges are non-evidentiary. Any successor must preregister
   criteria and a competitive adversarial baseline battery before output is
   seen, then report every run.
2. Stimulus content is machine-verified absent from all 1,721 public records.
3. Grading keys never enter any model's context. "Fresh session" means only
   no resumed conversation and no repository path; it says nothing about
   training-data exposure.
4. Transcripts are archived verbatim under `runs/`; graded records name their
   key and criteria.
5. Nothing produced here may enter `STATE.md`, `FINDINGS.md`, the paper, or
   any evidence surface. This directory is a quarantined methods archive.
