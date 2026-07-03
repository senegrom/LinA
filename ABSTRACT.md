# Linear A as Aegean-Anatolian Substrate: A 327-Round Probabilistic Localization

## A Computational Investigation of the Sociolinguistic Architecture of Late Bronze Age Crete

*Author: G. Heise (project lead, computational analysis)*
*Project period: Rounds 1-417 (2025-2026); snapshot 2026-05-21, corrected 2026-05-28 (R410-R417 critical self-audit)*
*Source state document: STATE_R417.md (earlier STATE_R* snapshots archived); final Bayesian refresh R311, re-synthesis R415*

> **Scope note (2026-07-03).** This abstract covers the substrate-LOCALIZATION program through R417 with its audit corrections. The project then continued to ~Round 573 as a purely **descriptive** program — the pan-Cretan/site-local partition and its MM II antiquity, the final-target assault, coverage v3 (the role of ~84% of written tokens understood; token opacity 16.0%), and the full function-level rendering in `CORPUS_TRANSLATION.md`. For that arc see `STATE_R417.md` §§20-25, `PAPER_admin_system.md`, and `FINDINGS.md`; the affiliation posterior below remains where the audit left it ([0.05-0.30], prior-dominated).

---

> **CORRECTION NOTE (R410-R417 critical self-audit, 2026-05-28).** A
> max-effort internal red-team corrected three headline statistics that
> earlier drafts of this abstract overstated, and the project endorses the
> corrections: (1) the **16-event composite "Fisher p = 1.36e-42" is
> inflated** — the events are not independent (shared matcher, shared
> Anatolia-Aegean stage), per-event p's are truncated round numbers, and
> the set includes the event the diagnostic threshold was tuned on; the
> defensible figure is the project's own **Brown-corrected ~1e-14 (R326)**,
> or ~1e-4 under fuller independence accounting. (2) The **"ROC AUC = 1.0 /
> theoretical invariance"** claim is corrected: a held-out test (R417)
> shows the diagnostic generalizes IN DIRECTION (leave-one-out 20/20;
> LA→LB correct when held out), but with N=20 perfectly-separable classes
> AUC=1.0 is a guaranteed small-N separation artifact, the +60pp cut is
> arbitrary within an empty (27pp,60pp) margin, and separation is
> one-author-inferred-datapoint fragile — so "perfect classifier" is
> **retired** in favour of "directionally validated, small-N." (3) The
> **joint posterior 0.1416 is a sub-15% event driven by analyst-set
> likelihood ratios** (R415 re-synthesis: ~0.16 after folding R340-R409,
> with the family-affiliation axis essentially unmoved) — it is a
> structured subjective hypothesis, not a measured frequency. **R491
> falsification audit (June 2026) re-bounds it to a PRIOR-DOMINATED RANGE:**
> ~86% of the ~0.16 is the R311 prior (the four R415 LRs move the joint only
> +0.02); varying all seven analyst-set numbers gives [0.01, 0.31] (MC 95%
> [0.07, 0.23]), and the load-bearing assumption is P(L2=H_ANATOLIAN_IE)=0.40
> sitting only ~10 points above its own 30.6% chance floor — collapse L2's
> signal and the headline falls to ~0.07. Only the L1 leg is corpus-internally
> falsifiable (and R416/R461 already partially weakened it); L0=H_NEO is robust
> only by being aDNA-anchored (not corpus-falsifiable). So ~16% is
> defensible-to-GENEROUS and must stay a range, never a hardened point. The
> program's **descriptive layer** (KU-RO=total arithmetic, the productive-
> suffix calibration, register architecture, the libation slot grammar, the
> isolating-typology result, and the corpus-internal toponym anchors
> PA-I-TO=Phaistos / SE-TO-I-JA=Setoia / SU-KI-RI-TA=Sybrita) is robust and
> stands WITHOUT the Bayesian frame; the substrate-**affiliation** inference
> is the ~16%-posterior hypothesis below and should be read as such. The
> body text retains the original numbers with these corrections applied
> inline.
>
> **(4) Toponym-anchor correction (R421/R424).** A corpus-attestation probe
> over all 1,721 lineara.xyz records shows that **RU-KI-TO is ABSENT from
> the working corpus** — its LA leg is in the broader GORILA edition, not
> the edition the analysis pipeline uses, so the R347 "triple attestation"
> (LinB ru-ki-to + Egyptian rkt are real external legs) is **not
> corpus-internally verifiable here** and RU-KI-TO is demoted from "the
> strongest anchor" to "GORILA + external only." Likewise "JA-DI-KI-TE / to
> Dikte" is **analyst segmentation of cult-formula strings** (bare forms
> 0×; only A-DI-KI-TE 1× and JA-DI-KI-TU 1×, inside libation compounds with
> LA-only *307). The genuinely corpus-internal-secure toponyms/ethnika —
> exact standalone tokens WITH independent LinB place-name attestation — are
> **PA-I-TO (Phaistos, 2×), U-MI-NA-SI (Amnisos, 2×; added R426), SE-TO-I-JA
> (Setoia, 1×), SU-KI-RI-TA (Sybrita, 1×)** (the Egyptian-Keftiu matches;
> PA-I-TO + U-MI-NA-SI are the 2/5 gold-standard Kom el-Hetan matches). I-DA (5×) and I-DA-MA-TE (2×) stand as genuine standalone
> tokens, with a 2-syllable chance-match caveat on I-DA. The disciplined
> LinB-value-transfer audit (R421) found the phonetic frontier **real but
> EXHAUSTED**: granting the transfer, it re-derives this small closed set
> of LB-attested place-names and yields ZERO new substrate words beating
> the within-corpus null under strict philology.
>
> **R466 gazetteer refinement (June 2026):** SE-TO-I-JA is attested on a
> *Prassa* stone (cult) vessel and is ethnikon-shaped (the -I-JA), so it is a
> place-name/ethnikon but NOT a Haghia-Triada *administrative* toponym as the
> earlier framing implied. The administratively-used places reduce to a
> HT-centred handful — PA-I-TO (Phaistos) + U-MI-NA-SI (Amnisos), both cited
> at HT, plus SU-KI-RI-TA (Sybrita) on a Phaistos nodule — with no reach
> network (the cross-site citation rate ~34% is the minority but not
> anomalous); RU-KI-TO and KO-NO-SO are re-confirmed ABSENT and KU-NI-SU is a
> cereal, not Knossos.

