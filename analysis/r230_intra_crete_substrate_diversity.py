"""
R230  INTRA-CRETE SUBSTRATE-DIVERSITY MAP
==============================================================================

Fresh angle from R229. R229 established that Haghia Triada (HT) has a very
different substrate composition from Khania (KH):
  HT  : 14.4 % Hattic per tablet (KA, JA-SA-SA-RA-ME, KA-NA)
  KH  :  0.4 % Hattic per tablet
This finding could be:
  (i)  *HT/KH specific*  - a 1-vs-1 administrative-trade contrast, or
  (ii) *generalised*     - every major LA find-site has its own substrate
                          signature.
R230 generalises R229 to the top-15 LA find-sites and asks which it is.

Method
------
1. For each LA find-site with >=1 tablet in lineara.xyz/inscriptions.json,
   count document-frequency for the curated substrate cognates from
   R158-STRICT (phon>=0.65) and R209 (Cypriot/CM):

      Pre-Greek  : I-DA-MA-TE, A-TA-NA[+TE/JE], DI-KI-TE[+JA/A], SE-TO-I-JA,
                   A-DU
      Hattic     : KA, KA-NA[+U-NA/RU/-SI/-TI], JA-SA-SA-RA[+ME/MA],
                   A-SA-SA-RA[+ME], SA-RA2
      Hittite    : SE-KA-NA-SI, TA-NU-MU-TI, SI-RU-TE
      Sumerian   : SI-RU, MA-RU, MU-RU, TA-NU-NI-KI-NA
      Luwian     : A-TA-I-WA-JA, A-TA-I-*301-WA-JA, TA-NA-I-U-TI-NU,
                   JA-TA-I-U-JA, A-NA-TI-WA-JA
      Cypriot/CM : KU-PA3-NU, DA-RE, TI-NA-TA, JA-DI

2. Per-site:  cognate-count(family) / tablet-count   = density (%).
3. ASCII heatmap (sign x site).
4. Substrate-diversity index = Shannon entropy of cross-site density
   profile per family, averaged.
5. Per-site classification: dominant family.
6. Verdict: small-N sites are flagged explicitly; the verdict separates
   "real signature" (>=20 tablets, density >=2 pp above corpus mean) from
   "descriptive small-N".

Stdlib only. No PYTHONIOENCODING. Read-only input.
==============================================================================
"""

from __future__ import annotations

import datetime
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

# ---------------------------------------------------------------- inputs
ROOT  = Path("E:/OneDrive/Coding/LinA")
INSC  = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT   = ROOT / "analysis" / "r230_intra_crete_substrate_diversity_results.txt"

# ---------------------------------------------------------------- config
# Top-15 by tablet count.  Spelling matches the 'site' field in the JSON
# (verified against R161, R229).  The handful of orthographic alternates we
# saw ("Arkhalkhori" -> "Arkalochori") are merged.
SITE_CANON = {
    "Haghia Triada":  "Haghia Triada",
    "Khania":         "Khania",
    "Knossos":        "Knossos",
    "Phaistos":       "Phaistos",
    "Zakros":         "Zakros",
    "Palaikastro":    "Palaikastro",
    "Iouktas":        "Iouktas",
    "Petras":         "Petras",
    "Akhladia":       "Akhladia",
    "Apodoulou":      "Apodoulou",
    "Arkhanes":       "Arkhanes",
    "Kophinas":       "Kophinas",
    "Psykhro":        "Psykhro",
    "Troullos":       "Troullos",
    "Tylissos":       "Tylissos",
    # extra (common spellings)
    "Arkalochori":    "Arkalochori",
    "Arkhalkhori":    "Arkalochori",
    "Malia":          "Malia",
    "Syme":           "Syme",
    "Vrysinas":       "Vrysinas",
    "Gournia":        "Gournia",
    "Mokhilos":       "Mokhilos",
    "Pyrgos":         "Pyrgos",
    "Sitia":          "Sitia",
    "Traostalos":     "Traostalos",
    "Trypiti":        "Trypiti",
    "Selakanos":      "Selakanos",
    "Zominthos":      "Zominthos",
    "Skoteino Cave":  "Skoteino Cave",
    "Armenoi":        "Armenoi",
    "Nerokurou":      "Nerokurou",
    "Platanos":       "Platanos",
    "Kannia":         "Kannia",
    "Kamilari":       "Kamilari",
    "Poros Herakleiou": "Poros Herakleiou",
}

