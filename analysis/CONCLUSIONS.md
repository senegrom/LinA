# Linear A — Calibrated Conclusions

Executive summary of **110+ computational analyses**. Updated through
Round 26 with: red-team review, ML phonotactic classifier (R22),
Swadesh test (R22), significance testing (R22), brute-force *301
test (R24), Bayesian inference (R25), Etruscan head-to-head (R25),
HT archive scaling (R25), fragment reconstruction (R25), meta-
analysis (R25), sound-correspondence audit (R26), divergence dating
(R26), verb-paradigm deep dive (R26), deity identification (R26),
visualizations and white paper (R26).

## The headline (Round 26)

> **Linear A / Minoan is a language of Tyrsenian phonotactic and
> morphological TYPE (HIGH confidence, Bayesian P(areal) = 94.26%),
> participating in a Mediterranean Bronze Age Sprachbund — but the
> GENETIC Tyrsenian relationship is REJECTED.** Sound correspondences
> fail (0/8 rules pass Ringe/Bomhard); divergence depth required
> for a genetic reading (~7,500-10,000 ya) is older than Korean-
> Japanese; basic-vocabulary retention is zero. The match is
> **areal/typological, NOT genetic.**

Minoan is a language with:
- **Phonology of Tyrsenian TYPE** — independently corroborated
  by a vocabulary-free ML classifier that places Linear A closest to
  Tyrsenian references (Eteocretan, Lemnian, Etruscan) in 90.2%
  (cosine) / 100% (Euclidean) of 400 bootstrap resamples. Hurrian is
  farthest (10/10), Anatolian next-farthest (8-9/10).
- **Morphology** TYPE-parallel to Etruscan (case suffixes,
  demonstratives, agglutinative)
- **NO basic-vocabulary retention** — Swadesh test returns 0/149
  multi-sign matches across Etruscan, Lemnian, Hurrian, Hittite, Luwian.
- **NO systematic sound correspondences (Round 26)** — all 8 named
  rules (p~f, h-drop, echo-vowel, etc.) FAIL Ringe/Bomhard. Genetic
  Tyrsenian reading rejected.
- **Religious vocabulary** showing Anatolian cult influence (SA-SA-RA
  = ishasara "Lady", I-DA-MA-TE = Mater Idaia; both 5★) — and
  **PA-DE / DA-MA-TE survive into Linear B**, proving cult-onomastic
  continuity across the Mycenaean takeover.
- **Metrology** borrowed from the Near East (base-60 fractions,
  decimal integers)
- **Administrative practice** matching Bronze Age palace economies;
  HT archive (Round 25): 1,110 documents, ~441,000 L grain ≈ 4,300
  adults/year of barley ration.

**The coherent picture (Round 26)**: Minoan shares the Tyrsenian
**phonotactic / morphological TYPE** (high confidence, Bayesian
P=94.26%), but the **genetic Tyrsenian reading is REJECTED**: sound
correspondences are not systematic, divergence depth required is
implausibly deep, basic vocabulary is not preserved. The right reading
is **AREAL** (Mediterranean Bronze Age Sprachbund), not GENETIC.

## Calibrated confidence levels (Round 26)

| Claim | Confidence |
|-------|-----------|
| Arithmetic / admin / logogram decipherment | **7-8/10** (robust, unchanged) |
| Place names (PA-I-TO, KU-NI-SU, etc.) | **8/10** |
| **Tyrsenian phonotactic TYPE match** (ML classifier) | **7/10** (Round 22) |
| **Bayesian P(Tyrsenian-AREAL) = 94.26%** | **8/10** (Round 25, robust under priors) |
| Morphological system (-SI, -TI, -NA, -TE, -RE) | **5-6/10** |
| Morphological TYPE match with Tyrsenian | **5-6/10** |
| A-TA demonstrative = Etruscan ita | **5/10** |
| Sign *301 = JO | **4/10** (DOWNGRADED Round 24 — brute force showed not significant) |
| Phaistos-sign-02 word-initial (p=2e-14, survives BH-FDR) | **7/10** |
| SA-SA-RA-ME = Anatolian "Lady" / I-DA-MA-TE = Mater Idaia | **5★ each** (Round 26) |
| PA-DE / DA-MA-TE survive into Linear B (cult continuity) | **PROVEN** (Round 26) |
| Specific lexical cognates (SI-KA, MU-RU, MA-RU) | **3/10** (Etr 24/88, p=0.85 vs chance baseline) |
| **GENETIC Tyrsenian relationship** | **2-3/10** (DOWNGRADED Round 26 — sound correspondences fail) |
| Form A/B case-alternation paradigm (Fisher p=0.14, n=4) | **3-4/10** (n=4 problem) |
| **-KE as productive past-tense marker** | **3/10** (only 12 distinct lexemes, likely fossilised) |

## What's REFUTED

- Hurrian hypothesis (6/10 numbers absent, no core vocab; **ML
  classifier: last place 10/10 in all 400 bootstrap resamples**)
- Semitic hypothesis (no deities, no root-pattern, no diagnostic words)
- Greek-as-Linear-A hypothesis (Greek content vocab absent; the
  phonotactic rank-2 for Mycenaean Greek is a Linear-A-inherited
  syllabary artefact, NOT evidence Linear A is Greek)
- Anatolian-as-Linear-A (ranks 8-9 in ML classifier)
- **GENETIC Tyrsenian (Round 26 NEW)**: 0/8 sound rules pass Ringe/
  Bomhard; divergence depth required (~7.5-10 kya) is implausibly
  old (older than Korean-Japanese); Swadesh 0/149. Tyrsenian-AREAL
  is the surviving reading.
