# Linear A as Aegean-Anatolian Substrate: A 327-Round Probabilistic Localization

## A Computational Investigation of the Sociolinguistic Architecture of Late Bronze Age Crete

*Author: G. Heise (project lead, computational analysis)*
*Project period: Rounds 1-327 (2025-2026); definitive snapshot 2026-05-21*
*Source state documents: STATE_R295.md, STATE_R308.md; final Bayesian refresh R311*

---

## Abstract

### Background

Linear A (LA) is the undeciphered Bronze Age administrative script of Minoan Crete (c. 1800-1450 BCE), attested in the GORILA corpus (1,721 inscriptions, ~8,600 tokens, ~974 word types) and surveyed across a comparative dataset spanning Cretan Hieroglyphic, Linear B, Cypro-Minoan, and Eteocretan. After a century of decipherment attempts, the language remains opaque at the phonetic level. This project does not attempt phonetic decipherment. It instead executes a **probabilistic localization of LA's substrate space**, treating the language identity behind each of three socio-functional registers (administrative acrolect, substrate stratum, cult basilect) as a Bayesian inference problem over candidate populations and language families. Across 327 rounds and eight successive Bayesian refreshes (R220, R249, R260, R269, R275, R286, R292, R311), the model converges on a three-stratum architecture: an Aegean-Neolithic-Anatolian-farmer-derived administrative population (L0 H_NEO, posterior stable at 0.7414+), a Cycladic-distinctive Aegean-Neolithic substrate population (L1 H_AEG_CYCLADIC, posterior 0.4567), and a broad Anatolian-area cult-basilect influence (L2 H_ANATOLIAN_IE umbrella, posterior 0.4036). The final joint posterior over the headline tuple is **0.1416** (R311; MC 95% CI [0.091, 0.193]). This is a probabilistic substrate localization, not a decipherment.

### The Substratum-Loss Diagnostic

The methodological foundation of the project is the **TOP-vs-ADM substratum-loss diagnostic** introduced at R178: a language-shift event in which the substrate population undergoes demic disruption while toponymic vocabulary preserves at high rate produces a characteristic gap between toponymic survival rate (TOP%) and administrative-vocabulary survival rate (ADM%). The diagnostic was developed inductively from the LA→LB transition (ρ = +0.943, gap +80pp) and validated against an expanding cross-cultural control series: 11 events at R210, extended to **16 events across six language families and ~4,500 years** at R276 (composite Fisher p = **1.36e-42**, approximately 10²⁰ stronger than the R210 baseline). The R297 ROC AUC = 1.0 result demonstrates **theoretical invariance under matcher correction**: the diagnostic separates positive demic-disruption cases from negative continuity controls perfectly across the full Bayesian-refresh sequence, and this invariance holds analytically (not merely empirically) under any symmetric matcher reweighting. Demic substrate loss with toponym-preservation is the diagnosing event-type, and its discriminative structure is matcher-independent.

### The Three-Stratum Linear A Substrate Model

The headline architecture comprises three demographic-linguistic strata partitioned by sociolinguistic register:

**L0 — Administrative Acrolect: H_NEO.** The script-using population is identified with the Aegean Neolithic Anatolian-farmer-derived genetic horizon (Hofmanová 2016, Lazaridis 2017, Mathieson 2018). Across all eight Bayesian refreshes from R220 through R311, H_NEO has remained the L0 modal candidate at posterior ≥ 0.7414, and at the R300 milestone test L0 H_NEO emerged 100% modal stable across the refresh chain. This is the most robustly localized of the three strata.

**L1 — Substrate Population: H_AEG_CYCLADIC.** Following the R286 PIVOT from the earlier H_AEG_LOCAL placeholder, L1 is identified specifically with the Cycladic-distinctive Aegean-Neolithic-related population revealed by archaeogenetic substructure analysis. The R305 aDNA refresh **REINFORCED** this assignment with a +1.48 PCA-offset z-score for Cycladic-distinctive demic signal, and R311 fixed the L1 posterior at 0.4567 with 99.5% modal-stable across the refresh sequence. R311 further specifies that H_AEG_CYCLADIC reads as a **placename/geographic stratum** rather than a cult stratum — consistent with the R178 TOP%-driven discriminative profile.

**L2 — Cult Basilect: H_ANATOLIAN_IE Umbrella.** The cult basilect localizes to the broad Anatolian-area Indo-European umbrella, with the umbrella-level identification 100% stable across refreshes (R311 posterior 0.4036). At the **sub-bucket** level the identification is methodology-contingent: cognate-based methods (R263, R267, R277) favor Luwic/Hittite, while phonotactic methods (R285, R288, R291) favor Hattic. R301 resolves the apparent Hurrian-style theonym diffusion as a **separate Late Bronze Age religious koine layer above the substrate stratum**, not as evidence for a Hurrian-language sub-bucket — preserving the umbrella while accommodating the Hurrian phonotactic similarity that motivated R299.

### Multi-Methodology Convergence

The headline tuple is supported by independent convergence across five evidence streams:

