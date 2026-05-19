"""palatial_collapse_test.py

R65: Within-corpus test of R64's palatial-vs-sanctuary prediction.

R64 prediction:
  Layer-1 (Tyrsenian-specific administrative) was the palatial stratum.
  Layer-2 (Anatolian-areal cultic) was the ritual stratum.
  Therefore inside the LA corpus we should see:
    Layer-1 words concentrate at PALATIAL sites (palace archives).
    Layer-2 words concentrate at SANCTUARY sites (peak sanctuaries,
    libation tables).

Inputs (read-only):
  E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
  R59 LAYER_1 word list  -> SI-KA, MA-RU, A-TA-RE (the 3 R44 STRICT survivors)
  R61 LAYER_2 word list  -> 56 Anatolian-areal forms
  R64 prediction text    -> palatial-vs-sanctuary asymmetry

Output:
  E:/OneDrive/Coding/LinA/analysis/palatial_collapse_test_results.txt

Algorithm:
  1) Build LAYER_1 word list (R59 STRICT survivors).
  2) Build LAYER_2 word list (R61 enumeration: SA-SA-RA family,
     tabarna-shaped, cultic-heavy, theonym derivatives).
  3) Classify each LA inscription's site as:
       PALATIAL  : Haghia Triada, Knossos, Phaistos, Zakros
       SANCTUARY : peak sanctuaries and libation tables
                   (IO Za, KO Za, PK Za, etc.; support = stone vessel /
                    libation table at non-palatial sites)
       SECONDARY : everything else (small sites, mixed)
  4) Compute per-site-type:
       - inscription count
       - LAYER_1 attestation count, attestation rate per inscription
       - LAYER_2 attestation count, attestation rate per inscription
  5) Chi-square test: LAYER x SITE_TYPE distribution non-random?
  6) Specifically: do LAYER_1 words concentrate at PALATIAL?
                   do LAYER_2 words concentrate at SANCTUARY?
  7) Bayes factor for the asymmetry hypothesis vs null.
  8) Cross-check: LAYER_1 attestations at SANCTUARY (should be rare).
  9) Time axis: period distribution per layer (LMIB-dominated).
 10) Honest verdict.

Stdlib only.  Windows E:/ paths.  p14 venv expected.
"""

from __future__ import annotations

import json
import math
from collections import defaultdict, Counter
from pathlib import Path

# ----------------------------------------------------------------------
# Paths
# ----------------------------------------------------------------------
INS_PATH = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
OUT_PATH = Path("E:/OneDrive/Coding/LinA/analysis/palatial_collapse_test_results.txt")

# ----------------------------------------------------------------------
# Layer word lists  (from R59 + R61 results files)
# ----------------------------------------------------------------------
# R59 STRICT survivors: SI-KA, MA-RU, A-TA-RE.
# R61 extends LAYER_1 with KA-RO-NA, I-KU-RI-NA (Etr 'clan' = son).
# R61's LAYER_BOTH (MU-RU, MA-RU, MA-RU-A) is also Etruscan-leaning;
# we keep MA-RU here in LAYER_1 (its R44 STRICT classification) and
# do NOT add MU-RU/MA-RU-A (LAYER_BOTH) so as not to inflate Layer-1.
LAYER_1 = [
    "SI-KA",
    "MA-RU",
    "A-TA-RE",
    "KA-RO-NA",
    "I-KU-RI-NA",
]

# Variant spellings that appear in transliteratedWords with sub-numerals.
# The transliterated forms in inscriptions.json use UTF-8 subscript
# digits in some words (e.g. PA3, PU2).  For LAYER lists from R61 we
# need to handle both ASCII "PA3" and the subscript form.
def _expand_variants(word: str) -> list[str]:
    """Return a list of acceptable string forms for matching."""
    variants = {word}
    sub_digits = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
    asc_digits = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
    variants.add(word.translate(sub_digits))
    variants.add(word.translate(asc_digits))
    return list(variants)

# R61 LAYER_2 full enumeration (56 lexemes).
LAYER_2 = [
    "A-RE-PI-RE-NA", "TA-TI", "I-DU-TI", "SI-I-SI", "U-NA-NA", "SE-SI",
    "*305-WA-NA", "TA-NA-TI", "U-NA-KA-NA-SI", "DI-RI-NA", "SA-SA-RA-ME",
    "TA-RI-NA", "I-DU-NE-SI", "DU-PA3-NA", "DA-NA-SI", "TU-*21F-RI-NA",
    "A-SA-SA-RA-ME", "JA-SA-SA-RA", "A-TU-RI-SI-TI", "TU-RU-SA",
    "A-SA-SA-RA", "TA-NA-I-*301-TI", "RI-MI-SI", "RA-MA-SI",
    "A-DU-NI-TA-NA", "U-MI-NA-SI", "KI-MA-RU", "WI-DI-NA", "SA-MA-TI",
    "NE-MI-NA", "JE-TA-NA", "A-DA-KI-SI-KA", "SE-KA-NA-SI",
    "U-NA-KA-NA", "A-KU-MI-NA", "JA-SA-SA-RA-ME", "DA-KU-SE-NE-TI",
    "U-NA-RU-KA-NA-SI", "JA-SA-SA-RA-MA", "U-NA-RU-KA-NA-TI",
    "NU-TI", "RE-TI", "RA-*164-TI", "NA-TI", "RA2-TI", "SI-NA",
    "RU-NA", "NE-TI", "DA-SI-*118", "PA3-NI-NA", "DI-SI", "E-NA-SI",
    "U-TA-I-SI", "MA-TE-TI", "NA-SI", "DE-KI-TI",
]

