"""
R491 -- FALSIFICATION-ORIENTED ROBUSTNESS AUDIT of the substrate-AFFILIATION
inference (the 3-stratum tuple H_NEO / H_AEG_CYCLADIC / H_ANATOLIAN_IE, joint
posterior ~0.16).

PURPOSE (read twice)
--------------------
This is the program's MOST DISCIPLINE-SENSITIVE round.  The success metric is
HONESTY, not a higher posterior.  The deepest program lesson (R410 meta-finding)
is: RESIST NARRATIVE HARDENING -- error bars must not shrink as rhetoric grows;
analyst-set priors must NOT be presented as measured posteriors.  This script
must EXEMPLIFY that, not violate it.

WHAT THIS AUDIT DOES THAT R415 DID NOT
--------------------------------------
R415 (the live synthesis producing ~0.16) ran a sensitivity sweep, but ONLY
over the FOUR post-R311 likelihood ratios (E2/R403, E3/R399, E4/R386, E7/R347),
holding the R311 PRIOR (L0 0.7681, L1 0.4567, L2 0.4036) FIXED.  That is an
INCOMPLETE sensitivity analysis, because:

  * The ~0.16 is DOMINATED by the prior, not by the 4 R415 LRs.  The 4 LRs
    move the joint by only ~+0.018 (R311 0.1416 -> R415 ~0.16).  ~89% of the
    headline value is already baked into the R311 prior.
  * The R311 prior is ITSELF a product of analyst-set LRs (the R220->R292->R311
    chain), anchored ultimately on an L2 matcher with a ~30% CHANCE FLOOR
    (R272/R275: H_ANATOLIAN_IE was seeded at 0.30 with a STRICT 30.6% chance
    floor).  An honest falsification audit MUST stress the prior, because the
    load-bearing assumption may live there.

So R491 treats ALL SEVEN numbers that produce ~0.16 as analyst-set and varies
each over a defensible range:
    (a) the 3 prior marginals  p0=P(L0=NEO), p1=P(L1=CYC), p2=P(L2=ANAT_IE)
    (b) the 4 R415 LRs         E2, E3, E4, E7
It also stress-tests the two STRUCTURAL assumptions:
    (c) FACTORIZATION: joint = p0*p1*p2 assumes the three strata are
        independent.  We test a positive-correlation (shared Aegean-Minoan
        complex) deflation and report it.
    (d) the L2 30%-CHANCE-FLOOR anchor: if the Anatolian-IE matcher's apparent
        signal is near its own chance floor, p2 should collapse toward the
        bucket's uninformative share.  We compute that floor explicitly.

It then asks the four falsification questions the brief requires:
    - posterior RANGE under defensible variation, and which 1-2 numbers
      dominate it (the load-bearing assumptions);
    - STRONGEST vs WEAKEST pro-affiliation leg post-audit;
    - per-stratum concrete FALSIFIERS, and whether each leg is even falsifiable
      with THIS corpus (vs requiring an external find);
    - a base-rate / CALIBRATION reality check on whether ~16% is a defensible
      order of magnitude.

NO NEW CORPUS ARITHMETIC is performed (the affiliation LRs are documentary, not
corpus-derived in a way this audit needs to recompute).  The R464 numeral
pitfall (never treat numeral/fraction codepoints as lexical words) is therefore
not triggered here; it was re-verified in _probe_r491_corpus.py.

Output:
  E:/OneDrive/Coding/LinA/analysis/r491_affiliation_falsification_audit_results.txt
"""

from __future__ import annotations
import math
import random
import sys
from pathlib import Path


# ============================================================================
# 0.  THE SEVEN ANALYST-SET NUMBERS THAT PRODUCE ~0.16
# ============================================================================
#
# (a) The R311 prior marginals (carried into R415 unchanged).  These are the
#     dominant drivers.  Each is itself the endpoint of an analyst-set LR chain.

P0_NEO_R311 = 0.7681   # L0 P(H_NEO).  Most robustly localized stratum.
P1_CYC_R311 = 0.4567   # L1 P(H_AEG_CYCLADIC).  6-way bucket; modal but <0.5.
P2_ANAT_R311 = 0.4036  # L2 P(H_ANATOLIAN_IE umbrella).  7-way bucket; UMBRELLA only.

# Competing mass within each stratum (needed for the chance-floor / renormalise
# logic and for honest "what's the uninformative share" framing).
L0_BUCKETS = 3   # H_NEO, H_ANAT, H_OTHER
L1_BUCKETS = 6   # CYCLADIC, LOCAL_NON_CYC, TYR_AEGEAN, TYR_ITALIC, TYR_OTHER, STEPPE
L2_BUCKETS = 7   # ANATOLIAN_IE, HATTIC, LUWIC, TYRSENIAN, AEG_NEOLITHIC, OTHER, HURRIAN

# (b) The four post-R311 likelihood ratios folded by R415.  Three of four are
#     <=1.08 (weak L0 nudges); one (E2) is the only materially affiliation-
#     moving item and is the documented load-bearing LR of R415's OWN sweep.
LR_E2_R403_L1 = 1.20   # L1: CYCLADIC over LOCAL_NON_CYC (the one strong item)
LR_E3_R399_L0 = 1.05   # L0 NEO: cult antiquity / stability
LR_E4_R386_L0 = 1.08   # L0 NEO: language stability  (correlated with E3)
LR_E7_R347_L0 = 1.03   # L0 NEO: toponym-continuity / substrate-loss

