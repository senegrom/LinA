# Linear A Decipherment — Executive Summary

> **SUPERSEDED (2026-05-28).** This is a historical R72-era briefing. The
> project's current authoritative statement is **ABSTRACT.md** + **STATE_R417.md**,
> which reframe the program as a *probabilistic substrate localization* (3-stratum
> model, headline tuple joint posterior ~0.16, a sub-16% structured-subjective
> event) rather than a "decipherment," and which fold in the **R410-R417 critical
> self-audit**. Headline-statistic corrections that POSTDATE this document and
> govern over it: the 16-event chain "Fisher p=1.36e-42" is corrected to the
> Brown-adjusted ~1e-14 (R326/R410); the "ROC AUC=1.0 perfect classifier" is
> retired in favour of "directionally validated, small-N" (R417); KU-RO=total
> remains bedrock but its "15.8x" headline overstates (~4-6x scale-aware). The
> H_NEO posterior figures quoted below (98.6% / 51.1%) are R35/R72-era and are
> superseded by the R311/R415 three-stratum localization. Read the body below as
> project HISTORY, not current state.

*A 5-minute briefing on a 30-round, 130-analysis computational decipherment project.*

*Last updated: 2026-05-07 (R72 state; SUPERSEDED 2026-05-28 — see banner) — synthesised from 1,721 inscriptions, 8,600 tokens, 974 word types.*

---

## 1. The Bottom Line

**Linear A is the Bronze-Age administrative and ritual script of Minoan Crete (c. 1800-1450 BCE), and it records a non-Indo-European, non-Semitic, non-Hurrian language whose closest typological relatives are the Tyrsenian languages (Etruscan, Lemnian, Rhaetic) and Pre-Greek.** Its *administrative content* — arithmetic, commodity logograms, place names, and tablet structure — has been substantially deciphered. Its *grammar* (five case suffixes, demonstratives, suffix-dominant agglutinative morphology) has been reconstructed by typological analogy. The strongest current model is that Linear A is the last direct epigraphic witness of a **Neolithic Anatolian-Aegean substrate language family** carried into Crete by the first farmers c. 7000 BCE — a substrate stratum from which Tyrsenian, Pre-Greek, Pre-Hattic, Old European, and Vasconic later branched at sub-diagnostic depth.

---

## 1a. Round 72 state (current converged model)

*Forty further rounds (R31-R72) tightened the model from the Round-35 revision summarised above. The headline framing is unchanged; the numbers and stratification are sharpened.*

- **LA-CORE posterior** (the layer common to administrative and ritual inscriptions): **P(H_NEO) = 51.1%** (R63 MIDLINE, `analysis/h_neo_cross_validation.py`); H_ANATOLIAN runner-up at **27%**; H_PREGREEK collapses to **1.3%**. The 95% credible set retains H_NEO + H_ANATOLIAN. The earlier 98.60% midline (R35) reflected un-stratified evidence and a wider hypothesis space; R63 separates LA-CORE from contact-loan signal.
- **Phonotactic profile of LA-CORE**: vowel-rich (a-frequency 0.42), open-syllable rate 87.9%, mean word length 5.41 phonemes — consistent with the Anatolian-Aegean substrate type, distinguishable from both Pre-Greek lexical residue and IE intrusions.
- **Pre-Greek paradox resolved (R71)**: the appellative lexicon does *not* preserve Pre-Greek substrate signal (R57/R66 `analysis/pregreek_blind_test.py`, `analysis/cretan_toponym_pregreek.py`), but the **toponym layer does** (R61). This is the standard substratum-loss pattern attested in Iberian/Britain/USA: place names survive, common nouns are replaced.
- **Two contact layers identified.** Layer 1 (R55, Tyrsenian-specific, palatial only): SI-KA, MA-RU, A-TA-RE. Layer 2 (R57/R68, Anatolian-areal, cultic-sanctuary only): SA-SA-RA family, tabarna-shaped roots. These are loans, not the LA-CORE identity.
- **Falsifiability index**: **0.855** with **36 active falsifiers** (R72 audit). H_NEO has yet to fail any of its falsifiers.
- **Related-script picture (consolidated)**: Cretan Hieroglyphic is predecessor; Linear B is successor with 36% LOOSE retention; Cypro-Minoan is sister at 57% typological match; Phaistos Disc is sister of LA-core; Eteocretan is a late descendant.
- **Primary current reference**: `LA_CORE_REFERENCE.html` (R70).

