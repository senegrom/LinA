# Contributing analyses and corrections

The project is designed to make attractive false readings difficult to promote.
A new contribution should improve either the evidence base, the reproducibility
of an existing result, or a preregistered test. It should not merely add another
unbounded list of possible cognates.

## New scientific round checklist

Before inspecting the primary outcome, record in the script header:

- the exact question and target population;
- the corpus snapshot, source, and identifier crosswalk;
- the unit of independence: physical document, face, site, scribe, or token;
- the primary statistic and directional prediction;
- null construction and simulation count;
- multiple-testing and look-elsewhere correction;
- held-out partition;
- treatment of damage, uncertain signs, ligatures, numerals, and word dividers;
- register and support gates;
- seed and software version; and
- the claim-promotion rule.

Then provide:

1. `analysis/rNNN_name.py` using only declared inputs and repo-relative paths;
2. `analysis/rNNN_name_results.txt` containing the complete deterministic run;
3. optional secondary artefacts under `reports/rNNN/`;
4. assertions that reproduce all inherited anchor totals; and
5. a concise update to current-state prose only if the preregistered gate passes.

## Statistical discipline

- Cluster resampling by the physical unit that could share a scribe, archive,
  or inscription; token-level independence is rarely defensible.
- Separate discovery from confirmation. A form selected because it looked
  promising cannot be its own holdout.
- Correct across every candidate actually searched, not only the candidates
  reported.
- Report effect sizes, denominators, and uncertainty, not only p-values.
- Treat damage and missingness as potentially directional. Run the standing
  damage/survivorship sensitivity where relevant.
- Preserve register-specific split profiles. A sealing tag and a tablet
  homograph need not share function.
- Never infer numerals from digits inside sign identifiers such as `*317`.
- Preserve the Zakros support/ID gate used by the current scorecards.

## Claim promotion

### OPAQUE → FUNCTION

Requires a stable, non-circular role or class that predicts held-out contexts
and beats an appropriate within-corpus null. The label must describe the level
actually recovered: `WHO-tag`, `count-unit`, or `offering-slot`, not an invented
lexical gloss.

### FUNCTION → READ

Requires all of the following:

1. secure epigraphic sign identity;
2. independently defensible sign values;
3. within-corpus morphological or syntactic coherence;
4. more than one independent lexical correspondence under regular sound rules;
5. chance and look-elsewhere controls; and
6. a successful held-out semantic or distributional prediction.

A single famous resemblance, even a culturally plausible one, stays
speculative.

### Affiliation claims

The descriptive-vs-affiliation firewall is absolute. A proposed word reading
cannot update the language-family posterior unless a separately preregistered,
multi-item comparative test passes the regular-correspondence and holdout gates.

## Data provenance and rights

Every new source must be entered in
[`data/provenance/corpus_sources.tsv`](data/provenance/corpus_sources.tsv).
Source-specific identifiers must be reconciled in a crosswalk before corpus
counts are compared. Do not redistribute copyrighted transcriptions, scans, or
book tables unless the licence or permission clearly permits it. Metadata and
results derived from a legally accessed source should still cite edition and
page.

## Maintenance contributions

Use `Maintenance:` rather than `Round N:` for documentation, links, formatting,
or tooling. Run:

```bash
python -m unittest discover -s tests -v
python tools/repo_audit.py
```

Notes about legacy paths or old round exceptions may remain. New errors,
warnings and machine-specific paths should not.