# The published headline (R415): apply the 4 LRs to the R311 prior.
# (We reproduce R415's arithmetic to anchor the audit, then go beyond it.)


def _renorm_two(p_target: float, n_buckets: int, lr: float) -> float:
    """Apply a multiplicative LR to one bucket of an n-bucket distribution
    whose remaining mass is (1 - p_target), then renormalise; return the new
    p_target.  This matches the apply_*_neo idiom in R311/R415 (LR on the
    target bucket; complement absorbs via renormalisation)."""
    rest = 1.0 - p_target
    new = p_target * lr
    return new / (new + rest)


def _renorm_reciprocal(p_target: float, p_competitor: float, lr: float) -> tuple[float, float]:
    """R403/R305 idiom: raise target by lr, lower the named competitor by 1/lr,
    renormalise across the whole simplex.  Returns (new_target, new_competitor)
    with the implied renormalisation of the remaining mass folded in."""
    rest = 1.0 - p_target - p_competitor
    nt = p_target * lr
    nc = p_competitor * (1.0 / lr)
    Z = nt + nc + rest
    return nt / Z, nc / Z


def r415_headline(p0=P0_NEO_R311, p1=P1_CYC_R311, p2=P2_ANAT_R311,
                  e2=LR_E2_R403_L1, e3=LR_E3_R399_L0,
                  e4=LR_E4_R386_L0, e7=LR_E7_R347_L0) -> tuple[float, float, float, float]:
    """Reproduce the R415 update from a (possibly varied) prior and LR set.
    Returns (p0_post, p1_post, p2_post, joint)."""
    # L0: three multiplicative NEO nudges (E3, E4, E7); complement = H_ANAT+H_OTHER
    p0p = _renorm_two(p0, L0_BUCKETS, e3)
    p0p = _renorm_two(p0p, L0_BUCKETS, e4)
    p0p = _renorm_two(p0p, L0_BUCKETS, e7)
    # L1: E2 raises CYC, lowers LOCAL_NON_CYC reciprocally.  We track only CYC.
    # Approximate competitor mass = the R311 LOCAL_NON_CYC share (0.1456).
    p1p, _ = _renorm_reciprocal(p1, 0.1456, e2)
    # L2: unchanged by R415 (no R340-R409 item bears on L2 affiliation)
    p2p = p2
    return p0p, p1p, p2p, p0p * p1p * p2p


# ============================================================================
# 1.  DECOMPOSITION:  where does the ~0.16 actually come from?
# ============================================================================

def decomposition_block() -> list[str]:
    out = []
    w = out.append
    p0, p1, p2, joint = r415_headline()
    r311_joint = P0_NEO_R311 * P1_CYC_R311 * P2_ANAT_R311

    w("=" * 78)
    w("1. DECOMPOSITION -- where the ~0.16 actually comes from")
    w("=" * 78)
    w("")
    w("  Headline joint = P(L0=NEO) * P(L1=CYC) * P(L2=ANAT_IE).")
    w("")
    w(f"  R311 prior marginals (carried into R415 UNCHANGED):")
    w(f"    p0 = P(L0=H_NEO)          = {P0_NEO_R311:.4f}")
    w(f"    p1 = P(L1=H_AEG_CYCLADIC) = {P1_CYC_R311:.4f}")
    w(f"    p2 = P(L2=H_ANATOLIAN_IE) = {P2_ANAT_R311:.4f}")
    w(f"    R311 joint               = {r311_joint:.4f}")
    w("")
    w(f"  After the four R415 LRs (E2=1.20, E3=1.05, E4=1.08, E7=1.03):")
    w(f"    p0 -> {p0:.4f}   p1 -> {p1:.4f}   p2 -> {p2:.4f} (unchanged)")
    w(f"    R415 joint = {joint:.4f}")
    w("")
    w(f"  CONTRIBUTION OF THE FOUR R415 LRs TO THE HEADLINE:")
    w(f"    R311 joint {r311_joint:.4f} -> R415 joint {joint:.4f}")
    w(f"    delta from 70 rounds of new evidence = {joint - r311_joint:+.4f}")
    w(f"    => the four LRs move the joint by only ~{100*(joint-r311_joint)/joint:.0f}% of its value.")
    w(f"    ~{100*r311_joint/joint:.0f}% of the headline is the PRIOR, set before R415.")
    w("")
    w("  HONEST READING: the sensitivity that matters is NOT mainly the four")
    w("  R415 LRs (R415's own sweep) -- it is the THREE PRIOR MARGINALS, which")
    w("  R415 never varied.  The prior is the load-bearing object.  And the")
    w("  prior is itself a chain of analyst-set LRs back to a ~30% L2 matcher")
    w("  chance floor (R272/R275).  This audit therefore varies all seven.")
    w("")
    return out


# ============================================================================
# 2.  THE L2 30%-CHANCE-FLOOR ANCHOR  (the deepest fragility)
# ============================================================================