---

## 2. Top 5 Confident Findings

| # | Finding | Confidence |
|---|---------|------------|
| 1 | **KU-RO = "total"**: arithmetic verified to p=0.001 across the corpus; commodity logograms (GRA, OLE, VIN, OLIV, TELA, VIR), tablet structure (Name + Commodity + Quantity), decimal integers + base-60 fractions all parsed | **8/10** |
| 2 | **Linear A → Linear B continuity**: 299-lexeme audit shows ~46% of Minoan toponyms and theonyms survive into Mycenaean Greek; Bayes factor over alternatives = **274,770**; Mycenaeans "preserved names, replaced admin" | **9/10** |
| 3 | **Tyrsenian phonotactic TYPE**: Round 30 ML revalidation across **7 independent methods** (Kneser-Ney 4-gram, reservoir embedding, LDA, distribution divergences, Markov-NLL, gzip-NCD, edit-distance NN) — a Tyrsenian language is in the top-3 of **7/7** methods, rank-1 of 3/7 | **8/10** |
| 4 | **Egyptian Keftiu confirmation**: 3 exact toponym matches with Linear A — Knossos = KU-NI-SU (5x), Phaistos = PA-I-TO (2x), Setoia = SE-TO-I-JA (1x); joint p < **10^-6**; external corroboration from a second ancient writing system | **8-9/10** |
| 5 | **H_NEO wins formal Bayesian synthesis**: 11-hypothesis, 25-evidence formal Bayesian update yields **P(H_NEO) in [94.54%, 99.71%], midline 98.60%** (Round-35 revision via `analysis/bayesian_synthesis_r35.py` after the Pre-Greek lexical sub-prediction was refuted by `analysis/pregreek_blind_test.py`) — H_NEO modal under every prior tested; Bayes factor on data 53.13–62.79 (Kass-Raftery "very strong"; the original "decisive" framing BF=109 is downgraded). The unrevised 99.09% headline is superseded. | **6-7/10** |

---

## 3. Top 5 Things We Cannot Do

1. **No word-for-word translation**. Grammatical function is recovered for most word forms, but specific lexical meaning remains opaque for over 60% of content vocabulary. Without a bilingual, this gap is structural, not procedural.
2. **Genetic Tyrsenian relationship is rejected**. All 8 named sound-correspondence rules **fail** the Ringe/Bomhard regularity test; Swadesh-100 returns **0/149** matches; required divergence depth (~7,500-10,000 ya) is too old for the comparative method.
3. **Most personal names are unetymologisable**. The top-30 personal-name etymology pass produced no high-confidence reconstructions; many appear to be local Aegean stems with no surviving cognates.
4. **Verb morphology is underdetermined**. The U-NA-(RU-)KA-NA- stem still shows 9 attested surface forms, but Round 35 (`analysis/verb_paradigm_full.py`) reframes these as predicative/derivational variants of a **deverbal-nominal stem KA-NA** — bare KA-NA appears on HT 23a and HT 123+124b next to CYP and KU-RO 20 totals as a noun in inventory context, so the libation-formula occurrences are deverbal-nominal predicates ("offering / rite / sacred-portion"), not finite verbs. The "9-form verb paradigm" framing is withdrawn. A-TA-I-\*301-WA-JA (composite score 56) is reanalysed as a compound vocative divine address. The -KE past-tense suffix is **downgraded to 3/10** (only 12 lexemes; likely fossilised, not productive).
5. **No bilingual inscription exists**. The Eteocretan Dreros bilinguals are *sister*-language anchors, not direct LA Rosetta stones (Round 29: 19.4% lexical retention is too low for direct descent).

---

## 4. The Model in One Sentence