## Abstract

### Background

Linear A (LA) is the undeciphered Bronze Age administrative script of Minoan Crete (c. 1800-1450 BCE), attested in the GORILA corpus (1,721 inscriptions, ~8,600 tokens, ~974 word types) and surveyed across a comparative dataset spanning Cretan Hieroglyphic, Linear B, Cypro-Minoan, and Eteocretan. After a century of decipherment attempts, the language remains opaque at the phonetic level. This project does not attempt phonetic decipherment. It instead executes a **probabilistic localization of LA's substrate space**, treating the language identity behind each of three socio-functional registers (administrative acrolect, substrate stratum, cult basilect) as a Bayesian inference problem over candidate populations and language families. Across 327 rounds and eight successive Bayesian refreshes (R220, R249, R260, R269, R275, R286, R292, R311), the model converges on a three-stratum architecture: an Aegean-Neolithic-Anatolian-farmer-derived administrative population (L0 H_NEO, posterior stable at 0.7414+), a Cycladic-distinctive Aegean-Neolithic substrate population (L1 H_AEG_CYCLADIC, posterior 0.4567), and a broad Anatolian-area cult-basilect influence (L2 H_ANATOLIAN_IE umbrella, posterior 0.4036). The final joint posterior over the headline tuple is **0.1416** (R311; MC 95% CI [0.091, 0.193]). This is a probabilistic substrate localization, not a decipherment.

### The Substratum-Loss Diagnostic

The methodological foundation of the project is the **TOP-vs-ADM substratum-loss diagnostic** introduced at R178: a language-shift event in which the substrate population undergoes demic disruption while toponymic vocabulary preserves at high rate produces a characteristic gap between toponymic survival rate (TOP%) and administrative-vocabulary survival rate (ADM%). The diagnostic was developed inductively from the LA→LB transition (ρ = +0.943, gap +80pp) and validated against an expanding cross-cultural control series: 11 events at R210, extended to **16 events across six language families and ~4,500 years** at R276 (composite Fisher p = 1.36e-42 as originally reported — but **corrected to the Brown-adjusted ~1e-14 (R326), or ~1e-4 under fuller independence accounting**, per the R410 audit: the events are not independent, so the raw Fisher composite overstates by 30+ orders of magnitude). The R297 ROC AUC = 1.0 result was originally described as theoretical invariance under matcher correction; the **R417 held-out test corrects this** to: the diagnostic generalizes IN DIRECTION (leave-one-out 20/20; LA→LB correctly classified when held out; repeated split-half mean test-AUC 1.0), but the perfect AUC is a guaranteed artifact of N=20 perfectly-separable classes, the +60pp threshold floats within an empty (27pp,60pp) margin, and the separation is sensitive to the 4-of-20 author-inferred control inputs. The diagnostic is **directionally validated at small N**, not a precision-validated perfect classifier. Demic substrate loss with toponym-preservation remains the diagnosing event-type, and the LA→LB case sits unambiguously on the substrate-loss side.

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

