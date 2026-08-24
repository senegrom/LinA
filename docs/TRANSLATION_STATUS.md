# Translation status after R670

## Current answer

The repository does not have a defensible word-for-word translation of Linear
A. It has an inherited whole-corpus functional rendering, a new source-critical
apparatus, and a rebuild-only semantic-frame edition that keeps transcription,
structure, attachment, lexical meaning, and completeness separate.

For new work, use these layers in order:

1. `reports/r664/source_critical_alignment.json` for witness agreement and
   disagreement;
2. `artifacts/r665/semantic_frame_edition.json` (rebuild locally) for the
   typed translation interface;
3. `reports/r666/further_entry_audit.tsv` before asserting cross-line scope;
4. R667/R669 abstentions before assigning a clean-core role or numbered-sign
   value;
5. R670's material/domain failure before extrapolating structure across support
   types or scripts; and
6. `CORPUS_TRANSLATION.md` only as the legacy inherited functional surface.

## What changed

| Round | Question | Result | Translation consequence |
|---|---|---|---|
| R664 | Do the committed witnesses align at sign, word, and line level? | Baseline↔SigLA 965/1,260 exact/boundary (76.59%); baseline↔Zolden 1,067/1,212 (88.04%); SigLA↔Zolden 1,062/1,175 (90.38%). | Cite apparatus events; do not silently choose a witness or turn boundary differences into sign substitutions. |
| R665 | Can the whole corpus be rendered without collapsing evidence types? | 1,721 records and 3,913 physical lines represented; diplomatic tokens are source-linked; inherited lexical and attachment conjectures are isolated and disabled. | Use five confidence axes and controlled structural paraphrases; no canonical rewrite. |
| R666 | Does an entity or commodity carry automatically into *Further entry for* lines? | Entity 0/76 held out; commodity 31/81 (0.383), no better than null; zero promotions. | Keep cross-line subjects and commodities empty unless separately evidenced. |
| R667 | Can target-free context assign broad roles in the clean core? | Macro-F1 gain 0.0021; balanced-accuracy gain 0.0025; TOTAL_OPERATOR recall 0; 93/93 abstain. | Do not backfill FUNCTION roles from surrounding layout. |
| R668 | Can the narrow masked-value method recover known Linear B values? | Held-out top-1 38/40; MRR 0.965; 38/38 selective accuracy; permutation p = 0.00009999. | The method has a positive control, but only within its narrow one-edit/overlapping-source domain. |
| R669 | Does the frozen method identify any Linear A numbered sign? | 22 signs × 61 candidates searched; zero provisional candidates after holdout, stability, and familywise gates. | Diagnostic winners are not readings; every tested sign remains opaque/unvalued. |
| R670 | Does sign-blind administrative topology transfer across material or script? | Clay LOSO passes (gain 0.060), but vessel and sealing transfers fail; CH↔LA degree-preserving test abstains for missing exact-pair/domain metadata. | Do not generalize a clay structural model to other supports or treat the 32/60 aggregate as a rescorable same-language/role result. |

## Source-critical limits

R664 directly decodes the committed `data/sigla/database.js` OCaml-Marshal
payload. The observed witness has 772 map documents and 4,942 sign occurrences
(3,286 word-assigned), SHA-256
`89639e803ac6750b0b0252212d7259851418c85e18b740d7d6099d7bd744105f`.
The historical provenance row instead claimed 802 documents, 5,144 signs, and
a different hash. The repository preserves both statements and labels their
relationship `UNRESOLVED_SNAPSHOT_MISMATCH`.

RILA Supplement 1 remains missing as a committed witness: the crosswalk has
zero rows. Its public totals must not be subtracted from the 1,721 database
records because the units and segmentation differ. A lawfully acquired edition
may contribute factual identifier mappings with page citations, but neither
edition text nor plates belong in git.

The open evidence requests are machine-readable in
`data/provenance/evidence_acquisition_queue.tsv`. It distinguishes ordinary
lawful acquisition from redistribution permission and records exactly which
factual, non-reconstructive derivatives may enter the repository. It also
tracks restricted INSCRIBE/pa-i-to surfaces and the exact CH↔Linear A pair
metadata required to rerun R670.

## Semantic-frame contract

Each R665 line keeps five confidence axes independent:

- source transcription;
- structural role;
- cross-line attachment;
- lexical semantics; and
- completeness.

The diplomatic surface is the actual baseline sign sequence, with damage,
uncertainty, ligatures, numerals, and dividers preserved. The inherited R653
functional prose is labeled as inherited rather than diplomatic. Name-shaped
slots become neutral `ENTITY/HEADING` placeholders unless an independent
anchor warrants more. Optional hypothesis-inclusive prose is always separately
named and cannot enable a hypothesis or change the conservative field.

## Promotion firewall

A future change may move:

- source uncertainty only through a cited witness or direct epigraphic audit;
- structural scope only through an object-grouped held-out test;
- a numbered sign toward a provisional value only after a frozen known-script
  positive control, support and margin thresholds, object/form-disjoint
  validation, stability checks, and familywise correction; and
- READ or lexical gloss only through independent evidence beyond these
  structural procedures.

No fluent paraphrase, exact Linear B homograph, diagnostic winner, small
p-value without its effect-size gates, repeated token on one physical object,
or aggregate cross-script overlap without pair/domain metadata can promote a
claim.
