"""
R415 -- FORMAL BAYESIAN RE-SYNTHESIS:  folding R340-R409 into the joint posterior

Goal
----
R311 was the last full Bayesian tuple refresh, producing the headline
joint = 0.1416 for (H_NEO, H_AEG_CYCLADIC, H_ANATOLIAN_IE).  Since then
~70 rounds (R340-R409) have added substantial evidence.  R415 folds the
EIGHT highest-signal findings into the joint posterior.

CENTRAL METHODOLOGICAL POSITION (pre-registered before computing)
-----------------------------------------------------------------
Most of the R340-R409 findings bear on REGISTER ARCHITECTURE and
LANGUAGE TYPOLOGY.  Register/typology constrains the language-TYPE
(agglutinative-vs-fusional, admin-acrolect-vs-vernacular, script-internal
innovation), but it is only WEAKLY DIAGNOSTIC of language-FAMILY
AFFILIATION (which clade / substrate the language belongs to).

  * A finding that LinA tablets are accounting documents (R397) is
    near-certain under EVERY affiliation hypothesis -- accounting is a
    cultural-administrative universal.  LR ~ 1.0 on all affiliation axes.

  * A finding that LinA has weak inflection / only one unified suffix
    (R377/R388) does rule OUT richly-fusional IE morphology in the
    *attested admin register*, but Anatolian IE (our L2 umbrella) is
    itself agglutinating-leaning and the admin acrolect is a register,
    so the diagnostic force on the affiliation axes is small.

  * Script-internal dual-function-sign innovations (R387/R390/R407)
    are about how scribes built a register system AFTER the script
    existed.  They say essentially nothing about which language family
    the underlying speech belonged to.  LR ~ 1.0 on affiliation.

The EXCEPTIONS -- findings that genuinely move an affiliation axis:
  * R403 (Theran vs Cretan cult lexical exclusivity) is a DIRECT
    corroboration of the L1 H_AEG_CYCLADIC trichotomy (a distinct
    Theran/Cycladic layer that does not reduce to Cretan stock).
  * R386 + R399 (language AND cult-system stable MM IIB -> LM IB) bear
    on the L0 H_NEO "settled, deeply-rooted, pre-IE substrate language"
    reading: a long-stable in-situ language is more consistent with an
    OLD (Neolithic) substrate than with a recent intrusive language.

We therefore EXPECT, going in, that R415 should mostly REFINE the
typology/register picture while moving the family-affiliation posterior
only modestly.  The arithmetic below tests whether that pre-registered
expectation holds, and the script is written so that the honest answer
("affiliation barely moves") can emerge if that is what the LRs imply.
We do NOT inflate LRs to manufacture posterior movement.

Starting prior
--------------
R311 final point posteriors (the latest documented joint posterior;
reaffirmed unchanged at R326).  No Bayesian refresh has run between
R311 and R415, so R311 is the correct prior.

  L0:  H_NEO              = 0.7681
       H_ANAT             = 0.1690
       H_OTHER            = 0.0630

  L1:  H_AEG_CYCLADIC      = 0.4567
       H_AEG_LOCAL_NON_CYC = 0.1456
       H_TYR_AEGEAN        = 0.1363
       H_TYR_ITALIC        = 0.0931
       H_TYR_OTHER         = 0.0864
       H_STEPPE            = 0.0819

  L2:  H_ANATOLIAN_IE      = 0.4036
       H_HATTIC            = 0.2852
       H_LUWIC             = 0.1997
       H_TYRSENIAN         = 0.0575
       H_AEGEAN_NEOLITHIC  = 0.0437
       H_OTHER             = 0.0082
       H_HURRIAN           = 0.0022

  R311 headline joint:
    (H_NEO, H_AEG_CYCLADIC, H_ANATOLIAN_IE)
    = 0.7681 * 0.4567 * 0.4036 = 0.1416

The eight new evidence items (R340-R409)
----------------------------------------
Each is encoded as a likelihood ratio P(E|H)/P(E|not-H) on the axis it
bears on.  An LR>1 raises the targeted hypothesis; LR=1.0 means the
finding is non-diagnostic for that axis (true under H and not-H alike).

  E1  R397  KU-RO=total arithmetic closure (60% at +/-1, vs 3.8% null,
            15.8x).  Confirms LinA admin tablets ARE accounting docs.
            Bears on: the FOUNDATIONAL assumption of the whole edifice
            (admin register is administrative).  But accounting is a
            cultural universal -- true under EVERY affiliation.  This is
            a REGISTER-FUNCTION confirmation, not a family signal.
            ==> LR = 1.00 on all affiliation axes.  (Records the
                foundational-confidence bump qualitatively only.)

  E2  R403  H_AEG_CYCLADIC lexical exclusivity (Thera vs Crete: 0 shared
            canonical libation tokens; sign-cosine 0.612; Jaccard 0.027;
            -(J)E suffix Theran-exclusive).  Bears on: L1 H_AEG_CYCLADIC
            vs H_AEG_LOCAL_NON_CYC.  DIRECTLY affiliation-relevant at L1:
            a distinct Theran/Cycladic layer that does not reduce to
            Cretan stock.  Modest because (i) tiny Theran corpus (N=18),
            (ii) hapax-dominated dedications may mask overlap, (iii)
            same phonological inventory (cosine 0.612) limits how far
            the layers diverge.
            ==> LR = 1.20 toward H_AEG_CYCLADIC over H_AEG_LOCAL_NON_CYC.

  E3  R399  Old-Palatial cult (SYZa1 MM IIIB canonical formula; cult
            lexicon present from ~MM IIIB, ~250yr pre-LM IB).  Bears on:
            cult-system antiquity / substrate stability -> supports the
            L0 H_NEO old-settled-substrate reading.  Weakly diagnostic:
            an old in-situ cult is more likely under an OLD substrate
            but not impossible under H_ANAT (an intrusive language could
            also have been in place by MM III).
            ==> LR = 1.05 on L0 H_NEO.  (Pooled with E4 in independence
                audit -- both are "stability" evidence.)

  E4  R386  LinA stable MM IIB -> LM IB (sign system, syllabic
            structure, productive morphology all already operative in
            PE1/PE2; no diachronic evolution).  Bears on: settled-
            substrate-language reading (H_NEO).  Same logic as E3:
            long in-situ stability favours an old substrate.  Weakly
            diagnostic and HEAVILY CORRELATED with E3 (same stability
            claim, language vs cult facet).
            ==> LR = 1.08 on L0 H_NEO (naive).  Pooled with E3 in the
                independence-discounted run.

  E5  R377/R388  Suffix calibration: of 11 R348 candidate suffixes,
            only -TE is a TIER-1 unified morpheme; the rest are
            register-bounded or polysemous/phonotactic.  Weak
            inflection.  Bears on: agglutinative/isolating typology;
            NOT richly-IE-fusional.  This constrains language-TYPE.
            On affiliation it is near-neutral: it mildly disfavours a
            heavily-inflecting IE substrate at L0/L2, but our L2
            umbrella (Anatolian IE) is agglutinating-leaning, and the
            attested forms are an ADMIN ACROLECT (register), so the
            inflectional poverty may be register-driven, not language-
            driven.
            ==> LR = 1.00 on affiliation axes (typology, not family);
                we log a tiny LR=1.02 toward H_NEO/non-fusional at L0
                only in a sensitivity variant, NOT in the base run.

  E6  R387/R390/R407  Dual-function sign class (*301 cult-dominant,
            *307 admin-dominant, *306 intermediate; all LinA-internal
            innovations with NO Cretan-Hieroglyphic ancestor and NO
            Linear B descendant; KH19 *306-VIR+*307 triple ligature
            confirms scribal class-recognition).  Bears on: SCRIPT-
            INTERNAL register architecture.  This is about how the
            WRITING SYSTEM encodes registers, not which language family
            is written.  Essentially zero affiliation diagnosticity.
            ==> LR = 1.00 on all affiliation axes.  (ONE finding split
                across 3 rounds -- collapsed to a single item in the
                independence audit.)

  E7  R347  RU-KI-TO = Lyttos triple-attestation (LinA RU-KI-TO,
            LinB ru-ki-to, Egyptian Kom el-Hetan Aegean list).  Bears
            on: toponym-continuity + substrate-loss diagnostic.  A
            toponym surviving LinA->LinB->Greek is consistent with the
            substrate-loss model (R178), but a place-NAME is the single
            most family-agnostic lexical class -- toponyms are routinely
            retained across complete language replacement.  The match is
            semantic/geographic, not a Cretan-language WORD in the
            Egyptian text.
            ==> LR = 1.03 on L0 H_NEO (mild substrate-loss confirmation,
                NOT a family discriminator).

  E8  R378  Khania/Malia regional commodity specialization (Bonferroni
            p<0.01 against ~700-test correction; survives admin-only
            cross-validation).  Bears on: administrative-economy reading
            (a real economic-geographic signal in the logogram
            inventory).  This is a REGISTER / economic-organisation
            finding -- true of any literate palatial economy regardless
            of the scribes' language family.
            ==> LR = 1.00 on all affiliation axes.

Summary of assigned base LRs (affiliation axes only)
----------------------------------------------------
  E1 R397   LR = 1.00   (register-function; accounting is universal)
  E2 R403   LR = 1.20   (L1: CYCLADIC vs LOCAL_NON_CYC)  <-- only strong one
  E3 R399   LR = 1.05   (L0 H_NEO: cult antiquity / stability)
  E4 R386   LR = 1.08   (L0 H_NEO: language stability)    [corr. w/ E3]
  E5 R377/388 LR = 1.00 (typology, not family)
  E6 R387/390/407 LR = 1.00 (script-internal register architecture)  [1 item x3]
  E7 R347   LR = 1.03   (L0 H_NEO: toponym-continuity / substrate-loss)
  E8 R378   LR = 1.00   (admin-economy register, not family)

Five of eight LRs are 1.00 BY DESIGN because they are typology/register
findings.  This is the honest encoding -- not an oversight.

Independence audit
------------------
  * E3 (R399) and E4 (R386) are the SAME stability claim (cult facet vs
    language facet).  Pool to ONE stability item with the GEOMETRIC MEAN
    of their LRs: sqrt(1.05*1.08) ~ 1.065, applied once (not twice).
  * E6 is already ONE finding (the dual-function sign class) split across
    R387/R390/R407; it is LR=1.00 so collapsing it has no numeric effect,
    but we record it explicitly.
  * E5 and E8 are LR=1.00; no double-count concern.
  * E2 (R403 L1) and E7 (R347 L0) are on different axes and largely
    independent of the stability cluster.
  The discounted run therefore differs from the naive run ONLY by
  collapsing E3+E4 into one stability update.

Sensitivity analysis
--------------------
  Each of the 8 LRs is varied over [0.5x, 2.0x] of its assigned value
  (LR=1.00 items map to [1.00, 1.00] since halving/doubling 1.0 in the
  "toward-H" sense leaves a non-diagnostic item non-diagnostic; we ALSO
  run a separate variant that lets the typology items take a small
  LR=1.10 to test how much the conclusion depends on them being exactly
  1.0).  We report the headline-tuple posterior range and identify the
  single most influential evidence item by one-at-a-time perturbation.

Output:
  E:/OneDrive/Coding/LinA/analysis/r415_bayesian_resynthesis_results.txt
"""

