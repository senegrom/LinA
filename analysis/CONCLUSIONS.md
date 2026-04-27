# Linear A — Calibrated Conclusions

Executive summary of 88+ computational analyses. Updated with
red-team review and Round 22 independent tests (ML phonotactic
classifier, Swadesh basic-vocabulary test, significance testing).

## The headline

Minoan is a language with:
- **Phonology of Tyrsenian TYPE** — now independently corroborated
  by a vocabulary-free ML classifier that places Linear A closest to
  Tyrsenian references (Eteocretan, Lemnian, Etruscan) in 90.2%
  (cosine) / 100% (Euclidean) of 400 bootstrap resamples. Hurrian is
  farthest (10/10), Anatolian next-farthest (8-9/10).
- **Morphology** recognizably parallel to Etruscan (case suffixes,
  demonstratives, agglutinative)
- **NO basic-vocabulary retention** — Swadesh test returns 0/149
  multi-sign matches across Etruscan, Lemnian, Hurrian, Hittite,
  Luwian. Inconsistent with a CLOSE genetic relationship; consistent
  with a deeply divergent TYPE match.
- **Religious vocabulary** showing Anatolian cult influence (SA-SA-RA
  = ishasara "Lady") — loan layer, not substrate
- **Metrology** borrowed from the Near East (base-60 fractions,
  decimal integers)
- **Administrative practice** matching Bronze Age palace economies

**The coherent picture**: Minoan shares the Tyrsenian
**phonotactic/morphological TYPE** (high confidence) but
**diverged so deeply that basic vocabulary was replaced** (Swadesh
supports this reading, not refutes it). Whether the TYPE match
reflects common ancestry (genetic) or long areal contact
(convergence) **cannot be determined from the corpus alone**. The
comparative-method standard for genetic proof is not met; close
genetic affiliation to any single attested Tyrsenian language is
not supported by the Swadesh null.

## Calibrated confidence levels (Round 22)

| Claim | Confidence |
|-------|-----------|
| Arithmetic / admin / logogram decipherment | **7-8/10** (robust) |
| Place names (PA-I-TO, KU-NI-SU, etc.) | **8/10** |
| **Tyrsenian phonotactic/typological match** | **7/10** (upgraded Round 22 — ML classifier) |
| Morphological system (-SI, -TI, -NA, -TE, -RE) | **6/10** |
| Morphological match with Tyrsenian | **6/10** |
| A-TA demonstrative = Etruscan ita | **5/10** |
| Sign *301 = JO | **5/10** |
| Phaistos-sign-02 word-initial (p=2e-14, survives BH-FDR) | **7/10** |
| Specific lexical cognates (SI-KA, MU-RU, MA-RU) | **3/10** (Etr 24/88, p=0.85 vs random) |
| **Minoan = Tyrsenian (genetic, close sister)** | **3/10** (Swadesh 0/149 multi-sign matches) |
| Form A/B case-alternation paradigm (Fisher p=0.14 on n=4) | **3-4/10** |
| **-KE as productive past-tense marker** | **3/10** (downgraded Round 22: only 7 distinct lexemes, likely fossilised) |

## What's REFUTED

- Hurrian hypothesis (6/10 numbers absent, no core vocab; **ML
  classifier: last place 10/10 in all 400 bootstrap resamples**)
- Semitic hypothesis (no deities, no root-pattern, no diagnostic words)
- Greek-as-Linear-A hypothesis (Greek content vocab absent; the
  phonotactic rank-2 for Mycenaean Greek is a Linear-A-inherited
  syllabary artefact, NOT evidence Linear A is Greek)
- Anatolian-as-Linear-A (ranks 8-9 in ML classifier)
- Language isolate (unfalsifiable, contributes nothing)

## The libation formula

Best-available reading of IOZa2 (Mount Iouktas, fullest attestation):

```
A-TA-I-*301-WA-JA    (DEM + deity + case)   "This deity *301-Wa"
JA-DI-KI-TU          (ART + Mt.Dikte + gen) "of Dikte"
JA-SA-SA-RA-ME       (VOC + Lady + PRON)    "O Lady, she"
U-NA-KA-NA-SI        (verb + PERT)           "dedicated for KA-NA"
I-PI-NA-MA           (LOC phrase)            "in PINA"
SI-RU-TE             (LOC closing)           "at SIRU"
```

**Confidence**: structure 60%, specific meanings 20%. Note: the
Form A vs Form B case alternation that we highlight has n=4 triple-
observations and Fisher p=0.14 — NOT significant.

## New in Round 22

- **ML phonotactic classifier** (`ml_family_classifier.py`): 400
  bootstrap resamples against 10 reference ancient languages.
  Tyrsenian wins 90.2% (cosine) / 100% (Euclidean). Eteocretan,
  Lemnian, Etruscan always top-3. Hurrian dead last. Anatolian 8-9.
  Vocabulary-free — pure phonotactic features.
- **Swadesh comparison** (`swadesh_comparison.py`): 0/149 multi-sign
  matches. Basic vocabulary not preserved. Consistent with deep
  divergence, not a close sister.
- **Significance testing**: Etruscan lexical 24/88 is
  indistinguishable from random CV chance (p=0.85). Phaistos-sign-02
  word-initial (19/19, p=2e-14) survives BH-FDR.
- **-KE past tense downgraded**: only 7 distinct lexemes, most
  likely fossilised, not productive.
- **KNZc6** identified as a unique inked-inscription genre (letter
  or prayer), distinct from administrative / libation registers.
- **Full Minoan grammar** documented in `MINOAN_GRAMMAR.md`.

## Inventory

88+ Python scripts, 83+ result files, pushed to
github.com/senegrom/LinA. See `MASTER_INDEX.md` for the full
browsable catalogue (93 catalogued analyses as of Round 22).

## For more detail

- `FINDINGS.md` — full findings document
- `FINAL_REPORT.md` — comprehensive project report
- `MINOAN_GRAMMAR.md` — full grammar sketch
- `comprehensive_glossary_results.txt` — 71-entry vocabulary
- `tyrsenian_evidence_aggregation_results.txt` — full evidence list
- `red_team_review_results.txt` — adversarial critique of claims
- `negative_space_results.txt` — refutation of alternatives
- `ml_family_classifier_results.txt` — phonotactic ML classifier
- `swadesh_comparison_results.txt` — Swadesh basic-vocabulary test