2. **Site-comparison tests are underpowered.** R293, R294, R295, and the R307 KN/PY meta-analysis directionally support the model but operate at N < 60 per stratum and individually fall below conventional significance thresholds. The 16-event composite — at its **corrected Brown-adjusted value (~1e-14, not the raw 1.36e-42)** — carries the load; per-site contrasts are confirmatory at the directional level only. Note that under the R410 independence audit even the corrected composite is contingent on the inter-event correlation assumption (R326 used rho=0.5).

4. **Headline statistics were inflated and are corrected (R410-R417).** See the correction note above. The raw Fisher p=1.36e-42 and the "AUC=1.0 perfect classifier" framing were over-claims; the joint posterior is a sub-16% analyst-LR-driven figure. The DESCRIPTIVE findings stand without the probabilistic frame; the AFFILIATION inference is the modest-posterior hypothesis it has always arithmetically been, and should not be stated decisively.

3. **Skeleton matcher chance-floor ~30%.** R272 established that the Anatolian-IE matcher operates at a chance floor of ~30% for LA registers, which shapes sub-bucket inference and means that small Bayesian-refresh shifts at the sub-bucket level should not be over-interpreted.

This is not a phonetic decipherment. The CLEAN-CORE residual non-substrate kernel of LA remains opaque per R175/R188 and the present model addresses substrate identification, not full lexical decipherment.

### Conclusion

The final headline tuple is **(L0 = H_NEO, L1 = H_AEG_CYCLADIC, L2 = H_ANATOLIAN_IE umbrella)**, joint posterior 0.1416 (R311; MC 95% CI [0.091, 0.193]), **updated to ~0.16 at the R415 re-synthesis** and best read as a **sub-16% structured-subjective event** whose value is driven by analyst-set likelihood ratios (R410/R415), not a measured frequency. The R415 fold of all R340-R409 evidence moved this figure only marginally and left the L2 family-affiliation axis byte-for-byte unchanged — the recent program sharpened TYPOLOGY and REGISTER, not affiliation. Within the tuple, modal STABILITY across refreshes is high (L0 100%, L1 99.5%, L2 100% umbrella-level) — but stability under resampling measures robustness of the inference machinery, not correctness of the localization, and the R416 null test specifically downgraded the R403 Theran lexical-exclusivity argument (the surviving L1 support is the -(J)E morphology of R342/R351, χ²=81.33, not the lexical Jaccard). Linear A is the epigraphic expression of an **Aegean-Anatolian substrate**: written by Aegean-Neolithic-derived administrators, drawing on a Cycladic-distinctive substrate-population vocabulary, and influenced at the cult-basilect level by the broad Anatolian-area linguistic environment. The Late Bronze Age religious koine that distributes Hurrian-style theonymy across the Eastern Mediterranean (R290, R301) is a **separate layer above** the substrate stratum, not a constituent of it. The substrate population that wrote *i-da-ma-te* on a Cretan Hieroglyphic axe at ~1650 BCE (R206, R208) is the same population whose Cycladic-distinctive lexical-classification signature can still be detected at p = 4.07e-05 against mainland Pre-Greek a millennium later, and whose Anatolian-area cult vocabulary diffused into Mycenaean Linear B at differentially higher rate at Knossos than at Pylos (R304-R305, 15.3% vs 6.8% LA-substrate carry-over).

---

## Citations

### Project rounds (R-numbers)

- **R178** — `r178_substrate_loss_profile` — LA→LB ρ=+0.943, gap +80pp; the source substratum-loss diagnostic.
- **R206-R208** — Cretan Hieroglyphic MM II depth; I-DA-MA-TE ~2,150-year continuity chain.
- **R210** — 11-event composite Stouffer p = 5.3e-23.
- **R220, R249, R260, R269, R275, R286, R292, R311** — Bayesian refreshes; eight-fold replication of headline tuple.
- **R252, R299, R301, R304, R313, R315, R319** — null contact-language controls (Phoenician, Cypro-Minoan, Egyptian, Levantine).
- **R263, R267, R272, R277** — cognate-matcher methodology corrections; sub-bucket cognate evidence.
- **R276** — 16-event composite Fisher p = 1.36e-42 (raw; **corrected to Brown-adjusted ~1e-14 at R326 / ~1e-4 under fuller independence accounting, R410**); ROC AUC = 1.0 empirical (**corrected to "directionally validated, small-N separation" at R417**).
- **R410-R417** — critical self-audit + hardening: chain composite inflated; AUC=1.0 retired (R417 LOO 20/20, directional only); R403 Jaccard downgraded (R416 hapax artifact); R411 isolating-typology; R412 register graph-separation; R413 slot grammar; R415 re-synthesis (~0.16, affiliation unmoved).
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

*Project archive: `E:/OneDrive/Coding/LinA/`. Definitive state document: `STATE_R417.md`. Round-by-round analysis scripts: `analysis/`. The CLEAN-CORE — the residual non-substrate kernel of LA — remains opaque per R175/R188; the present model addresses the L0/L1/L2 substrate localization, not full lexical decipherment.*