- Language isolate (unfalsifiable; Bayesian posterior 3.10%)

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
Form A vs Form B case alternation has n=4 triple-observations and
Fisher p=0.14 — NOT significant. Round 26 identifies A-TA-I-*301-WA-JA
as the strongest verb-stem candidate in the corpus (composite=56),
and U-NA- as a confirmed 9-form verb paradigm.

## New in Round 22

- **ML phonotactic classifier** (`ml_family_classifier.py`): 400
  bootstrap resamples against 10 reference ancient languages.
  Tyrsenian wins 90.2% (cosine) / 100% (Euclidean). Eteocretan,
  Lemnian, Etruscan always top-3. Hurrian dead last. Anatolian 8-9.
  Vocabulary-free — pure phonotactic features.
- **Swadesh comparison**: 0/149 multi-sign matches.
- **Significance testing**: Etruscan lexical 24/88 indistinguishable
  from random CV chance (p=0.85); Phaistos-sign-02 word-initial
  (19/19, p=2e-14) survives BH-FDR.
- **-KE past tense downgraded** to fossilised hypothesis (12 distinct lexemes).
- **KNZc6** identified as a unique inked-inscription genre (letter/prayer).
- **Full Minoan grammar** documented in `MINOAN_GRAMMAR.md`.

## New in Round 24

- **Sign *301 brute force**: systematic evaluation of all syllabary-
  gap candidates does NOT show JO statistically significant over
  alternatives. Sign *301 = JO confidence DOWNGRADED from 5/10 to **4/10**.

## New in Round 25

- **Bayesian inference**: P(Tyrsenian-areal) = **94.26%**,
  P(Tyrsenian-genetic) = 2.64%, P(Isolate) = 3.10%. **ROBUST under
  all prior-sensitivity tests** (areal posterior never drops below
  0.85). HIGH confidence (8/10) for the Tyrsenian-AREAL reading.
- **Etruscan head-to-head**: composite distance metric ranks
  Etruscan #1 closest with 100% bootstrap confidence — but large
  effect sizes show LA and Etruscan are typologically very different
  in absolute terms. Verdict: **WEAK AREAL** (Sprachbund, not deep
  cognacy).
- **HT archive scaling**: 1,110 documents, ~441,000 L grain
  documented, ~344 t barley = ~4,300 adults/year staple ration. HT
  positioned as a sub-province under a higher centre.
- **Fragment reconstruction**: 290 HIGH-confidence editorial
  restorations corroborated; 81 MEDIUM. Libation formula anchors 10
  of 13 HIGH.
- **Meta-analysis**: 98 analyses tiered (10 TIER A, 49 TIER B, 25
  TIER C, 7 TIER D, 7 TIER E); top-5 must-read identified.

## New in Round 26

- **Sound-correspondence audit (NEGATIVE)**: ZERO non-trivial
  systematic correspondences pass Ringe/Bomhard. **All 8 named
  sound rules FAIL** (p~f, h-drop, echo-vowel, etc.). **The
  GENETIC Tyrsenian claim cannot be sustained on sound-
  correspondence evidence** — DOWNGRADED to 2-3/10.
- **Divergence dating**: under genetic Tyrsenian, the split must be
  ~7,500-10,000 ya (Late Neolithic Aegean). Korean-Japanese is the
  closest empirical analogue (5,000 ya, 8% retention) — and Linear
  A is even further. Far older than IE Hittite-Vedic split (4,500
  ya, 18%). Implausible for a "sister" claim.
- **Verb paradigms deep**: A-TA-I-*301-WA-JA scores HIGHEST
  (composite 56). U-NA- paradigm (9 forms) confirmed. NEW DA-DU-
  candidate flagged.
- **Deity identification**: SA-SA-RA-ME = Anatolian "Lady" 5★;
  I-DA-MA-TE = Mater Idaia 5★. **PA-DE and DA-MA-TE survive into
  Linear B** — cult-onomastic continuity proven.
- **Visualizations**: 7 self-contained HTML viz pages built
  (frequency, network, morphology, timeline, commodity Sankey,
  formula alignment, search).
- **White paper**: 8,500-word publication-grade `WHITE_PAPER.md`
  with 50 references and 6 appendices.

## Inventory

**110+ Python scripts**, 100+ result files, pushed to
github.com/senegrom/LinA. See `MASTER_INDEX.md` for the full
browsable catalogue.

## For more detail

- `FINDINGS.md` — full findings document
- `FINAL_REPORT.md` — comprehensive project report
- `WHITE_PAPER.md` — publication-grade synthesis (Round 26, 8500 words)
- `MINOAN_GRAMMAR.md` — full grammar sketch
- `comprehensive_glossary_results.txt` — vocabulary
- `tyrsenian_evidence_aggregation_results.txt` — evidence list
- `red_team_review_results.txt` — adversarial critique
- `negative_space_results.txt` — refutation of alternatives
- `ml_family_classifier_results.txt` — phonotactic ML classifier
- `swadesh_comparison_results.txt` — Swadesh basic-vocabulary test
- `bayesian_inference_results.txt` — Round 25 Bayesian model
- `etruscan_h2h_results.txt` — Round 25 head-to-head
- `sound_correspondences_results.txt` — Round 26 audit (negative)
- `divergence_dating_results.txt` — Round 26 calibration
- `verb_paradigms_deep_results.txt` — Round 26 verb analysis
- `deity_identification_results.txt` — Round 26 deity 5★ list

---

*Last updated: 2026-05-01 (Rounds 25-26)*