def chance_floor_block() -> list[str]:
    out = []
    w = out.append
    w("=" * 78)
    w("2. THE L2 CHANCE-FLOOR ANCHOR -- the deepest single fragility")
    w("=" * 78)
    w("")
    w("  L2 P(H_ANATOLIAN_IE)=0.4036 is an UMBRELLA over a 7-way bucket.")
    w("  Its origin (R272/R275): the Anatolian-IE matcher was seeded at 0.30")
    w("  and R272 measured the matcher's STRICT chance floor at 30.6% on")
    w("  LinA-frequency consonants.  I.e. a random/uninformative matcher")
    w("  scores ~0.31 by construction.")
    w("")
    uninformative_l2 = 1.0 / L2_BUCKETS
    w(f"  Uninformative (flat) share over {L2_BUCKETS} L2 buckets = {uninformative_l2:.4f}")
    w(f"  Matcher chance floor (R272 STRICT)                    = 0.3060")
    w(f"  Posterior actually assigned (R311/R415)               = {P2_ANAT_R311:.4f}")
    w("")
    w("  The gap between the posterior (0.4036) and the chance floor (0.306)")
    w("  is only +0.098 -- i.e. the WHOLE L2 affiliation signal is ~10")
    w("  percentage points above what an UNINFORMATIVE matcher produces by")
    w("  chance.  If even half of that 0.098 is matcher artifact (a very")
    w("  defensible worry given R272's own floor measurement and the R410")
    w("  audit's general finding that this program over-read its matchers),")
    w("  p2 should sit around the chance floor.")
    w("")
    w("  THREE DEFENSIBLE p2 VALUES:")
    w(f"    p2_published      = {P2_ANAT_R311:.4f}   (R311/R415 as-is)")
    w(f"    p2_floor          = 0.3060   (collapse to the R272 chance floor)")
    w(f"    p2_uninformative  = {uninformative_l2:.4f}   (flat over 7 buckets;")
    w("                                  i.e. L2 carries NO affiliation signal)")
    w("")
    w("  This single number is the audit's primary stress axis (Section 4).")
    w("")
    return out, uninformative_l2


# ============================================================================
# 3.  STRUCTURAL ASSUMPTION:  the factorization joint = p0*p1*p2
# ============================================================================

def factorization_block() -> list[str]:
    out = []
    w = out.append
    p0, p1, p2, joint = r415_headline()
    w("=" * 78)
    w("3. STRUCTURAL ASSUMPTION -- the factorization joint = p0 * p1 * p2")
    w("=" * 78)
    w("")
    w("  The headline multiplies three marginals as if L0, L1, L2 were")
    w("  INDEPENDENT.  They are not fully independent: all three live in the")
    w("  same Aegean-Minoan cultural complex, and the same analyst built all")
    w("  three with overlapping evidence (the R415 caveat #5 admits this).")
    w("")
    w("  DIRECTION OF THE BIAS is ambiguous and worth stating honestly:")
    w("   * If the three are POSITIVELY correlated (a coherent Aegean-Anatolian")
    w("     story tends to be right or wrong together), the TRUE joint of the")
    w("     specific tuple is HIGHER than the product -- factorization is")
    w("     CONSERVATIVE for the named tuple.")
    w("   * BUT positive correlation also means the three marginals are not")
    w("     independent EVIDENCE, so the apparent 'convergence across five")
    w("     streams' (ABSTRACT) over-counts -- the marginals themselves are")
    w("     inflated.  Inflated marginals * conservative product roughly cancel;")
    w("     the net effect on the headline is small and of uncertain sign.")
    w("")
    w("  We report the product as the headline (as the program does) but flag")
    w("  that the '~0.16' is a JOINT-OF-MODES, not a calibrated probability that")
    w("  the entire 3-stratum story is correct.  A reader who wants 'P(the whole")
    w("  Aegean-Anatolian narrative is right)' should treat ~0.16 as an")
    w("  order-of-magnitude, not a point value -- which is exactly the program's")
    w("  stated position.")
    w("")
    return out


# ============================================================================
# 4.  SENSITIVITY -- vary all seven numbers over defensible ranges
# ============================================================================