from __future__ import annotations
import math
import random
import sys
from pathlib import Path


# ----------------------------------------------------------------------------
# 1. R311 POSTERIORS  (starting prior for R415)
# ----------------------------------------------------------------------------

L0_R311 = {
    "H_NEO":   0.7681,
    "H_ANAT":  0.1690,
    "H_OTHER": 0.0630,
}

L1_R311 = {
    "H_AEG_CYCLADIC":      0.4567,
    "H_AEG_LOCAL_NON_CYC": 0.1456,
    "H_TYR_AEGEAN":        0.1363,
    "H_TYR_ITALIC":        0.0931,
    "H_TYR_OTHER":         0.0864,
    "H_STEPPE":            0.0819,
}

L2_R311 = {
    "H_ANATOLIAN_IE":     0.4036,
    "H_HATTIC":           0.2852,
    "H_LUWIC":            0.1997,
    "H_TYRSENIAN":        0.0575,
    "H_AEGEAN_NEOLITHIC": 0.0437,
    "H_OTHER":            0.0082,
    "H_HURRIAN":          0.0022,
}


def _renormalise(d: dict) -> dict:
    s = sum(d.values())
    if s <= 0:
        return d
    return {k: v / s for k, v in d.items()}


L0_R311 = _renormalise(L0_R311)
L1_R311 = _renormalise(L1_R311)
L2_R311 = _renormalise(L2_R311)

R311_JOINT = (
    L0_R311["H_NEO"]
    * L1_R311["H_AEG_CYCLADIC"]
    * L2_R311["H_ANATOLIAN_IE"]
)


# ----------------------------------------------------------------------------
# 2. BASE LIKELIHOOD RATIOS  (affiliation axes)
# ----------------------------------------------------------------------------
#
# Five of eight are 1.00 because they are typology / register findings.

LR_E1_R397            = 1.00   # accounting universal -> non-diagnostic of family
LR_E2_R403_L1_CYC     = 1.20   # L1: CYCLADIC over LOCAL_NON_CYC (only strong one)
LR_E3_R399_L0_NEO     = 1.05   # L0 H_NEO: cult antiquity / stability
LR_E4_R386_L0_NEO     = 1.08   # L0 H_NEO: language stability (corr. with E3)
LR_E5_R377_R388       = 1.00   # weak inflection -> typology, not family
LR_E6_DUALFUNC        = 1.00   # dual-function signs -> script-internal architecture
LR_E7_R347_L0_NEO     = 1.03   # L0 H_NEO: toponym-continuity / substrate-loss
LR_E8_R378            = 1.00   # admin-economy register, not family

# Pooled stability LR for the independence-discounted run (E3+E4 -> one item)
LR_STABILITY_POOLED   = math.sqrt(LR_E3_R399_L0_NEO * LR_E4_R386_L0_NEO)  # ~1.065

# Optional "typology-leak" value used only in a sensitivity variant:
# what if the typology/register findings each carried a small LR=1.10
# toward H_NEO (the non-fusional, settled-substrate reading)?
LR_TYPOLOGY_LEAK      = 1.10


# ----------------------------------------------------------------------------
# 3. UPDATE FUNCTIONS  (multiplicative LRs, then renormalise)
# ----------------------------------------------------------------------------

def apply_L0_neo(L0_prior: dict, lr_neo: float) -> dict:
    """LR on H_NEO at L0 (competing mass H_ANAT / H_OTHER absorbs the
    complement via renormalisation)."""
    L0_new = dict(L0_prior)
    L0_new["H_NEO"] = L0_new.get("H_NEO", 0.0) * lr_neo
    return _renormalise(L0_new)