- **Cognate-based identification** (R263, R267, R277): substrate-cognate inventories favor Luwic/Hittite within the Anatolian-IE umbrella for L2.
- **Phonotactic identification** (R285, R288, R291): libation-formula phonotactic profiles fit Hattic best within the same umbrella.
- **Archaeogenetic** (R305): Cycladic-distinctive PCA offset (+1.48z) reinforces L1 H_AEG_CYCLADIC over a generic Aegean-local null.
- **Lexical-classification stratification** (R306, R308): Cretan-substrate continuity is confirmed at the lexical-class level, with Cretan-vs-Mainland substrate signal at p = 4.07e-05 (R306) and 3-stratum decomposition holding at p = 0.018 (R308).
- **Null contact-language controls**: four independent NULL tests against non-Aegean candidate contact languages — Phoenician (R252, R313), Cypro-Minoan (R299, R319), Egyptian (R301, R315), and a fourth Levantine-bucket exclusion (R304) — jointly confirm that **no L3 Levantine, Egyptian, Cypriot, or Sumerian stratum is needed** to explain the LA substrate signal. The Aegean-Anatolian frame is sufficient and the isolation result is robust.

### Three-Stratum Substrate-Decay Framework

A surprising emergent finding from R306-R308 is that the substrate signal **decomposes by evidence-level**:

- **Cognate level**: substrate signal **dies** in Eteocretan (R307 NULL; no detectable LA-substrate cognate continuity into 1st-millennium Cretan inscriptional material).
- **Lexical-classification level**: substrate signal **persists with Cretan-lean** at p = 0.018 (R306, R308), separable from generic mainland Pre-Greek.
- **Phonotactic level**: substrate signal is **universally retained** as a pan-Pelasgian baseline (R308 NS — phonotactic similarity does not discriminate Cretan substrate from mainland Pre-Greek).

This stratified decay structure mirrors the R178 TOP-vs-ADM gap architecture at a finer-grained level: lexical-class TOP-analogue features survive into the substrate-replaced record, cognate ADM-analogue features die, and phonotactic features retain across both. The framework supplies an internally-consistent explanation for why the substrate is detectable at all in post-LM-IB Crete and simultaneously why Eteocretan fails to provide direct cognate continuation.

### Limits and Caveats

The methodology is heuristically Bayesian throughout. Priors are constructed from the linguistic and archaeogenetic literature; likelihoods aggregate across multiple matcher implementations (STRICT, symmetric, composite) with cross-validation against held-out events. Three caveats bound the strength of the headline finding:

1. **L2 sub-bucket pick is fundamentally methodology-contingent.** The Anatolian-IE umbrella is 100% stable; the choice between Luwic/Hittite (cognate-favored) and Hattic (phonotactic-favored) is not. R301's LBA religious koine layer absorbs the residual Hurrian-style signal and preserves the umbrella, but the sub-bucket choice should be reported as umbrella-level, not as a specific Anatolian language.

2. **Site-comparison tests are underpowered.** R293, R294, R295, and the R307 KN/PY meta-analysis directionally support the model but operate at N < 60 per stratum and individually fall below conventional significance thresholds. The 16-event composite p = 1.36e-42 carries the load; per-site contrasts are confirmatory at the directional level only.

3. **Skeleton matcher chance-floor ~30%.** R272 established that the Anatolian-IE matcher operates at a chance floor of ~30% for LA registers, which shapes sub-bucket inference and means that small Bayesian-refresh shifts at the sub-bucket level should not be over-interpreted.

This is not a phonetic decipherment. The CLEAN-CORE residual non-substrate kernel of LA remains opaque per R175/R188 and the present model addresses substrate identification, not full lexical decipherment.

### Conclusion

The final headline tuple is **(L0 = H_NEO, L1 = H_AEG_CYCLADIC, L2 = H_ANATOLIAN_IE umbrella)**, joint posterior **0.1416** (R311; MC 95% CI [0.091, 0.193]). Within this tuple, L0 H_NEO is 100% modal stable across 8 refreshes (R220 → R311); L1 H_AEG_CYCLADIC is 99.5% modal stable post-R286 pivot; L2 H_ANATOLIAN_IE umbrella is 100% modal stable with methodology-contingent sub-bucket identification. Linear A is the epigraphic expression of an **Aegean-Anatolian substrate**: written by Aegean-Neolithic-derived administrators, drawing on a Cycladic-distinctive substrate-population vocabulary, and influenced at the cult-basilect level by the broad Anatolian-area linguistic environment. The Late Bronze Age religious koine that distributes Hurrian-style theonymy across the Eastern Mediterranean (R290, R301) is a **separate layer above** the substrate stratum, not a constituent of it. The substrate population that wrote *i-da-ma-te* on a Cretan Hieroglyphic axe at ~1650 BCE (R206, R208) is the same population whose Cycladic-distinctive lexical-classification signature can still be detected at p = 4.07e-05 against mainland Pre-Greek a millennium later, and whose Anatolian-area cult vocabulary diffused into Mycenaean Linear B at differentially higher rate at Knossos than at Pylos (R304-R305, 15.3% vs 6.8% LA-substrate carry-over).

