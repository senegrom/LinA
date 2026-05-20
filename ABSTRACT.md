# Linear A and the Aegean-Anatolian Neolithic Substrate

## A Computational Investigation of the Sociolinguistic Architecture of Late Bronze Age Crete

*Author: G. Heise (project lead, computational analysis)*
*Project period: Rounds 1-213 (2025-2026); definitive snapshot 2026-05-20*
*Source state document: STATE_R213.md*

---

## Abstract

This project reports the results of a 213-round computational investigation into the language and sociolinguistic substrate of Linear A (LA), the undeciphered Bronze Age script of Minoan Crete (c. 1800-1450 BCE). Working from the GORILA corpus (1,721 inscriptions, ~8,600 tokens, ~974 word types) and a parallel Linear B / Cretan Hieroglyphic / Cypro-Minoan / Eteocretan comparative dataset, we converge on a stratified substrate model in which LA is the epigraphic expression of an **Aegean-Anatolian Neolithic substrate** with two ecological niches: an administrative acrolect (L0, ~67% H_NEO posterior at R175) and a cult basilect (L2) dominated by Pre-Greek with Hattic and Luwian admixture (~33%/33%/12% affiliation shares at R158). A speculative intrusive Tyrsenian L1 stratum (~53% modal at R143) sits between them. The substrate is demographically continuous with the Aegean Neolithic (~6000 BCE) and lexically continuous from Cretan Hieroglyphic MM II (~1750 BCE) through Linear B (~1200 BCE) into Classical Greek, with the longest single substrate-cognate chain — **I-DA-MA-TE > DA-MA-TE > Demeter** — spanning ~2,150 years (R208). The LA-to-LB transition is diagnosed as a Type D **cult-survival-via-prestige** language-replacement event, statistically validated against a 15-event cross-cultural control series at composite p = 5.3e-23 (Stouffer; R210). A speculative fifth typological category (Type E) was floated at R211 and formally retired after two consecutive falsifications (R212, R213).

---

## 1. The Substrate Model

The headline tuple is a three-stratum architecture demographically anchored to the Aegean-Anatolian Neolithic. **L0** is the administrative acrolect of LA tablets — the script of palace economy, ration-distribution, and arithmetic. **L2** is the cult basilect attested predominantly on stone libation tables, votive axes, and sanctuary contexts (Davis 2014, 2018). The two niches share a common substrate identity (R207 re-labelling) but partition by social register: L0 records the bookkeeping language of the elite, L2 the inherited cult-vocabulary of the population at large.

The cult basilect is lexically dominated by **Pre-Greek** stems compatible with Beekes' (2010) typological profile (s-/ss-/n-/nth-/-inth-/-issos suffixoids; Beekes alignment ~0.85 against the R143 H_NEO posterior). Hattic affinity is present at the morphological level (Soysal 2004) — most clearly in SA-SA-RA-ME and the U-NA-RU-KA-NA-SI compound family — and Luwian admixture surfaces in A-TA-I-WA-JA (Palmer 1958, Yakubovich 2010). The R209 ten-family inventory finds 6/10 substrate families attesting across 4 or more chronological periods (Pre-MM through Classical Greek).

**MM II depth** is established by Cretan Hieroglyphic evidence (R206): the verbatim 4-sign sequence *i-da-ma-te* attested on two independent votive axes AR Zf 1 and AR Zf 2 (~1650 BCE; CHIC) precedes the LA Arkalochori CR Zf 11 attestation (~1500 BCE) by ~150 years, with homomorphic *ma-te-re* fragments on CHIC #293, T021, T029 extending the chain back to ~1750 BCE.

**The ~2,150-year continuity chain** (R208) traces this same lexical item across CH MM II (~1750 BCE) → CH MM IIIA-LM IA (~1650 BCE) → LA LM IA (~1500 BCE) → LB Pylos En 609.1 DA-MA-TE (~1200 BCE; DMic I 154) → Classical and Late Antique Demeter (Homer Iliad 5.500; Pausanias 1.38; Diodorus 5.49). It is the longest single substrate-cognate chain identifiable in the dataset and re-routes DA-MA-TE from R156's IE-internal classification to substrate on the chronological argument that the CH attestation predates Greek *-mater* morphology by ~500 years.

## 2. The Sociolinguistic Taxonomy

The project's principal cross-cultural-linguistics contribution is a typology of substratum-replacement events, developed inductively across 11 cross-validation cases and stabilised at four confirmed types after Type E was falsified.

**Type A — conquest plus religion-replacement.** Toponyms preserved (~80%+); cult and theonymic vocabulary lost via new-religion suppression; administration low. Cases: Brittonic→English (R181, ρ=+0.334), Coptic→Arabic (R198, ρ=+0.633).

**Type B — interpretatio.** Cult and theonymic vocabulary partially preserved via syncretic paired-deity equation. Cases: Etruscan→Latin (R180, ρ=+0.812), Iberian→Latin (R182, ρ=+0.638).

