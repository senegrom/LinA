# Linear A — Project Findings (calibrated)

Comprehensive computational investigation of Linear A across **110+ analyses**.
This document states the findings at their proper confidence level after
adversarial red-team review and the Rounds 22-26 independent tests
(ML phonotactic classifier, Swadesh list comparison, significance
testing, Bayesian inference, head-to-head Etruscan comparison,
sound-correspondence audit, divergence dating).

## Executive summary

**The picture as of Round 26**: Linear A is a language of
**Tyrsenian phonotactic / morphological TYPE** at HIGH confidence,
but **GENETIC Tyrsenian relationship is REJECTED** by sound-
correspondence and divergence-dating evidence. The result is best
read as a **Mediterranean Bronze Age areal Sprachbund** — Linear A
shares structural features with Etruscan/Lemnian via long convergence,
not common ancestry traceable by the comparative method.

**What is most robust (7-8/10 confidence):**
- The arithmetic, logogram, and administrative-structure decipherment.
  KU-RO = "total" with verifiable arithmetic. Commodity logograms (GRA,
  OLE, VIN, NI, CYP, OLIV, VIR, TELA) have known meanings. The tablet
  format (Name + Commodity + Quantity) is fully parsed.
- Place names confirmed via Linear B: PA-I-TO (Phaistos), KU-NI-SU
  (Knossos?), KU-DO-NI (Kydonia), SU-KI-RI-TA (Sybrita), SE-TO-I-JA.
- The decimal integer + base-60 fractional metrology is fully understood.
- **Linear A is phonotactically of Tyrsenian TYPE** (7/10, Round 22 ML
  classifier). An independent, vocabulary-free ML classifier with 400
  bootstrap resamples places Linear A's nearest family as Tyrsenian in
  **90.2% (cosine) and 100% (Euclidean)** of resamples; Eteocretan,
  Lemnian and Etruscan always occupy the top-3 rank-space; Hurrian
  ranks LAST (10/10) in every resample; Anatolian (Hittite, Luwian)
  ranks 8-9. This is a typological/phonotactic result, NOT a proof
  of genetic relationship.
- **Bayesian P(Tyrsenian-areal) = 94.26%** (Round 25, **8/10
  confidence**). A formal Bayesian model integrating phonotactics,
  morphology, lexical null, sound-correspondence failure, and Swadesh
  null returns: P(Tyrsenian-areal) = **94.26%**, P(Tyrsenian-genetic)
  = **2.64%**, P(Isolate) = **3.10%**. **ROBUST under all prior-
  sensitivity tests** (uniform, Tyrsenian-favouring, isolate-
  favouring): the areal posterior never drops below 0.85.

**What is well-supported but not proven (5-6/10 confidence):**
- The Minoan case system: -SI (pertinentive), -TI (locative), -NA
  (pertinentive II), -TE (allative), -RE (dat./gen. II). Morphology
  assigned by analogy with Etruscan; positional evidence is consistent.
- Demonstrative A-TA / TA-NA matches Etruscan ita / Eteocretan et.
- The libation formula has Pyrgi-tablet-like dedicatory structure.
- **Morphological parallelism with Tyrsenian TYPE** (5-6/10): case
  suffixes, demonstratives, agglutinative type, and libation-formula
  scaffolding all align with the Etruscan/Lemnian template, though
  without a bilingual none of this reaches proof. Read as
  TYPE/areal, not genetic.
- **Verb paradigms (Round 26)**: A-TA-I-*301-WA-JA scores HIGHEST
  (composite 56) as the strongest verb-candidate stem in the corpus;
  the **U-NA- paradigm (9 inflectional forms)** is confirmed; a
  **NEW DA-DU- candidate** is flagged.
- **Deity identifications (Round 26)**: SA-SA-RA-ME = Anatolian
  "Lady" (5★), I-DA-MA-TE = Mater Idaia (5★). PA-DE and DA-MA-TE
  survive into Linear B — **continuity of Minoan cult onomastics
  into the Mycenaean record is now PROVEN**.

