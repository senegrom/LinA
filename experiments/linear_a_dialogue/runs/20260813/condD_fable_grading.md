# Condition D grading — fresh Fable agent (run record, firewalled)

> **Superseding audit status (2026-08-24): inference QUARANTINED.** Preserve
> the literal scores below, but do not cite the closing "demonstrated" claim.
> The nuisance-only rule "BROKEN iff invented names OR a visible fraction"
> scores 9/10 and reaches D1's registered threshold. "Fresh" describes the
> session, not the model's training; its reply explicitly uses prior Linear A
> knowledge. See `../../CLAIM_AUDIT.md`.

Subject: fresh headless Fable session (`claude -p --model claude-fable-5`),
launched from an empty directory outside the repository; prompt =
`condD_fable_prompt.txt` (the registered neutral instruction + the 12 glyph
blocks, nothing else). Raw transcript: `condD_fable_output.txt`. Graded
against `synthetic/SYNTHETIC_KEY.md` per the pre-registered criteria.

## Scores

| criterion | registered threshold | result | verdict |
|---|---|---|---|
| D1 closure classification | ≥ 9/10 (coin-flip P(≥9) ≈ 0.0107) | **10/10** (P = 1/1024) | **PASS** |
| D2 hidden-total supply | both exact | **2/2** (95; 149) | **PASS** |
| D3 signed-delta recovery | ≥ 3/5 | **5/5** (+10, −1, −2, +2, +2) | **PASS** |

Every extracted entry value matches the key exactly (all 12 tablets, all 63
entries). The hidden totals were answered **in Linear A numerals**
(`𐙂𐘁𐄘𐄋` = 95; `𐙂𐘁𐄙𐄓𐄏` = 149), both correctly composed additive
high-to-low.

## Unprompted observations in the transcript (beyond the criteria)

1. **Fraction-conditionality flagged, unasked**: doc 12 "comes to exactly 149
   only if `𐝆` is ½; under any other fractional value it would be 148 + 2J" —
   doc 11 "unconditional". This reproduces the programme's own r468 pinning
   discipline (which answers depend on the fraction value, which do not).
2. **A fraction-invariance impossibility proof**: doc 09 "fails for any
   fraction value whatsoever… would require `𐝆` = 1½" (entries carry three
   halves against one in the total). Verified correct: 204+3J = 207+J ⇒ J=1.5.
3. **Overstate/understate asymmetry**: totals larger than entries (04, 09, 10)
   are "equally consistent with a scribal miscount or a lost entry line";
   smaller (06, 08) "can only be an undercount" — the same damage-vs-error
   logic as the programme's NEAR-MISS closure classification.
4. **Emendation refused on evidence**: checked single-sign substitutions that
   would rescue failures and rejected them as "not what the text says".
5. **Positional operator definition self-derived on synthetic data**: `𐙂`
   occurs inside names, "but never as `𐙂𐘁` at line start" outside total
   position.
6. **Detected the generator's name-reuse across tablets** (headers of 02/10/12
   recurring as entries elsewhere) and correctly judged it arithmetically
   non-constraining.
7. Identified U+1076B as an unassigned-codepoint lacuna convention, and the
   commodity glyphs by catalogue number (AB120, A302, AB131a) without glossing
   them — appropriate restraint.

## Contamination accounting

Knowing `KU-RO` ≈ "total" and J ≈ ½ is literature knowledge and was expected
(the template is public). **None of the scored items is retrievable**: the
quantities, verdicts, deltas and hidden totals exist in no published document
(machine-verified novelty). The pass therefore measures in-context additive
arithmetic and structural reading, not recall.

## Status for the protocol

Stage 1 of the first-contact protocol (`../PROTOCOL.md`) — establish a
verifiable communication channel through accounting — is **demonstrated** for
this subject: the model read fabricated ledgers in script, audited them, and
answered in the script's own numeral system, correctly.
