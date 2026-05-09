# Linear A Decipherment — Executive Summary

*A 5-minute briefing on a 30-round, 130-analysis computational decipherment project.*

*Last updated: 2026-05-07 — synthesised from 1,721 inscriptions, 8,600 tokens, 974 word types.*

---

## 1. The Bottom Line

**Linear A is the Bronze-Age administrative and ritual script of Minoan Crete (c. 1800-1450 BCE), and it records a non-Indo-European, non-Semitic, non-Hurrian language whose closest typological relatives are the Tyrsenian languages (Etruscan, Lemnian, Rhaetic) and Pre-Greek.** Its *administrative content* — arithmetic, commodity logograms, place names, and tablet structure — has been substantially deciphered. Its *grammar* (five case suffixes, demonstratives, suffix-dominant agglutinative morphology) has been reconstructed by typological analogy. The strongest current model is that Linear A is the last direct epigraphic witness of a **Neolithic Anatolian-Aegean substrate language family** carried into Crete by the first farmers c. 7000 BCE — a substrate stratum from which Tyrsenian, Pre-Greek, Pre-Hattic, Old European, and Vasconic later branched at sub-diagnostic depth.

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