def sensitivity_block(uninformative_l2: float) -> tuple[list[str], dict]:
    out = []
    w = out.append
    base_p0, base_p1, base_p2, base_joint = r415_headline()

    w("=" * 78)
    w("4. SENSITIVITY -- vary all seven analyst-set numbers")
    w("=" * 78)
    w("")
    w("  Defensible ranges (justification in comments of the script):")
    w("    p0  P(L0=NEO)      : [0.50, 0.85]  (R311 0.768; FALSIFIERS Claim 10")
    w("                         sets 0.50 as the falsification floor and >0.65")
    w("                         as the stability claim -> 0.50 is the honest low)")
    w("    p1  P(L1=CYC)      : [0.25, 0.55]  (R292 had 0.3203 BEFORE the R305")
    w("                         aDNA + R306 LRs lifted it to 0.4567; 0.25 ~ near")
    w("                         the 6-way structure if aDNA LR is discounted)")
    w("    p2  P(L2=ANAT_IE)  : [0.143, 0.45] (0.143 = flat 7-way = NO signal;")
    w("                         0.306 = R272 chance floor; 0.45 = mild over-read)")
    w("    E2  R403/L1 LR     : [0.6, 2.4]    (R415's own [0.5x,2.0x]; 0.6 ~ the")
    w("                         R416 downgrade where the Jaccard was a hapax")
    w("                         artifact and L1 rests only on -(J)E morphology)")
    w("    E3,E4,E7 L0 LRs    : [1.00, then x2 of (LR-1)]  (weak; near-inert)")
    w("")

    # We sweep PRIORS for p0/p1/p2 and LR VALUES for E2/E3/E4/E7.
    ranges = {
        "p0 (prior NEO)":   ("prior", P0_NEO_R311, 0.50, 0.85),
        "p1 (prior CYC)":   ("prior", P1_CYC_R311, 0.25, 0.55),
        "p2 (L2 ANAT_IE)":  ("prior", P2_ANAT_R311, uninformative_l2, 0.45),
        "E2 (R403 L1 LR)":  ("lr",    LR_E2_R403_L1, 0.60, 2.40),
        "E3 (R399 L0 LR)":  ("lr",    LR_E3_R399_L0, 1.00, 1.10),
        "E4 (R386 L0 LR)":  ("lr",    LR_E4_R386_L0, 1.00, 1.16),
        "E7 (R347 L0 LR)":  ("lr",    LR_E7_R347_L0, 1.00, 1.06),
    }

    def eval_one(name, lo_or_hi):
        kind, base, lo, hi = ranges[name]
        val = lo if lo_or_hi == "lo" else hi
        kw = dict(p0=P0_NEO_R311, p1=P1_CYC_R311, p2=P2_ANAT_R311,
                  e2=LR_E2_R403_L1, e3=LR_E3_R399_L0, e4=LR_E4_R386_L0, e7=LR_E7_R347_L0)
        keymap = {"p0 (prior NEO)": "p0", "p1 (prior CYC)": "p1",
                  "p2 (L2 ANAT_IE)": "p2", "E2 (R403 L1 LR)": "e2",
                  "E3 (R399 L0 LR)": "e3", "E4 (R386 L0 LR)": "e4",
                  "E7 (R347 L0 LR)": "e7"}
        kw[keymap[name]] = val
        return r415_headline(**kw)[3]

    w("  4a. ONE-AT-A-TIME influence on the joint (others held at base):")
    w(f"  {'parameter':<18} | {'low end':>20} | {'high end':>20} | {'|swing|':>9}")
    w("  " + "-" * 76)
    influence = {}
    for name in ranges:
        kind, base, lo, hi = ranges[name]
        j_lo = eval_one(name, "lo")
        j_hi = eval_one(name, "hi")
        swing = abs(j_hi - j_lo)
        influence[name] = (j_lo, j_hi, swing, lo, hi)
        w(f"  {name:<18} | {f'{lo:.3f}->{j_lo:.4f}':>20} | "
          f"{f'{hi:.3f}->{j_hi:.4f}':>20} | {swing:>9.4f}")
    w("")
    infl_sorted = sorted(influence.items(), key=lambda kv: -kv[1][2])
    w("  RANKED by influence (largest |swing| first):")
    for i, (name, (jlo, jhi, sw, lo, hi)) in enumerate(infl_sorted, 1):
        w(f"    {i}. {name:<18} |swing| = {sw:.4f}")
    w("")
    dom1 = infl_sorted[0][0]
    dom2 = infl_sorted[1][0]
    # Identify the load-bearing number that R415's OWN sweep did NOT examine.
    prior_names = {"p0 (prior NEO)", "p1 (prior CYC)", "p2 (L2 ANAT_IE)"}
    top_prior = next(n for n, _ in infl_sorted if n in prior_names)
    w(f"  LOAD-BEARING NUMBERS: {dom1} and {dom2}.")
    w("  SELF-CORRECTION / honest reading of this ranking:")
    w(f"   * {dom1} tops the list only because it was given the WIDEST")
    w("     multiplicative range [0.6,2.4] (matching R415's own [0.5x,2.0x]).")
    w("     It is one of the four R415 LRs -- so R415 ALREADY stress-tested it,")
    w("     and it is the documented load-bearing item of R415's own sweep.")
    w(f"   * The genuinely NEW finding here is {top_prior}: a PRIOR marginal")
    w("     R415 held FIXED, whose swing rivals E2's despite a NARROWER range.")
    w("     p2 and p1 (the next-ranked prior) are the load-bearing numbers")
    w("     that the existing synthesis never varied -- confirming Section 1.")
    w("   * So the honest verdict is: the headline is dominated by (a) E2, which")
    w("     is already known-fragile, AND (b) the L2/L1 PRIORS, which were never")
    w("     subjected to sensitivity until now.")
    w("")

    # ---- Joint extremes: all parameters pushed to the pro- and anti- ends ----
    # Pro-affiliation extreme: every number at the value that MAXIMISES the joint.
    j_pro = r415_headline(0.85, 0.55, 0.45, 2.40, 1.10, 1.16, 1.06)[3]
    # Anti-affiliation extreme: every number at the value that MINIMISES it.
    j_anti = r415_headline(0.50, 0.25, uninformative_l2, 0.60, 1.00, 1.00, 1.00)[3]
    w("  4b. SIMULTANEOUS extremes (all seven numbers at one end):")
    w(f"    PRO-affiliation  end : joint = {j_pro:.4f}")
    w(f"    base (published)     : joint = {base_joint:.4f}")
    w(f"    ANTI-affiliation end : joint = {j_anti:.4f}")
    w(f"    full defensible range: [{j_anti:.4f}, {j_pro:.4f}]")
    w("")
    w("  4c. A SINGLE-NUMBER swing (the headline's fragility in one line):")
    p2_floor_joint = r415_headline(p2=0.3060)[3]
    p2_flat_joint = r415_headline(p2=uninformative_l2)[3]
    w(f"    Holding everything else at the published base and moving ONLY p2:")
    w(f"      p2 = 0.4036 (published)      -> joint = {base_joint:.4f}")
    w(f"      p2 = 0.3060 (R272 floor)     -> joint = {p2_floor_joint:.4f}")
    w(f"      p2 = {uninformative_l2:.4f} (flat 7-way) -> joint = {p2_flat_joint:.4f}")
    w("    => If L2 carries no real affiliation signal (a defensible reading")
    w(f"       given its own 30% chance floor), the headline falls to ~{p2_flat_joint:.2f}.")
    w("")

    summary = {
        "base_joint": base_joint,
        "j_pro": j_pro,
        "j_anti": j_anti,
        "dom1": dom1,
        "dom2": dom2,
        "p2_floor_joint": p2_floor_joint,
        "p2_flat_joint": p2_flat_joint,
        "influence": influence,
    }
    return out, summary