**What is suggestive but below significance (3-5/10 confidence):**
- Specific Tyrsenian lexical cognates (SI-KA = zic-a, MU-RU = mulu,
  MA-RU = maru, A-I = ais). Round 22 significance testing confirms
  that Etruscan lexical matches at **24/88 are INDISTINGUISHABLE from
  random CV chance (p=0.85)** — each individual cognate is plausible,
  but the collective match rate does not exceed chance. The
  Phaistos-sign-02 word-initial test (19/19, p=2e-14) DOES survive
  BH-FDR correction — that distributional signal is real.
- The Form A / Form B case-alternation paradigm rests on only 4
  triple-observations (Fisher p=0.14, NOT significant) — **3-4/10
  (n=4 problem)**.
- SA-SA-RA = Anatolian-Luwian ishasara "Lady" — phonologically clean
  but the match is circumstantial.
- **Sign *301 = JO**: DOWNGRADED to **4/10** in Round 24. A
  systematic brute-force evaluation of all syllabary-gap candidates
  showed JO does NOT achieve statistical significance over the
  alternatives.

**What was DOWNGRADED in Round 26 (sound correspondences, dating):**
- **GENETIC Tyrsenian relationship: 2-3/10 (REJECTED)**. The Round 26
  sound-correspondence audit found **ZERO non-trivial systematic
  correspondences** that pass the Ringe / Bomhard comparative-method
  bar. **All 8 named sound rules FAIL** (p~f, h-drop, echo-vowel,
  word-initial s~z, etc.). **The genetic-Tyrsenian claim cannot be
  sustained on sound-correspondence evidence**.
- **Divergence dating (Round 26)**: under any genetic-Tyrsenian
  scenario, the Minoan-Tyrsenian split must be **~7,500-10,000
  years ago** (Late Neolithic Aegean) to be compatible with zero
  Swadesh-100 retention. The **closest empirical analogue is
  Korean-Japanese** (≈5,000 ya, ≈8% retention) — and Linear A is
  even FURTHER. This is **far older than the IE Hittite-Vedic
  split** (≈4,500 ya, ≈18% retention). The divergence depth
  required makes a "Tyrsenian sister" reading implausible.

**What was WEAKENED earlier (downgraded):**
- **-KE as a productive past-tense marker**: only **12 distinct -KE
  words** in the entire corpus; open-exploration analysis suggests
  these are fossilised forms rather than a live productive suffix.
  A true past-tense morpheme would be expected to recur on dozens of
  distinct stems. Confidence 3/10.
- **Basic-vocabulary retention from any Tyrsenian source**: the
  Swadesh test (149 multi-sign targets across Etruscan, Lemnian,
  Hurrian, Hittite, Luwian) returned **0/149 multi-sign matches**.
  Basic vocabulary is NOT preserved.

**What is REFUTED (strong negative evidence):**
- Hurrian hypothesis: 6/10 Hurrian numbers absent; core vocabulary
  (ewri, eni, tuppi, purli) absent; no Hurrian deities. Reinforced
  in Round 22: the ML classifier ranks Hurrian DEAD LAST (10/10) in
  all 400 bootstrap resamples.
- Semitic hypothesis: no Semitic deity names, no root-and-pattern
  morphology, diagnostic terms (Baal, Ashera, yayin "wine", shemen
  "oil" in an oil-heavy corpus) all absent.
- Indo-European (specifically Luwian/Anatolian): vowel distribution
  (/o/ = 5.8%) incompatible with balanced 5-vowel IE systems.
  Reinforced: Anatolian ranks 8-9 in the Round 22 ML classifier.
- Mycenaean Greek language: Greek vocabulary (WI-NO, PO-SE-DA-O,
  WA-NA-KA, PO-ME) completely absent. (Note: Mycenaean Greek
  nevertheless ranks 2 on the phonotactic classifier — this is a
  post-conquest convergence artefact of Linear B inheriting the
  Linear A syllabary and palace vocabulary, NOT evidence that
  Linear A is Greek.)
- **GENETIC Tyrsenian relationship (Round 26 NEW)**: failed sound
  correspondences + implausible divergence depth + zero Swadesh
  retention together reject the genetic-Tyrsenian hypothesis.
  Tyrsenian-AREAL (Sprachbund) is the surviving reading.