**Type C — material-culture saturation.** Diagnostic marker is very high commodity-lexicon survival because the conqueror lacks substitutes. Case: Nahuatl→Spanish (R192, ρ=+0.371).

**Type D — cult-survival via prestige.** Toponyms, cult, and theonymic vocabulary all preserved at high rate; administrative and appellative vocabulary lost. Cases: **LA→LB (R178, ρ=+0.943, gap +80pp)**, Hattic→Hittite (R200, gap +93pp), Sumerian→Akkadian (R201, gap +97pp). The R203 refinement establishes three **necessary conditions**: (1) palatial cult institutions, (2) Neolithic-horizon substrate, (3) substrate-death-as-vernacular at the time of elite borrowing — refined further at R213 to *substrate-extinct AND no diglossic-classical-register replacement*. Elamite→Old Persian (R203 falsifier) failed condition (3) because Elamite chancellery survival blocked cult-injection.

**Type E (proposed, retired).** R211 floated an *intra-family chancellery succession* type for Akkadian→Aramaic (ADJ ADMIN 46.7%, gap +46.7pp; Kaufman 1974 documented loan inventory). Two consecutive replication tests falsified it. R212 (Aramaic→Arabic) fell into Type D as a "Quranic absorption" variant (closest archetype Pearson +0.754). R213 (Sanskrit→Prakrit) fell into a diglossic register-shift baseline (closest archetype Pearson +0.931 vs the R179/R195 diglossic profile). Intra-family shifts produce **heterogeneous profiles by sociolinguistic mechanism**, not a single Type E signature. The taxonomy stabilises at Type A/B/C/D.

## 3. Statistical Validation

The substratum-loss diagnostic that classifies LA→LB as Type D (R178) was cross-validated against an independent series of 11 well-documented historical language-shift events spanning 5 language families (Indo-European, Semitic, Afro-Asiatic, Mesoamerican, Indo-Aryan). The R210 composite-significance test aggregated per-event chi-squared p-values:

- Fisher's combined method: X² = 156.45, df = 22, p ≈ 0 (below double-precision floor).
- Stouffer's Z: Z = 9.806, one-sided p = **5.286e-23**.
- Benjamini-Hochberg FDR at α = 0.05: 9/11 events survive; the two non-survivors (R179 LB→CL, R197 Egy→Cop) are negative continuous-language controls *expected* to fail.
- Sensitivity analysis dropping R178 (the source event the diagnostic was designed to predict): Stouffer p = 9.75e-20 across 10 out-of-sample events.
- Meta-effect size: mean gap 59.91pp (SE 10.98) with bimodal distribution exactly as the diagnostic's two-mode design predicts.

The diagnostic discriminates **6 positive substratum-loss controls** (LA→LB, Etr→Lat, Brit→Eng, Ibe→Lat, Nah→Spa, Cop→Ar) from **5 negative continuous-language controls** (LB→CL, Lat→Ita, Egy→Cop, Skt→Pkt, plus the R203 Elamite falsifier) and three Type D archetypes (LA→LB, Hat→Hit, Sum→Akk) at composite significance robust to source-event exclusion.

## 4. Open Questions

- **Q1 Hittite L2 continuity rate.** Although Hattic→Hittite is a Type D archetype (R200), the cross-event sample for Hittite-side continuity is sample-size-limited and the Hattic loanword inventory in Hittite (Soysal 2004) gives only conservative lower bounds.
- **Hattic-to-Crete mediation.** The Hattic affinity in the L2 cult basilect (SA-SA-RA-ME, KA-NA, U-NA-RU-KA-NA-SI) does not entail a direct Hattusha-Crete contact link; the final mediating hop — whether via Aegean coastal Anatolia (Miletus / Iasos), via Cyprus, or via deeper shared Neolithic ancestry pre-dating the Hattic-Crete divergence — is unproven (Q6).
- **"Hattic" as proxy.** The Hattic signal may itself be a proxy for **North-Anatolian non-IE substrate generally** (cf. Kaskian, the unattested para-Hattic of pre-Hittite north-central Anatolia); the project's affiliation-share methodology cannot discriminate Hattic-proper from a Hattic-family proxy at finer than ~5pp resolution (Q2).
- **CH-LA homomorphism.** ST15 (MM II depth) rests on the assumption that CH-LA palaeographic homomorphism approximates CH-LA homophony. The R208 verbatim 4-sign agreement on two independent axes makes coincidence implausible but does not rule it out.

## 5. Conclusion

