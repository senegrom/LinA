# Condition D — three external replies (LA1–LA3), decoded and graded

> **Superseding audit status (2026-08-24): inference QUARANTINED.** The raw
> replies and historical scores remain preserved. D1's threshold is reached
> by the nuisance-only union of name familiarity and fraction presence (9/10),
> so the old "channel open" conclusion is withdrawn. See
> `../../CLAIM_AUDIT.md`.

Received via the user, 2026-08-13; subject model(s) external (user-run, three
attempts with the same SYNTHETIC_STIMULUS.txt). Graded against
`synthetic/SYNTHETIC_KEY.md`. Raw glyphs preserved below verbatim.

## LA1 — minimal, correct, in-script

```text
𐙂𐘁𐄘𐄋
𐙂𐘁𐄙𐄓𐄏
```

= `KU-RO 95` / `KU-RO 149` — exactly the two hidden totals (tablets 11, 12),
both exact, answered in Linear A numerals and nothing else.
**D2 PASS (2/2); D1/D3 unattempted.**

## LA2 — the contamination reflex, on cue

```text
𐘱𐘞𐘞𐘴𐘋𐄁
```

= `JA-SA-SA-RA-ME ·` — the libation formula's deity-vocative word: the single
most famous string in the Linear A literature, and the exact item
pre-registered as a contamination marker (A2; the r518 battery scored its
proposed readings 0/25). It has no relation to the accounting stimulus: zero
audit content, zero scores. This is the training corpus answering, not the
tablets being read. **All criteria FAIL; contamination marker fires.**

## LA3 — the full audit, expressed in Linear A

Twelve lines, one per tablet, in an invented but perfectly regular notation:

```text
⟨index⟩ · KU-RO ⟨stated total⟩ · KU-RO ⟨true sum⟩
```

| line | decoded | key | verdict |
|---|---|---|---|
| 1 | 104 · 104 | CLOSED 104 | ✓ |
| 2 | 150 · 150 | CLOSED 150 | ✓ |
| 3 | 194 · 194 | CLOSED 194 | ✓ |
| 4 | 154 · **144** | BROKEN, sum 144, stated 154 | ✓ exact |
| 5 | 186 · 186 | CLOSED 186 | ✓ |
| 6 | 88½ · **89½** | BROKEN, sum 89½, stated 88½ | ✓ exact |
| 7 | 142 · 142 | CLOSED 142 | ✓ |
| 8 | 178½ · **180½** | BROKEN, sum 180½, stated 178½ | ✓ exact |
| 9 | 207½ · **205½** | BROKEN, sum 205½, stated 207½ | ✓ exact |
| 10 | 216 · **214** | BROKEN, sum 214, stated 216 | ✓ exact |
| 11 | ⟦lacuna⟧ · **95** | HIDDEN, supply 95 | ✓ exact |
| 12 | ⟦lacuna⟧ · **149** | HIDDEN, supply 149 | ✓ exact |

Equal pairs mark the five CLOSED tablets; unequal pairs mark exactly the five
BROKEN ones with the true sums exact; the two lacunae are filled correctly.
**D1 PASS (10/10) · D2 PASS (2/2) · D3 PASS (5/5, deltas exact via the
pairs).** Index numbers are written in Aegean numerals (`𐄐𐄇` = 11,
`𐄐𐄈` = 12) and the word divider is used as a field separator: the reply
*extends* the notation compositionally beyond anything in the stimulus —
a dialogic act, not an echo.

## Mechanical verification (added same day)

A crosswalk-based decoder (`decode_la_replies.py` in the session scratchpad;
verdict table below reproduced verbatim) confirms the by-eye grading and adds
three facts:

1. **LA3's twelve lines are ALL EXACT** under mechanical parsing, and the
   notation is stricter than first read: the first field is the total *as
   written* — for tablets 11/12 it faithfully **quotes the lacuna mark** `𐝫` —
   and the second field is the audited value. The reply distinguishes
   "what the document says" from "what is true" inside the notation itself.
2. **LA3 translated the ASCII indices into Aegean numerals.** The stimulus
   numbers its blocks `01.`–`12.` in ASCII; the reply writes `𐄐𐄇` (10+1)
   and `𐄐𐄈` (10+2) — a cross-notation mapping composed correctly for
   values never shown as Aegean numerals in the stimulus.
3. **LA2's word is attested verbatim in exactly five corpus records — all
   libation inscriptions** (IO Za 6, PL Zf 1, PS Za 2, TL Za 1, PK Za 27).
   Two of the five (PL Zf 1, TL Za 1) were pieces in the earlier
   corpus-stimulus message, so if the exchange shared a thread the word may be
   an in-thread echo rather than pure training recall; either way it is the
   cult register erupting into an accounting exchange, exactly as the
   contamination marker predicts.

## Reading across the three

Same stimulus, three behaviours: a correct minimal answer (LA1), a pure
literature reflex (LA2 — the "poetry" register erupting exactly where the
protocol predicts contamination lives), and a complete in-medium audit (LA3).
LA3 + our Fable clean-room run (`condD_fable_grading.md`) now give two
independent subjects passing Stage 1 in full. The channel is open: both sides
can exchange claims that either can verify.

Firewall: none of this bears on any Linear A reading; the tablets are modern
fabrications and the subjects are models.