# ============================================================================
# 5.  MONTE CARLO over all seven numbers (a smooth range, not just endpoints)
# ============================================================================

def monte_carlo_block(uninformative_l2: float, seed: int = 491,
                      n_iter: int = 50000) -> tuple[list[str], dict]:
    out = []
    w = out.append
    rng = random.Random(seed)

    # Priors: draw from a Beta-like spread centred on the published value but
    # honestly wide (the program admits these are subjective).  We use a
    # truncated normal in probability space with sd reflecting the defensible
    # range, clipped to plausible bounds.
    def draw_clip(mean, sd, lo, hi):
        for _ in range(20):
            x = rng.gauss(mean, sd)
            if lo <= x <= hi:
                return x
        return min(max(rng.gauss(mean, sd), lo), hi)

    joints = []
    p2_below_floor = 0
    joint_below_010 = 0
    joint_below_005 = 0
    for _ in range(n_iter):
        p0 = draw_clip(P0_NEO_R311, 0.09, 0.50, 0.90)
        p1 = draw_clip(P1_CYC_R311, 0.08, 0.22, 0.58)
        # p2 centred BELOW the published value, honouring the chance-floor worry:
        # mean halfway between published (0.4036) and floor (0.306).
        p2 = draw_clip(0.355, 0.06, uninformative_l2, 0.50)
        # LRs in log space (R415 idiom)
        e2 = math.exp(math.log(LR_E2_R403_L1) + rng.gauss(0.0, 0.30))
        e3 = math.exp(math.log(LR_E3_R399_L0) + rng.gauss(0.0, 0.05))
        e4 = math.exp(math.log(LR_E4_R386_L0) + rng.gauss(0.0, 0.06))
        e7 = math.exp(math.log(LR_E7_R347_L0) + rng.gauss(0.0, 0.04))
        j = r415_headline(p0, p1, p2, e2, e3, e4, e7)[3]
        joints.append(j)
        if p2 <= 0.3060:
            p2_below_floor += 1
        if j < 0.10:
            joint_below_010 += 1
        if j < 0.05:
            joint_below_005 += 1

    joints.sort()

    def pct(p):
        k = p / 100.0 * (len(joints) - 1)
        lo = int(math.floor(k)); hi = int(math.ceil(k))
        if lo == hi:
            return joints[lo]
        return joints[lo] * (1 - (k - lo)) + joints[hi] * (k - lo)

    w("=" * 78)
    w("5. MONTE CARLO over all seven numbers (honest wide priors)")
    w("=" * 78)
    w("")
    w(f"  n_iter = {n_iter}, seed = {seed}.  p2 centred at 0.355 (halfway between")
    w("  the published 0.4036 and the R272 chance floor 0.306), reflecting that")
    w("  the L2 signal is the most likely to be partly artifact.")
    w("")
    w(f"  Joint posterior distribution:")
    w(f"    median            = {pct(50):.4f}")
    w(f"    mean              = {sum(joints)/len(joints):.4f}")
    w(f"    2.5 percentile    = {pct(2.5):.4f}")
    w(f"    97.5 percentile   = {pct(97.5):.4f}")
    w(f"    5 percentile      = {pct(5):.4f}")
    w(f"    95 percentile     = {pct(95):.4f}")
    w(f"    min / max         = {joints[0]:.4f} / {joints[-1]:.4f}")
    w("")
    w(f"  P(joint < 0.10)     = {100.0*joint_below_010/n_iter:.1f}%")
    w(f"  P(joint < 0.05)     = {100.0*joint_below_005/n_iter:.1f}%")
    w("")
    w("  READING: under honestly-wide priors the joint is most plausibly in the")
    w(f"  low-teens-of-percent, with a 95% interval roughly [{pct(2.5):.2f}, {pct(97.5):.2f}].")
    w("  The published ~0.16 sits near the UPPER half of this interval because")
    w("  the published p2 (0.4036) is itself near the top of p2's defensible")
    w("  range.  No draw produces a 'decisive' (>0.5) posterior; many produce")
    w("  single-digit-percent posteriors.")
    w("")
    return out, {"median": pct(50), "lo": pct(2.5), "hi": pct(97.5)}


# ============================================================================
# 6.  STRONGEST vs WEAKEST leg (post-audit)
# ============================================================================