def apply_L1_cyc(L1_prior: dict, lr_cyc: float) -> dict:
    """R403: LR toward H_AEG_CYCLADIC vs H_AEG_LOCAL_NON_CYC.

    Because the contrast R403 establishes is specifically Cycladic-Theran
    vs Cretan-local-Aegean, we raise H_AEG_CYCLADIC by lr_cyc and apply
    the reciprocal down-weight to H_AEG_LOCAL_NON_CYC, so the LR is
    genuinely *between the two competitors* (same idiom as R311's R305
    update).  The Tyrsenian / Steppe buckets are different demic
    hypotheses untouched by a Theran-vs-Cretan cult contrast.
    """
    L1_new = dict(L1_prior)
    L1_new["H_AEG_CYCLADIC"] = L1_new.get("H_AEG_CYCLADIC", 0.0) * lr_cyc
    L1_new["H_AEG_LOCAL_NON_CYC"] = L1_new.get("H_AEG_LOCAL_NON_CYC", 0.0) * (1.0 / lr_cyc)
    return _renormalise(L1_new)


def compute_R415(
    L0_prior: dict,
    L1_prior: dict,
    L2_prior: dict,
    *,
    lr_e2_l1_cyc: float,
    lr_e3_l0_neo: float,
    lr_e4_l0_neo: float,
    lr_e7_l0_neo: float,
    lr_typology_l0_neo: float = 1.00,   # E1/E5/E6/E8 leak onto L0 NEO (default off)
) -> tuple[dict, dict, dict]:
    """Apply all R415 affiliation updates and return (L0, L1, L2)."""
    # L0 updates: stability (E3,E4) + toponym-continuity (E7) [+ optional leak]
    L0_post = apply_L0_neo(L0_prior, lr_e3_l0_neo)
    L0_post = apply_L0_neo(L0_post, lr_e4_l0_neo)
    L0_post = apply_L0_neo(L0_post, lr_e7_l0_neo)
    if lr_typology_l0_neo != 1.0:
        # four typology/register items (E1,E5,E6,E8) each leak this LR
        for _ in range(4):
            L0_post = apply_L0_neo(L0_post, lr_typology_l0_neo)

    # L1 update: R403 Cycladic exclusivity (E2)
    L1_post = apply_L1_cyc(L1_prior, lr_e2_l1_cyc)

    # L2: no posterior shift this round (no R340-R409 item bears on L2
    # affiliation; the dual-function and typology findings are register/
    # script-internal).
    L2_post = _renormalise(dict(L2_prior))

    return L0_post, L1_post, L2_post


def compute_R415_discounted(
    L0_prior: dict, L1_prior: dict, L2_prior: dict,
    *,
    lr_e2_l1_cyc: float,
    lr_stability_l0_neo: float,
    lr_e7_l0_neo: float,
) -> tuple[dict, dict, dict]:
    """Independence-discounted run: E3+E4 collapsed to ONE pooled
    stability update (geometric mean), applied once."""
    L0_post = apply_L0_neo(L0_prior, lr_stability_l0_neo)
    L0_post = apply_L0_neo(L0_post, lr_e7_l0_neo)
    L1_post = apply_L1_cyc(L1_prior, lr_e2_l1_cyc)
    L2_post = _renormalise(dict(L2_prior))
    return L0_post, L1_post, L2_post


# ----------------------------------------------------------------------------
# 4. MONTE CARLO 95% CI  (base, naive update)
# ----------------------------------------------------------------------------

def monte_carlo_ci(
    L0_prior: dict, L1_prior: dict, L2_prior: dict,
    *,
    lr_e2_med: float,
    lr_e3_med: float,
    lr_e4_med: float,
    lr_e7_med: float,
    sd: float = 0.20,
    n_iter: int = 10000,
    seed: int = 415,
) -> dict:
    rng = random.Random(seed)

    H_NEO_samples, AEG_CYC_samples, AEG_LOC_samples = [], [], []
    ANATIE_samples, HATTIC_samples, LUWIC_samples = [], [], []
    joint_main_samples = []
    joint_cyc_hattic_samples = []
    joint_locnc_anat_samples = []
    joint_tyr_anat_samples = []
    L0_modal_counts: dict[str, int] = {}
    L1_modal_counts: dict[str, int] = {}
    L2_modal_counts: dict[str, int] = {}

    for _ in range(n_iter):
        lr_e2 = math.exp(math.log(lr_e2_med) + rng.gauss(0.0, sd))
        # stability LRs perturbed (small base, small sd to reflect weak signal)
        lr_e3 = math.exp(math.log(lr_e3_med) + rng.gauss(0.0, sd))
        lr_e4 = math.exp(math.log(lr_e4_med) + rng.gauss(0.0, sd))
        lr_e7 = math.exp(math.log(lr_e7_med) + rng.gauss(0.0, sd))

        L0_s, L1_s, L2_s = compute_R415(
            L0_prior, L1_prior, L2_prior,
            lr_e2_l1_cyc=lr_e2,
            lr_e3_l0_neo=lr_e3,
            lr_e4_l0_neo=lr_e4,
            lr_e7_l0_neo=lr_e7,
        )

        H_NEO_samples.append(L0_s.get("H_NEO", 0.0))
        AEG_CYC_samples.append(L1_s.get("H_AEG_CYCLADIC", 0.0))
        AEG_LOC_samples.append(L1_s.get("H_AEG_LOCAL_NON_CYC", 0.0))
        ANATIE_samples.append(L2_s.get("H_ANATOLIAN_IE", 0.0))
        HATTIC_samples.append(L2_s.get("H_HATTIC", 0.0))
        LUWIC_samples.append(L2_s.get("H_LUWIC", 0.0))

        L0_top = max(L0_s.items(), key=lambda kv: kv[1])[0]
        L1_top = max(L1_s.items(), key=lambda kv: kv[1])[0]
        L2_top = max(L2_s.items(), key=lambda kv: kv[1])[0]
        L0_modal_counts[L0_top] = L0_modal_counts.get(L0_top, 0) + 1
        L1_modal_counts[L1_top] = L1_modal_counts.get(L1_top, 0) + 1
        L2_modal_counts[L2_top] = L2_modal_counts.get(L2_top, 0) + 1

        Hneo = L0_s.get("H_NEO", 0.0)
        cyc = L1_s.get("H_AEG_CYCLADIC", 0.0)
        locnc = L1_s.get("H_AEG_LOCAL_NON_CYC", 0.0)
        tyr = L1_s.get("H_TYR_AEGEAN", 0.0)
        joint_main_samples.append(Hneo * cyc * L2_s.get("H_ANATOLIAN_IE", 0.0))
        joint_cyc_hattic_samples.append(Hneo * cyc * L2_s.get("H_HATTIC", 0.0))
        joint_locnc_anat_samples.append(Hneo * locnc * L2_s.get("H_ANATOLIAN_IE", 0.0))
        joint_tyr_anat_samples.append(Hneo * tyr * L2_s.get("H_ANATOLIAN_IE", 0.0))

    def percentiles(samples: list, p: tuple = (2.5, 50.0, 97.5)) -> tuple:
        s = sorted(samples)
        out = []
        for pp in p:
            k = pp / 100.0 * (len(s) - 1)
            lo = int(math.floor(k))
            hi = int(math.ceil(k))
            if lo == hi:
                out.append(s[lo])
            else:
                wgt = k - lo
                out.append(s[lo] * (1 - wgt) + s[hi] * wgt)
        return tuple(out)

    return {
        "L0_H_NEO_pct":         percentiles(H_NEO_samples),
        "L1_AEG_CYC_pct":       percentiles(AEG_CYC_samples),
        "L1_AEG_LOC_pct":       percentiles(AEG_LOC_samples),
        "L2_ANATIE_pct":        percentiles(ANATIE_samples),
        "L2_HATTIC_pct":        percentiles(HATTIC_samples),
        "L2_LUWIC_pct":         percentiles(LUWIC_samples),
        "joint_main_pct":       percentiles(joint_main_samples),
        "joint_cyc_hat_pct":    percentiles(joint_cyc_hattic_samples),
        "joint_locnc_anat_pct": percentiles(joint_locnc_anat_samples),
        "joint_tyr_anat_pct":   percentiles(joint_tyr_anat_samples),
        "L0_modal_counts":      L0_modal_counts,
        "L1_modal_counts":      L1_modal_counts,
        "L2_modal_counts":      L2_modal_counts,
        "n_iter":               n_iter,
        "sd":                   sd,
    }