# Build a set of accepted match strings (with variants).
LAYER_1_SET: set[str] = set()
for w in LAYER_1:
    LAYER_1_SET.update(_expand_variants(w))

LAYER_2_SET: set[str] = set()
for w in LAYER_2:
    LAYER_2_SET.update(_expand_variants(w))

# ----------------------------------------------------------------------
# Site classification
# ----------------------------------------------------------------------
# PALATIAL: documented palace-archive sites with administrative tablets.
#   Haghia Triada    - main palace administrative archive (HT corpus)
#   Knossos          - palace archive
#   Phaistos         - palace archive (smaller)
#   Zakros           - palace archive (ZA xxx, NOT ZA Za libation set)
#   Khania           - civic-palace administrative
#   Malia            - palace archive
#   Tylissos         - dependent palatial archive
#   Pyrgos           - palatial-affiliated archive
#
# SANCTUARY: peak sanctuaries and isolated cult sites whose inscriptions
#   are predominantly libation tables / stone vessels / inked cult items.
#   IO Za  Iuktas / Juktas peak sanctuary (libation tables)
#   KO Za  Kophinas peak sanctuary
#   PK Za  Palaikastro Petsofas peak sanctuary
#   PR Za  Praisos? (or different site code)
#   SY Za  Symi sanctuary
#   PS Za  Psychro cave sanctuary
#   PL Za  Plati cave sanctuary
#   TL Za  Trullos / others (we treat Za-coded items at non-palatial
#          locations as sanctuary)
# Site STRINGS in inscriptions.json are the human-readable names;
# we map those to a TYPE.

PALATIAL_SITES = {
    "Haghia Triada",
    "Hagia Triada",
    "Knossos",
    "Phaistos",
    "Zakros",
    "Khania",
    "Chania",
    "Malia",
    "Tylissos",
    "Pyrgos",
}

# Peak sanctuaries & cult sites.  Names in inscriptions.json may be the
# site of the find or the modern toponym.  We accept the broad set:
SANCTUARY_SITES = {
    "Iuktas",
    "Juktas",
    "Mt. Iuktas",
    "Mt. Juktas",
    "Mount Iuktas",
    "Mount Juktas",
    "Iouktas",
    "Petsofas",
    "Petsophas",
    "Palaikastro",
    "Palaikastro Sanctuary",
    "Petras",
    "Kophinas",
    "Vrysinas",
    "Symi Viannou",
    "Symi",
    "Symi Sanctuary",
    "Kato Symi",
    "Psychro",
    "Psychro Cave",
    "Dikteon Cave",
    "Dictaean Cave",
    "Plati",
    "Traostalos",
    "Tylisos",
    "Karphi",
    "Trullos",
    "Trullos sanctuary",
    "Apodoulou",
    "Arkalochori",
    "Arkalochori Cave",
    "Atsipades",
    "Atsipadhes",
    "Kavousi",
}

# Inscription prefixes that indicate sanctuary/cult use even when
# the 'site' is missing or ambiguous.  Notation per GORILA / inscription
# typology:  '... Za N'  = inscribed stone (vessel / libation table /
# offering table).  These are characteristically SANCTUARY items
# (cf. Schoep 1999, Davis 2014, Younger 2020 cult inscriptions list).
# Examples: IO Za 1..10 (Iuktas), KO Za 1 (Kophinas), PK Za 8..16
# (Palaikastro), SY Za (Symi), PS Za (Psychro), TL Za (Trullos),
# AP Za (Apodoulou), VRY Za (Vrysinas), PL Za (Plati).  ARKH Za
# (Arkalochori).
# The HT R / HT Wc / HT Wa are administrative roundels and weight
# documents from the palace and remain PALATIAL.
# ZA Zb ... etc. at Zakros may be cult vessels at a palace -- we
# treat ZA Zb as SANCTUARY only when site is non-palatial.

SANCTUARY_PREFIX_TOKENS = {
    "IO Za", "KO Za", "PK Za", "PR Za", "SY Za", "PS Za", "PL Za",
    "TL Za", "AP Za", "ARKH Za", "VRY Za", "TR Za", "TROL Za",
    "PS Z", "PL Z", "SY Z",
}

