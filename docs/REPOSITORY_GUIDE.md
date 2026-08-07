# Repository guide

## Design decision: preserve the research ledger

The `analysis/` directory is large and flat, but it is also a citation system.
Round numbers and filenames are referenced by `STATE.md`, `FINDINGS.md`, the
paper, the dashboard, result files, and commit messages. A cosmetic mass move
would break those addresses and make old results harder to reproduce.

The repository therefore adopts an **additive structure**:

- historical paths are frozen;
- new navigation and governance live in `docs/`;
- reusable maintenance code lives in `tools/`;
- source provenance and identifier crosswalks live in `data/provenance/`;
- temporary or rights-restricted source intake belongs in `data/intake/` and is
  committed only when redistribution is permitted;
- derived, non-canonical reports belong in `reports/` and can be regenerated.

## Source-of-truth hierarchy

When two surfaces disagree, use this order:

1. **The source corpus snapshot and a numbered analysis script.** A claim must
   be reproducible from identified input data and code.
2. **The numbered `_results.txt` output.** This is the saved run record for the
   script with the same stem.
3. **`STATE.md`.** This is the canonical current synthesis, including
   corrections and retired claims.
4. **`FINDINGS.md`.** This is the calibrated claim ledger.
5. **`PAPER_admin_system.md`.** This is a publication surface, not an
   independent database of claims.
6. **`CORPUS_TRANSLATION.md`, dashboards, and visualisations.** These are
   generated or presentation surfaces and must never silently outrank their
   generating analysis.
7. **The git log.** It records project operations, but a commit message alone is
   not evidence.

A stale presentation surface should be fixed or marked stale; it should not be
used to reinterpret the analysis that generated it.

## Directory responsibilities

```text
/
├── STATE.md, FINDINGS.md, PAPER_admin_system.md   current science
├── CORPUS_TRANSLATION.md, dashboard_v3.html      generated/reference outputs
├── START_HERE.md, CONTRIBUTING.md                 contributor entry points
├── docs/                                          methods, governance, roadmap
├── analysis/                                      immutable numbered ledger
├── data/
│   ├── lineara.xyz/                               current baseline snapshot
│   ├── provenance/                                sources and id crosswalks
│   └── intake/                                    candidate source snapshots
├── tools/                                         reusable, repo-relative tools
├── tests/                                         standard-library regression tests
└── reports/                                       regenerable future round reports
```

## Analysis numbering

The analysis archive currently ends at `r573`. Project maintenance continued in
the git log through round 616 without corresponding scientific scripts. The next
scientific experiment is therefore **r617**. The missing script numbers
r574–r616 are a documented maintenance interval, not missing data.

Use these commit prefixes going forward:

- `Analysis r617: ...` for a new scientific experiment with a script and saved
  output;
- `Maintenance: ...` for documentation, portability, visualisation, or tooling;
- `Correction: ...` when a result or current-state claim is being revised.

Do not call maintenance work a scientific round. Do not reuse an existing
project number.

## Files produced by a new analysis

A minimal round consists of:

```text
analysis/r617_short_descriptive_name.py
analysis/r617_short_descriptive_name_results.txt
```

Optional tables, JSON, or figures should go under `reports/r617/`. The saved
stdout remains the compact canonical run record. A round header must state:

- question and scope;
- exact corpus path and snapshot identifier;
- preregistered hypotheses and primary statistic;
- null model, multiple-testing correction, and holdout unit;
- damage, register, numeral, and uncertain-sign policy;
- seed and interpreter version;
- expected outputs; and
- promotion rule for READ, FUNCTION, OPAQUE, or no change.

Exploratory probes may be named `_probe_r617_*`, but they do not carry claims.
Fold useful logic into the numbered script or delete the probe before declaring
the round complete.

## Portability rule

Historical scripts may retain machine-specific paths as part of the archived
record. Every new maintained script must derive paths from its own location:

```python
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
```

Do not add `E:/...`, `/Users/name/...`, or `/home/name/...` paths to new code.
Do not import a historical script merely for its path-bound side effects; move
reusable pure functions into the new round or a clearly documented helper.

## Generated files and manual prose

Generated files should carry, near the top:

- generator path;
- input snapshot;
- generating round;
- command; and
- whether manual edits will be overwritten.

Manual prose may summarise a result but must cite its round and preserve its
confidence tier. Promotion from FUNCTION to READ requires a new round; editing
prose cannot perform that promotion.

## Corrections

Corrections are first-class results. A correction must identify:

1. the superseded claim;
2. the exact failure mode;
3. the corrected computation or interpretation;
4. every downstream surface affected; and
5. whether any other result depends on the corrected item.

Retired claims remain discoverable in the historical ledger but must be clearly
marked retired in current-state prose.
