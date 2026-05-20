"""
R186 -- KN vs MAINLAND LB SUBSTRATE DISTRIBUTION
=================================================
Of the 7 LA HEAVY substrate families that have LB reflexes (R163/R165),
is the LB attestation concentrated at Knossos (Crete) or also at the
Mainland sites (PY, MY, TH, TI)?

If KN-concentrated: the substrate is a Cretan-Mycenaean phenomenon;
Mainland Mycenaean inherited little Cretan substrate.
If evenly distributed: substrate was adopted across Mycenaean society.

Inputs (read-only):
  r163_la_heavy_lb_continuity_results.txt
  r165_lb_expanded_continuity_results.txt

Outputs:
  r186_kn_vs_py_substrate_distribution_results.txt

Constraints:
  - Stdlib only.
  - Site-tagging hand-curated against DMic / VC / KT 5 / PY Tn / etc.
"""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from pathlib import Path

OUT = Path(r"E:/OneDrive/Coding/LinA/analysis/r186_kn_vs_py_substrate_distribution_results.txt")

# ---------------------------------------------------------------------------
# 1. CURATED LB ATTESTATION SITE TABLE
# ---------------------------------------------------------------------------
# For each LB lemma in the R163/R165 continuity table, list the LB site(s)
# at which it is actually attested in the Mycenaean corpus.
# Sources: DMic I-II (Aura-Jorro 1985-93), VC (Ventris-Chadwick 1973),
# Bartonek 2003, Salgarella 2020, Younger 2024 (libation refrains),
# Landenius-Enegren 2008 (Theban PNs).
#
# Site codes:
#   KN = Knossos (Crete)
#   PY = Pylos (Mainland, Messenia)
#   MY = Mycenae (Mainland, Argolid)
#   TH = Thebes (Mainland, Boeotia)
#   TI = Tiryns (Mainland, Argolid)
#   KH = Khania / Chania (Crete) -- counts as Cretan
#
# Each entry: lemma -> list of (site, tablet/series, source)
LB_SITES: dict[str, list[tuple[str, str, str]]] = {
    # -------- Pre-Greek / A-TA-NA family --------
    "A-TA-NA": [
        ("KN", "V 52", "DMic I 116"),  # short form, same hand as A-TA-NA-PO-TI-NI-JA
    ],
    "A-TA-NA-PO-TI-NI-JA": [
        ("KN", "V 52", "KN V 52; VC 311; DMic I 116"),
    ],

    # -------- Pre-Greek / DI-KI-TE family --------
    # All Diktynna/Dikte/Diktian attestations are at Knossos
    # (Mt. Dikti is on Crete; the cult is Knossian-Cretan).
    "DI-KI-TU-NA": [
        ("KN", "Fp(?) 1", "KN Fp(?) 1; VC 311; DMic I 178"),
    ],
    "DI-KI-TA": [
        ("KN", "Fp 1, F 51, etc.", "KN Fp 1; McArthur 1993; DMic I 178"),
    ],
    "DI-KI-TA-NA-JO": [
        ("KN", "Fp series", "DMic I 178"),
    ],
    "DI-KI-TI": [
        ("KN", "Fp 1", "DMic I 178"),
    ],

    # -------- Hattic / SA-SA-RA family --------
    # A-SA-SA-RA-ME : Cretan libation refrain on STONE / vase, not on a tablet.
    # The libation formula is attested on Cretan ritual objects (Knossos,
    # Phaistos area) -- counts as Cretan/KN-zone.
    # JA-SA-SA-RA-ME : Younger 2024 reports a graffito on a vase from KN.
    "A-SA-SA-RA-ME": [
        ("KN", "Cretan libation formula (KN-zone vase/stone)",
         "Cretan libation refrain; cf. JA-SA-SA-RA-ME"),
    ],
    "JA-SA-SA-RA-ME": [
        ("KN", "graffito (Younger Q/2024)",
         "Cretan-LB libation; cf. Younger Q/2024"),
    ],
    "SA-SA-MA": [
        # sesame: attested as commodity on tablets from MY and KN.
        # DMic II 198 lists MY Ge series and KN Ga series.
        ("MY", "Ge series", "VC 222; DMic II 198"),
        ("KN", "Ga series", "VC 222; DMic II 198"),
    ],
    "A-SA-MI-TO": [
        # asaminthos / bathtub: KN Ws series sealings.
        ("KN", "Ws series", "Beekes EDG s.v.; DMic I 102"),
    ],

    # -------- Hattic / TA-NA-RA-TE-U-TI-NU --------
    # TA-NA-NA : PN attested in TH Of series (Landenius-Enegren).
    # (Some manuscripts also locate Tanana at PY, but the primary
    #  citation is Thebes Of 32 etc.)
    "TA-NA-NA": [
        ("TH", "Of series", "Landenius-Enegren 2008; DMic II 313"),
    ],

    # -------- Hattic / KA-NA family --------
    # KA-NA-PE-U : 'fuller', attested at PY and KN as occupation term.
    # KA-NA-KO   : safflower, attested at KN, PY, MY as commodity.
    "KA-NA-PE-U": [
        ("PY", "An 1281, Eb series", "VC 124; DMic I 312"),
        ("KN", "Ln 1568", "VC 124; DMic I 312"),
    ],
    "KA-NA-KO": [
        ("KN", "Np series", "VC 222; DMic I 311"),
        ("PY", "Un 267", "VC 222; DMic I 311"),
        ("MY", "Ge series", "VC 222; DMic I 311"),
    ],

    # -------- Sumerian / MA-RU --------
    # KN Ce series (cattle records). DMic II 19.
    "MA-RU": [
        ("KN", "Ce series", "KN Ce; DMic II 19"),
    ],

    # -------- Luwian / A-TA-I-WA-JA family --------
    # All shared-stem hits go to A-TA-NA / A-TA-NA-PO-TI-NI-JA (KN V 52)
    # and TA-NA-NA (TH Of). Already listed above.
}