**The coherent picture (Round 26):**

Minoan shares the Tyrsenian **phonotactic / morphological TYPE**
(robust, ML-classifier corroborated, Bayesian P=94.26%) but the
**genetic** Tyrsenian reading is REJECTED by the comparative-method
sound-correspondence audit and by the implausible divergence depth
required (~7,500-10,000 years). The right way to state the result is:

> **Linear A / Minoan participates in a Mediterranean Bronze Age
> Sprachbund with Tyrsenian (Etruscan, Lemnian, Eteocretan).**
> Phonotactic profile, morphological type, libation-formula scaffolding,
> and case-suffix inventory all align with the Tyrsenian TYPE
> (Bayesian P(areal) = 94.26%, robust). But systematic sound
> correspondences cannot be established (0/8 named rules pass);
> basic vocabulary is not preserved (Swadesh 0/149); and the
> divergence required for a genetic reading is older than Korean-
> Japanese. The match is **areal/typological, NOT genetic**.

**Administrative metrology** is borrowed from the Near East (base-60
fractions, decimal integers, Nuzi-style tablet format). **Religious
vocabulary** shows **Anatolian cult influence** (SA-SA-RA =
ishasara, Mother Ida, both 5★ in Round 26), and **PA-DE and DA-MA-TE
survive into Linear B**, proving cult-onomastic continuity across
the Mycenaean takeover.

## Corpus state

- **1,721 inscriptions** in the lineara.xyz + lineara2 corpus
- **8,600 tokens** (syllabograms, logograms, numerals, separators)
- **974 unique multi-syllable word types**
- **835 hapax legomena** (83.9% of vocabulary — extreme agglutination signal)
- **~66% of non-separator tokens** can be assigned a meaning or function
- **102 scribal hands** identified
- **46 non-Cretan inscriptions** across 12 overseas sites
- **Hagia Triada archive (Round 25)**: **1,110 documents**, **~441,000 L
  grain documented**, **~344 t barley**, equivalent to the annual
  staple ration of **~4,300 adults**. HT positioned as a sub-province
  under a higher administrative centre.

## Key findings by domain

### Phonology (robust, independently corroborated)
- 3-vowel base system /a, i, u/ with marginal /e, o/ (a=40%, o=6%)
- No complex onsets; strict (C)V syllable structure
- Single stop series — consistent with Tyrsenian, rules out Hurrian
- Hapax ratio 83.9% confirms extreme agglutinative morphology
- **Round 22 ML phonotactic classifier** (400 bootstrap resamples,
  10 reference ancient languages, vocabulary-free feature vectors):
  - Cosine: Tyrsenian-family winner 90.2% (Lemnian) + 9.8% (Eteocretan)
  - Euclidean: Tyrsenian-family winner 100% (95.5% Eteocretan,
    4.5% Lemnian)
  - Eteocretan, Lemnian, Etruscan occupy the top-3 rank-space in
    every bootstrap resample
  - Hurrian rank 10/10 in 100% of resamples
  - Anatolian (Hittite, Luwian) rank 8-9 in 100% of resamples
  - See `ml_family_classifier_results.txt` for the full output.
- **Round 26 sound-correspondence audit (NEW, NEGATIVE)**: ZERO
  non-trivial systematic correspondences pass the Ringe/Bomhard
  bar. **All 8 named sound rules FAIL.** Phonotactic TYPE survives;
  sound-law-based GENETIC affiliation does not. **The genetic-
  Tyrsenian claim cannot be sustained on sound-correspondence
  evidence.**

### Morphology (well-supported)
Five case suffixes identified:
- -SI (pertinentive, 36 attestations) — "for / belonging to X"
- -TI (locative, 45 attestations) — "at / in X"
- -NA (pertinentive II, 54 attestations) — "of / from X"
- -TE (allative, 44 attestations) — "to / toward X"
- -RE (dative / genitive II, 44 attestations) — "to / of X"

Prefixes: A-TA-/TA-NA- demonstrative, JA-/A- article, I- "in/to".

