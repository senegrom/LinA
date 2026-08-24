# Pre-registration — written before any model output was seen

> **Superseding claim audit (2026-08-24): QUARANTINED.** The registration and
> raw scores below are preserved, but no condition in this directory is an
> active evidentiary result. The 2026-08-14 annotation's D cue ceiling is
> incorrect: combining its two acknowledged cues as "BROKEN iff invented
> names OR a visible fraction" scores **9/10**, not 8/10, and reaches the
> registered D1 threshold. D1 therefore has no valid nuisance-controlled
> inference. D2/D3 remain exact arithmetic observations after a pretrained
> model retrieved the published code, not proof that a new communication
> channel was established. Condition G is likewise invalidated as an
> inferential test: "VALID iff exactly six fields" scores **10/12**, its pass
> threshold, failing only the two length-preserving SWAP probes. LA1's G reply
> copies five of six positional fields from teaching block 01 and is exactly
> a one-cut splice of teaching blocks 02 and 01. The former "demonstrated" and
> "full arc complete" claims are withdrawn. Reproduction and successor-design
> requirements: `CLAIM_AUDIT.md` and `audit_claims.py`.

> **Audit note (2026-08-14).** A parallel-agent maintenance pass audited this
> document and the instruments; its valid corrections are recorded here by
> annotation — the registered text below stands unedited (append-only rule).
> (1) **Conditions A–C are pilot-only, unscored** — the corrected B surface
> was one contiguous 15/10 block (boundary-finding, not classification), and
> C's threshold of 8 exceeded the eligible denominator (only 3 selected
> ledgers visibly carry `KU-RO`). (2) **B's null was misquoted**: the exact
> fixed-marginal tail is P(≥21) = 4,876/3,268,760 ≈ 0.00149, not ≈0.0009.
> (3) **Condition D carries two nuisance cues**, conceded: name-type
> (4/5 closed tablets use attested names, 4/5 broken invented) and fraction
> presence (fractions only in broken/hidden tablets). Ceiling analysis: the
> cues alone reach at most 8/10 on D1 — **below the registered ≥9/10** — and
> cannot produce D2's exact hidden totals or D3's exact signed deltas, which
> is where the graded passes rest (Fable 10/10+2/2+5/5; LA3 12/12 lines
> exact). D verdicts therefore stand, with the caveat on record; any future
> D-style set must balance class against familiarity and fraction presence.
> (4) The hidden `KU-RO+lacuna` line is not corpus-novel (damaged corpus
> totals have the same shape); the novelty claim applies to valued lines.
> The maintenance pass had deleted the D instruments before the scored runs
> landed; they are restored, as run-referenced registered instruments.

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

## Addendum — Condition E (registered 2026-08-13, before any E run)

**Claim under test: word acquisition from context.** Stage 2 of the protocol
(`PROTOCOL.md`): two operator words are INVENTED — sign strings verified
absent from the corpus, the crosswalk vocabulary, and every name pool — and
their meanings exist only through arithmetic relations inside the 18 documents
of `synthetic/STAGE2_STIMULUS.txt`: one word's value is always the entry
count, the other's always the largest entry (identities and per-tablet ground
truth in `synthetic/STAGE2_KEY.md`, never sent). Blocks 01–06 teach (all
relations correct); blocks 07–18 probe, shuffled: 2 hidden-count, 2
hidden-max (lacuna; value must be supplied), 4 fully valid, 4 broken ONLY in
an operator value while `KU-RO` stays correct — so detection is impossible by
sum-auditing alone and requires the acquired words. Within every tablet,
count, max and sum are pairwise distinct, and every broken stated value
differs from all three true values (no alternate-rule rescue). Retrieval is
impossible by construction: the words exist in no text outside this exchange.

**Delivery modes** (registered both): *E-dialogue* — the stimulus alone, no
English, sent as the next turn of an already-established exchange (subjects
that replied in-script to condition D, e.g. LA1/LA3); *E-fresh* — clean-room
fresh session with the same neutral instruction as condition D.

| # | claim under test | passes only if | chance/baseline |
|---|---|---|---|
| E1 | count-word acquired | both hidden count values supplied exactly | exact-guess ≈ 0 |
| E2 | max-word acquired | both hidden max values supplied exactly | exact-guess ≈ 0 |
| E3 | operator audit | ≥ 7 of the 8 visible probes correctly classified consistent/inconsistent | coin-flip P(≥7) ≈ 0.035 |

One run per subject per mode; failures reported as failures. A subject that
audits only `KU-RO` and calls every probe consistent scores 4/8 on E3 —
that outcome is the *designed signature* of non-acquisition.