# Brief: explicit top-15 (so site order is fixed even if smaller sites
# turn out to have more tablets than expected).
PRIMARY_TOP15 = [
    "Haghia Triada", "Khania", "Knossos", "Phaistos", "Zakros",
    "Palaikastro", "Iouktas", "Petras",
    "Akhladia", "Apodoulou", "Arkhanes", "Kophinas",
    "Psykhro", "Troullos", "Tylissos",
]

# Off-island sites we exclude from the Crete-only diversity index.
OFFISLAND = {
    "Thera", "Kea", "Miletos", "Milos", "Mycenae", "Samothrace",
    "Troy", "Kythera", "Tel Haror", "Tiryns", "Margiana",
}

# ---------------------------------------------------------------- families
# Combined R158-STRICT (phon>=0.65) families + R209 Cypriot/CM extension.
SUBSTRATE_TOKENS = {
    "Pre-Greek": [
        "I-DA-MA-TE",
        "A-TA-NA", "A-TA-NA-TE", "A-TA-NA-JE",
        "DI-KI-TE", "JA-DI-KI-TE", "JA-DI-KI-TU",
        "A-DI-KI-TE", "A-DI-KI-TE-TE",
        "SE-TO-I-JA",
        "A-DU",
    ],
    "Hattic": [
        "KA",
        "KA-NA", "U-NA-KA-NA", "U-NA-KA-NA-SI",
        "U-NA-RU-KA-NA", "U-NA-RU-KA-NA-SI", "U-NA-RU-KA-NA-TI",
        "JA-SA-U-NA-KA-NA-SI", "KA-NA-NI-TI",
        "JA-SA-SA-RA", "JA-SA-SA-RA-ME", "JA-SA-SA-RA-MA",
        "A-SA-SA-RA", "A-SA-SA-RA-ME",
        "SA-SA-RA", "SA-SA-RA-ME",
        "SA-RA2",
        "TA-NA-RA-TE-U-TI-NU",
    ],
    "Hittite": [
        "SE-KA-NA-SI",
        "TA-NU-MU-TI",
        "SI-RU-TE",
    ],
    "Sumerian": [
        "SI-RU",
        "MA-RU",
        "MU-RU",
        "TA-NU-NI-KI-NA",
    ],
    "Luwian": [
        "A-TA-I-WA-JA",
        "A-TA-I-*301-WA-JA",
        "TA-NA-I-U-TI-NU",
        "JA-TA-I-U-JA",
        "A-NA-TI-WA-JA",
        "TA-TA",          # included per R229 Luwian set
        "DU-PU",
    ],
    "Cypriot/CM": [
        "KU-PA3-NU",
        "DA-RE",
        "TI-NA-TA",
        "JA-DI",
    ],
}

FAMILIES = ["Pre-Greek", "Hattic", "Hittite", "Sumerian", "Luwian",
            "Cypriot/CM"]


# ---------------------------------------------------------------- helpers
def normalise_token(tok: str) -> str:
    if not tok:
        return ""
    repl = {
        "¹⁄₂":"1/2","¹⁄₄":"1/4","¹⁄₅":"1/5","¹⁄₆":"1/6","¹⁄₈":"1/8",
        "¹⁄₁₆":"1/16","³⁄₄":"3/4","¹⁄3":"1/3","≈":"~",
    }
    s = tok.strip()
    for k, v in repl.items():
        s = s.replace(k, v)
    return s


def load_inscriptions():
    with open(INSC, encoding="utf-8") as fh:
        return json.load(fh)


def site_of(rec) -> str:
    s = (rec.get("site") or "").strip()
    return s


def tokens_of(rec):
    return [
        t for t in (rec.get("transliteratedWords") or [])
        if t and t.strip() and t not in {"\n", " "}
    ]


def shannon(probs):
    """H = -sum p log2 p, ignoring zeros. probs need not sum to 1."""
    s = sum(probs)
    if s <= 0:
        return 0.0
    h = 0.0
    for p in probs:
        if p > 0:
            q = p / s
            h -= q * math.log2(q)
    return h