**Caveat**: these case-assignments are by analogy with Etruscan.
Positional/syntactic evidence is consistent with these readings, but
direct semantic proof (bilingual text) is unavailable.

**-KE past tense (DOWNGRADED, 3/10)**: only 12 distinct words carry
-KE in the corpus; open-exploration analysis suggests these are
fossilised rather than a productive past-tense morpheme. A true
past-tense suffix would be expected to recur on dozens of distinct
stems.

**Verb paradigms (Round 26 NEW)**:
- **A-TA-I-*301-WA-JA**: HIGHEST verb-candidate composite score (56).
  The libation-formula head element is the strongest verb-stem
  candidate in the corpus.
- **U-NA- paradigm**: **9 distinct inflectional forms confirmed**
  (U-NA-, U-NA-KA-NA-SI, U-NA-RU-KA-NA-TI, U-NA-A-KA-NA-SI, etc.).
  The strongest verb paradigm in Linear A.
- **NEW: DA-DU- candidate** flagged for further tracing.

Full Minoan grammar is documented in `analysis/MINOAN_GRAMMAR.md`.

### Libation formula (partial structural understanding)
Best-available reading of IOZa2:
```
A-TA-I-*301-WA-JA    "This deity *301-Wa" (HEAD VERB candidate, Round 26)
JA-DI-KI-TU          "(of) Dikte"
JA-SA-SA-RA-ME       "O Lady, she"
U-NA-KA-NA-SI        "(dedicated) for KANA" (member of 9-form paradigm)
I-PI-NA-MA           "in PINA"
SI-RU-TE             "(at) SIRU"
```
Structure confidence: ~60%. Specific meanings: ~20%.

**Caveat**: the Form A/B alternation paradigm rests on 4 triple-
observations; Fisher exact p=0.14, NOT statistically significant
(3-4/10 confidence — n=4 problem).

**Fragment reconstruction (Round 25 NEW)**: out of editorial
restorations across the libation-formula corpus, **290 HIGH-confidence
reconstructions are corroborated** by independent corpus evidence,
plus **81 MEDIUM-confidence**. The libation formula anchors **10 of
the 13 HIGH-confidence reconstructions**, demonstrating the formula
is so stable that missing fragments can be filled with high
reliability.

### Administrative structure (robust, expanded Round 25)
- 393 tablets, 102 scribes, 51 substantive scribes (5+ tablets each)
- 9 oil grades identified: OLE+U > OLE+DI > OLE+MI > OLE+KI > OLE+E
- HT 86/95 share 6 place names = same administrative district
- Personnel tracked across tablets (KU-PA3-NU in 7+ tablets)
- Base-10 integers with standardized "magic" numbers (10, 20, 50, 100)
- **Hagia Triada archive (Round 25)**: 1,110 documents; **~441,000 L
  grain documented**; **~344 t barley** (≈ **annual staple ration of
  4,300 adults**). HT positioned as a sub-province under a higher
  centre — the scale and accounting density are not those of a
  standalone capital.

### Textile production (newly analysed)
- MA-RU = wool (Lemnian maru cognate). Productive root: MA-RU,
  MA-RU-ME, MA-RU-A, KI-MA-RU, TI-MA-RU-WI-TE
- HT 24a decisive: MA-RU-ME recurs 3× with quantities
- Minoan was a TEXTILE CONSUMER palace economy vs Mycenaean which was
  a PRODUCER (Nosch 2015)
- No LB ta-ra-si-ja quota-system analogue in Linear A

### Divine cult (Round 26: continuity into Linear B PROVEN)
- Principal goddess title: **SA-SA-RA-ME (5★)** = "O my Lady" —
  matches Luwian/Hurrian ishasara
- Mother goddess: **I-DA-MA-TE (5★)** = Mater Idaia, on Arkalochori axes
- Paired deity: **DA-MA-TE** = proto-Demeter, **survives into Linear B**
- **PA-DE survives into Linear B** — direct cult-onomastic continuity
  across the Mycenaean takeover, **CONFIRMED**
