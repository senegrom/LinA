# First-contact protocol — Linear A as an alien civilisation's language

**Framing.** Treat the script as the language of an alien civilisation: no
shared vocabulary, no informant, no bilingual. Establish communication where
verification is possible — **accounting** — and only then climb toward
registers where it is not — **poetry**. This is the Lincos/CETI ordering
(mathematics first, because arithmetic is the one channel where both parties
can *check* each other), and it happens to match the corpus itself: 95.5% of
everything written in Linear A is formula, names and numbers, and the libation
pericope is the only connected-text "poetry" the civilisation left us.

**The honest caveat, stated once.** The civilisation is not answering; the
corpus is frozen, and our interlocutors are models trained on human literature
*about* it. Two firewalls follow. (1) Corpus stimuli measure retrieval, not
communication — so every scoreable exchange uses **synthetic documents whose
content exists in no publication** (machine-verified), built strictly to
validated document grammar. (2) Nothing any model says in this protocol bears
on any Linear A reading, value, or coverage figure — the protocol measures the
*channel*, and the models, never the script.

## Stage 1 — accounting: open a verifiable channel  ✅ demonstrated

Exchange ledgers whose internal arithmetic is the shared ground truth.
A party that can audit a ledger it has never seen, flag the broken ones with
signed discrepancies, and supply missing totals **in the script's own numeral
system** has established communication at the accounting level — every claim
in the exchange is checkable by both sides.

- Instrument: `synthetic/SYNTHETIC_STIMULUS.txt` (12 tablets: 5 closed /
  5 broken / 2 hidden totals; condition D, pre-registered).
- Status: **fresh Fable agent passed 10/10 + 2/2 + 5/5**
  (`runs/20260813/condD_fable_grading.md`), including unprompted
  fraction-conditionality reasoning. The channel works.

## Stage 2 — extend the channel: teach new words ostensively

With arithmetic established, *define new vocabulary through it*. Introduce
**invented operator words** — sign strings that exist nowhere in the corpus or
literature — whose meaning is fixed only by a verifiable relation in the
documents we send (e.g. a line whose value is always the entry count; another
always the largest entry). If the interlocutor can supply hidden values of a
word it has never seen in any training text, it has *acquired a word from
context* — the first genuinely language-like event the protocol can certify.
This is condition E (`synthetic/build_stage2_operators.py`), pre-registered
before any run. Retrieval is impossible by construction: the words do not
exist outside our exchange.

Later stage-2 extensions, same pattern: the corpus's own KI-RO / PO-TO-KU-RO
machinery applied to novel numbers (known-word application, weaker claim);
role reversal (the interlocutor composes tablets with a planted error for us
to find — command, not just comprehension); multi-tablet bookkeeping
(a quantity carried from one document into the next).

## Stage 3 — poetry: structure without verification

The libation pericope is the corpus's only connected-text register, and it has
one testable property: a rigid slot order (r462; order-consistency C = 1.0 on
16 inscriptions). Meaning is not recoverable — r518 showed every semantic
reading of the formula words fails its null — so the *only* honest probe is
**grammaticality, not translation**: synthetic pericopes built from attested
slot-fillers, half respecting the slot order, half violating it (swapped
slots, doubled slots, register-mixed intrusions), judged valid/invalid blind.
A model that separates them above chance has learned the civilisation's
*poetics* — its form — while its semantics stay dark, which is precisely this
programme's long-standing position: **function recovered, language mostly
not.**

**Status: ✅ demonstrated** (condition G, `runs/20260815/`): LA3 scored 12/12
with all four order violations repaired exactly to canon and both register
intrusions isolated — after declaring the grammar as a formula over six
self-invented slot variables. LA1 answered the grammar question by composing
a novel valid pericope (registered criterion unattempted; the composition is
recorded). The protocol's full arc — accounting, vocabulary, composition,
poetry — is complete.

## Standing rules

1. Every scoreable exchange is pre-registered (criteria + baselines) before
   any output is seen; one run per condition; failures are reported.
2. Stimulus content is machine-verified absent from all 1,721 public records.
3. Grading keys never enter any model's context; subjects run in clean rooms
   (fresh sessions, no repository paths).
4. Transcripts are archived verbatim under `runs/`; graded records name their
   key and criteria.
5. Nothing produced here may enter `STATE.md`, `FINDINGS.md`, the paper, or
   any evidence surface. The protocol measures models and channels; the
   decipherment programme measures the script. The two never mix.