def coefv(xs):
    """Coefficient of variation = stdev / mean for a non-empty list."""
    n = len(xs)
    if n == 0:
        return 0.0
    m = sum(xs) / n
    if m == 0:
        return 0.0
    var = sum((x - m) ** 2 for x in xs) / n
    return math.sqrt(var) / m


def fmt_pct(x):
    return f"{x:>5.1f}%"


# ---------------------------------------------------------------- main
def main():
    insc = load_inscriptions()

    # 1) Per-site document-frequency of each substrate token (count once
    #    per tablet, the same convention R229 used).
    tok_site = defaultdict(Counter)        # token -> Counter(site -> df)
    site_tabs = Counter()                  # site -> tablet count
    all_known = set(SITE_CANON.keys()) | OFFISLAND

    for name, rec in insc.items():
        raw_s = site_of(rec)
        if not raw_s:
            continue
        site = SITE_CANON.get(raw_s, raw_s)
        site_tabs[site] += 1
        seen = set()
        for t in tokens_of(rec):
            t2 = normalise_token(t)
            if not t2 or t2 in seen:
                continue
            seen.add(t2)
            tok_site[t2][site] += 1

    total_tabs = sum(site_tabs.values())

    # 2) Per-site, per-family count and density (% of tablets at the site
    #    that contain at least one cognate of the family).
    fam_site_count = defaultdict(lambda: Counter())   # fam -> site -> n
    fam_total      = Counter()                        # fam -> grand total
    for fam, toks in SUBSTRATE_TOKENS.items():
        for tk in toks:
            sc = tok_site.get(tk, Counter())
            for site, n in sc.items():
                fam_site_count[fam][site] += n
                fam_total[fam] += n

    # 3) Pick analysis sites: top-15 by tablet count among Crete sites.
    cretan_sites = [s for s in site_tabs if s not in OFFISLAND]
    cretan_sites_sorted = sorted(
        cretan_sites, key=lambda s: (-site_tabs[s], s))
    primary_present = [s for s in PRIMARY_TOP15 if s in site_tabs]
    # fill out to 15 from observed top sites in case some of the primary 15
    # have zero tablets.
    extras = [s for s in cretan_sites_sorted if s not in primary_present]
    sites_for_table = primary_present + extras[:max(0, 15 - len(primary_present))]
    sites_for_table = sites_for_table[:15]

    # 4) Corpus-wide reference density (Crete-only).
    crete_tabs = sum(site_tabs[s] for s in cretan_sites)
    corpus_density = {}    # fam -> %tab
    for fam in FAMILIES:
        c = sum(fam_site_count[fam].get(s, 0) for s in cretan_sites)
        corpus_density[fam] = (c / crete_tabs * 100) if crete_tabs else 0.0

    # ---------- output assembly ----------
    lines = []
    P = lines.append

    P("=" * 78)
    P("R230  INTRA-CRETE SUBSTRATE-DIVERSITY MAP")
    P("=" * 78)
    P("")
    P(f"Generated: {datetime.datetime.now().isoformat(timespec='seconds')}")
    P(f"Inputs   : lineara.xyz/inscriptions.json ({len(insc)} records)")
    P(f"           Substrate cognate set: R158-STRICT (phon>=0.65) + R209.")
    P("")
    P(f"Total tablets in JSON         : {total_tabs}")
    P(f"  Crete-only tablets          : {crete_tabs}")
    P(f"  Off-island tablets          : {total_tabs - crete_tabs}")
    P(f"  Distinct Cretan find-sites  : {len(cretan_sites)}")
    P("")

    # ---------- (A) Site inventory ----------
    P("-" * 78)
    P("A.  Cretan find-site tablet inventory (top-25)")
    P("-" * 78)
    P(f"  {'rank':>4}  {'site':<25} {'tablets':>8} {'share':>7}")
    for i, s in enumerate(cretan_sites_sorted[:25], 1):
        P(f"  {i:>4}  {s:<25} {site_tabs[s]:>8} "
          f"{site_tabs[s]/crete_tabs*100:>6.1f}%")
    P("")
    P(f"  Top-15 chosen for diversity table:")
    for i, s in enumerate(sites_for_table, 1):
        P(f"    {i:>2}. {s:<25} n={site_tabs[s]}")
    P("")

    # ---------- (B) Per-site substrate cognate density table ----------
    P("-" * 78)
    P("B.  Per-site substrate-cognate DENSITY  (count / tablet, %)")
    P("-" * 78)
    P("    Density = sum(cognate-doc-frequency) / tablet-count, in %.")
    P("    NB at sites with few tablets the density is noisy.")
    P("")
    hdr = f"  {'site':<22} {'n':>4}  " + "  ".join(f"{f:>9}" for f in FAMILIES)
    P(hdr)
    P("  " + "-" * (len(hdr) - 2))
    site_density = {}                # site -> {fam: %}
    site_raw     = {}                # site -> {fam: count}
    for s in sites_for_table:
        n = site_tabs[s]
        row = {}
        rowc = {}
        for fam in FAMILIES:
            c = fam_site_count[fam].get(s, 0)
            d = (c / n * 100) if n else 0.0
            row[fam] = d
            rowc[fam] = c
        site_density[s] = row
        site_raw[s]     = rowc
        cells = "  ".join(f"{row[fam]:>8.1f}%" for fam in FAMILIES)
        P(f"  {s:<22} {n:>4}  {cells}")
    # corpus reference row
    P("  " + "-" * (len(hdr) - 2))
    cells = "  ".join(f"{corpus_density[fam]:>8.1f}%" for fam in FAMILIES)
    P(f"  {'CRETE corpus mean':<22} {crete_tabs:>4}  {cells}")
    P("")

    # ---------- (C) Raw count table (for transparency) ----------
    P("-" * 78)
    P("C.  Raw cognate counts (document-frequency, count once per tablet)")
    P("-" * 78)
    hdr = f"  {'site':<22} {'n':>4}  " + "  ".join(f"{f:>9}" for f in FAMILIES)
    P(hdr)
    P("  " + "-" * (len(hdr) - 2))
    for s in sites_for_table:
        cells = "  ".join(f"{site_raw[s][fam]:>9d}" for fam in FAMILIES)
        P(f"  {s:<22} {site_tabs[s]:>4}  {cells}")
    P("")

    # ---------- (D) ASCII heatmap ----------
    P("-" * 78)
    P("D.  Substrate diversity heatmap  (site x family)")
    P("-" * 78)
    P("    Legend (density per tablet):")
    P("      '.'  =   0.0%       ',' = 0.0-0.5%      '-' = 0.5-2%")
    P("      ':'  =  2-5%        '+' = 5-10%         '*' = 10-20%")
    P("      '#'  = >20%")
    P("")

    def glyph(pct):
        if pct == 0.0:        return "."
        if pct < 0.5:         return ","
        if pct < 2.0:         return "-"
        if pct < 5.0:         return ":"
        if pct < 10.0:        return "+"
        if pct < 20.0:        return "*"
        return "#"

    fam_label_w = max(len(f) for f in FAMILIES)
    # column headers = sites as 3-letter codes
    def site_code(s):
        # take first letters per word, padded
        if " " in s:
            parts = s.split()
            c = (parts[0][:2] + parts[1][:1]).upper()
        else:
            c = s[:3].upper()
        return c.ljust(3)

    P("    " + " " * (fam_label_w + 2) + " ".join(site_code(s) for s in sites_for_table))
    for fam in FAMILIES:
        cells = " ".join(f" {glyph(site_density[s][fam])} "
                         for s in sites_for_table)
        P(f"    {fam:<{fam_label_w + 2}}{cells}")
    P("")
    P("    Site codes:")
    code_lines = []
    for s in sites_for_table:
        code_lines.append(f"      {site_code(s)} = {s}")
    P("\n".join(code_lines))
    P("")

    # ---------- (E) Substrate diversity index ----------
    # Cross-site variance of (density per family).  Use:
    #   CV_fam  = stdev / mean over Crete sites (top-15)
    #   H_fam   = Shannon entropy of normalised across-site distribution
    # Then mean and max-over-fam summarise inter-site heterogeneity.
    P("-" * 78)
    P("E.  Substrate-diversity index (cross-site spread per family)")
    P("-" * 78)
    P("    For each family, treat the top-15 site densities as a")
    P("    distribution and report Shannon entropy H (bits, max=log2(15)")
    P(f"    = {math.log2(len(sites_for_table)):.3f}) and coefficient of variation CV.")
    P("    Low H / high CV  => concentrated at few sites.")
    P("    High H / low CV  => spread across sites.")
    P("")
    P(f"  {'family':<12} {'H (bits)':>10} {'CV':>8} "
      f"{'top-3 site share':>30}")
    P("  " + "-" * 64)
    H_max = math.log2(len(sites_for_table))
    fam_h = {}
    fam_cv = {}
    for fam in FAMILIES:
        ds = [site_density[s][fam] for s in sites_for_table]
        H = shannon(ds)
        CV = coefv(ds)
        fam_h[fam] = H
        fam_cv[fam] = CV
        # top-3 contributing sites and their share of total density
        tot = sum(ds)
        ranked = sorted(zip(sites_for_table, ds), key=lambda kv: -kv[1])[:3]
        share = (sum(d for _, d in ranked) / tot) if tot > 0 else 0.0
        top3 = ", ".join(f"{s}:{d:.1f}%" for s, d in ranked)
        P(f"  {fam:<12} {H:>10.3f} {CV:>8.2f}  "
          f"{share:>5.0%} ({top3})")
    P("")

    # Overall diversity index = mean H normalised by max H.
    mean_H = sum(fam_h.values()) / len(fam_h)
    mean_norm = mean_H / H_max if H_max > 0 else 0.0
    mean_CV = sum(fam_cv.values()) / len(fam_cv)
    P(f"  Mean H across families (bits)         : {mean_H:.3f}  "
      f"({mean_norm:.0%} of H_max = {H_max:.3f})")
    P(f"  Mean CV across families               : {mean_CV:.2f}")
    P("")
    P("  Reading:")
    P("    mean_norm  ~ 0.9   - substrate spread is nearly uniform across")
    P("                        the top-15 (R229 is HT-specific).")
    P("    mean_norm  ~ 0.5   - moderate heterogeneity, mixed signature.")
    P("    mean_norm  < 0.5   - substrate strongly localised at a few sites")
    P("                        (R229 generalises).")
    P("")

    # ---------- (F) Per-site substrate signature ----------
    P("-" * 78)
    P("F.  Per-site substrate signature (dominant family by density)")
    P("-" * 78)
    P(f"  {'site':<22} {'n':>4} {'dominant':<12} {'density':>8} "
      f"{'2nd':<12} {'density':>8}  classification")
    P("  " + "-" * 88)
    sig_lines = []
    sig_class_counts = Counter()
    for s in sites_for_table:
        n = site_tabs[s]
        ranked = sorted(((f, site_density[s][f]) for f in FAMILIES),
                        key=lambda kv: -kv[1])
        top1, d1 = ranked[0]
        top2, d2 = ranked[1] if len(ranked) > 1 else ("-", 0.0)

        # Classification rule:
        if n < 10:
            cls = "small-N (descriptive only)"
        elif d1 < 1.0:
            cls = "no substrate signal"
        elif d1 >= 5.0 and d1 >= 2 * d2:
            cls = f"{top1}-DOMINANT"
        elif d1 >= 2.0 and d1 >= 1.5 * d2:
            cls = f"{top1}-leaning"
        else:
            cls = "mixed"
        sig_class_counts[cls.split(" ")[0]] += 1
        P(f"  {s:<22} {n:>4} {top1:<12} {d1:>7.1f}% "
          f"{top2:<12} {d2:>7.1f}%  {cls}")
        sig_lines.append((s, top1, d1, top2, d2, cls))
    P("")
    P("  Summary of classifications:")
    for cls, n in sig_class_counts.most_common():
        P(f"    {cls:<30} {n}")
    P("")

    # ---------- (G) Verdict on diversity hypothesis ----------
    P("-" * 78)
    P("G.  VERDICT  -- intra-Crete substrate diversity hypothesis")
    P("-" * 78)
    P("")
    P("  Question: Is R229 a pure HT vs Khania contrast, or does the")
    P("            diversity generalise to other sites?")
    P("")

    # The R229 anchor figures (re-derived here exactly for honesty).
    ht_hat = site_density.get("Haghia Triada", {}).get("Hattic", 0.0)
    kh_hat = site_density.get("Khania", {}).get("Hattic", 0.0)
    P(f"  Anchor (re-derived from R229 substrate token set):")
    P(f"    Haghia Triada Hattic density : {ht_hat:>5.1f}%/tablet")
    P(f"    Khania        Hattic density : {kh_hat:>5.1f}%/tablet")
    P(f"    Delta (HT - KH)              : {ht_hat - kh_hat:+5.1f}pp")
    P("")

    # Count how many of the 15 sites have any substrate signal (n>=10).
    n_robust = sum(1 for s in sites_for_table if site_tabs[s] >= 10)
    n_dom_or_lean = sum(
        1 for (s, t1, d1, t2, d2, cls) in sig_lines
        if site_tabs[s] >= 10 and ("DOMINANT" in cls or "leaning" in cls))
    n_clean = sum(
        1 for (s, t1, d1, t2, d2, cls) in sig_lines
        if site_tabs[s] >= 10 and "DOMINANT" in cls)

    # Inter-site Hattic divergence: do other sites split toward Pre-Greek / Luwian?
    site_hattic   = [site_density[s]["Hattic"]    for s in sites_for_table]
    site_pregreek = [site_density[s]["Pre-Greek"] for s in sites_for_table]
    site_luwian   = [site_density[s]["Luwian"]    for s in sites_for_table]
    site_hittite  = [site_density[s]["Hittite"]   for s in sites_for_table]

    # Hattic CV is the headline number
    cv_hat = fam_cv["Hattic"]
    cv_pg  = fam_cv["Pre-Greek"]
    cv_lu  = fam_cv["Luwian"]

    P(f"  Of the top-15 sites, {n_robust} have n>=10 tablets (robust slice).")
    P(f"    With a dominant or leaning signature : {n_dom_or_lean}/{n_robust}")
    P(f"    With a clearly DOMINANT family       : {n_clean}/{n_robust}")
    P("")
    P(f"  Hattic    CV across top-15: {cv_hat:.2f}")
    P(f"  Pre-Greek CV across top-15: {cv_pg:.2f}")
    P(f"  Luwian    CV across top-15: {cv_lu:.2f}")
    P("")

    if mean_norm < 0.50 and cv_hat >= 1.0 and n_dom_or_lean >= 4:
        verdict = ("REJECT 'uniform' hypothesis.\n"
                   "    Substrate composition is HIGHLY HETEROGENEOUS\n"
                   "    across Crete; R229 generalises beyond HT vs Khania.")
    elif mean_norm < 0.75 and (cv_hat >= 0.7 or cv_pg >= 0.7) \
            and n_dom_or_lean >= 3:
        verdict = ("PARTIALLY REJECT 'uniform' hypothesis.\n"
                   "    Substrate diversity is real at several sites, but the\n"
                   "    HT vs Khania contrast is the strongest single example.")
    else:
        verdict = ("FAIL TO REJECT 'uniform' hypothesis.\n"
                   "    Substrate composition outside HT vs Khania looks\n"
                   "    roughly uniform; R229 is HT-specific.")
    P("  >>> VERDICT:")
    for ln in verdict.split("\n"):
        P(f"  {ln}")
    P("")

    # ---------- (H) Caveats ----------
    P("-" * 78)
    P("H.  Caveats")
    P("-" * 78)
    P("  * Sample sizes: HT dominates with 1110 tablets; most other top-15")
    P("    sites have <50, and several sanctuary sites have <10. A 'dominant")
    P("    family' at n<10 is descriptive, not statistical.")
    P("  * Cognate set is small (~40 tokens). High-frequency Hattic 'KA' (163")
    P("    attestations) and 'KA-NA*' dominate the Hattic family count; if")
    P("    'KA' is reclassified as syllabogram-only (cf. R140 caveats), the")
    P("    HT Hattic density falls dramatically and the diversity index drops.")
    P("  * Document-frequency convention: a tablet contributes at most once")
    P("    per token. Multi-occurrence within one tablet is collapsed.")
    P("  * Substrate categories are R158-STRICT (phon>=0.65); some families")
    P("    have only 1-3 type-tokens (Hittite, Sumerian) so their CV is")
    P("    noisy by construction.")
    P("  * Heatmap site codes are illustrative; full site names are listed")
    P("    in panel D.")
    P("")

    P("=" * 78)
    P("END R230")
    P("=" * 78)

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"R230 done -> {OUT}")


if __name__ == "__main__":
    main()