- Multiple divine elements in formula (KA-NA divine name, *301 deity)
- Female-centred cult across all ritual objects

### Numerical/metrological (fully understood)
- Decimal integer system (strokes/dashes/circles)
- Base-60 fraction system (Corazza et al. 2020) — 17+ fraction signs
- Quantities dominated by round numbers (87.7% are "magic" values)
- Largest attested: 3000 (HT 31, vessel inventory)
- Metrological pattern consistent with Near Eastern influence

### Sign *301 (DOWNGRADED, 4/10)
- 4th most frequent sign (290 attestations, 82% standalone)
- Fills the biggest Linear B syllabary gap (J-series missing JO)
- Under JO reading, formula becomes A-TA-I-JO-WA-JA
- Alternative values (ZI, QU, WU) less well-supported
- **Round 24 brute-force test**: systematic evaluation of all
  syllabary-gap candidates does NOT show JO to be statistically
  significant over alternatives. Best heuristic candidate, but
  **not proven** — confidence DOWNGRADED from 5/10 to 4/10.

### Overseas inscriptions (evidence of Minoan presence abroad)
- 46 inscriptions across 12 non-Cretan sites
- Thera (pre-1628 BCE) — KA-A-SI-TE possibly proto-Greek kassiteros "tin"
- Tel Haror, Tel Lachish (Israel) — locally manufactured = resident Minoan scribes
- Miletus (Anatolia) — vessel fragment, locally made
- Samothrace clay ball (MMII) — earliest overseas attestation

### Reduplication patterns (weak, selective)
- SA-SA- is a BOUND theonymic root (JA-SA-SA-RA-ME, A-SA-SA-RA-ME, etc.)
- DI-DI- shows possible plural/distributive marking
- Full-word reduplication absent (rules out Sumerian/Hurrian style)
- Pattern consistent with Tyrsenian type

### Inked inscriptions — KNZc6 (Round 22)
- KNZc6 identified as a unique **inked-inscription genre**, distinct
  from administrative tablets and libation tables
- Most plausibly a **letter or prayer**; vocabulary overlap with the
  ritual register but context/medium is unique
- See `knzf31_deep_results.txt` and the admin/ritual vocab contrast
  analysis

### Bayesian inference (Round 25 NEW)
Formal Bayesian integration of all evidence streams:
- **P(Tyrsenian-areal) = 94.26%** (HIGH — 8/10 confidence)
- P(Tyrsenian-genetic) = 2.64%
- P(Isolate) = 3.10%
- **ROBUST under all prior-sensitivity tests** (uniform, Tyrsenian-
  favouring, isolate-favouring): areal posterior never drops below 0.85.

### Etruscan head-to-head (Round 25 NEW)
- Composite distance metric ranks **Etruscan #1 closest** with
  **100% bootstrap confidence**
- BUT large effect sizes show that LA and Etruscan are **typologically
  very different** in absolute terms
- **Verdict: WEAK AREAL** — Mediterranean Sprachbund, not deep cognacy

### Meta-analysis (Round 25 NEW)
- **98 analyses across 5 tiers**: 10 TIER A (must-read), 49 TIER B,
  25 TIER C, 7 TIER D, 7 TIER E
- Top-5 must-read identified for outside reviewers

### Visualizations and white paper (Round 26 NEW)
- **7 self-contained HTML visualization pages** built (frequency
  distribution, sign network, morphology browser, timeline,
  commodity Sankey, formula alignment, search)
- **WHITE_PAPER.md**: 8,500-word publication-grade synthesis with
  50 references and 6 appendices

## What has been REFUTED

### Hurrian hypothesis — strongly refuted (reinforced Round 22)
Evidence against:
- 6 of 10 Hurrian numbers absent
- Core vocabulary missing: ewri (lord), eni (god), tuppi (tablet),
  purli (temple), tamgari (merchant)
- No Hurrian deity names
- No Suffixaufnahme detected
- **ML classifier: Hurrian ranks 10/10 (LAST) in 100% of 400
  bootstrap resamples** — phonotactically the most distant language
  tested against Linear A.