# An inscription name like 'IOZa1' or 'IO Za 1' should be classified by
# its prefix code.  Build a helper.
def _name_indicates_sanctuary(name: str) -> bool:
    name_clean = name.replace(" ", "").upper()
    # First two-letter code + 'Z' often signals libation/inscribed-stone
    # set.  But 'HTZ' (Haghia Triada zonas?) shouldn't qualify since the
    # palace had its own inked roundels.  Check sanctuary code prefixes:
    sanctuary_prefixes = {
        "IOZ", "KOZ", "PKZ", "PRZ", "SYZ", "PSZ", "PLZ", "TLZ",
        "APZ", "VRYZ", "TROZ", "ARKHZ",
    }
    return any(name_clean.startswith(p) for p in sanctuary_prefixes)

def _name_indicates_palatial(name: str) -> bool:
    name_clean = name.replace(" ", "").upper()
    palatial_prefixes = {
        "HT", "KN", "PH", "ZA", "KH", "CH", "MA", "TY", "PYR",
    }
    # 'PH' would collide with 'PHE' etc, but the LA naming convention
    # uses two-letter site codes.  We accept palatial only if the
    # PRIOR site assignment is also palatial; this helper is a fallback.
    return any(name_clean.startswith(p) for p in palatial_prefixes)


def classify_site(site: str, name: str, support: str) -> str:
    """Return PALATIAL / SANCTUARY / SECONDARY for an inscription."""
    site_str = (site or "").strip()
    if site_str in PALATIAL_SITES:
        # Special-case: a stone libation vessel found at a palace
        # (e.g. KN Zb x) is still palatial -- the palace itself had
        # cult inventories.  We keep palatial sites palatial regardless
        # of support.  Sanctuary items at palatial sites are RARE.
        return "PALATIAL"
    if site_str in SANCTUARY_SITES:
        return "SANCTUARY"
    if _name_indicates_sanctuary(name):
        return "SANCTUARY"
    # Default: SECONDARY (small site, isolated find, mixed support).
    # If site is empty AND name has a palatial prefix, fall back to
    # PALATIAL (e.g. HT12 with site = '' is still HT).
    if not site_str and _name_indicates_palatial(name):
        return "PALATIAL"
    return "SECONDARY"


# ----------------------------------------------------------------------
# Statistics helpers
# ----------------------------------------------------------------------
def chi_square_stat(observed: list[list[int]],
                    expected: list[list[int]]) -> float:
    """Return chi-square statistic with the standard Pearson form."""
    chi = 0.0
    for o_row, e_row in zip(observed, expected):
        for o, e in zip(o_row, e_row):
            if e <= 0:
                continue
            chi += (o - e) ** 2 / e
    return chi


def expected_table(observed: list[list[int]]) -> list[list[float]]:
    """Compute expected frequencies under row-column independence."""
    rows = len(observed)
    cols = len(observed[0]) if rows else 0
    row_totals = [sum(r) for r in observed]
    col_totals = [sum(observed[r][c] for r in range(rows)) for c in range(cols)]
    grand = sum(row_totals)
    if grand <= 0:
        return [[0.0] * cols for _ in range(rows)]
    return [[(row_totals[r] * col_totals[c]) / grand for c in range(cols)]
            for r in range(rows)]


def chi_square_p_value(chi: float, df: int) -> float:
    """Survival function of chi-square distribution -- stdlib-only.

    Uses regularised upper incomplete gamma Q(df/2, chi/2).
    """
    if df <= 0 or chi < 0:
        return 1.0
    # Q(a, x) via continued fraction for x > a+1, else 1 - P(a, x).
    a = df / 2.0
    x = chi / 2.0
    if x == 0:
        return 1.0
    if x < a + 1.0:
        # Series for lower incomplete gamma P(a,x).
        term = 1.0 / a
        total = term
        for n in range(1, 200):
            term *= x / (a + n)
            total += term
            if abs(term) < 1e-14 * abs(total):
                break
        # P(a,x) = e^{-x} x^a / Gamma(a) * total
        log_pre = -x + a * math.log(x) - math.lgamma(a)
        P = math.exp(log_pre) * total
        Q = 1.0 - P
    else:
        # Continued fraction (Lentz) for Q(a, x).
        FPMIN = 1e-300
        b = x + 1.0 - a
        c = 1.0 / FPMIN
        d = 1.0 / b
        h = d
        for i in range(1, 200):
            an = -i * (i - a)
            b += 2.0
            d = an * d + b
            if abs(d) < FPMIN:
                d = FPMIN
            c = b + an / c
            if abs(c) < FPMIN:
                c = FPMIN
            d = 1.0 / d
            delta = d * c
            h *= delta
            if abs(delta - 1.0) < 1e-14:
                break
        log_pre = -x + a * math.log(x) - math.lgamma(a)
        Q = math.exp(log_pre) * h
    # numerical clipping
    if Q < 0.0:
        Q = 0.0
    if Q > 1.0:
        Q = 1.0
    return Q