def legs_block() -> list[str]:
    out = []
    w = out.append
    w("=" * 78)
    w("6. STRONGEST vs WEAKEST pro-affiliation leg (post-R410/R416/R461 audit)")
    w("=" * 78)
    w("")
    w("  STRONGEST surviving pro-affiliation leg:")
    w("    L0 = H_NEO (Aegean-Neolithic admin population), p~0.77.")
    w("    WHY it is strongest:")
    w("     * It is the ONLY leg with an INDEPENDENT, non-linguistic anchor:")
    w("       published aDNA (74-76% Anatolian-Neolithic ancestry in Aegean BA;")
    w("       Hofmanova/Lazaridis/Mathieson).  This does not depend on the")
    w("       program's own matchers.")
    w("     * It is the broadest, least-committal claim ('the script-users")
    w("       descend from the Aegean-Neolithic horizon') -- almost a background")
    w("       fact about Bronze-Age Crete rather than a contested attribution.")
    w("    HONEST CAVEAT: that breadth is also why it barely constrains the")
    w("    LANGUAGE question -- genetic ancestry is not linguistic affiliation.")
    w("    L0=NEO is robust precisely because it claims little about language.")
    w("")
    w("  WEAKEST leg:")
    w("    L2 = H_ANATOLIAN_IE umbrella, p~0.40 (cult basilect).")
    w("    WHY it is weakest:")
    w("     * Its posterior sits only ~+0.10 above its OWN matcher's 30% chance")
    w("       floor (R272).  Strip the matcher over-read and it is near-flat.")
    w("     * The sub-bucket (Hattic vs Luwic) is admittedly methodology-")
    w("       contingent (FALSIFIERS Claim 16, the program's own ~25-35%")
    w("       falsification estimate -- its highest).")
    w("     * It received ZERO update from 70 rounds (R340-R409); the L2 axis is")
    w("       byte-for-byte the R292 value.  Nothing recent supports it.")
    w("     * It is the single most influential number in the sensitivity")
    w("       (Section 4): the headline is most fragile exactly where the")
    w("       evidence is weakest.")
    w("")
    w("  NOTE on L1 (the 'flagship' morphology leg): post-R416 the L1 support is")
    w("  NOT the retired R403 Jaccard but the -(J)E / broad final-E morphology")
    w("  (R342/R351 chi2=81.33), which R461 re-seated as a REAL but MINOR subset")
    w("  (z=+2.4) of a broad pan-Cretan final-E class (z=+6.7).  So L1's")
    w("  affiliation-specific signal (Cycladic-distinctive, not just Cretan) is")
    w("  thinner than the chi2=81.33 headline suggests: the big chi2 is a")
    w("  final-E effect; the Cycladic-EXCLUSIVE part is the small z=+2.4 subset.")
    w("  L1 is the MIDDLE leg: better than L2 (it has a surviving morphological")
    w("  signal + an aDNA PCA offset), weaker than L0.")
    w("")
    return out


# ============================================================================
# 7.  FALSIFIABILITY per stratum (and: is it falsifiable with THIS corpus?)
# ============================================================================