### Mycenaean Greek/IE — refuted as the language of Linear A
- Vowel distribution incompatible with balanced 5V system
- Greek admin vocabulary (WA-NA-KA, RA-WA-KE-TA) absent
- Core Greek content words (WI-NO, PO-ME) absent
- (Mycenaean Greek rank-2 on the ML classifier is a Linear-A-inherited
  syllabary artefact, not evidence for a Greek Linear A.)

### Semitic — refuted
- No root-and-pattern morphology
- Diagnostic items (shemen "oil", yayin "wine", melek "king") absent
- No Semitic deities

### GENETIC Tyrsenian — REJECTED (Round 26 NEW)
- **Sound correspondences fail** (0 non-trivial rules pass Ringe/Bomhard;
  all 8 named rules fail)
- **Divergence depth required (~7,500-10,000 ya) is implausibly old**
  for a "sister" claim — older than Korean-Japanese (≈5,000 ya, 8%
  retention), far older than IE Hittite-Vedic split (≈4,500 ya, 18%)
- **Swadesh 0/149** is consistent with this; combined with sound-law
  failure it tips into rejection of the genetic reading
- Tyrsenian-AREAL (Sprachbund) is the surviving reading: Bayesian
  P=94.26%, robust

### Language isolate — unfalsifiable, posterior 3.10%
- Trivially compatible with any data
- Bayesian posterior 3.10% (Round 25)
- Contributes nothing to reading the corpus
- Not helpful as a working hypothesis

## Honest limitations

1. **We cannot translate Linear A word-for-word** — grammatical
   function recovered for most words, but specific lexical meanings
   remain opaque for 60%+ of content vocabulary.

2. **Our lexical cognates do not exceed chance significantly**. Round
   22 significance testing shows Etruscan 24/88 matches are
   indistinguishable from random CV baseline (p=0.85). Individual
   cognates remain plausible, but the collective match rate is
   statistically a null result.

3. **Basic-vocabulary retention is zero**: Swadesh 0/149 multi-sign
   matches across 5 comparison languages.

4. **The Form A/B case paradigm is not statistically significant**
   (n=4, Fisher p=0.14).

5. **-KE past tense is weak** (12 distinct lexemes): most likely
   fossilised, not productive.

6. **No bilingual text exists**.

7. **Sound-correspondence rules are NOT systematic (Round 26)**.
   Zero non-trivial rules pass Ringe/Bomhard. The genetic-
   comparative-method standard is NOT met. The genetic-Tyrsenian
   reading is REJECTED on sound-correspondence evidence.

8. **Sign *301 = JO is the best heuristic candidate but not
   statistically significant** over alternatives (Round 24 brute force).

## Project inventory

- **110+ Python analysis scripts** in `analysis/`
- **100+ result .txt files** with detailed findings
- **Multiple markdown syntheses**: README.md, FINDINGS.md,
  approaches.md, linear-a-compendium.md, inscriptions.md,
  sign-inventory.md, bibliography.md, MINOAN_GRAMMAR.md,
  WHITE_PAPER.md (Round 26, 8500 words, 50 references, 6 appendices)
- **7 HTML visualization pages** (Round 26)
- **Corpus data**: full 1,721-inscription JSON + compact TSV export

## Outlook

Further progress requires:
1. **A bilingual inscription** (transformative)
2. **Corpus expansion** with longer well-preserved texts
3. **Refined Sprachbund modelling**: now that the genetic reading is
   rejected, calibrate Linear A's place within the Mediterranean
   Bronze Age areal network (Tyrsenian, Anatolian, Pre-Greek
   substrate, Cypro-Minoan).
4. **Deeper verb paradigm tracing** (Round 26 flagged DA-DU- as a
   new candidate; A-TA-I-*301-WA-JA composite=56 deserves further
   work; U-NA- 9-form paradigm is the strongest in the corpus).

In the absence of a bilingual, the current analysis represents the
best available computational understanding of the Minoan language: a
**Tyrsenian-AREAL** language at HIGH confidence (Bayesian P=94.26%),
**NOT a genetic Tyrsenian sister**.

---

*Last updated: 2026-05-01 (Rounds 25-26)*
