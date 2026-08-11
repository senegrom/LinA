# R654 consensus-edition branch handoff

This branch is a non-destructive integration of the R654 consensus-edition work with current `master` through R655. It has two purposes: preserve every scientific decision and frozen input needed to reproduce R654, and avoid replacing the current canonical `CORPUS_TRANSLATION.md` maintained by later rounds.

## Branch integration

- Current-master parent: `8a278602739ff5acccdc632448bac2f54d0db9d5` (R655 clean-core reader).
- Original R654 staging parent: `2482e1bf6f20ec05d1f910ed7d73ebed58ef453d`.
- The merge retains all R655 files and places the R654 edition beside them under explicit R654/consensus names.
- No pull request and no force update are required.

## R654 scientific policy

R654 constructs three parallel surfaces for all 1,721 corpus records:

1. frozen R573 control;
2. consensus transcription/current critical apparatus;
3. consensus-aware best-effort English interpretation.

It changes selected text only where independent edition-level evidence is adequate. All unresolved alternatives stay visible rather than being silently normalized.

| Decision class | Count |
|---|---:|
| Decision-ledger rows | 92 |
| Adopted text changes | 1 |
| Adopted metadata changes | 53 |
| Open variants | 27 |
| Partial-consensus readings | 4 |
| Inline variants | 18 |
| Candidate annotations | 9 |
| READ/FUNCTION/OPAQUE grade moves | 0 |

The sole adopted text change is `HT119` line 2, `67 → 68`, anchored to the printed edition. This changes the adopted-only closure surface from the frozen R527 `16/26 = 61.5%` to `17/26 = 65.4%`; the separately registered R632 event cell remains `17/27 = 63.0%`.

## Explicitly unresolved material

Open or partial decisions include the HT9a fraction, KH105, KH103, KN49, KN54, PE1/PE2/PK1/GO2/KH104, KN Za 10 segmentation, PH54 `DU-TI`, AP Za 2 `-TA/-NU`, HT94b segmentation, HT115a fraction identity, and the proposed numerals on HT4, HT10a, HT113, HT17 and HT27a. These are apparatus entries, not adopted readings.

## Preserved inputs and reproducibility

- Frozen R573 SHA-256: `dc68d3c63e0068a688dad73b86cd75b2426f505a36a5ce2b851d23aa6a5f5500`.
- Frozen R573 Git blob: `fdce171f47fd321a7c6ea883f47e88080f1a4f78`.
- Frozen R653 interpretive source SHA-256: `0e0420f0cc96de9823dcf4dbbd581d0831a5124bc906c0ae19d2ce29ec0b170a`.
- Generator: `analysis/r654_consensus_translation_edition.py` plus its hash-locked source payload.
- Decision data: `analysis/r654_consensus_translation_data.py` plus its hash-locked source payload.
- Frozen interpretive records: `data/interpretive/r653_interpretive_records.json.xz.part*.b64`.
- Tests: `tests/test_r654_consensus_translation.py`; saved validation result: 11 tests passed in 3.457 seconds.

The large 1,721-record Markdown, TSV, JSON and browser payloads are deterministic rebuild products. Their expected file sizes and SHA-256 hashes are recorded in `analysis/r654_consensus_translation_edition_results.txt`; the branch commits the scientific source, frozen inputs, test ledger, comparison summaries and handoff rather than treating generated monoliths as independent evidence.

## R655 knowledge retained

Because this branch is merged from current `master`, it also contains the R655 clean-core finding: only 93 clean open-and-opaque tokens remain (~1.77% of everything written), of which 84 contain an uncatalogued `*NNN` sign, zero are multi-sign pure-syllabic word candidates, four are isolated syllabic signs, two contain numeral glyphs and three are complex/other. The practical unlock is therefore a secure palaeographic sign catalogue—especially RILA-S1 sign tables—more than another unconstrained lexical search.

## Promotion firewall

R654 does not create a new phonetic value, lexical READ, named grammatical case or language-family assignment. It rebases the transcription surface and makes uncertainty explicit; all analytical grades remain frozen pending targeted dependency reruns.