# ----------------------------------------------------------------------------
# 5. HELPERS
# ----------------------------------------------------------------------------

def fmt_dist(d: dict, header: str, baseline: dict | None = None,
             baseline_label: str = "R311", indent: str = "    ") -> list[str]:
    out = [header]
    for h, p in sorted(d.items(), key=lambda kv: -kv[1]):
        if baseline is not None and h in baseline:
            delta = p - baseline[h]
            out.append(f"{indent}{h:<22} {p:.4f}   ({delta:+.4f} vs {baseline_label})")
        else:
            out.append(f"{indent}{h:<22} {p:.4f}")
    return out


def joint_headline(L0: dict, L1: dict, L2: dict) -> float:
    return (L0.get("H_NEO", 0.0)
            * L1.get("H_AEG_CYCLADIC", 0.0)
            * L2.get("H_ANATOLIAN_IE", 0.0))


# ----------------------------------------------------------------------------
# 6. MAIN
# ----------------------------------------------------------------------------

def main(out_path: Path) -> None:
    # ---- base case (naive: all 8 items as independent updates) ----
    L0_base, L1_base, L2_base = compute_R415(
        L0_R311, L1_R311, L2_R311,
        lr_e2_l1_cyc=LR_E2_R403_L1_CYC,
        lr_e3_l0_neo=LR_E3_R399_L0_NEO,
        lr_e4_l0_neo=LR_E4_R386_L0_NEO,
        lr_e7_l0_neo=LR_E7_R347_L0_NEO,
    )
    joint_naive = joint_headline(L0_base, L1_base, L2_base)

    # ---- independence-discounted case (E3+E4 pooled) ----
    L0_disc, L1_disc, L2_disc = compute_R415_discounted(
        L0_R311, L1_R311, L2_R311,
        lr_e2_l1_cyc=LR_E2_R403_L1_CYC,
        lr_stability_l0_neo=LR_STABILITY_POOLED,
        lr_e7_l0_neo=LR_E7_R347_L0_NEO,
    )
    joint_disc = joint_headline(L0_disc, L1_disc, L2_disc)

    # ---- typology-leak variant (E1/E5/E6/E8 each LR=1.10 toward NEO) ----
    L0_leak, L1_leak, L2_leak = compute_R415(
        L0_R311, L1_R311, L2_R311,
        lr_e2_l1_cyc=LR_E2_R403_L1_CYC,
        lr_e3_l0_neo=LR_E3_R399_L0_NEO,
        lr_e4_l0_neo=LR_E4_R386_L0_NEO,
        lr_e7_l0_neo=LR_E7_R347_L0_NEO,
        lr_typology_l0_neo=LR_TYPOLOGY_LEAK,
    )
    joint_leak = joint_headline(L0_leak, L1_leak, L2_leak)

    top0, p0 = max(L0_base.items(), key=lambda kv: kv[1])
    top1, p1 = max(L1_base.items(), key=lambda kv: kv[1])
    top2, p2 = max(L2_base.items(), key=lambda kv: kv[1])

    L1_items = sorted(L1_base.items(), key=lambda kv: -kv[1])
    L2_items = sorted(L2_base.items(), key=lambda kv: -kv[1])
    L1_second, L1_p2 = L1_items[1]
    L2_second, L2_p2 = L2_items[1]

    same_tuple = (top0 == "H_NEO" and top1 == "H_AEG_CYCLADIC"
                  and top2 == "H_ANATOLIAN_IE")

    # ------------------------------------------------------------------
    # SENSITIVITY:  each LR over [0.5x, 2.0x]; affiliation LRs only.
    # We sweep the four non-trivial LRs (E2, E3, E4, E7).  The five
    # LR=1.0 items are also tested via the typology-leak variant above.
    # ------------------------------------------------------------------
    def joint_for(lr_e2, lr_e3, lr_e4, lr_e7):
        L0s, L1s, L2s = compute_R415(
            L0_R311, L1_R311, L2_R311,
            lr_e2_l1_cyc=lr_e2, lr_e3_l0_neo=lr_e3,
            lr_e4_l0_neo=lr_e4, lr_e7_l0_neo=lr_e7,
        )
        return joint_headline(L0s, L1s, L2s), L0s, L1s, L2s

    base_lrs = {
        "E2_R403": LR_E2_R403_L1_CYC,
        "E3_R399": LR_E3_R399_L0_NEO,
        "E4_R386": LR_E4_R386_L0_NEO,
        "E7_R347": LR_E7_R347_L0_NEO,
    }

    # 6a. One-at-a-time influence: hold others at base, swing one to 0.5x/2x.
    influence = {}   # name -> (joint_lo, joint_hi, swing)
    for name in base_lrs:
        lo_lrs = dict(base_lrs); hi_lrs = dict(base_lrs)
        # 0.5x / 2.0x in "distance from 1.0" sense: scale (LR-1) ... but to
        # match the brief's literal "0.5x..2x of assigned value" we scale the
        # LR value itself, clamped so it stays a valid (>0) ratio.
        lo_lrs[name] = base_lrs[name] * 0.5
        hi_lrs[name] = base_lrs[name] * 2.0
        j_lo = joint_for(lo_lrs["E2_R403"], lo_lrs["E3_R399"],
                         lo_lrs["E4_R386"], lo_lrs["E7_R347"])[0]
        j_hi = joint_for(hi_lrs["E2_R403"], hi_lrs["E3_R399"],
                         hi_lrs["E4_R386"], hi_lrs["E7_R347"])[0]
        influence[name] = (j_lo, j_hi, abs(j_hi - j_lo))

    # 6b. Joint extremes: all LRs simultaneously at 0.5x and at 2.0x.
    j_all_lo = joint_for(*[base_lrs[k] * 0.5 for k in
                           ("E2_R403", "E3_R399", "E4_R386", "E7_R347")])[0]
    j_all_hi = joint_for(*[base_lrs[k] * 2.0 for k in
                           ("E2_R403", "E3_R399", "E4_R386", "E7_R347")])[0]

    # 6c. Named sensitivity cases (for the table).
    sweep_cases = []
    sweep_cases.append(("BASE NAIVE (E2=1.20,E3=1.05,E4=1.08,E7=1.03; E1/E5/E6/E8=1.00)",
                        L0_base, L1_base, L2_base, joint_naive))
    sweep_cases.append(("INDEP-DISCOUNTED (E3+E4 pooled -> 1.065 once)",
                        L0_disc, L1_disc, L2_disc, joint_disc))
    sweep_cases.append(("TYPOLOGY-LEAK (E1/E5/E6/E8 each +1.10 on NEO)",
                        L0_leak, L1_leak, L2_leak, joint_leak))
    # E2 weak / strong
    jw, L0w, L1w, L2w = joint_for(0.5 * LR_E2_R403_L1_CYC, LR_E3_R399_L0_NEO,
                                  LR_E4_R386_L0_NEO, LR_E7_R347_L0_NEO)
    sweep_cases.append(("E2 R403 WEAK (LR=0.60 -> i.e. CYC vs LOC ~1.0x)",
                        L0w, L1w, L2w, jw))
    js, L0s2, L1s2, L2s2 = joint_for(2.0 * LR_E2_R403_L1_CYC, LR_E3_R399_L0_NEO,
                                     LR_E4_R386_L0_NEO, LR_E7_R347_L0_NEO)
    sweep_cases.append(("E2 R403 STRONG (LR=2.40)",
                        L0s2, L1s2, L2s2, js))
    # all 0.5x / all 2.0x
    sweep_cases.append(("ALL LRs 0.5x", *joint_for(
        *[base_lrs[k] * 0.5 for k in ("E2_R403", "E3_R399", "E4_R386", "E7_R347")])[1:],
        j_all_lo))
    sweep_cases.append(("ALL LRs 2.0x", *joint_for(
        *[base_lrs[k] * 2.0 for k in ("E2_R403", "E3_R399", "E4_R386", "E7_R347")])[1:],
        j_all_hi))

    sweep_joints = [(lbl, j) for (lbl, _, _, _, j) in sweep_cases]

    # ------------------------------------------------------------------
    # MONTE CARLO
    # ------------------------------------------------------------------
    mc = monte_carlo_ci(
        L0_R311, L1_R311, L2_R311,
        lr_e2_med=LR_E2_R403_L1_CYC,
        lr_e3_med=LR_E3_R399_L0_NEO,
        lr_e4_med=LR_E4_R386_L0_NEO,
        lr_e7_med=LR_E7_R347_L0_NEO,
        sd=0.20, n_iter=10000, seed=415,
    )

    # ==================================================================
    # WRITE REPORT
    # ==================================================================
    lines = []
    w = lines.append

    w("=" * 78)
    w("R415  FORMAL BAYESIAN RE-SYNTHESIS  --  folding R340-R409 into the joint")
    w("=" * 78)
    w("")
    w("Starting prior = R311 final point posteriors (latest documented joint,")
    w("reaffirmed at R326; no Bayesian refresh ran between R311 and R415).")
    w("")
    w(f"  L0 H_NEO            = {L0_R311['H_NEO']:.4f}")
    w(f"  L1 H_AEG_CYCLADIC   = {L1_R311['H_AEG_CYCLADIC']:.4f}")
    w(f"  L2 H_ANATOLIAN_IE   = {L2_R311['H_ANATOLIAN_IE']:.4f}")
    w(f"  R311 headline joint = {R311_JOINT:.4f}")
    w("")
    w("CENTRAL POSITION (pre-registered): most R340-R409 findings bear on")
    w("REGISTER ARCHITECTURE and TYPOLOGY, which constrain language-TYPE but")
    w("are only WEAKLY diagnostic of language-FAMILY AFFILIATION.  Five of the")
    w("eight LRs are therefore 1.00 on the affiliation axes BY DESIGN.")
    w("")

    w("=" * 78)
    w("A. THE EIGHT EVIDENCE ITEMS  (likelihood ratios + justification)")
    w("=" * 78)
    w("")
    items = [
        ("E1 R397  KU-RO=total arithmetic closure (60% vs 3.8% null, 15.8x)",
         f"LR = {LR_E1_R397:.2f}  on ALL affiliation axes",
         ["Bears on: FOUNDATIONAL assumption (admin tablets ARE accounting).",
          "Accounting is a cultural-administrative UNIVERSAL -- near-certain",
          "under EVERY affiliation hypothesis.  Confirms register FUNCTION,",
          "not language FAMILY.  Non-diagnostic of affiliation => LR=1.00.",
          "(Records a foundational-confidence bump qualitatively only.)"]),
        ("E2 R403  H_AEG_CYCLADIC lexical exclusivity (Thera vs Crete)",
         f"LR = {LR_E2_R403_L1_CYC:.2f}  toward H_AEG_CYCLADIC vs H_AEG_LOCAL_NON_CYC (L1)",
         ["0 shared canonical libation tokens; Jaccard 0.027; -(J)E suffix",
          "Theran-exclusive; sign-cosine 0.612.  DIRECTLY affiliation-relevant",
          "at L1: a distinct Theran/Cycladic layer not reducible to Cretan",
          "stock.  THE ONLY genuinely affiliation-moving item.  Modest (1.20)",
          "because (i) tiny Theran corpus N=18, (ii) hapax-dominated dedica-",
          "tions may mask overlap, (iii) cosine 0.612 = same phonology limits",
          "divergence.  Applied with reciprocal down-weight on LOCAL_NON_CYC."]),
        ("E3 R399  Old-Palatial cult (SYZa1 MM IIIB canonical formula)",
         f"LR = {LR_E3_R399_L0_NEO:.2f}  on L0 H_NEO",
         ["Cult lexicon present from ~MM IIIB (~250yr pre-LM IB).  Bears on",
          "cult-system antiquity -> supports the L0 H_NEO old-settled-substrate",
          "reading.  Weakly diagnostic: an old in-situ cult is MORE likely",
          "under an old substrate but not impossible under H_ANAT.  CORRELATED",
          "with E4 (same stability claim) -> pooled in independence audit."]),
        ("E4 R386  LinA stable MM IIB -> LM IB (no diachronic evolution)",
         f"LR = {LR_E4_R386_L0_NEO:.2f}  on L0 H_NEO (naive)",
         ["Sign system, syllabic structure, productive morphology all already",
          "operative in PE1/PE2.  Long in-situ stability favours an OLD",
          "(Neolithic) substrate over a recent intrusive language.  HEAVILY",
          "CORRELATED with E3 -> the two are pooled (geometric mean ~1.065,",
          "applied once) in the independence-discounted run."]),
        ("E5 R377/R388  Suffix calibration (only -TE TIER-1 unified)",
         f"LR = {LR_E5_R377_R388:.2f}  on affiliation axes",
         ["Of 11 candidate suffixes only -TE is a unified morpheme; weak",
          "inflection.  Constrains TYPOLOGY (agglutinative/isolating, NOT",
          "richly-fusional IE) -- a language-TYPE fact.  Near-neutral on",
          "FAMILY: the L2 umbrella (Anatolian IE) is agglutinating-leaning,",
          "and the attested forms are an ADMIN ACROLECT (register), so",
          "inflectional poverty may be register-driven => LR=1.00."]),
        ("E6 R387/R390/R407  Dual-function sign class (*301/*307/*306)",
         f"LR = {LR_E6_DUALFUNC:.2f}  on ALL affiliation axes",
         ["LinA-internal innovations, NO CH ancestor, NO LinB descendant;",
          "KH19 triple ligature confirms scribal class-recognition.  This is",
          "SCRIPT-INTERNAL register architecture -- how the WRITING SYSTEM",
          "encodes registers, not which language family it writes.  Essentially",
          "zero affiliation diagnosticity => LR=1.00.  (ONE finding split over",
          "3 rounds -> collapsed to a single item in the independence audit.)"]),
        ("E7 R347  RU-KI-TO=Lyttos triple-attestation (LinA+LinB+Egyptian)",
         f"LR = {LR_E7_R347_L0_NEO:.2f}  on L0 H_NEO",
         ["Toponym continuity LinA->LinB->Greek + Kom el-Hetan.  Consistent",
          "with R178 substrate-loss model, BUT a place-NAME is the most",
          "family-agnostic lexical class -- toponyms survive complete language",
          "replacement routinely.  Match is semantic/geographic, not a Cretan",
          "WORD in the Egyptian text.  Mild substrate-loss confirmation => 1.03."]),
        ("E8 R378  Khania/Malia regional commodity specialization (Bonferroni)",
         f"LR = {LR_E8_R378:.2f}  on ALL affiliation axes",
         ["Robust economic-geographic signal in the logogram inventory,",
          "survives admin-only cross-validation.  A REGISTER / economic-",
          "organisation fact -- true of any literate palatial economy",
          "regardless of the scribes' language family => LR=1.00."]),
    ]
    for hdr, lrline, just in items:
        w(f"  {hdr}")
        w(f"      {lrline}")
        for jl in just:
            w(f"        - {jl}")
        w("")
    w("  COUNT: 5 of 8 LRs = 1.00 (typology/register, non-diagnostic of family).")
    w("         Only E2 (L1) is materially affiliation-moving; E3/E4/E7 give")
    w("         small L0 nudges via stability + toponym-continuity.")
    w("")

    w("=" * 78)
    w("B. SEQUENTIAL UPDATE TRACE  (naive: 8 items as independent updates)")
    w("=" * 78)
    w("")
    w("Affiliation-moving updates only (the five LR=1.00 items leave the")
    w("posteriors unchanged and are omitted from the trace).")
    w("")
    w(f"Step 1.  E3 (R399) on L0: LR={LR_E3_R399_L0_NEO:.2f} toward H_NEO (cult antiquity).")
    L0_s1 = apply_L0_neo(L0_R311, LR_E3_R399_L0_NEO)
    for ln in fmt_dist(L0_s1, "  L0 after E3:", baseline=L0_R311):
        w(ln)
    w("")
    w(f"Step 2.  E4 (R386) on L0: LR={LR_E4_R386_L0_NEO:.2f} toward H_NEO (language stability).")
    L0_s2 = apply_L0_neo(L0_s1, LR_E4_R386_L0_NEO)
    for ln in fmt_dist(L0_s2, "  L0 after E4:", baseline=L0_s1, baseline_label="post-E3"):
        w(ln)
    w("")
    w(f"Step 3.  E7 (R347) on L0: LR={LR_E7_R347_L0_NEO:.2f} toward H_NEO (toponym-continuity).")
    L0_s3 = apply_L0_neo(L0_s2, LR_E7_R347_L0_NEO)
    for ln in fmt_dist(L0_s3, "  L0 after E7:", baseline=L0_s2, baseline_label="post-E4"):
        w(ln)
    w("")
    w(f"Step 4.  E2 (R403) on L1: LR={LR_E2_R403_L1_CYC:.2f} toward H_AEG_CYCLADIC")
    w("         (reciprocal down-weight on H_AEG_LOCAL_NON_CYC).")
    L1_s4 = apply_L1_cyc(L1_R311, LR_E2_R403_L1_CYC)
    for ln in fmt_dist(L1_s4, "  L1 after E2:", baseline=L1_R311):
        w(ln)
    w("")
    w("Step 5.  L2 unchanged (no R340-R409 item bears on L2 affiliation;")
    w("         dual-function + typology findings are register/script-internal).")
    w("")

    w("=" * 78)
    w("C. FINAL R415 POSTERIORS  (naive base case)")
    w("=" * 78)
    w("")
    for ln in fmt_dist(L0_base, "L0 (R415 naive):", baseline=L0_R311):
        w(ln)
    w("")
    for ln in fmt_dist(L1_base, "L1 (R415 naive):", baseline=L1_R311):
        w(ln)
    w("")
    for ln in fmt_dist(L2_base, "L2 (R415 naive, unchanged):", baseline=L2_R311):
        w(ln)
    w("")

    w("=" * 78)
    w("D. MODAL TUPLE  (R415 naive base case)")
    w("=" * 78)
    w("")
    w(f"  L0 modal: {top0:<22} p = {p0:.4f}")
    w(f"  L1 modal: {top1:<22} p = {p1:.4f}   2nd: {L1_second:<22} p = {L1_p2:.4f}  gap = {p1-L1_p2:+.4f}")
    w(f"  L2 modal: {top2:<22} p = {p2:.4f}   2nd: {L2_second:<22} p = {L2_p2:.4f}  gap = {p2-L2_p2:+.4f}")
    w("")
    w(f"  R415 HEADLINE TUPLE: ({top0}, {top1}, {top2})")
    w(f"  Joint posterior (naive):          {joint_naive:.4f}")
    w(f"  Joint posterior (indep-discount): {joint_disc:.4f}")
    w("")
    w(f"  R311 headline joint:              {R311_JOINT:.4f}")
    w(f"  R311 -> R415 delta (naive):       {joint_naive - R311_JOINT:+.4f}")
    w(f"  R311 -> R415 delta (discounted):  {joint_disc - R311_JOINT:+.4f}")
    if same_tuple:
        w("  STATUS:                           HEADLINE TUPLE PRESERVED (same as R311)")
    else:
        w(f"  STATUS:                           PIVOT.  R415 modal = ({top0}, {top1}, {top2})")
    w("")

    w("=" * 78)
    w("E. PER-AXIS MARGINALS  --  BEFORE (R311) vs AFTER (R415)")
    w("=" * 78)
    w("")
    w("  L0 (substrate base):")
    for h in ["H_NEO", "H_ANAT", "H_OTHER"]:
        a = L0_R311.get(h, 0.0); b = L0_base.get(h, 0.0); c = L0_disc.get(h, 0.0)
        w(f"    {h:<22} R311 {a:.4f} -> naive {b:.4f} (d {b-a:+.4f}) | disc {c:.4f} (d {c-a:+.4f})")
    w("")
    w("  L1 (Aegean/Cycladic layer):")
    for h in ["H_AEG_CYCLADIC", "H_AEG_LOCAL_NON_CYC", "H_TYR_AEGEAN",
              "H_TYR_ITALIC", "H_TYR_OTHER", "H_STEPPE"]:
        a = L1_R311.get(h, 0.0); b = L1_base.get(h, 0.0); c = L1_disc.get(h, 0.0)
        w(f"    {h:<22} R311 {a:.4f} -> naive {b:.4f} (d {b-a:+.4f}) | disc {c:.4f} (d {c-a:+.4f})")
    w("")
    w("  L2 (Anatolian-area umbrella; UNCHANGED this round):")
    for h in ["H_ANATOLIAN_IE", "H_HATTIC", "H_LUWIC", "H_TYRSENIAN",
              "H_AEGEAN_NEOLITHIC", "H_OTHER", "H_HURRIAN"]:
        a = L2_R311.get(h, 0.0); b = L2_base.get(h, 0.0)
        w(f"    {h:<22} R311 {a:.4f} -> R415 {b:.4f} (d {b-a:+.4f})")
    w("")

    w("=" * 78)
    w("F. INDEPENDENCE AUDIT  (naive vs correlation-discounted)")
    w("=" * 78)
    w("")
    w("  Correlation structure among the 8 items:")
    w("    * E3 (R399 cult antiquity) and E4 (R386 language stability) are the")
    w("      SAME stability claim, two facets.  Naive multiplication double-")
    w("      counts.  Pool -> geometric mean sqrt(1.05*1.08) = "
      f"{LR_STABILITY_POOLED:.4f}, applied ONCE.")
    w("    * E6 (R387/R390/R407) is already ONE finding split over 3 rounds;")
    w("      LR=1.00 so collapsing is numerically inert, recorded for honesty.")
    w("    * E1/E5/E8 are LR=1.00 -> no double-count.")
    w("    * E2 (L1) and E7 (L0) are on different axes, ~independent of stability.")
    w("")
    w(f"  Naive joint headline       : {joint_naive:.4f}")
    w(f"  Discounted joint headline  : {joint_disc:.4f}")
    w(f"  Discount effect            : {joint_disc - joint_naive:+.4f}")
    w("")
    w("  L0 H_NEO:  R311 "
      f"{L0_R311['H_NEO']:.4f} -> naive {L0_base['H_NEO']:.4f} -> disc {L0_disc['H_NEO']:.4f}")
    w("  (The discount pulls L0 H_NEO back toward the prior because the pooled")
    w("   stability LR (~1.065) is smaller than the naive product 1.05*1.08.)")
    w("")

    w("=" * 78)
    w("G. SENSITIVITY ANALYSIS")
    w("=" * 78)
    w("")
    w("  G1. Named cases:")
    w(f"  {'case':<55} | {'p(NEO)':>7} | {'p(CYC)':>7} | {'p(ANAT_IE)':>10} | {'joint':>7}")
    w("  " + "-" * 96)
    for lbl, L0s, L1s, L2s, j in sweep_cases:
        pn = L0s.get("H_NEO", 0.0)
        pc = L1s.get("H_AEG_CYCLADIC", 0.0)
        pa = L2s.get("H_ANATOLIAN_IE", 0.0)
        w(f"  {lbl:<55} | {pn:>7.4f} | {pc:>7.4f} | {pa:>10.4f} | {j:>7.4f}")
    w("")
    w("  G2. Headline-tuple joint range:")
    js_sorted = sorted(sweep_joints, key=lambda kv: kv[1])
    w(f"    min   {js_sorted[0][1]:.4f}   ({js_sorted[0][0]})")
    w(f"    max   {js_sorted[-1][1]:.4f}   ({js_sorted[-1][0]})")
    w(f"    range {js_sorted[-1][1] - js_sorted[0][1]:.4f}")
    w("")
    w("  G3. All-LRs-simultaneous extremes ([0.5x, 2.0x] on E2,E3,E4,E7):")
    w(f"    all 0.5x : joint = {j_all_lo:.4f}")
    w(f"    all 2.0x : joint = {j_all_hi:.4f}")
    w(f"    spread   : {j_all_hi - j_all_lo:.4f}")
    w("")
    w("  G4. One-at-a-time influence (swing each LR 0.5x -> 2.0x, others at base):")
    w(f"  {'item':<12} | {'joint@0.5x':>11} | {'joint@2.0x':>11} | {'|swing|':>9}")
    w("  " + "-" * 52)
    infl_sorted = sorted(influence.items(), key=lambda kv: -kv[1][2])
    for name, (jlo, jhi, sw) in infl_sorted:
        w(f"  {name:<12} | {jlo:>11.4f} | {jhi:>11.4f} | {sw:>9.4f}")
    w("")
    most_name, (mlo, mhi, msw) = infl_sorted[0]
    w(f"  MOST INFLUENTIAL ITEM: {most_name}  (|swing| = {msw:.4f})")
    w("  -> This is E2 (R403), the only item carrying a non-trivial,")
    w("     genuinely affiliation-relevant LR.  Every other item moves the")
    w("     headline joint by a small amount or (for the five LR=1.0 items)")
    w("     not at all.")
    w("")

    w("=" * 78)
    w("H. MONTE CARLO 95% CIs  (n_iter=10000, log-LR sd=0.20; naive base)")
    w("=" * 78)
    w("")
    w("  Marginal CIs:")
    w(f"    p(H_NEO)              = {L0_base['H_NEO']:.4f}   95% CI [{mc['L0_H_NEO_pct'][0]:.4f}, {mc['L0_H_NEO_pct'][2]:.4f}]")
    w(f"    p(H_AEG_CYCLADIC)     = {L1_base['H_AEG_CYCLADIC']:.4f}   95% CI [{mc['L1_AEG_CYC_pct'][0]:.4f}, {mc['L1_AEG_CYC_pct'][2]:.4f}]")
    w(f"    p(H_AEG_LOCAL_NON_CYC)= {L1_base['H_AEG_LOCAL_NON_CYC']:.4f}   95% CI [{mc['L1_AEG_LOC_pct'][0]:.4f}, {mc['L1_AEG_LOC_pct'][2]:.4f}]")
    w(f"    p(H_ANATOLIAN_IE)     = {L2_base['H_ANATOLIAN_IE']:.4f}   95% CI [{mc['L2_ANATIE_pct'][0]:.4f}, {mc['L2_ANATIE_pct'][2]:.4f}]  (fixed; no L2 update)")
    w("")
    w("  Modal identity stability across MC draws:")
    w("    L0 modal:")
    for h, n in sorted(mc["L0_modal_counts"].items(), key=lambda kv: -kv[1]):
        w(f"      {h:<22} = {n}/{mc['n_iter']} ({100.0*n/mc['n_iter']:.1f}%)")
    w("    L1 modal:")
    for h, n in sorted(mc["L1_modal_counts"].items(), key=lambda kv: -kv[1]):
        w(f"      {h:<22} = {n}/{mc['n_iter']} ({100.0*n/mc['n_iter']:.1f}%)")
    w("    L2 modal:")
    for h, n in sorted(mc["L2_modal_counts"].items(), key=lambda kv: -kv[1]):
        w(f"      {h:<22} = {n}/{mc['n_iter']} ({100.0*n/mc['n_iter']:.1f}%)")
    w("")
    w("  Joint posterior CIs:")
    w(f"    (H_NEO, H_AEG_CYCLADIC, H_ANATOLIAN_IE) = {joint_naive:.4f}")
    w(f"        95% CI [{mc['joint_main_pct'][0]:.4f}, {mc['joint_main_pct'][2]:.4f}]  median {mc['joint_main_pct'][1]:.4f}")
    w(f"    (H_NEO, H_AEG_CYCLADIC, H_HATTIC      ) = {L0_base['H_NEO']*L1_base['H_AEG_CYCLADIC']*L2_base['H_HATTIC']:.4f}")
    w(f"        95% CI [{mc['joint_cyc_hat_pct'][0]:.4f}, {mc['joint_cyc_hat_pct'][2]:.4f}]")
    w(f"    (H_NEO, H_AEG_LOCAL_NON_CYC, H_ANATOLIAN_IE) = {L0_base['H_NEO']*L1_base['H_AEG_LOCAL_NON_CYC']*L2_base['H_ANATOLIAN_IE']:.4f}")
    w(f"        95% CI [{mc['joint_locnc_anat_pct'][0]:.4f}, {mc['joint_locnc_anat_pct'][2]:.4f}]")
    w("")

    w("=" * 78)
    w("I. R311 -> R415 EVOLUTION SUMMARY")
    w("=" * 78)
    w("")
    w(f"  Headline joint (NEO, CYC, ANAT_IE):")
    w(f"    R311           : {R311_JOINT:.4f}")
    w(f"    R415 naive     : {joint_naive:.4f}   delta = {joint_naive - R311_JOINT:+.4f}")
    w(f"    R415 discounted: {joint_disc:.4f}   delta = {joint_disc - R311_JOINT:+.4f}")
    w("")
    w(f"  CYC vs LOCAL_NON_CYC gap (L1):")
    g_r311 = L1_R311["H_AEG_CYCLADIC"] - L1_R311["H_AEG_LOCAL_NON_CYC"]
    g_r415 = L1_base["H_AEG_CYCLADIC"] - L1_base["H_AEG_LOCAL_NON_CYC"]
    w(f"    R311: {g_r311:+.4f}")
    w(f"    R415: {g_r415:+.4f}    delta = {g_r415 - g_r311:+.4f}")
    w("")
    w("  HONEST READING OF THE MOVEMENT:")
    w("    * L2 (the family-affiliation umbrella) is COMPLETELY UNCHANGED:")
    w("      no R340-R409 item bears on L2 affiliation.  The whole 70-round")
    w("      block contributes ZERO to the L2 axis.")
    w("    * L0 H_NEO rises modestly via three weak stability/toponym nudges")
    w(f"      ({L0_R311['H_NEO']:.4f} -> {L0_base['H_NEO']:.4f} naive,"
      f" {L0_disc['H_NEO']:.4f} discounted).")
    w("    * L1 H_AEG_CYCLADIC rises via the one genuinely affiliation-")
    w(f"      relevant item E2/R403 ({L1_R311['H_AEG_CYCLADIC']:.4f} ->"
      f" {L1_base['H_AEG_CYCLADIC']:.4f}).")
    w("    * The headline joint moves only because L0 and L1 each tick up a")
    w("      little; the FAMILY question (L2) does not move at all.")
    w("")

    w("=" * 78)
    w("J. HONEST VERDICT")
    w("=" * 78)
    w("")
    w("  Does the R340-R409 evidence MATERIALLY change the substrate-")
    w("  AFFILIATION posterior, or does it mostly refine the TYPOLOGY/REGISTER")
    w("  picture while leaving affiliation roughly where R311 left it?")
    w("")
    w("  ANSWER: The latter.  The 70-round block is dominated by")
    w("  register-architecture and typology findings (E1, E5, E6, E8 =")
    w("  LR 1.00; E3/E4/E7 = weak L0 nudges).  These SHARPEN the language-")
    w("  TYPE and register picture enormously -- LinA is now demonstrably an")
    w("  administrative-accounting acrolect with a calibrated suffix system,")
    w("  a three-member dual-function sign class, regional economic")
    w("  specialization, and a cult lexicon stable since the Old-Palatial")
    w("  period -- but NONE of that discriminates between language FAMILIES.")
    w("")
    w("  The ONE materially affiliation-moving item is R403 (E2), which")
    w("  corroborates the L1 H_AEG_CYCLADIC trichotomy (Theran cult layer")
    w("  distinct from Cretan).  It is also the single most influential item")
    w("  in the sensitivity analysis -- but it moves an axis that R311 had")
    w("  already settled (L1 CYCLADIC was modal at 0.4567).  It deepens an")
    w("  existing finding rather than redirecting the family question.")
    w("")
    w(f"  Net: headline joint {R311_JOINT:.4f} -> "
      f"{joint_naive:.4f} (naive) / {joint_disc:.4f} (discounted).")
    w("  The modal tuple (H_NEO, H_AEG_CYCLADIC, H_ANATOLIAN_IE) is")
    w("  PRESERVED.  The L2 family umbrella is byte-for-byte unchanged.")
    w("")
    w("  BOTTOM LINE")
    w("  -----------")
    w("  The R340-R409 evidence is large in volume but narrow in kind: it is")
    w("  overwhelmingly about HOW Linear A was used (register, administration,")
    w("  script-internal architecture) and WHAT TYPE of language it encodes")
    w("  (weakly-inflecting, stable, in-situ), not WHICH FAMILY it belongs to.")
    w("  Accordingly the substrate-AFFILIATION posterior barely moves: the L2")
    w("  Anatolian-area umbrella is untouched, L0 H_NEO ticks up a little on")
    w("  stability grounds, and L1 H_AEG_CYCLADIC is reinforced by the single")
    w("  cross-axis finding (R403).  The headline joint rises from ~0.142 to")
    w(f"  {joint_naive:.3f} (naive) / {joint_disc:.3f} (discounted) -- a refinement,")
    w("  not a re-direction.  The intellectually honest summary is that")
    w("  R340-R409 SHARPENS THE LANGUAGE-TYPE AND REGISTER ARCHITECTURE while")
    w("  LEAVING THE FAMILY-AFFILIATION POSTERIOR ESSENTIALLY WHERE R311 LEFT")
    w("  IT.  Register and typology are weakly diagnostic of affiliation, and")
    w("  the arithmetic reflects exactly that.")
    w("")

    w("=" * 78)
    w("K. CAVEATS")
    w("=" * 78)
    w("")
    w("  1. HEURISTIC BAYESIAN.  All LR magnitudes are JUDGEMENT CALLS")
    w("     calibrated from the individual round verdicts.  The deliberate")
    w("     choice to set FIVE of eight LRs to 1.00 is the analytically honest")
    w("     encoding of 'typology/register is weakly diagnostic of family' --")
    w("     it is not an omission.  The TYPOLOGY-LEAK variant (G1) tests what")
    w("     happens if those five DID each carry a small LR=1.10 toward NEO;")
    w(f"     even then the joint only reaches {joint_leak:.4f}.")
    w("")
    w("  2. E2 (R403) IS THE LOAD-BEARING ITEM and rests on a TINY Theran")
    w("     corpus (N=18).  The WEAK variant (CYC-vs-LOC LR ~ 1.0) is included")
    w("     precisely because the small-N caveat could justify near-zero")
    w("     affiliation force.  Sign-cosine 0.612 shows the phonological")
    w("     inventory is shared, capping how far the layers truly diverge.")
    w("")
    w("  3. L2 UNCHANGED.  No R340-R409 finding bears on the Anatolian-area")
    w("     umbrella.  The dual-function-sign and suffix-calibration work is")
    w("     about LinA's own register system, not about which family supplied")
    w("     the substrate.  Whether the L2 modal is H_ANATOLIAN_IE, H_HATTIC,")
    w("     or H_LUWIC remains methodology-contingent; the umbrella mass")
    w("     (~70%) is carried forward unchanged from R311/R292.")
    w("")
    w("  4. STABILITY != ANTIQUITY-OF-ARRIVAL.  E3/E4 argue that LinA was")
    w("     stable MM IIB -> LM IB.  We read that as MILD support for an old")
    w("     in-situ (Neolithic) substrate (LR 1.05-1.08), but a language that")
    w("     ARRIVED earlier (e.g. an EBA Anatolian intrusion) could also be")
    w("     stable across this window.  Hence the small LRs and the pooling.")
    w("")
    w("  5. CONDITIONAL INDEPENDENCE.  E3+E4 are explicitly pooled.  Residual")
    w("     coupling remains (E2 and E3/E4 both ultimately touch the")
    w("     Aegean/Minoan cultural complex), so even the discounted joint may")
    w("     modestly over-count.  The discounted figure is the more defensible")
    w("     headline.")
    w("")

    w("=" * 78)
    w("END R415")
    w("=" * 78)

    text = "\n".join(lines) + "\n"
    out_path.write_text(text, encoding="utf-8")
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    print(text)


if __name__ == "__main__":
    out = Path("E:/OneDrive/Coding/LinA/analysis/r415_bayesian_resynthesis_results.txt")
    main(out)
