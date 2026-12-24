# NUMBERED-SIGN PRIORITY — R658/R659

> **Rounds R658 and R659 (August 2026), counted on the uncorrected text. Three ways to the sounds of these signs have been tried since; none led to one (R752; [`PAPER.md`](PAPER.md), section 5).**

The clean frontier is not blocked uniformly. R620 already codepoint-maps 
48 of its 55 numbered sign IDs. The first priority is therefore value and 
function for recurrent mapped signs; only seven singleton signs still need 
basic crosswalk completion.

## High-burden mapped signs

| sign | clean tokens | corpus aligned occurrences | sites | supports | positions | class |
|---|---:|---:|---:|---:|---|---|
| `*301` | 12 | 263 | 8 | 7 | FINAL, INITIAL, MEDIAL | MOBILE_COMPOSITIONAL_SIGN_CANDIDATE |
| `*306` | 6 | 12 | 3 | 3 | FINAL, INITIAL | MOBILE_COMPOSITIONAL_SIGN_CANDIDATE |
| `*118` | 5 | 18 | 5 | 3 | FINAL, INITIAL | MOBILE_COMPOSITIONAL_SIGN_CANDIDATE |
| `*314` | 4 | 4 | 3 | 2 | INITIAL, MEDIAL | MOBILE_COMPOSITIONAL_SIGN_CANDIDATE |
| `*333` | 3 | 3 | 2 | 2 | INITIAL | INITIAL_COMPOSITIONAL_BASE_CANDIDATE |
| `*47` | 3 | 5 | 3 | 3 | FINAL, MEDIAL, SOLE | MOBILE_COMPOSITIONAL_SIGN_CANDIDATE |
| `*805` | 3 | 3 | 1 | 1 | INITIAL | SUPPORT_RESTRICTED_LABEL_BASE_CANDIDATE |

The top ten mapped signs occur in **42 of 84** star-bearing clean-core 
token occurrences. Securing their values or broad functions would give at 
least one internal anchor to half of that frontier; it would not by itself 
translate those tokens.

### True R620 crosswalk gaps

`*347`, `*356`, `*357`, `*359`, `*360`, `*801`, `*809`.

All seven are singleton gaps. They are the material best suited to RILA-S1 
sign tables and plate collation. The recurrent mapped signs are instead 
suited to distributional, allographic and biscriptal testing.

<!-- manual sections below are preserved by r659 -->

## Frozen value-recovery result (R668–R669)

That test has now been run. R668 first calibrates a narrow masked
one-terminal-edit procedure on held-out Linear B (38/40 top-1; 38/38 among
accepted predictions), excluding exact-word overlap from its primary score.
R669 then freezes the 61-value inventory, minimum common support of 16, and
relative margin of 0.10 before inspecting Linear A.

All 22 eligible Linear A numbered signs abstain after object/form-disjoint
validation, leave-one-object stability checks, 10,000 paired-label simulations
per sign, and global Holm correction. Only `*301` could have passed: the rule
asks for support from 16 words, and the other 21 signs stand in 2 to 14 usable
ones (added by R757). The high-burden targets remain priorities
for new epigraphic evidence, but none is now a provisional value:

| sign | diagnostic winner | frozen common support | result |
|---|---|---:|---|
| `*118` | `ko` | 4 | abstain; directions disagree |
| `*301` | `ma` | 11 | abstain; below 16 and only one held-out context |
| `*306` | `a` | 5 | abstain |
| `*314` | `a` | 3 | abstain |
| `*47` | `ki` | 3 | abstain; no held-out support |

The displayed winners are audit diagnostics, not readings. Exact Linear B
homographs cannot rescue a failed primary gate.