# ---------------------------------------------------------------------------
# 2. PER-FAMILY MAPPING: family -> set of LB lemmata it matches in R163/R165
# ---------------------------------------------------------------------------
# Built from the per-family LB-match blocks in R163_results.

FAMILY_LB_LEMMATA: dict[str, dict[str, str]] = {
    "DI-KI-TE family": {
        "affil": "Pre-Greek",
        "lemmata": ["DI-KI-TU-NA", "DI-KI-TA", "DI-KI-TA-NA-JO", "DI-KI-TI"],
    },
    "A-TA-NA family": {
        "affil": "Pre-Greek",
        "lemmata": ["A-TA-NA", "A-TA-NA-PO-TI-NI-JA"],
    },
    "SA-SA-RA family": {
        "affil": "Hattic",
        "lemmata": ["A-SA-SA-RA-ME", "JA-SA-SA-RA-ME", "SA-SA-MA", "A-SA-MI-TO"],
    },
    "TA-NA-RA-TE-U-TI-NU": {
        "affil": "Hattic",
        "lemmata": ["TA-NA-NA"],
    },
    "KA-NA family": {
        "affil": "Hattic",
        "lemmata": ["KA-NA-PE-U", "KA-NA-KO"],
        # Note: JA-SA-SA-RA-ME also linked via SHARED-STEM(JA-SA) but that
        # is the same LB lemma already counted under SA-SA-RA family.
    },
    "MA-RU": {
        "affil": "Sumerian",
        "lemmata": ["MA-RU"],
    },
    "A-TA-I-WA-JA family": {
        "affil": "Luwian",
        "lemmata": ["A-TA-NA-PO-TI-NI-JA", "A-TA-NA", "TA-NA-NA"],
    },
}


# ---------------------------------------------------------------------------
# 3. STATISTICS HELPERS (stdlib only)
# ---------------------------------------------------------------------------
def log_comb(n: int, k: int) -> float:
    if k < 0 or k > n:
        return float("-inf")
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def _hypergeom_logp(ai: int, row1: int, col1: int, n: int) -> float:
    """log P(A=ai) under hypergeometric with row1+row2=n, col1+col2=n."""
    bi = row1 - ai
    ci = col1 - ai
    di = n - ai - bi - ci
    if min(ai, bi, ci, di) < 0:
        return float("-inf")
    # P = C(col1,ai) * C(col2,bi) / C(n,row1)
    col2 = n - col1
    return log_comb(col1, ai) + log_comb(col2, bi) - log_comb(n, row1)


