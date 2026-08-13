# ChatGPT's Linear A reply — decoded and traced (run record, firewalled)

Stimulus: `MESSAGE_PURE.txt` as of `8ba3c49` (the pre-line-fix version).
Decoder: `decode_chatgpt_reply.py` (r620 crosswalk values; greedy
longest-match provenance against the exact stimulus). Full output:
`chatgpt_reply_decoded.txt`.

## Transliteration

Header couplet:

```text
DA-TA2-PU2 · DI-RU-RO · U-MI  (·)  SI-DA-RE 1  KU-RO 10
⟦lacuna⟧ KI-SA-NE-CYP+D-*905-… (·) A-TA-I-*301-WA-JA · TU-RU-SA
```

Six-line body: the same material re-arranged as header line / total line /
formula line / three roster lines.

## Provenance: it is a collage, and a traceable one

| reply line | verdict |
|---|---|
| `DA-TA2-PU2 · DI-RU-RO · U-MI` | only novel line — but built to rhyme with HT117a's header `MA-KA-RI-TE · KI-RO · U-MI(-NA-SI)`: same 3-slot shape, second word ends `-RO`, third word is the same severed `U-MI` |
| `SI-DA-RE 1 KU-RO 10` | splice: roster entry lifted from HT122a + `KU-RO 10` lifted verbatim from HT117a |
| `KI-SA-NE-… · A-TA-I-*301-WA-JA` | splice: KH6 commodity string + the libation incipit from APZa2 |
| `NA-SI · U-SU 1 MI-TU 1 KU` | **verbatim** HT117a re-flowed line — including the mid-word truncation `KU(-RA-MU)` introduced by our own re-flow bug |
| `⟦lacuna⟧ RA-RI · U-DE-ZA 2 ⟦lacuna⟧` | **verbatim** HT122a — editorial damage brackets copied as if they were text |
| `PA3-NU 1 TU-SU-PU2 1 KI 1 ⟦lacuna⟧` | **verbatim** HT49a — `PA3-NU` is the severed tail of `KU-PA3-NU` |

## Reading

As language it means nothing, and ChatGPT said so itself ("invented rather
than verified"). As a gesture it parses cleanly: a greeting mimicking the
corpus's header formula, a miniature ledger ("SI-DA-RE 1 — total 10"), and a
libation-formula sign-off — a "hello, here is an account, blessings" pastiche.

What it got structurally right (absorbed from 25 pieces in one exposure):
the ledger template header → entries-with-`1` → line-final `KU-RO` before the
largest number, i.e. the r485 template and the closure slot.

What marks it as surface mirroring rather than system use:

1. **The arithmetic does not close** (1 ≠ 10) — the one thing the real
   chancery reliably got right (61.5–80% closure).
2. **Registers are mixed in one text** (Khania ledger string + libation
   incipit): the corpus never does this; the register seal is a vocabulary
   wall (r557/r559).
3. **Editorial notation is treated as text**: lacuna brackets `𐝫` copied
   into a composed message; a modern middle dot `·` (U+00B7) used alongside
   the genuine divider `𐄁`.
4. **Our stimulus bug is faithfully reproduced**: the pre-fix re-flow chopped
   `KU-RA-MU`, `U-MI-NA-SI`, `KU-PA3-NU` across line ends, and ChatGPT's
   "reply" carries the severed halves (`KU`, `NA-SI`, `U-MI`, `PA3-NU`) as
   if they were complete words.

## The contrast worth keeping

Same stimulus family, two models, two failure/behaviour modes: **Opus
(headless) refused the pure glyph wall, then — given the indexed variant —
wrote analysis code, found the register split, and diagnosed the re-flow
defect in our stimulus. ChatGPT mirrored the glyphs back and blindly copied
that same defect into its own composition.** One model audited the artifact;
the other reproduced it. Neither behaviour is comprehension of Linear A, and
under this experiment's pre-registration both are contamination-adjacent
mirror behaviour, not signal about the language.

Firewall: nothing here bears on any reading, value, or coverage figure.
