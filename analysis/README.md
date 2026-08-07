# Analysis archive

This directory is the project's append-only experiment ledger. It is
intentionally flat: `rNNN_*` filenames are stable citation addresses used by
prose, outputs, visualisations, and the git history.

## Numbering state

- Numbered scientific scripts currently run through **r573**.
- Project maintenance continued through git-log round **616** without adding
  numbered scientific scripts.
- The next scientific script is **r617**. The r574–r616 filename gap is
  intentional and records a maintenance-only interval.

Never renumber, move, or rewrite an old round merely to make the directory look
cleaner. A substantive correction should be a new round that cites the old one.

## File convention

```text
rNNN_descriptive_name.py
rNNN_descriptive_name_results.txt
```

The Python file is the method. The sibling result file is the saved run record.
Additional probes are non-canonical and use `_probe_rNNN_*` or an equivalent
clearly subordinate name.

Not every early file follows the mature convention. The audit tool reports
those exceptions without silently rewriting history:

```bash
python tools/repo_audit.py
```

## Current endpoint and key milestones

| Round | Role |
|---|---|
| [`r490_decipherment_scorecard.py`](r490_decipherment_scorecard.py) | Baseline READ / FUNCTION / OPAQUE tier machinery |
| [`r503_opaque_word_meaning_tests.py`](r503_opaque_word_meaning_tests.py)–[`r519_operator_etymology_tests.py`](r519_operator_etymology_tests.py) | Direct propose-and-falsify batch; class/function proposals sometimes pass, lexical readings do not |
| [`r547_damage_survivorship_audit.py`](r547_damage_survivorship_audit.py) | Damage and survivorship correction |
| [`r553_coverage_scorecard_v2.py`](r553_coverage_scorecard_v2.py) | Coverage v2 |
| [`r559_formulaicity_index.py`](r559_formulaicity_index.py) | Formula/name/number capstone and open residue |
| [`r560_corpus_translation.py`](r560_corpus_translation.py) | Whole-corpus structured rendering, edition 1 |
| [`r561_compositional_residue.py`](r561_compositional_residue.py) | Open-and-opaque residue decomposition |
| [`r563_predictions_ledger.py`](r563_predictions_ledger.py) | Pre-registered predictions for genuinely new evidence |
| `r564`–`r571` | Targeted assault on the final recurring opaque classes |
| [`r572_coverage_v3.py`](r572_coverage_v3.py) | Current coverage scorecard |
| [`r573_corpus_translation_v3.py`](r573_corpus_translation_v3.py) | Current whole-corpus function-level rendering engine |

The canonical scientific synthesis remains [`../STATE.md`](../STATE.md), not
this index.

## Running historical code

Many archived scripts embed the original workstation's absolute paths. Those
paths are a reproducibility defect, but editing hundreds of old rounds in place
would destroy the exact historical record. Preferred options are:

1. run the script in a compatibility checkout that mirrors the old layout;
2. create a small external wrapper that redirects inputs; or
3. for a substantive rerun, create a new numbered round with repo-relative
   paths and explicit equivalence assertions against the old saved output.

Every new round must use `pathlib` and resolve from the repository root.

## Interpretation firewall

A result can recover a distributional role without recovering a phonetic value
or lexical meaning. New rounds must preserve the three-way distinction:

- **READ** — defensible value under the repository's strict evidence gates;
- **FUNCTION** — role, class, slot, or document grammar recovered without a
  value claim;
- **OPAQUE** — neither value nor reliable role recovered.

External resemblance alone cannot promote a type. The source dataset's
`translatedWords` field is not an evidentiary input because it contains legacy,
pre-audit glosses.