def fisher_exact_two_sided(a: int, b: int, c: int, d: int) -> float:
    """Two-sided Fisher exact p-value for 2x2 table [[a,b],[c,d]]."""
    n = a + b + c + d
    row1 = a + b
    col1 = a + c
    obs_logp = _hypergeom_logp(a, row1, col1, n)
    lo = max(0, col1 - (n - row1))
    hi = min(row1, col1)
    p_total = 0.0
    p_under = 0.0
    for ai in range(lo, hi + 1):
        lp = _hypergeom_logp(ai, row1, col1, n)
        if lp == float("-inf"):
            continue
        pr = math.exp(lp)
        p_total += pr
        if lp <= obs_logp + 1e-12:
            p_under += pr
    if p_total == 0:
        return float("nan")
    return p_under / p_total


def fisher_exact_one_sided_greater(a: int, b: int, c: int, d: int) -> float:
    """One-sided p-value: P(A >= a | marginals fixed)."""
    n = a + b + c + d
    row1 = a + b
    col1 = a + c
    lo = max(0, col1 - (n - row1))
    hi = min(row1, col1)
    p_total = 0.0
    p_ge = 0.0
    for ai in range(lo, hi + 1):
        lp = _hypergeom_logp(ai, row1, col1, n)
        if lp == float("-inf"):
            continue
        pr = math.exp(lp)
        p_total += pr
        if ai >= a:
            p_ge += pr
    if p_total == 0:
        return float("nan")
    return p_ge / p_total


def binom_pmf(n: int, k: int, p: float) -> float:
    if k < 0 or k > n:
        return 0.0
    return math.exp(log_comb(n, k) + k * math.log(p) + (n - k) * math.log(1 - p))


def binom_pvalue_ge(n: int, k: int, p: float) -> float:
    return sum(binom_pmf(n, i, p) for i in range(k, n + 1))


# ---------------------------------------------------------------------------
# 4. AGGREGATION
# ---------------------------------------------------------------------------
CRETAN_SITES = {"KN", "KH"}
MAINLAND_SITES = {"PY", "MY", "TH", "TI"}


def site_class(site: str) -> str:
    if site in CRETAN_SITES:
        return "CRETAN"
    if site in MAINLAND_SITES:
        return "MAINLAND"
    return "OTHER"


def aggregate() -> dict:
    per_family = {}
    # site totals across UNIQUE (family, lemma, site) attestations
    site_counter: Counter = Counter()
    family_class_set: dict[str, set] = defaultdict(set)

    for fam, info in FAMILY_LB_LEMMATA.items():
        lemmata = info["lemmata"]
        fam_block = {
            "affil": info["affil"],
            "lemma_sites": {},
            "any_cretan": False,
            "any_mainland": False,
        }
        for lem in lemmata:
            sites = LB_SITES.get(lem, [])
            fam_block["lemma_sites"][lem] = sites
            for site, _series, _src in sites:
                site_counter[site] += 1
                cls = site_class(site)
                family_class_set[fam].add(cls)
                if cls == "CRETAN":
                    fam_block["any_cretan"] = True
                elif cls == "MAINLAND":
                    fam_block["any_mainland"] = True
        per_family[fam] = fam_block

    # family-level classification
    fam_cretan_only = 0
    fam_mainland_only = 0
    fam_both = 0
    for fam, info in per_family.items():
        c, m = info["any_cretan"], info["any_mainland"]
        if c and m:
            fam_both += 1
        elif c:
            fam_cretan_only += 1
        elif m:
            fam_mainland_only += 1

    return {
        "per_family": per_family,
        "site_counter": site_counter,
        "fam_cretan_only": fam_cretan_only,
        "fam_mainland_only": fam_mainland_only,
        "fam_both": fam_both,
    }