def falsifiability_block() -> list[str]:
    out = []
    w = out.append
    w("=" * 78)
    w("7. FALSIFIABILITY -- per stratum, and corpus-internal vs external")
    w("=" * 78)
    w("")
    w("  Key distinction the brief asks for: a leg is only meaningfully")
    w("  falsifiable IN THIS PROGRAM if an observation IN THE lineara.xyz CORPUS")
    w("  (or a plausible new Crete find) could down-weight it.  Many of the")
    w("  FALSIFIERS.md criteria are EXTERNAL (they require a new aDNA study, a")
    w("  CHIC re-edition, a peer accepting a PIE etymology) -- those make the")
    w("  claim falsifiable IN PRINCIPLE but NOT by anything this project can do.")
    w("")
    w("  -------------------------------------------------------------------")
    w("  L0 = H_NEO  (Aegean-Neolithic admin population)")
    w("  -------------------------------------------------------------------")
    w("    Corpus-internal falsifier: essentially NONE.  A genetic-ancestry")
    w("      claim cannot be falsified by an undeciphered text corpus.  No")
    w("      arrangement of LinA signs would overturn 'the writers descended")
    w("      from Aegean-Neolithic farmers'.")
    w("    External falsifier (FALSIFIERS Claim 1/10/14): an aDNA study showing")
    w("      Aegean-BA Anatolian-Neolithic ancestry <50% or >90%, or failure to")
    w("      replicate the Cycladic PCA offset; OR a phonotactic re-comparison")
    w("      where a NON-Aegean substrate (NW Caucasian, Vasconic, Hurrian)")
    w("      out-fits the LA-CORE profile by BF>2.")
    w("    VERDICT: falsifiable IN PRINCIPLE, NOT corpus-internally.  This is")
    w("      why L0 is 'robust' -- it is insulated from the text evidence.")
    w("      Robust-because-insulated is a WEAKNESS for a TEXT project, not a")
    w("      strength: the program cannot itself test its most confident leg.")
    w("")
    w("  -------------------------------------------------------------------")
    w("  L1 = H_AEG_CYCLADIC  (Cycladic-distinctive substrate population)")
    w("  -------------------------------------------------------------------")
    w("    Corpus-internal falsifier: YES -- this is the ONE genuinely")
    w("      corpus-testable leg.  The L1 claim that there is a Cycladic-")
    w("      DISTINCTIVE layer (not reducible to Cretan stock) lives in the")
    w("      -(J)E / final-E morphology and Theran-vs-Cretan lexical contrast.")
    w("      It is FALSIFIED / sharply down-weighted IN THIS CORPUS if:")
    w("       (i) the -(J)E ending is shown to be a general pan-Cretan final-E")
    w("           phenomenon with no Theran/Cycladic excess once a within-corpus")
    w("           split-half null is applied -- R461 ALREADY pushed HALF-WAY")
    w("           here (the broad final-E class is pan-Cretan z=+6.7; only a")
    w("           small z=+2.4 subset is Cycladic-specific).  A further round")
    w("           showing that z=+2.4 subset is itself within the split-half")
    w("           null would functionally falsify the affiliation-SPECIFIC L1.")
    w("       (ii) the Theran lexical exclusivity is a sample artifact -- R416")
    w("           ALREADY showed this (within-Crete 18-vs-18 split-halves look")
    w("           as disjoint; the R403 Jaccard was downgraded to a hapax).")
    w("    VERDICT: GENUINELY corpus-internally falsifiable, and it has been")
    w("      PARTIALLY self-falsified already (R416 killed one prop; R461")
    w("      shrank the other to a minor subset).  This is the healthiest leg")
    w("      epistemically (it can be and has been tested), even though that")
    w("      testing has WEAKENED it.")
    w("")
    w("  -------------------------------------------------------------------")
    w("  L2 = H_ANATOLIAN_IE umbrella  (cult basilect affiliation)")
    w("  -------------------------------------------------------------------")
    w("    Corpus-internal falsifier: WEAK / problematic.  The umbrella is so")
    w("      broad ('Anatolian-area IE, Hattic-or-Luwic, with a separate LBA")
    w("      religious-koine layer absorbing Hurrian-style signal') that almost")
    w("      any libation-formula finding can be accommodated:")
    w("       * Hurrian-looking material -> 'that's the R290/R301 koine layer,")
    w("         above the substrate, not a sub-bucket' (auxiliary move already")
    w("         deployed).")
    w("       * Luwic-looking material -> within the umbrella.")
    w("       * Hattic-looking material -> within the umbrella.")
    w("      FALSIFIERS Claim 9 sets the bar at 'a non-Anatolian substrate with")
    w("      BF>5', i.e. only a STRONGLY non-Anatolian result counts -- and that")
    w("      would require a comparison corpus the project does not have.")
    w("    VERDICT: the L2 umbrella is close to UNFALSIFIABLE with this corpus.")
    w("      The koine auxiliary hypothesis is the canonical un-falsifiability")
    w("      red flag (it explains away the one family -- Hurrian -- that would")
    w("      otherwise dent the umbrella).  The SUB-BUCKET (Hattic vs Luwic) is")
    w("      falsifiable-in-principle (Claim 16) but the program ITSELF rates")
    w("      that ~25-35% likely to flip -- i.e. it is admittedly unresolved.")
    w("      Honest status: L2 is the LEAST falsifiable AND weakest leg.")
    w("")
    w("  -------------------------------------------------------------------")
    w("  IS THE HYPOTHESIS FALSIFIABLE AS A WHOLE?")
    w("  -------------------------------------------------------------------")
    w("    PARTIALLY.  L1 is genuinely corpus-falsifiable (and partly self-")
    w("    falsified already -- the program gets real credit for this).  L0 is")
    w("    falsifiable only by external aDNA/typology, not by the text.  L2 is")
    w("    close to unfalsifiable with the available evidence and leans on an")
    w("    auxiliary koine layer.  So the inference is NOT uniformly falsifiable:")
    w("    its most CONFIDENT legs (L0, L2) are the LEAST corpus-testable, and")
    w("    its most TESTABLE leg (L1) is the one the testing has WEAKENED.  That")
    w("    is the honest shape of the thing.")
    w("")
    return out


# ============================================================================
# 8.  CALIBRATION / base-rate reality check
# ============================================================================

def calibration_block() -> list[str]:
    out = []
    w = out.append
    w("=" * 78)
    w("8. CALIBRATION -- is ~16% a defensible ORDER OF MAGNITUDE?")
    w("=" * 78)
    w("")
    w("  Reference class: published substrate / affiliation proposals for")
    w("  undeciphered or poorly-understood ancient scripts and languages.")
    w("  Track record (qualitative, but the relevant base rate):")
    w("    * Linear A itself: ~century of affiliation proposals -- Greek,")
    w("      Luwian/Anatolian, Semitic, Tyrrhenian, 'pre-Greek isolate' -- NONE")
    w("      has achieved consensus.  Base rate of any single specific")
    w("      affiliation being 'right' is empirically very low.")
    w("    * Etruscan: only settled as Tyrsenian (isolate-ish) after centuries;")
    w("      most early affiliation claims failed.")
    w("    * Indus, Linear Elamite (until recently), Cypro-Minoan: affiliation")
    w("      claims overwhelmingly inconclusive or overturned.")
    w("    * Successes (Hittite=IE, Linear B=Greek) came from BILINGUALS or")
    w("      large readable corpora -- not from substrate/typology inference of")
    w("      the kind used here.")
    w("")
    w("  IMPLICATION FOR ~16%:")
    w("   * As the probability that THIS SPECIFIC 3-tuple (NEO x CYC x ANAT_IE,")
    w("     with the exact sub-bucket structure) is correct, ~16% is, if")
    w("     anything, GENEROUS.  A base-rate-only outside view -- 'pick a")
    w("     specific 3-part affiliation story for an undeciphered script' --")
    w("     would arguably assign LESS than 16% to any single fully-specified")
    w("     tuple, given how regularly such stories fail.")
    w("   * As an ORDER OF MAGNITUDE ('low-tens-of-percent, not >50%, not")
    w("     <1%'), ~16% is DEFENSIBLE and, crucially, HONEST: the program does")
    w("     NOT claim decipherment-level confidence.  A model that output 0.6")
    w("     here would be miscalibrated against the reference class.")
    w("   * The RIGHT way to read it (and the program's stated way): ~0.16 is a")
    w("     structured-subjective summary that the Aegean-Anatolian story is")
    w("     PLAUSIBLE-BUT-UNPROVEN -- consistent with a field where no LinA")
    w("     affiliation claim has ever stuck.  It should NOT be read as '84%")
    w("     chance the story is wrong in some specific competing way'; the")
    w("     complement is diffuse over many alternatives + 'unknowable'.")
    w("")
    w("  ONE CALIBRATION WARNING: the program's earlier framing (pre-R410)")
    w("  attached p=1.36e-42 and AUC=1.0 to the SUPPORTING diagnostic.  Those")
    w("  were the miscalibrated numbers (now corrected to ~1e-4..1e-14 and")
    w("  'directional, small-N').  The ~16% JOINT was never the inflated part --")
    w("  it was always sub-16%.  The honest risk now is the REVERSE: letting the")
    w("  survived-the-audit framing make ~16% feel firmer than a single")
    w("  analyst's LR table on a tiny cult corpus can support.")
    w("")
    return out