---

## Citations

### Project rounds (R-numbers)

- **R178** — `r178_substrate_loss_profile` — LA→LB ρ=+0.943, gap +80pp; the source substratum-loss diagnostic.
- **R206-R208** — Cretan Hieroglyphic MM II depth; I-DA-MA-TE ~2,150-year continuity chain.
- **R210** — 11-event composite Stouffer p = 5.3e-23.
- **R220, R249, R260, R269, R275, R286, R292, R311** — Bayesian refreshes; eight-fold replication of headline tuple.
- **R252, R299, R301, R304, R313, R315, R319** — null contact-language controls (Phoenician, Cypro-Minoan, Egyptian, Levantine).
- **R263, R267, R272, R277** — cognate-matcher methodology corrections; sub-bucket cognate evidence.
- **R276** — 16-event composite Fisher p = 1.36e-42; ROC AUC = 1.0 empirical.
- **R285, R288, R291** — phonotactic methodology; Hattic best-fit at phonotactic level.
- **R286** — L1 PIVOT to H_AEG_CYCLADIC (split from H_AEG_LOCAL).
- **R290, R297, R301** — LBA religious koine separation; ROC AUC = 1.0 theoretical invariance proof.
- **R293-R295** — directional site-comparison tests (underpowered).
- **R300** — milestone: L0 H_NEO 100% modal stable across 8 refreshes.
- **R304-R305** — LinB Knossos vs Pylos LA-substrate differential (15.3% vs 6.8%); aDNA Cycladic reinforcement +1.48 z.
- **R306-R308** — three-stratum substrate-decay framework: cognate dies, lexical-class persists Cretan-lean, phonotactic universal.
- **R307** — Eteocretan NULL at cognate level; framework stratifies signal by evidence-level.
- **R311** — final joint posterior 0.1416, MC 95% CI [0.091, 0.193].

### Primary corpora

- Godart, L. & Olivier, J.-P. **GORILA** *Recueil des inscriptions en linéaire A*. Études Crétoises XXI, 5 vols. (1976-1985, suppl. 2011-).
- Olivier, J.-P. & Godart, L. **CHIC** *Corpus Hieroglyphicarum Inscriptionum Cretae*. Études Crétoises 31 (1996).
- **DMic** *Diccionario micénico* (Aura Jorro 1985-1993).

### Comparative-linguistic sources

- Beekes, R.S.P. *Etymological Dictionary of Greek*. Brill (2010). [Pre-Greek typological profile].
- Soysal, O. *Hattischer Wortschatz in hethitischer Textüberlieferung*. Brill (2004). [Hattic lexicon].
- Yakubovich, I. *Sociolinguistics of the Luvian Language*. Brill (2010). [Luwian substrate in Anatolia].
- Kloekhorst, A. *Etymological Dictionary of the Hittite Inherited Lexicon*. Brill (2008). [Hittite/Anatolian-IE].

### Archaeogenetic sources

- Hofmanová, Z. *et al.* "Early farmers from across Europe directly descended from Neolithic Aegeans." *PNAS* 113 (2016).
- Mathieson, I. *et al.* "The genomic history of southeastern Europe." *Nature* 555 (2018).
- Lazaridis, I. *et al.* "Genomic insights into the origin of farming in the ancient Near East." *Nature* 536 (2016); "Genetic origins of the Minoans and Mycenaeans." *Nature* 548 (2017); "The genetic history of the Southern Arc." *Science* 377 (2022). [R305 Cycladic-distinctive PCA reinforcement].

### Key LA / LB scholarship

- Davis, B. *Minoan Stone Vessels with Linear A Inscriptions*. Aegaeum 36, Peeters (2014).
- Davis, B. "The Phaistos Disk." *Oxford J. Archaeology* 37(4) (2018), 373-410.
- Salgarella, E. *Aegean Linear Script(s)*. CUP (2020); *Writing in Bronze Age Crete*. CUP Elements (2024).
- García-Ramón, J.L. "Mycenaean onomastics." in *A Companion to Linear B* vol. 2, Peeters (2011). [PY An 1281.1 reading debate].
- Marinatos, S. "The Minoan and Mycenaean civilization and its influence on the Mediterranean and on Europe." *Atti del VI Congresso Internazionale delle Scienze Preistoriche e Protostoriche* I (1962). [Arkalochori].
- Ventris, M. & Chadwick, J. *Documents in Mycenaean Greek*. CUP (1956; 2nd ed. 1973).

---

*Project archive: `E:/OneDrive/Coding/LinA/`. Definitive state documents: `STATE_R295.md`, `STATE_R308.md`. Round-by-round analysis scripts: `analysis/`. The CLEAN-CORE — the residual non-substrate kernel of LA — remains opaque per R175/R188; the present model addresses the L0/L1/L2 substrate localization, not full lexical decipherment.*