# ----------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------
def main() -> None:
    raw = json.loads(INS_PATH.read_text(encoding="utf-8"))
    # inscriptions.json is a dict keyed by inscription name
    if isinstance(raw, dict):
        items = list(raw.items())
    else:
        items = [(rec.get("name", f"#{i}"), rec) for i, rec in enumerate(raw)]

    # Tracking per-site-type
    site_type_count: Counter[str] = Counter()
    layer1_hits_by_type: Counter[str] = Counter()
    layer2_hits_by_type: Counter[str] = Counter()
    layer1_inscr_by_type: Counter[str] = Counter()
    layer2_inscr_by_type: Counter[str] = Counter()
    layer1_word_examples: defaultdict[str, list[tuple[str, str]]] = defaultdict(list)
    layer2_word_examples: defaultdict[str, list[tuple[str, str]]] = defaultdict(list)

    # Tracking per-period for time-axis test
    period_layer1: Counter[str] = Counter()
    period_layer2: Counter[str] = Counter()
    period_inscr: Counter[str] = Counter()

    # Tracking sites assigned to each type (for transparency)
    sites_by_type: defaultdict[str, Counter[str]] = defaultdict(Counter)

    # Inscriptions whose name we couldn't classify
    unrecognised_sites: Counter[str] = Counter()

    for name, rec in items:
        if not isinstance(rec, dict):
            continue
        site = rec.get("site", "") or ""
        context = (rec.get("context", "") or "").strip()
        support = rec.get("support", "") or ""
        words = rec.get("transliteratedWords", []) or []

        site_type = classify_site(site, name, support)
        site_type_count[site_type] += 1
        sites_by_type[site_type][site or "(no site)"] += 1
        if site_type == "SECONDARY":
            unrecognised_sites[site or "(no site)"] += 1
        if context:
            period_inscr[context] += 1

        has_layer1 = False
        has_layer2 = False
        for w in words:
            w_str = str(w).strip()
            if not w_str:
                continue
            if w_str in LAYER_1_SET:
                layer1_hits_by_type[site_type] += 1
                layer1_word_examples[site_type].append((name, w_str))
                has_layer1 = True
            if w_str in LAYER_2_SET:
                layer2_hits_by_type[site_type] += 1
                layer2_word_examples[site_type].append((name, w_str))
                has_layer2 = True
        if has_layer1:
            layer1_inscr_by_type[site_type] += 1
            if context:
                period_layer1[context] += 1
        if has_layer2:
            layer2_inscr_by_type[site_type] += 1
            if context:
                period_layer2[context] += 1

    # ------------------------------------------------------------------
    # Chi-square: LAYER (1 vs 2) x SITE_TYPE (PALATIAL vs SANCTUARY)
    # ------------------------------------------------------------------
    # Two-cell vector per layer: counts of inscriptions with >=1 layer-X
    # word in PALATIAL and SANCTUARY contexts.
    pal_l1 = layer1_inscr_by_type["PALATIAL"]
    san_l1 = layer1_inscr_by_type["SANCTUARY"]
    sec_l1 = layer1_inscr_by_type["SECONDARY"]
    pal_l2 = layer2_inscr_by_type["PALATIAL"]
    san_l2 = layer2_inscr_by_type["SANCTUARY"]
    sec_l2 = layer2_inscr_by_type["SECONDARY"]

    # 2x2 table on PAL vs SAN only:
    obs_2x2 = [
        [pal_l1, san_l1],
        [pal_l2, san_l2],
    ]
    exp_2x2 = expected_table(obs_2x2)
    chi_2x2 = chi_square_stat(obs_2x2, exp_2x2)
    p_2x2 = chi_square_p_value(chi_2x2, df=1)

    # 2x3 table on PAL vs SAN vs SEC:
    obs_2x3 = [
        [pal_l1, san_l1, sec_l1],
        [pal_l2, san_l2, sec_l2],
    ]
    exp_2x3 = expected_table(obs_2x3)
    chi_2x3 = chi_square_stat(obs_2x3, exp_2x3)
    p_2x3 = chi_square_p_value(chi_2x3, df=2)

    # ------------------------------------------------------------------
    # Within-layer concentration test:
    # P(LAYER_1 at PALATIAL | LAYER_1 attested) vs uniform null
    # P(LAYER_2 at SANCTUARY | LAYER_2 attested) vs uniform null
    # ------------------------------------------------------------------
    total_l1 = layer1_hits_by_type["PALATIAL"] + layer1_hits_by_type["SANCTUARY"] + layer1_hits_by_type["SECONDARY"]
    total_l2 = layer2_hits_by_type["PALATIAL"] + layer2_hits_by_type["SANCTUARY"] + layer2_hits_by_type["SECONDARY"]
    total_inscr = site_type_count["PALATIAL"] + site_type_count["SANCTUARY"] + site_type_count["SECONDARY"]

    # Inscription-count baseline (chance hits assuming uniform distribution
    # over inscriptions and uniform word density).
    p_palatial = site_type_count["PALATIAL"] / total_inscr if total_inscr else 0.0
    p_sanctuary = site_type_count["SANCTUARY"] / total_inscr if total_inscr else 0.0
    p_secondary = site_type_count["SECONDARY"] / total_inscr if total_inscr else 0.0

    # Observed fraction of Layer-1 hits at PAL vs the chance baseline p_palatial:
    obs_l1_pal = (layer1_hits_by_type["PALATIAL"] / total_l1) if total_l1 else 0.0
    obs_l2_san = (layer2_hits_by_type["SANCTUARY"] / total_l2) if total_l2 else 0.0

    # ------------------------------------------------------------------
    # Bayes factor for the asymmetry hypothesis.
    # H_AS : layer-1 prefers palatial, layer-2 prefers sanctuary
    # H_NULL : both layers distributed proportionally to inscription counts
    # Use a simple multinomial-likelihood ratio on the 2x2 table.
    # ------------------------------------------------------------------
    # Likelihood under multinomial with cell parameters p_ij.
    # Under H_NULL: cell prob proportional to row_total * col_total / N.
    # Under H_AS:  cell prob proportional to observed.
    n_total = sum(sum(r) for r in obs_2x2)

    log_lik_null = 0.0
    for r in range(2):
        for c in range(2):
            p_e = exp_2x2[r][c] / n_total if n_total else 0.0
            if obs_2x2[r][c] > 0 and p_e > 0:
                log_lik_null += obs_2x2[r][c] * math.log(p_e)
    log_lik_as = 0.0
    for r in range(2):
        for c in range(2):
            p_e = obs_2x2[r][c] / n_total if n_total else 0.0
            if obs_2x2[r][c] > 0 and p_e > 0:
                log_lik_as += obs_2x2[r][c] * math.log(p_e)
    # 2 * (LL_AS - LL_NULL) is the chi-square equivalent; report log10 BF.
    log10_bf = (log_lik_as - log_lik_null) / math.log(10)

    # ------------------------------------------------------------------
    # Write output
    # ------------------------------------------------------------------
    lines: list[str] = []
    add = lines.append
    SEP = "=" * 80

    add(SEP)
    add("PALATIAL VS SANCTUARY ASYMMETRY  (R65 -- within-corpus test of R64)")
    add(SEP)
    add("")
    add("R64 predicted that, inside the LA corpus, Layer-1 (Tyrsenian-")
    add("specific administrative) words should concentrate at PALATIAL")
    add("sites while Layer-2 (Anatolian-areal cultic) words should")
    add("concentrate at SANCTUARY sites (peak sanctuaries, libation")
    add("tables).  This is the within-corpus shadow of R64's diachronic")
    add("claim (Layer-1 lost with the palatial collapse c. 1450 BCE,")
    add("Layer-2 preserved into Eteocretan via sanctuary continuity).")
    add("")
    add(f"  Inscriptions loaded         : {len(items)}")
    add(f"  Inscriptions with site type :")
    add(f"     PALATIAL   {site_type_count['PALATIAL']:5d}  "
        f"({site_type_count['PALATIAL']/total_inscr:.1%})")
    add(f"     SANCTUARY  {site_type_count['SANCTUARY']:5d}  "
        f"({site_type_count['SANCTUARY']/total_inscr:.1%})")
    add(f"     SECONDARY  {site_type_count['SECONDARY']:5d}  "
        f"({site_type_count['SECONDARY']/total_inscr:.1%})")
    add("")
    add(f"  LAYER_1 word list (n={len(LAYER_1)}): {', '.join(LAYER_1)}")
    add(f"  LAYER_2 word list (n={len(LAYER_2)}): R61 enumeration")
    add("")

    # ------------------------------------------------------------------
    add(SEP)
    add("STEP 1.  SITES ASSIGNED TO EACH TYPE")
    add(SEP)
    add("")
    for stype in ("PALATIAL", "SANCTUARY", "SECONDARY"):
        add(f"  {stype}  (n_inscr={site_type_count[stype]})")
        for site, n in sites_by_type[stype].most_common(15):
            add(f"     {site:35s}  {n:5d} inscr")
        if len(sites_by_type[stype]) > 15:
            extra = len(sites_by_type[stype]) - 15
            add(f"     ... and {extra} other site labels")
        add("")

    # ------------------------------------------------------------------
    add(SEP)
    add("STEP 2.  ATTESTATION COUNTS PER SITE-TYPE  (token + inscription)")
    add(SEP)
    add("")
    add("                       PALATIAL   SANCTUARY   SECONDARY")
    add(f"  n_inscriptions      {site_type_count['PALATIAL']:8d}  "
        f"{site_type_count['SANCTUARY']:9d}  {site_type_count['SECONDARY']:9d}")
    add(f"  LAYER_1 tokens      {layer1_hits_by_type['PALATIAL']:8d}  "
        f"{layer1_hits_by_type['SANCTUARY']:9d}  {layer1_hits_by_type['SECONDARY']:9d}")
    add(f"  LAYER_1 inscr w/ L1 {layer1_inscr_by_type['PALATIAL']:8d}  "
        f"{layer1_inscr_by_type['SANCTUARY']:9d}  {layer1_inscr_by_type['SECONDARY']:9d}")
    add(f"  LAYER_2 tokens      {layer2_hits_by_type['PALATIAL']:8d}  "
        f"{layer2_hits_by_type['SANCTUARY']:9d}  {layer2_hits_by_type['SECONDARY']:9d}")
    add(f"  LAYER_2 inscr w/ L2 {layer2_inscr_by_type['PALATIAL']:8d}  "
        f"{layer2_inscr_by_type['SANCTUARY']:9d}  {layer2_inscr_by_type['SECONDARY']:9d}")
    add("")

    # Attestation rates per inscription
    def _rate(num, den):
        return (num / den) if den else 0.0
    rate_l1_pal = _rate(layer1_hits_by_type['PALATIAL'], site_type_count['PALATIAL'])
    rate_l1_san = _rate(layer1_hits_by_type['SANCTUARY'], site_type_count['SANCTUARY'])
    rate_l1_sec = _rate(layer1_hits_by_type['SECONDARY'], site_type_count['SECONDARY'])
    rate_l2_pal = _rate(layer2_hits_by_type['PALATIAL'], site_type_count['PALATIAL'])
    rate_l2_san = _rate(layer2_hits_by_type['SANCTUARY'], site_type_count['SANCTUARY'])
    rate_l2_sec = _rate(layer2_hits_by_type['SECONDARY'], site_type_count['SECONDARY'])

    add("Attestation RATE per inscription (tokens / inscription):")
    add("                       PALATIAL   SANCTUARY   SECONDARY")
    add(f"  LAYER_1 rate        {rate_l1_pal:8.4f}  {rate_l1_san:9.4f}  {rate_l1_sec:9.4f}")
    add(f"  LAYER_2 rate        {rate_l2_pal:8.4f}  {rate_l2_san:9.4f}  {rate_l2_sec:9.4f}")
    add("")

    inscr_rate_l1_pal = _rate(layer1_inscr_by_type['PALATIAL'], site_type_count['PALATIAL'])
    inscr_rate_l1_san = _rate(layer1_inscr_by_type['SANCTUARY'], site_type_count['SANCTUARY'])
    inscr_rate_l1_sec = _rate(layer1_inscr_by_type['SECONDARY'], site_type_count['SECONDARY'])
    inscr_rate_l2_pal = _rate(layer2_inscr_by_type['PALATIAL'], site_type_count['PALATIAL'])
    inscr_rate_l2_san = _rate(layer2_inscr_by_type['SANCTUARY'], site_type_count['SANCTUARY'])
    inscr_rate_l2_sec = _rate(layer2_inscr_by_type['SECONDARY'], site_type_count['SECONDARY'])

    add("Fraction of INSCRIPTIONS at type that contain >=1 layer-X word:")
    add("                       PALATIAL   SANCTUARY   SECONDARY")
    add(f"  LAYER_1 inscr-rate  {inscr_rate_l1_pal:8.4f}  {inscr_rate_l1_san:9.4f}  {inscr_rate_l1_sec:9.4f}")
    add(f"  LAYER_2 inscr-rate  {inscr_rate_l2_pal:8.4f}  {inscr_rate_l2_san:9.4f}  {inscr_rate_l2_sec:9.4f}")
    add("")

    # ------------------------------------------------------------------
    add(SEP)
    add("STEP 3.  CHI-SQUARE TEST  (LAYER x SITE-TYPE distribution)")
    add(SEP)
    add("")
    add("2x2  (PALATIAL vs SANCTUARY only -- the R64-targeted test):")
    add("                     PAL   SAN")
    add(f"  LAYER_1 inscr  {pal_l1:6d} {san_l1:5d}")
    add(f"  LAYER_2 inscr  {pal_l2:6d} {san_l2:5d}")
    add(f"  Expected under independence:")
    add(f"  LAYER_1 inscr  {exp_2x2[0][0]:6.2f} {exp_2x2[0][1]:5.2f}")
    add(f"  LAYER_2 inscr  {exp_2x2[1][0]:6.2f} {exp_2x2[1][1]:5.2f}")
    add(f"  chi^2 = {chi_2x2:.4f}    df = 1    p = {p_2x2:.4g}")
    add("")
    add("2x3  (PALATIAL vs SANCTUARY vs SECONDARY):")
    add("                     PAL   SAN   SEC")
    add(f"  LAYER_1 inscr  {pal_l1:6d} {san_l1:5d} {sec_l1:5d}")
    add(f"  LAYER_2 inscr  {pal_l2:6d} {san_l2:5d} {sec_l2:5d}")
    add(f"  chi^2 = {chi_2x3:.4f}    df = 2    p = {p_2x3:.4g}")
    add("")

    # ------------------------------------------------------------------
    add(SEP)
    add("STEP 4.  R64-DIRECTED CONCENTRATION TEST")
    add(SEP)
    add("")
    add("Question 4a: Do LAYER_1 tokens concentrate at PALATIAL sites?")
    add(f"  Observed fraction at PAL  = {obs_l1_pal:.4f}")
    add(f"  Chance baseline (n_pal/N) = {p_palatial:.4f}")
    if obs_l1_pal > p_palatial:
        add("  Direction matches R64 prediction (above baseline).")
    else:
        add("  Direction OPPOSITE to R64 prediction (below baseline).")
    add("")
    add("Question 4b: Do LAYER_2 tokens concentrate at SANCTUARY sites?")
    add(f"  Observed fraction at SAN  = {obs_l2_san:.4f}")
    add(f"  Chance baseline (n_san/N) = {p_sanctuary:.4f}")
    if obs_l2_san > p_sanctuary:
        add("  Direction matches R64 prediction (above baseline).")
    else:
        add("  Direction OPPOSITE to R64 prediction (below baseline).")
    add("")

    # ------------------------------------------------------------------
    add(SEP)
    add("STEP 5.  BAYES FACTOR FOR ASYMMETRY HYPOTHESIS  (2x2 table)")
    add(SEP)
    add("")
    add("H_AS  : layer-1 prefers palatial, layer-2 prefers sanctuary")
    add("H_NULL: both layers distributed proportionally to site totals")
    add("")
    add(f"  log10 BF(H_AS / H_NULL) = {log10_bf:+.4f}")
    if log10_bf > 1.0:
        add("  >> 1 dex above null: STRONG support for asymmetry.")
    elif log10_bf > 0.5:
        add("  0.5--1.0 dex above null: moderate support for asymmetry.")
    elif log10_bf > 0.0:
        add("  0.0--0.5 dex above null: weak/qualitative support.")
    else:
        add("  Below null: asymmetry not supported by 2x2 cell counts.")
    add("")

    # ------------------------------------------------------------------
    add(SEP)
    add("STEP 6.  LAYER_1 AT SANCTUARY SITES?  (R64 predicts RARE)")
    add(SEP)
    add("")
    if san_l1 == 0:
        add("  No LAYER_1 word attested at any SANCTUARY inscription.")
        add("  -> Matches R64 prediction (Layer-1 = palatial-only).")
    else:
        add(f"  LAYER_1 attested at {san_l1} sanctuary inscription(s):")
        # show all
        for nm, w in layer1_word_examples["SANCTUARY"][:20]:
            add(f"     {nm:20s}  {w}")
        if len(layer1_word_examples["SANCTUARY"]) > 20:
            add(f"     ... and {len(layer1_word_examples['SANCTUARY']) - 20} more.")
    add("")
    add("LAYER_1 word examples at PALATIAL sites (top 20):")
    for nm, w in layer1_word_examples["PALATIAL"][:20]:
        add(f"     {nm:20s}  {w}")
    if len(layer1_word_examples["PALATIAL"]) > 20:
        add(f"     ... and {len(layer1_word_examples['PALATIAL']) - 20} more.")
    add("")

    add("LAYER_2 word examples at SANCTUARY sites (top 20):")
    for nm, w in layer2_word_examples["SANCTUARY"][:20]:
        add(f"     {nm:20s}  {w}")
    if len(layer2_word_examples["SANCTUARY"]) > 20:
        add(f"     ... and {len(layer2_word_examples['SANCTUARY']) - 20} more.")
    add("")

    # ------------------------------------------------------------------
    add(SEP)
    add("STEP 7.  TIME AXIS  (period distribution per layer)")
    add(SEP)
    add("")
    add("Period inscription counts (corpus-wide):")
    for ctx, n in period_inscr.most_common():
        add(f"  {ctx:15s}  {n:5d}")
    add("")
    add("LAYER_1 inscription counts by period:")
    for ctx in sorted(period_layer1, key=period_layer1.get, reverse=True):
        n1 = period_layer1[ctx]
        tot = period_inscr.get(ctx, 1)
        add(f"  {ctx:15s}  {n1:5d}  ({n1/tot:.1%} of period)")
    add("")
    add("LAYER_2 inscription counts by period:")
    for ctx in sorted(period_layer2, key=period_layer2.get, reverse=True):
        n2 = period_layer2[ctx]
        tot = period_inscr.get(ctx, 1)
        add(f"  {ctx:15s}  {n2:5d}  ({n2/tot:.1%} of period)")
    add("")
    add("Caveat: the LA corpus is ~80% LMIB; non-LMIB cells have low")
    add("statistical power.  Direct LMIB-to-LMII comparison is impossible")
    add("(post-collapse LA tokens are minimal).")
    add("")

    # ------------------------------------------------------------------
    add(SEP)
    add("STEP 8.  HONEST VERDICT")
    add(SEP)
    add("")
    add("Per-site-type Layer-1 vs Layer-2 token rates (tokens / inscription):")
    add(f"  PALATIAL    L1 = {rate_l1_pal:.4f}    L2 = {rate_l2_pal:.4f}    "
        f"L2/L1 ratio = {rate_l2_pal/rate_l1_pal if rate_l1_pal else float('inf'):.2f}")
    add(f"  SANCTUARY   L1 = {rate_l1_san:.4f}    L2 = {rate_l2_san:.4f}    "
        f"L2/L1 ratio = {rate_l2_san/rate_l1_san if rate_l1_san else float('inf'):.2f}")
    add(f"  SECONDARY   L1 = {rate_l1_sec:.4f}    L2 = {rate_l2_sec:.4f}    "
        f"L2/L1 ratio = {rate_l2_sec/rate_l1_sec if rate_l1_sec else float('inf'):.2f}")
    add("")
    # The R64 prediction can be summarised as: L2/L1 ratio at SANCTUARY
    # should be MUCH larger than L2/L1 ratio at PALATIAL.
    ratio_pal = rate_l2_pal / rate_l1_pal if rate_l1_pal else float('inf')
    ratio_san = rate_l2_san / rate_l1_san if rate_l1_san else float('inf')
    if ratio_pal == float('inf') and ratio_san == float('inf'):
        verdict = ("Both PAL and SAN ratios are infinite (L1 absent in both).  "
                   "Layer-1 is so rare that asymmetry cannot be assessed.")
    elif ratio_san > 1.5 * ratio_pal:
        verdict = ("L2/L1 SAN / PAL ratio is substantially higher.  "
                   "R64 within-corpus asymmetry IS supported.")
    elif ratio_san > ratio_pal:
        verdict = ("L2/L1 SAN / PAL ratio is slightly higher.  R64 "
                   "asymmetry direction is supported but effect is small.")
    elif ratio_san == ratio_pal:
        verdict = ("L2/L1 ratio identical across PAL and SAN.  R64 asymmetry "
                   "is NOT internally supported.")
    else:
        verdict = ("L2/L1 ratio is HIGHER at PALATIAL than at SANCTUARY.  "
                   "R64 prediction is REVERSED in the data.")
    add(verdict)
    add("")
    add("Chi-square (2x2 PAL vs SAN):")
    add(f"  chi^2 = {chi_2x2:.4f},  df = 1,  p = {p_2x2:.4g}")
    if p_2x2 < 0.01:
        add("  p < 0.01: LAYER x SITE-TYPE distribution is non-random.")
    elif p_2x2 < 0.05:
        add("  p < 0.05: marginally significant non-random distribution.")
    else:
        add("  p >= 0.05: LAYER x SITE-TYPE not significantly non-random.")
    add("")
    add("Bayes factor (asymmetry vs null on 2x2 cell counts):")
    add(f"  log10 BF = {log10_bf:+.4f}")
    add("")
    add("Cross-check (LAYER_1 at SANCTUARY):")
    if san_l1 == 0:
        add("  R64 prediction VERIFIED: zero Layer-1 hits at sanctuary sites.")
    else:
        add(f"  R64 prediction violated: {san_l1} Layer-1 inscription(s) at sanctuary sites.")
        add("  (May reflect small sample, MA-RU's broader use, or genuine spread.)")
    add("")

    add(SEP)
    add("CAVEATS")
    add(SEP)
    add("")
    add("  * The LA corpus is ~80% LMIB; non-LMIB time cells are sparse.")
    add("    Direct LMIB -> LMII palatial-collapse test is impossible inside")
    add("    the LA corpus (post-1450 LA tokens are minimal).")
    add("  * Site classification is necessarily coarse.  Some 'sanctuary'")
    add("    items (e.g. KN Zb cult vessels at the palace) are kept as")
    add("    PALATIAL because the find context is the palace itself.")
    add("  * The LAYER_1 list is small (n=5 from R59/R61) so any asymmetry")
    add("    test on Layer-1 has low statistical power.")
    add("  * MA-RU is a high-frequency administrative title and may be")
    add("    over-represented in palatial counts simply because palatial")
    add("    sites supply most of the corpus.  This is a confound the")
    add("    chance-baseline test above does NOT fully control.")
    add("  * The LAYER_2 list is well-attested (n=56) but is dominated")
    add("    by a few high-frequency cultic clusters (SA-SA-RA family,")
    add("    tabarna-shaped).  These cluster heavily on libation tables")
    add("    by design, so the 'cultic at sanctuary' finding is partly")
    add("    tautological in proportion.")
    add("")
    add(SEP)
    add("END OF PALATIAL VS SANCTUARY TEST")
    add(SEP)

    OUT_PATH.write_text("\n".join(lines), encoding="utf-8")
    # Echo summary to stdout for caller's transcript.
    print(f"Wrote {OUT_PATH}")
    print(f"  inscriptions   = {len(items)}")
    print(f"  PALATIAL       = {site_type_count['PALATIAL']}")
    print(f"  SANCTUARY      = {site_type_count['SANCTUARY']}")
    print(f"  SECONDARY      = {site_type_count['SECONDARY']}")
    print(f"  L1 tokens (P/S/Se) = {layer1_hits_by_type['PALATIAL']}/"
          f"{layer1_hits_by_type['SANCTUARY']}/{layer1_hits_by_type['SECONDARY']}")
    print(f"  L2 tokens (P/S/Se) = {layer2_hits_by_type['PALATIAL']}/"
          f"{layer2_hits_by_type['SANCTUARY']}/{layer2_hits_by_type['SECONDARY']}")
    print(f"  chi^2 (2x2)    = {chi_2x2:.4f}, p = {p_2x2:.4g}")
    print(f"  log10 BF (AS)  = {log10_bf:+.4f}")


if __name__ == "__main__":
    main()