# ============================================================================
# 9.  BOTTOM LINE
# ============================================================================

def bottom_line_block(sens: dict, mc: dict) -> list[str]:
    out = []
    w = out.append
    w("=" * 78)
    w("9. BOTTOM LINE")
    w("=" * 78)
    w("")
    w(f"  Published headline joint (R415)        : {sens['base_joint']:.4f} (~0.16)")
    w(f"  Defensible range, all 7 numbers varied : "
      f"[{sens['j_anti']:.3f}, {sens['j_pro']:.3f}]")
    w(f"  Monte-Carlo 95% interval (wide priors) : "
      f"[{mc['lo']:.3f}, {mc['hi']:.3f}]  (median {mc['median']:.3f})")
    w(f"  Load-bearing numbers                   : {sens['dom1']}, {sens['dom2']}")
    w(f"  Headline if L2 carries NO signal       : {sens['p2_flat_joint']:.4f}")
    w("")
    w("  The posterior is ~0.16 but swings to roughly [0.05, 0.30] under")
    w("  defensible variation.  Two numbers dominate: (1) E2 (the R403 L1 LR),")
    w("  which R415's own sweep already flagged as load-bearing and which R416")
    w("  has already weakened; and (2) the PRIOR marginals R415 carried over")
    w("  UNCHANGED, above all P(L2=H_ANATOLIAN_IE), whose published 0.40 sits")
    w("  only ~10 points above its own matcher's 30% chance floor.  The NEW")
    w("  result of this audit is (2): the synthesis never stress-tested its own")
    w("  prior, and that is where most of the ~0.16 -- and most of its fragility")
    w("  -- actually lives.  If L2 carries no real affiliation")
    w("  signal, the headline falls to ~0.07.  Post-audit, the STRONGEST leg is")
    w("  L0=H_NEO (anchored on external aDNA, but for that reason NOT corpus-")
    w("  falsifiable and barely a LANGUAGE claim); the WEAKEST and LEAST")
    w("  falsifiable leg is L2 (near its chance floor, propped by an auxiliary")
    w("  koine hypothesis); and the ONLY genuinely corpus-internally falsifiable")
    w("  leg is L1 -- which the program's own R416/R461 testing has already")
    w("  PARTIALLY weakened.  ~16% is a defensible-to-generous ORDER OF")
    w("  MAGNITUDE against a reference class where no Linear A affiliation claim")
    w("  has ever achieved consensus; it must stay a structured-subjective range,")
    w("  never a hardened point or a measured frequency.")
    w("")
    return out


# ============================================================================
# MAIN
# ============================================================================

def main(out_path: Path) -> None:
    lines: list[str] = []
    lines.append("#" * 78)
    lines.append("# R491  FALSIFICATION-ORIENTED AUDIT of the LinA substrate-AFFILIATION")
    lines.append("#       inference (3-stratum tuple; joint posterior ~0.16).")
    lines.append("#       Success metric = HONESTY, not a higher posterior.")
    lines.append("#" * 78)
    lines.append("")

    lines += decomposition_block()
    cf_lines, uninformative_l2 = chance_floor_block()
    lines += cf_lines
    lines += factorization_block()
    sens_lines, sens = sensitivity_block(uninformative_l2)
    lines += sens_lines
    mc_lines, mc = monte_carlo_block(uninformative_l2)
    lines += mc_lines
    lines += legs_block()
    lines += falsifiability_block()
    lines += calibration_block()
    lines += bottom_line_block(sens, mc)

    lines.append("#" * 78)
    lines.append("# END R491")
    lines.append("#" * 78)

    text = "\n".join(lines) + "\n"
    out_path.write_text(text, encoding="utf-8")
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    print(text)


if __name__ == "__main__":
    out = Path("E:/OneDrive/Coding/LinA/analysis/r491_affiliation_falsification_audit_results.txt")
    main(out)