> **Linear A is the last direct epigraphic witness of the Anatolian-Neolithic substrate language family carried into Crete c. 7000 BCE; Tyrsenian (Etruscan, Lemnian, Rhaetic), Pre-Greek, Pre-Hattic, Old European, and Vasconic are collateral branches of that same Late-Neolithic source community.**

---

## 5. What Changed Our Minds Across 30+ Rounds

| Round | Inflection | Effect |
|-------|-----------|--------|
| **R14** | Hurrian numbers 6/10 absent; core vocabulary missing | Hurrian hypothesis killed |
| **R22** | ML phonotactic classifier — first vocabulary-free quantitative answer | **Tyrsenian becomes the leading hypothesis** |
| **R25** | Formal Bayesian inference (6 H, 12 evidence) | P(Tyrsenian-areal) = 94.26% |
| **R26** | Sound-correspondence audit fails 8/8 rules; divergence dating ~7,500-10,000 ya | **Genetic Tyrsenian rejected**; areal/typological survives |
| **R28** | Hattic prefix-dominant vs LA suffix-dominant (WALS 26A); formal Bayesian re-validation | Anatolian-substrate (Hattic-related) hypothesis killed |
| **R30** | Neolithic substrate test: H_NEO wins 7/7 ex ante predictions vs H_AREA's 2/7 | **Tyrsenian-areal subsumed under deeper Neolithic substrate** |
| **R31** | Final formal Bayesian synthesis (11 H, 25 evidence) | **P(H_NEO) = 99.09%**; modal under all 6 alternative priors |
| **R35** | Audit corrections: Pre-Greek phonotactic signal absent at corpus scale (`pregreek_blind_test.py`); *118 polyvalence claim refuted (`sign_polyvalence_audit.py`); KA-NA reframed as deverbal-nominal (`verb_paradigm_full.py`); Bayesian re-run (`bayesian_synthesis_r35.py`) | **P(H_NEO) revised to [94.54%, 99.71%], midline 98.60%**; BF downgraded from "decisive" to "very strong" (BF > 30); H_NEO still modal |

**Key reframings**: Eteocretan moved from *descendant* to *sister* (R29); Cretan Hieroglyphic confirmed as same language at 82.6% logogram continuity (R28); LA → LB continuity established at Bayes factor 274,770 (R28).

---

## 6. Where to Read More

| Document | Purpose |
|----------|---------|
| **`WHITE_PAPER_v3.md`** | Full academic treatment (~19,000 words, 50+ references) |
| **`REPORT.md`** | 68-page consolidated project report |
| **`dashboard.html`** | Interactive corpus, network, and morphology browser |
| **`CASE_STUDIES.md`** | Detailed readings of specific inscriptions |
| **`FINDINGS.md`** | Full calibrated findings document |
| **`analysis/CONCLUSIONS.md`** | Round-by-round conclusions log |
| **`analysis/MASTER_INDEX.md`** | Tiered catalogue of all 130+ analyses |
| **`TIMELINE.md`** | 30-round narrative arc of hypothesis evolution |
| **`analysis/final_bayesian_synthesis_results.txt`** | The 11-hypothesis, 25-evidence formal Bayesian update |

---

*Prepared from 130+ computational analyses, 1,721 inscriptions, and adversarial red-team review across Rounds 1-30, with Round-35 audit corrections folded in. The genetic affiliation of Linear A to any specific known language family is rejected; its place in the Aegean-Neolithic substrate framework is supported at posterior P(H_NEO) in [94.54%, 99.71%] (midline 98.60%) under the Round-35-revised formal Bayesian synthesis (`analysis/bayesian_synthesis_r35.py`).*

*Round-72 update: under the stratified LA-CORE / contact-layer model converged in R63 (`analysis/h_neo_cross_validation.py`), the LA-CORE posterior is P(H_NEO) = 51.1% (midline; H_ANATOLIAN 27% runner-up; H_PREGREEK 1.3%). The earlier ~98% headline reflected un-stratified evidence and is superseded by the layered figure; the qualitative conclusion (H_NEO modal; genetic affiliation rejected) is unchanged. See section 1a above and `LA_CORE_REFERENCE.html` (R70) for the current canonical statement.*