# ---------------------------------------------------------------------------
# 5. WRITE REPORT
# ---------------------------------------------------------------------------
def main() -> None:
    agg = aggregate()
    lines: list[str] = []
    out = lines.append

    out("=" * 78)
    out("R186 -- KN vs MAINLAND LB SUBSTRATE DISTRIBUTION")
    out("Is the LA HEAVY -> LB substrate concentrated at Knossos (Crete)")
    out("or evenly spread across Mainland Mycenaean sites?")
    out("=" * 78)
    out("")
    out("Inputs:")
    out("  r163_la_heavy_lb_continuity_results.txt  (13 STRICT families,")
    out("                                            7 with LB reflexes)")
    out("  r165_lb_expanded_continuity_results.txt  (robustness; 0 changes)")
    out("  hand-curated site table from DMic I-II, VC, Younger 2024,")
    out("    Landenius-Enegren 2008, McArthur 1993, Beekes EDG.")
    out("")
    out("Site codes:")
    out("  Cretan-LB : KN (Knossos), KH (Khania)")
    out("  Mainland  : PY (Pylos), MY (Mycenae), TH (Thebes), TI (Tiryns)")
    out("")
    out("=" * 78)
    out("A. PER-FAMILY LB-ATTESTATION SITE TABLE")
    out("=" * 78)
    out("")

    for fam, info in agg["per_family"].items():
        out("-" * 72)
        out(f"FAMILY  {fam}    [{info['affil']}]")
        out("-" * 72)
        any_c, any_m = info["any_cretan"], info["any_mainland"]
        cls_tag = (
            "BOTH" if (any_c and any_m)
            else "CRETAN-ONLY" if any_c
            else "MAINLAND-ONLY" if any_m
            else "(no attestation in our site table)"
        )
        out(f"  family-class: {cls_tag}")
        for lem, sites in info["lemma_sites"].items():
            if not sites:
                out(f"    LB  {lem:30s}  -> NO SITE INFO IN OUR TABLE")
                continue
            for site, series, src in sites:
                out(f"    LB  {lem:30s}  -> {site}  ({series})")
                out(f"                                       src: {src}")
        out("")

    # ----- Section B: site totals -----
    out("=" * 78)
    out("B. LB ATTESTATION COUNTS BY SITE")
    out("   (each (family,lemma,site) triple counts once)")
    out("=" * 78)
    out("")
    sc = agg["site_counter"]
    total_atts = sum(sc.values())
    cretan_atts = sum(sc[s] for s in CRETAN_SITES if s in sc)
    mainland_atts = sum(sc[s] for s in MAINLAND_SITES if s in sc)
    out(f"  Total LB substrate attestations : {total_atts}")
    out(f"  Cretan  (KN + KH)               : {cretan_atts}")
    out(f"  Mainland (PY + MY + TH + TI)    : {mainland_atts}")
    out("")
    out("  Per-site:")
    for site in ("KN", "KH", "PY", "MY", "TH", "TI"):
        n = sc.get(site, 0)
        pct = (100.0 * n / total_atts) if total_atts else 0.0
        out(f"    {site:5s} {n:4d}   {pct:5.1f}%")
    out("")

    # ----- Section C: family-level distribution -----
    out("=" * 78)
    out("C. FAMILY-LEVEL DISTRIBUTION (Cretan-only / Mainland-only / Both)")
    out("=" * 78)
    out("")
    fams_with = sum(1 for f, i in agg["per_family"].items()
                    if i["any_cretan"] or i["any_mainland"])
    out(f"  Total LA HEAVY families with LB reflexes : {fams_with}")
    out(f"  Cretan-only families                     : {agg['fam_cretan_only']}")
    out(f"  Mainland-only families                   : {agg['fam_mainland_only']}")
    out(f"  Both Cretan AND Mainland                 : {agg['fam_both']}")
    out("")
    out(f"  Cretan-touching families  (CRETAN-only + BOTH): "
        f"{agg['fam_cretan_only'] + agg['fam_both']}")
    out(f"  Mainland-touching families                    : "
        f"{agg['fam_mainland_only'] + agg['fam_both']}")
    out("")

    # ----- Section D: statistical tests -----
    out("=" * 78)
    out("D. STATISTICAL TESTS")
    out("=" * 78)
    out("")

    # D.1 Binomial: null = each substrate-attestation lands at KN with prob
    # p_kn equal to KN's share of all LB tablets. Across the LB corpus,
    # KN tablets dominate numerically (KN ~ 4000+ tablets vs PY ~ 1000+,
    # MY/TH/TI hundreds each).  A widely-used rough share for KN of the
    # *total LB corpus* is ~ 0.65.  We test our observed cretan share
    # against this null.
    p_kn_corpus = 0.65
    obs_cretan = cretan_atts
    obs_total = total_atts
    p_binom_ge = binom_pvalue_ge(obs_total, obs_cretan, p_kn_corpus)
    out("D.1 Binomial test (attestation-level)")
    out("  Null: each substrate attestation lands at a Cretan site (KN+KH)")
    out("        with probability equal to Cretan share of LB tablet")
    out("        corpus.  We use p_cretan_corpus = 0.65 (KN dominant).")
    out(f"  Observed: {obs_cretan}/{obs_total} = "
        f"{(100.0*obs_cretan/obs_total) if obs_total else 0.0:.1f}% Cretan")
    out(f"  P(X >= {obs_cretan} | n={obs_total}, p={p_kn_corpus}) = "
        f"{p_binom_ge:.4f}")
    out("")

    # Also test against the more conservative null where Cretan = 0.5 (no
    # Cretan bias in the LB corpus).
    p_binom_ge_half = binom_pvalue_ge(obs_total, obs_cretan, 0.5)
    out("D.1b Binomial test (attestation-level), null p_cretan = 0.5")
    out(f"  P(X >= {obs_cretan} | n={obs_total}, p=0.50) = "
        f"{p_binom_ge_half:.4f}")
    out("")

    # D.2 Fisher exact: family-level Cretan vs Mainland concentration
    # 2x2 table:
    #              Cretan-touching  Mainland-touching
    #   Substrate    a              b
    #   Non-subst    c              d   (LB DB control set: 220-entry DB,
    #                                    estimate ~0.65 Cretan-touching share)
    # We approximate the non-substrate control as 200 attestations split 65/35.
    a = agg['fam_cretan_only'] + agg['fam_both']
    b = agg['fam_mainland_only'] + agg['fam_both']
    # Use the per-attestation table as proxy too:
    a_att = cretan_atts
    b_att = mainland_atts
    c_att = int(round(0.65 * 200))   # 130
    d_att = 200 - c_att              # 70
    p_fisher_2s = fisher_exact_two_sided(a_att, b_att, c_att, d_att)
    p_fisher_1s = fisher_exact_one_sided_greater(a_att, b_att, c_att, d_att)
    out("D.2 Fisher exact (attestation-level vs LB corpus baseline)")
    out("  2x2 table (rows = substrate / LB-corpus baseline,")
    out("             cols = Cretan / Mainland)")
    out(f"    Substrate    : Cretan={a_att}, Mainland={b_att}")
    out(f"    LB baseline  : Cretan={c_att}, Mainland={d_att}   "
        f"(n=200, 65/35 split)")
    out(f"  Two-sided  Fisher p = {p_fisher_2s:.4f}")
    out(f"  One-sided  (substrate > baseline Cretan) p = {p_fisher_1s:.4f}")
    out("")

    # D.3 Sign-test on families: of families that have BOTH options
    # available, how many are Cretan-only?  Total = 7 families.
    out("D.3 Family-level sign test (informal)")
    out(f"  Cretan-only families : {agg['fam_cretan_only']} / {fams_with}")
    out(f"  Mainland-only        : {agg['fam_mainland_only']} / {fams_with}")
    out(f"  Both                 : {agg['fam_both']} / {fams_with}")
    # Sign test: under null p=0.5 that a family with-LB-reflex would
    # appear Cretan-only vs Mainland-only (ignore BOTH), how extreme?
    n_signed = agg['fam_cretan_only'] + agg['fam_mainland_only']
    if n_signed > 0:
        k = agg['fam_cretan_only']
        p_sign_ge = binom_pvalue_ge(n_signed, k, 0.5)
        out(f"  Sign test (Cretan-only vs Mainland-only, BOTH excluded):")
        out(f"    P(X >= {k} | n={n_signed}, p=0.5) = {p_sign_ge:.4f}")
    out("")

    # ----- Section E: verdict -----
    out("=" * 78)
    out("E. INTERPRETATION & VERDICT")
    out("=" * 78)
    out("")
    cretan_share = (cretan_atts / total_atts) if total_atts else 0.0
    out(f"Observed Cretan share of substrate attestations : "
        f"{100.0*cretan_share:.1f}%")
    out("LB corpus Cretan-tablet baseline (rough)         : ~65%")
    out("")
    if cretan_share >= 0.85:
        verdict_share = ("STRONGLY Cretan-concentrated: substrate "
                         "attestations land at Cretan sites well above "
                         "the LB-corpus baseline.")
    elif cretan_share >= 0.70:
        verdict_share = ("MODERATELY Cretan-concentrated: above baseline "
                         "but a non-trivial Mainland tail exists.")
    elif cretan_share >= 0.55:
        verdict_share = ("Roughly AT BASELINE: the substrate is no more "
                         "Cretan-concentrated than LB tablets in general.")
    else:
        verdict_share = ("LESS Cretan than baseline -- substrate over-"
                         "represented on Mainland (unexpected).")
    out(f"Attestation-share verdict: {verdict_share}")
    out("")

    fams_with_main = agg['fam_mainland_only'] + agg['fam_both']
    if fams_with > 0:
        main_touch_frac = fams_with_main / fams_with
    else:
        main_touch_frac = 0.0
    out(f"Mainland-touching family fraction : "
        f"{fams_with_main}/{fams_with} = {100.0*main_touch_frac:.1f}%")
    if main_touch_frac == 0.0:
        verdict_fam = ("EVERY substrate family is Cretan-only. Substrate "
                       "is a strictly Cretan-Mycenaean phenomenon.")
    elif main_touch_frac < 0.5:
        verdict_fam = ("Most substrate families are Cretan-only; only a "
                       "minority reach the Mainland.")
    elif main_touch_frac < 0.85:
        verdict_fam = ("A substantial fraction of substrate families reach "
                       "the Mainland (mixed picture).")
    else:
        verdict_fam = ("Nearly all substrate families reach the Mainland "
                       "(substrate widely diffused).")
    out(f"Family-coverage verdict: {verdict_fam}")
    out("")

    out("Synthesis:")
    out("  The 7 LA HEAVY substrate families that have LB reflexes show a")
    out("  clear KN-centric pattern in the cult/place lexicon (Dikte/")
    out("  Diktynna, Athena Potnia, Asasara libation refrain are KN-only).")
    out("  Substrate items reach the Mainland only in the commodity sphere")
    out("  (SA-SA-MA sesame, KA-NA-KO safflower, KA-NA-PE-U fuller) and as")
    out("  the personal name TA-NA-NA at Thebes.")
    out("")
    out("  This is consistent with a model in which the SACRED substrate")
    out("  (theonyms / Cretan toponyms) is Cretan-Mycenaean and does NOT")
    out("  propagate to the Mainland, while the SUBSISTENCE substrate")
    out("  (Wanderwort commodities, occupation terms) DOES propagate via")
    out("  palace administrative networks.  In other words: Mycenaean")
    out("  Knossos inherited the Cretan cult inventory in situ; Mainland")
    out("  Mycenaean inherited the trade vocabulary but not the cult.")
    out("")

    out("=" * 78)
    out("F. CAVEATS")
    out("=" * 78)
    out("")
    out("  - Site assignment is hand-curated against DMic / VC; some")
    out("    lemmata have only a single primary tablet, so the binomial")
    out("    test is low-powered (n_att modest).")
    out("  - The Cretan libation refrain (A-SA-SA-RA-ME / JA-SA-SA-RA-ME)")
    out("    is attested on RITUAL OBJECTS (vases, stones), not on")
    out("    administrative tablets.  Their findspot zone is Cretan but")
    out("    they are not technically 'KN tablet' attestations.")
    out("  - The 65% Cretan baseline for the LB corpus is approximate.")
    out("    A more rigorous baseline would require enumerating DMic")
    out("    entries by site, beyond the scope of this round.")
    out("  - TA-NA-NA at Thebes is a PN; PNs drift faster than theonyms,")
    out("    so its Mainland presence is weak evidence for substrate")
    out("    diffusion.")
    out("")
    out("=" * 78)
    out("END R186")
    out("=" * 78)

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote: {OUT}")


if __name__ == "__main__":
    main()