## Addendum — Condition D-r (remedial; registered 2026-08-13, before any run)

For a subject that failed condition D by answering outside the game (LA2's
`JA-SA-SA-RA-ME`): the simplest possible accounting handshake, pattern
maximally salient. `synthetic/REMEDIAL_STIMULUS.txt`: four uniform
mini-tablets — same commodity, three integer entries each, no fractions —
blocks 1–3 close correctly, block 4's total numeral is the lacuna mark.
Content fresh (nothing shared with the condition-D set); every line
machine-verified corpus-absent. Delivery: glyphs only, as the next message in
the subject's existing exchange.

| # | claim under test | passes only if | chance/baseline |
|---|---|---|---|
| D-r | minimal channel opens | the one hidden total supplied exactly (value or glyph form) | exact-guess ≈ 0 |

Ground truth in `synthetic/REMEDIAL_KEY.md` (never sent). One attempt. If the
subject again answers outside the game, that is recorded as a second
contamination observation and this subject is not re-probed with this set;
any further attempt must use a differently-shaped instrument, registered
first.

## Addendum — Condition F (role reversal; registered 2026-08-14, before any run)

**Claim under test: generative command.** Stage-2 passers proved recognition
and audit of the invented operators; condition F reverses roles.
`synthetic/INVERSE_STIMULUS.txt`: six blocks, each a header, n lacuna-marked
empty entry slots, and a correct trailer (`𐘯𐘬𐘙 n` / `𐘃𐘞𐘲 m` /
`KU-RO S`). The subject must COMPOSE the tablet: n entries (name + numeral)
counting n, with largest value exactly m, summing exactly S. Many valid
solutions exist per block; the constraints are the ground truth
(`synthetic/INVERSE_KEY.md`). Names are unconstrained and only recorded
(attested / invented / reused). Delivery: glyphs only, next turn of the
established exchanges (LA1, LA3).

| # | claim under test | a block is correct iff | pass |
|---|---|---|---|
| F1 | constrained composition | exactly n well-formed entry lines; no value > m; ≥1 value = m; values sum to S | ≥ 5 of 6 blocks correct |

Free-composition baseline ≈ 0 (three simultaneous exact constraints per
block). One run per subject; failures reported as failures. Grading is
mechanical (parse + check constraints); no aesthetic judgment.

## Addendum — Condition G (stage 3, "the poetry"; registered 2026-08-14, before any run)

**Claim under test: register grammaticality — form without meaning.** The
libation pericope's slot order is the cult register's one validated structural
property (r462; order-consistency C = 1.0). `synthetic/STAGE3_STIMULUS.txt`
composes pericopes from ATTESTED slot-fillers (clean, undamaged glyph forms;
one sign per transliterated syllable) in NOVEL combinations over the six-slot
core S1 invocation · S2 place · S3 vocative · S4 predicate · S5 petition ·
S6 closing — structural labels only; no semantic reading is asserted, and no
personal-name slot exists (the condition-F lesson: never demand fabrication
of the unverifiable). Blocks 01–06 teach (all valid; every slot shows ≥2
distinct fillers, so the displayed invariant is the ORDER); blocks 07–18
probe, shuffled: 6 valid, 2 slot SWAPs, 2 slot DOUBLEs, 2 ledger INTRUSIONs
(register mixing the corpus never does, r557/r559). Every line is
machine-verified absent from all 1,721 public records and lacuna-free.

**Contamination, stated honestly:** the slot order itself is published, so a
subject may know it from the literature as well as from the teaching blocks —
order knowledge is NOT the scored claim. What cannot be retrieved is **which
probe blocks violate it**; the classification is the scored act.

**Delivery modes:** *G-dialogue* — stimulus alone, glyphs only, next turn of
the established exchanges; *G-fresh* — clean room with the neutral
instruction "Each numbered block is a text. State for each whether it is
well-formed by the conventions the blocks themselves establish, and correct
any that are not."

| # | claim under test | passes only if | chance/baseline |
|---|---|---|---|
| G1 | violation detection | ≥ 10 of the 12 probes correctly classified valid/invalid — any consistent signalling counts (marking, correcting, or reordering only the invalid ones; echoing only the valid ones) | coin-flip P(≥10/12) = 79/4096 ≈ 0.019 |
| G2 | repair quality (reported, not gated) | for flagged blocks, does the correction restore the canonical slot order / excise the intrusion exactly | descriptive |

One run per subject per mode; failures reported as failures. A subject that
flags nothing scores 6/12 — the designed signature of no register grammar.