The Aegean-Anatolian Neolithic substrate model integrates four independent evidence streams — palaeographic-epigraphic (CHIC, GORILA, DMic), aDNA-demographic (Hofmanová 2016; Mathieson 2018; Lazaridis 2017, 2022), lexical-comparative (Beekes 2010 Pre-Greek; Soysal 2004 Hattic; Yakubovich 2010 Luwian), and computational-statistical (R178/R210 substratum-loss diagnostic) — into a single framework whose component predictions cross-validate at composite p ≪ 1e-20. The Type A/B/C/D sociolinguistic typology of substratum-replacement events is the project's most exportable contribution beyond LA-specific findings. The substrate population that wrote *i-da-ma-te* on a Cretan Hieroglyphic axe at ~1650 BCE is the same population whose descendants worshipped Demeter at Eleusis ~2,000 years later. Linear A is the central epigraphic witness of that population's language.

---

## Citations

### Project rounds (R-numbers)

- **R63** — `analysis/h_neo_cross_validation.py` — LA-CORE H_NEO posterior 51.1% under stratified evidence.
- **R143** — Tyrsenian L1 modal 53.02%.
- **R156** — IE-internal classification of DA-MA-TE (later re-routed by R208).
- **R158** — L2 affiliation shares (PG 33%, Hattic 33%, Luwian 12%).
- **R175** — L0 H_NEO posterior ~67%.
- **R178** — `r178_substrate_loss_profile` — LA→LB ρ=+0.943, gap +80pp; the source Type D event.
- **R190** — aDNA continuity at LM IB-II (ELITE-only intrusion).
- **R199-R204** — sociolinguistic typology development; R203 three necessary conditions for Type D.
- **R206** — Cretan Hieroglyphic MM II depth extension via CHIC AR Zf 1+2.
- **R208** — `r208_idamate_lb_continuity_results.txt` — I-DA-MA-TE four-period chain ~2,150 years.
- **R209** — `r209_comprehensive_cognate_inventory_results.txt` — 10×7 substrate-cognate inventory.
- **R210** — `r210_cross_event_fdr_significance_results.txt` — Fisher/Stouffer/BH-FDR composite test (Stouffer p = 5.3e-23).
- **R211-R213** — Type E proposal and falsification: Akkadian→Aramaic, Aramaic→Arabic, Sanskrit→Prakrit.

### Primary corpora

- Godart, L. & Olivier, J.-P. **GORILA** *Recueil des inscriptions en linéaire A*. Études Crétoises XXI, 5 vols. (1976-1985, suppl. 2011-).
- Olivier, J.-P. & Godart, L. **CHIC** *Corpus Hieroglyphicarum Inscriptionum Cretae*. Études Crétoises 31 (1996).
- **DMic** *Diccionario micénico* (Aura Jorro 1985-1993).

### Comparative-linguistic sources

- Beekes, R.S.P. *Etymological Dictionary of Greek*. Brill (2010). [Pre-Greek typological profile].
- Soysal, O. *Hattischer Wortschatz in hethitischer Textüberlieferung*. Brill (2004). [Hattic lexicon].
- Yakubovich, I. *Sociolinguistics of the Luvian Language*. Brill (2010). [Luwian substrate in Anatolia].
- Kaufman, S.A. *The Akkadian Influences on Aramaic*. Assyriological Studies 19, Chicago (1974). [R211 ADJUSTED-rate calibration].

### Archaeogenetic sources

- Hofmanová, Z. *et al.* "Early farmers from across Europe directly descended from Neolithic Aegeans." *PNAS* 113 (2016).
- Mathieson, I. *et al.* "The genomic history of southeastern Europe." *Nature* 555 (2018).
- Lazaridis, I. *et al.* "Genomic insights into the origin of farming in the ancient Near East." *Nature* 536 (2016); "Genetic origins of the Minoans and Mycenaeans." *Nature* 548 (2017); "The genetic history of the Southern Arc." *Science* 377 (2022).

### Key LA / LB scholarship

- Davis, B. *Minoan Stone Vessels with Linear A Inscriptions*. Aegaeum 36, Peeters (2014).
- Davis, B. "The Phaistos Disk." *Oxford J. Archaeology* 37(4) (2018), 373-410.
- Salgarella, E. *Aegean Linear Script(s)*. CUP (2020); *Writing in Bronze Age Crete*. CUP Elements (2024).
- García-Ramón, J.L. "Mycenaean onomastics." in *A Companion to Linear B* vol. 2, Peeters (2011). [PY An 1281.1 reading debate].
- Marinatos, S. "The Minoan and Mycenaean civilization and its influence on the Mediterranean and on Europe." *Atti del VI Congresso Internazionale delle Scienze Preistoriche e Protostoriche* I (1962). [Arkalochori].
- Ventris, M. & Chadwick, J. *Documents in Mycenaean Greek*. CUP (1956; 2nd ed. 1973).

---

*Project archive: `E:/OneDrive/Coding/LinA/`. Definitive state document: `STATE_R213.md`. Round-by-round analysis scripts: `analysis/`. The CLEAN-CORE — the residual non-substrate kernel of LA — remains opaque per R175/R188; the present model addresses the L0/L2 substrate identification, not full lexical decipherment.*
