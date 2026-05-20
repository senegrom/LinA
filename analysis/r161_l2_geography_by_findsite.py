"""
R161 -- L2 GEOGRAPHY BY FIND-SITE
Test whether the heterogeneous L2 substrate (Hattic, Hittite, Hurrian,
Sumerian, Pre-Greek, Luwian) detected in R158 shows GEOGRAPHIC
STRATIFICATION across Cretan find-sites, or is uniformly distributed.

For each LA HEAVY family with a STRICT R158 affiliation (phon >= 0.65),
list its corpus attestations, aggregate by find-site, tag by R158
language affiliation, and build a contingency table (find-site x
language). Chi-square test of independence. Per-site dominant language
+ trade-network interpretation.

Stdlib only.  Read-only.  No PYTHONIOENCODING.
"""

from __future__ import annotations

import json
import math
import datetime
from collections import Counter, defaultdict
from pathlib import Path

INSC_PATH = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
OUT_PATH = Path("E:/OneDrive/Coding/LinA/analysis/r161_l2_geography_by_findsite_results.txt")


# ---------------------------------------------------------------------------
# 1. R158 STRICT family -> language tagging
# ---------------------------------------------------------------------------
# Only families whose R158-corrected best DB has phon >= 0.65 (STRICT).
# From R158 Section B, "Per-DB winning families (CORRECTED)".  We assemble:
#   family_id  -> language affiliation
#   family_id  -> phon score (for reference)
#   family_id  -> set of LA tokens that belong to it.

STRICT_FAMILY_LANGUAGE = {
    # Pre-Greek (2)
    "DI-KI-TE family":          ("Pre-Greek", 0.930),
    "A-TA-NA family":           ("Pre-Greek", 0.870),
    # Hattic (3)
    "SA-SA-RA family":          ("Hattic",    0.907),
    "TA-NA-RA-TE-U-TI-NU":      ("Hattic",    0.764),
    "KA-NA family":             ("Hattic",    0.721),
    # Hittite (3)
    "SE-KA-NA-SI":              ("Hittite",   0.750),
    "TA-NU-MU-TI":              ("Hittite",   0.733),
    "SI-RU-TE":                 ("Hittite",   0.667),
    # Sumerian (4)
    "SI-RU":                    ("Sumerian",  0.783),
    "MA-RU":                    ("Sumerian",  0.713),
    "MU-RU":                    ("Sumerian",  0.713),
    "TA-NU-NI-KI-NA":           ("Sumerian",  0.688),
    # Luwian (1)
    "A-TA-I-WA-JA family":      ("Luwian",    0.696),
}

# LA tokens per family (verbatim from R159 ALREADY_TESTED_TOKENS,
# split per family).
FAMILY_TOKENS = {
    "SA-SA-RA family": [
        "SA-SA-RA", "SA-SA-RA-ME",
        "JA-SA-SA-RA", "JA-SA-SA-RA-ME", "JA-SA-SA-RA-MA",
        "A-SA-SA-RA", "A-SA-SA-RA-ME",
    ],
    "A-TA-NA family": [
        "A-TA-NA", "A-TA-NA-TE", "A-TA-NA-JE",
    ],
    "KA-NA family": [
        "KA-NA", "U-NA-KA-NA", "U-NA-KA-NA-SI",
        "U-NA-RU-KA-NA", "U-NA-RU-KA-NA-SI", "U-NA-RU-KA-NA-TI",
        "JA-SA-U-NA-KA-NA-SI", "KA-NA-NI-TI",
    ],
    "DI-KI-TE family": [
        "DI-KI-TE", "JA-DI-KI-TE", "JA-DI-KI-TU",
        "A-DI-KI-TE", "A-DI-KI-TE-TE",
    ],
    "A-TA-I-WA-JA family": [
        "A-TA-I-WA-JA", "A-TA-I-*301-WA-JA",
        "TA-NA-I-U-TI-NU", "JA-TA-I-U-JA", "A-NA-TI-WA-JA",
    ],
    "TA-NA-RA-TE-U-TI-NU": ["TA-NA-RA-TE-U-TI-NU"],
    "SE-KA-NA-SI":         ["SE-KA-NA-SI"],
    "TA-NU-MU-TI":         ["TA-NU-MU-TI"],
    "SI-RU-TE":            ["SI-RU-TE"],
    "SI-RU":               ["SI-RU"],
    "MA-RU":               ["MA-RU"],
    "MU-RU":               ["MU-RU"],
    "TA-NU-NI-KI-NA":      ["TA-NU-NI-KI-NA"],
}


# ---------------------------------------------------------------------------
# 2. SITE NORMALISATION
# ---------------------------------------------------------------------------
# Inscriptions.json provides a 'site' field; normalise spelling to
# canonical labels.  Group very-low-N peripheral sites under "Other".
SITE_NORMALISE = {
    "Haghia Triada": "HagiaTriada",
    "Khania":        "Khania",
    "Phaistos":      "Phaistos",
    "Knossos":       "Knossos",
    "Zakros":        "Zakros",
    "Palaikastro":   "Palaikastro",
    "Malia":         "Malia",
    "Iouktas":       "Iouktas",
    "Arkhalkhori":   "Arkalochori",
    "Petras":        "Petras",
    "Syme":          "Syme",
    "Apodoulou":     "Apodoulou",
    "Psykhro":       "Psykhro",
    "Troullos":      "Troullos",
    "Tylissos":      "Tylissos",
    "Gournia":       "Gournia",
    "Pyrgos":        "Pyrgos",
    "Mokhilos":      "Mokhilos",
    "Kophinas":      "Kophinas",
    "Selakanos":     "Selakanos",
    "Skoteino Cave": "SkoteinoCave",
    "Vrysinas":      "Vrysinas",
    "Sitia":         "Sitia",
    "Traostalos":    "Traostalos",
    "Trypiti":       "Trypiti",
    "Zominthos":     "Zominthos",
    "Poros Herakleiou": "PorosHerakleiou",
    "Armenoi":       "Armenoi",
    "Nerokurou":     "Nerokurou",
    "Platanos":      "Platanos",
    "Kannia":        "Kannia",
    "Kamilari":      "Kamilari",
    "Larani":        "Larani",
    "Papourou":      "Papourou",
    "Prassa":        "Prassa",
    "Fourni":        "Fourni",
    "Haghios Stehanos": "HaghiosStephanos",
    "Kalo Chorafi":  "KaloChorafi",
    "Skhinia":       "Skhinia",
    "Kardamoutsa":   "Kardamoutsa",
    "Crete":         "Crete-other",
}

# Off-island finds (excluded from Crete-only contingency table)
OFFISLAND = {
    "Thera", "Kea", "Miletos", "Milos", "Mycenae", "Samothrace",
    "Troy", "Kythera", "Tel Haror", "Tiryns", "Margiana",
}

# Geographic region (for cross-ref with trade-network hypothesis)
SITE_REGION = {
    "HagiaTriada":   "South-central",
    "Phaistos":      "South-central",
    "Apodoulou":     "South-central",
    "Knossos":       "North-central",
    "Khania":        "Northwest",
    "Iouktas":       "North-central (peak sanctuary)",
    "Tylissos":      "North-central",
    "Arkalochori":   "North-central (cave sanctuary)",
    "PorosHerakleiou":"North-central",
    "Psykhro":       "Central (cave sanctuary)",
    "Zakros":        "East",
    "Palaikastro":   "East",
    "Petras":        "East",
    "Sitia":         "East",
    "Mokhilos":      "East",
    "Traostalos":    "East",
    "Selakanos":     "East",
    "Malia":         "North-central / east",
    "Gournia":       "East",
    "Pyrgos":        "South-central",
    "Syme":          "South-central (sanctuary)",
    "Kophinas":      "South-central (peak sanctuary)",
    "Troullos":      "North-central (peak sanctuary)",
    "SkoteinoCave":  "North-central (cave sanctuary)",
    "Vrysinas":      "Northwest (peak sanctuary)",
    "Zominthos":     "North-central (mountain)",
    "Armenoi":       "Northwest",
    "Nerokurou":     "Northwest",
    "Platanos":      "South-central",
    "Kannia":        "South-central",
    "Kamilari":      "South-central",
    "Trypiti":       "South-central",
    "Larani":        "?",
    "Papourou":      "?",
    "Prassa":        "?",
    "Fourni":        "North-central",
    "HaghiosStephanos":"?",
    "KaloChorafi":   "Northwest",
    "Skhinia":       "?",
    "Kardamoutsa":   "?",
    "Crete-other":   "?",
}


# Languages in fixed column order.
LANGUAGES = ["Pre-Greek", "Hattic", "Hittite", "Sumerian", "Luwian"]


# ---------------------------------------------------------------------------
# 3. CHI-SQUARE (stdlib only)
# ---------------------------------------------------------------------------
def chi_square_independence(table: list[list[int]]) -> tuple[float, int, float]:
    """Return (chi2, df, p-value) for an R x C contingency table.

    p-value via Wilson-Hilferty cube-root chi^2 approximation to a
    standard normal.  Stdlib only -- adequate for screening N>=5 cells.
    """
    R = len(table)
    if R == 0:
        return (0.0, 0, 1.0)
    C = len(table[0])
    if C == 0:
        return (0.0, 0, 1.0)
    row_tot = [sum(row) for row in table]
    col_tot = [sum(table[i][j] for i in range(R)) for j in range(C)]
    N = sum(row_tot)
    if N == 0:
        return (0.0, 0, 1.0)
    chi2 = 0.0
    for i in range(R):
        for j in range(C):
            e = row_tot[i] * col_tot[j] / N
            if e > 0:
                d = table[i][j] - e
                chi2 += d * d / e
    df = (R - 1) * (C - 1)
    if df <= 0:
        return (chi2, df, 1.0)
    p = chi2_sf_wh(chi2, df)
    return (chi2, df, p)


def chi2_sf_wh(x: float, df: int) -> float:
    """Wilson-Hilferty survival function approximation."""
    if x <= 0 or df <= 0:
        return 1.0
    h = 2.0 / (9.0 * df)
    z = ((x / df) ** (1.0 / 3.0) - (1.0 - h)) / math.sqrt(h)
    # P(Z >= z) for standard normal
    # erf-based normal sf
    return 0.5 * math.erfc(z / math.sqrt(2.0))


# ---------------------------------------------------------------------------
# 4. LOAD CORPUS, INDEX TOKEN -> ATTESTATIONS
# ---------------------------------------------------------------------------
def load_corpus() -> dict:
    return json.loads(INSC_PATH.read_text(encoding="utf-8"))


def normalise_token(tok: str) -> str:
    if not tok:
        return ""
    # Strip leading/trailing punctuation and any '?' query markers.
    t = tok.strip()
    return t


def find_attestations(corpus: dict, token: str) -> list[tuple[str, str]]:
    """Return list of (inscription_id, site) where token appears in
    transliteratedWords.  Match case-sensitive, exact-word.
    """
    out = []
    for insc_id, rec in corpus.items():
        tw = rec.get("transliteratedWords") or []
        for w in tw:
            if normalise_token(w) == token:
                site = rec.get("site") or "(unknown)"
                out.append((insc_id, site))
                break  # one hit per inscription is enough
    return out


# ---------------------------------------------------------------------------
# 5. MAIN
# ---------------------------------------------------------------------------
def main():
    corpus = load_corpus()
    lines: list[str] = []

    def p(s: str = ""):
        lines.append(s)

    p("=" * 80)
    p("R161 -- L2 GEOGRAPHY BY FIND-SITE")
    p("Does the heterogeneous L2 substrate (Hattic / PG / Hittite /")
    p("Sumerian / Luwian) show geographic stratification on Crete, or")
    p("is it spread uniformly across find-sites?")
    p("=" * 80)
    p("")
    p(f"Generated: {datetime.datetime.now().isoformat(timespec='seconds')}")
    p("Inputs: lineara.xyz inscriptions.json (1721 records);")
    p("        R158 STRICT family -> language affiliation;")
    p("        R145/R141 geography baseline.")
    p("")

    # ----- A. Per-family find-site list -----
    p("=" * 80)
    p("A. PER-FAMILY FIND-SITE ATTESTATIONS")
    p("=" * 80)
    p("")
    p("STRICT (phon >= 0.65) R158-corrected family -> language tag.")
    p("Attestations from inscriptions.json transliteratedWords field.")
    p("")

    family_site_counts: dict[str, Counter] = {}
    family_total: dict[str, int] = {}

    for fam in sorted(STRICT_FAMILY_LANGUAGE.keys()):
        lang, phon = STRICT_FAMILY_LANGUAGE[fam]
        toks = FAMILY_TOKENS.get(fam, [])
        site_ctr: Counter = Counter()
        per_tok_total: Counter = Counter()
        for tok in toks:
            atts = find_attestations(corpus, tok)
            per_tok_total[tok] = len(atts)
            for insc_id, site in atts:
                if site in OFFISLAND:
                    # keep but tag separately
                    site_label = f"OFFISLAND:{site}"
                else:
                    site_label = SITE_NORMALISE.get(site, site if site else "(unknown)")
                site_ctr[site_label] += 1
        family_site_counts[fam] = site_ctr
        family_total[fam] = sum(site_ctr.values())

        p("-" * 72)
        p(f"  FAMILY  {fam}    [{lang}, phon={phon:.3f}]")
        p("-" * 72)
        for tok in toks:
            p(f"    token {tok:<24} attestations = {per_tok_total[tok]}")
        p(f"    family total attestations: {family_total[fam]}")
        if family_total[fam] == 0:
            p("    (no corpus attestations -- token strings not present in")
            p("     transliteratedWords; family is purely lexicon-derived)")
            p("")
            continue
        p("    by find-site:")
        for site, n in site_ctr.most_common():
            reg = SITE_REGION.get(site.split(":", 1)[-1], "?")
            p(f"      {site:<22} {n:>4}    [{reg}]")
        p("")

    # ----- B. Build contingency table (Crete-only, top sites) -----
    p("=" * 80)
    p("B. CONTINGENCY TABLE  -- Crete find-sites x L2 languages")
    p("=" * 80)
    p("")
    p("Rows: Cretan find-sites (off-island and 'unknown' excluded).")
    p("Cols: R158 language affiliation.")
    p("Cells: family attestation count.")
    p("")

    site_lang_count: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for fam, ctr in family_site_counts.items():
        lang = STRICT_FAMILY_LANGUAGE[fam][0]
        for site_label, n in ctr.items():
            if site_label.startswith("OFFISLAND:"):
                continue
            if site_label in ("(unknown)", ""):
                continue
            site_lang_count[site_label][lang] += n

    # Determine top sites by row total
    site_totals = sorted(site_lang_count.items(), key=lambda kv: -sum(kv[1].values()))
    # Restrict to sites with >=2 attestations for chi-square cell stability
    keep_sites = [s for s, d in site_totals if sum(d.values()) >= 2]
    rare_sites = [s for s, d in site_totals if sum(d.values()) < 2]

    # Header
    hdr = f"  {'site':<22}" + "".join(f"{lang:>11}" for lang in LANGUAGES) + f"{'total':>9}"
    p(hdr)
    p("  " + "-" * (22 + 11 * len(LANGUAGES) + 9))
    table_rows: list[list[int]] = []
    used_sites: list[str] = []
    for site in keep_sites:
        d = site_lang_count[site]
        row = [d.get(lang, 0) for lang in LANGUAGES]
        if sum(row) == 0:
            continue
        used_sites.append(site)
        table_rows.append(row)
        cells = "".join(f"{c:>11}" for c in row)
        p(f"  {site:<22}{cells}{sum(row):>9}")

    if rare_sites:
        # collapse to "Other" row
        agg = Counter()
        for s in rare_sites:
            for lang, n in site_lang_count[s].items():
                agg[lang] += n
        agg_row = [agg.get(lang, 0) for lang in LANGUAGES]
        if sum(agg_row) > 0:
            used_sites.append(f"Other(<2) ({len(rare_sites)} sites)")
            table_rows.append(agg_row)
            cells = "".join(f"{c:>11}" for c in agg_row)
            p(f"  {'Other(<2)':<22}{cells}{sum(agg_row):>9}")

    p("  " + "-" * (22 + 11 * len(LANGUAGES) + 9))
    col_tot = [sum(table_rows[i][j] for i in range(len(table_rows))) for j in range(len(LANGUAGES))]
    cells = "".join(f"{c:>11}" for c in col_tot)
    p(f"  {'COL TOTAL':<22}{cells}{sum(col_tot):>9}")
    p("")

    # ----- C. Chi-square -----
    p("=" * 80)
    p("C. CHI-SQUARE TEST OF INDEPENDENCE")
    p("=" * 80)
    p("")
    p("H_0  : language affiliation is INDEPENDENT of find-site")
    p("       (= uniform substrate adstrate, no directional trade routes).")
    p("H_1  : language is associated with find-site")
    p("       (= directional trade-network signature).")
    p("")

    chi2, df, pval = chi_square_independence(table_rows)
    p(f"  chi^2     = {chi2:.3f}")
    p(f"  df        = {df}")
    p(f"  p-value   = {pval:.4g}    (Wilson-Hilferty cube-root approx)")
    p("")

    # Cell-expected diagnostic
    R = len(table_rows)
    C = len(LANGUAGES)
    row_t = [sum(r) for r in table_rows]
    N = sum(row_t)
    small_cells = 0
    total_cells = R * C
    for i in range(R):
        for j in range(C):
            e = row_t[i] * col_tot[j] / N if N > 0 else 0.0
            if e < 5.0:
                small_cells += 1
    pct_small = 100.0 * small_cells / total_cells if total_cells else 0.0
    p(f"  cells with expected < 5 : {small_cells} / {total_cells}  ({pct_small:.0f}%)")
    if pct_small > 20:
        p("  WARNING -- chi-square approximation degrades when >20% of")
        p("  cells have expected count < 5.  Treat p-value as a screen,")
        p("  not as a definitive test.")
    p("")

    # ----- D. Per-site dominant language -----
    p("=" * 80)
    p("D. PER-SITE DOMINANT L2 LANGUAGE")
    p("=" * 80)
    p("")
    p(f"  {'site':<22} {'region':<35} {'top-lang':<11} {'n':>4} {'share':>7}")
    p("  " + "-" * 80)
    for i, site in enumerate(used_sites):
        row = table_rows[i]
        total_n = sum(row)
        if total_n == 0:
            continue
        # site name without "(N sites)" suffix
        site_key = site.split(" ", 1)[0]
        reg = SITE_REGION.get(site_key, "?")
        best_idx = max(range(len(LANGUAGES)), key=lambda k: row[k])
        best_lang = LANGUAGES[best_idx]
        share = row[best_idx] / total_n if total_n else 0
        p(f"  {site:<22} {reg:<35} {best_lang:<11} {total_n:>4} {share:>6.0%}")
    p("")

    # ----- E. Regional aggregation -----
    p("=" * 80)
    p("E. REGIONAL AGGREGATION  (East / North-central / South-central)")
    p("=" * 80)
    p("")
    region_lang: dict[str, Counter] = defaultdict(Counter)
    for i, site in enumerate(used_sites):
        if site.startswith("Other"):
            continue
        reg = SITE_REGION.get(site, "?")
        # Coarse bin
        if "East" in reg:
            bin_ = "East (Zakros / Palaikastro / Petras / Mokhilos)"
        elif "South-central" in reg:
            bin_ = "South-central (HT / Phaistos / Apodoulou)"
        elif "North-central" in reg:
            bin_ = "North-central (Knossos / Iouktas / Arkalochori)"
        elif "Northwest" in reg:
            bin_ = "Northwest (Khania / Vrysinas)"
        else:
            bin_ = "Other / unknown"
        row = table_rows[i]
        for j, lang in enumerate(LANGUAGES):
            region_lang[bin_][lang] += row[j]

    p(f"  {'region':<55}" + "".join(f"{lang:>11}" for lang in LANGUAGES) + f"{'total':>9}")
    p("  " + "-" * (55 + 11 * len(LANGUAGES) + 9))
    region_rows: list[list[int]] = []
    region_labels: list[str] = []
    for reg, ctr in sorted(region_lang.items(), key=lambda kv: -sum(kv[1].values())):
        row = [ctr.get(lang, 0) for lang in LANGUAGES]
        if sum(row) == 0:
            continue
        region_labels.append(reg)
        region_rows.append(row)
        cells = "".join(f"{c:>11}" for c in row)
        p(f"  {reg:<55}{cells}{sum(row):>9}")
    p("")

    # Region-level chi-square (coarser, larger cells)
    chi2r, dfr, pvalr = chi_square_independence(region_rows)
    p(f"  Region-level chi^2 = {chi2r:.3f}   df = {dfr}   p = {pvalr:.4g}")
    Rr, Cr = len(region_rows), len(LANGUAGES)
    if Rr:
        col_tr = [sum(region_rows[i][j] for i in range(Rr)) for j in range(Cr)]
        row_tr = [sum(r) for r in region_rows]
        Nr = sum(row_tr)
        small_r = sum(
            1 for i in range(Rr) for j in range(Cr)
            if Nr > 0 and (row_tr[i] * col_tr[j] / Nr) < 5
        )
        p(f"  cells with expected < 5 : {small_r} / {Rr * Cr}  "
          f"({100 * small_r / (Rr * Cr):.0f}%)")
    p("")

    # Per-region dominant language
    p("  Per-region dominant language:")
    for i, reg in enumerate(region_labels):
        row = region_rows[i]
        total_n = sum(row)
        if total_n == 0:
            continue
        best_idx = max(range(len(LANGUAGES)), key=lambda k: row[k])
        share = row[best_idx] / total_n
        p(f"    {reg:<55} {LANGUAGES[best_idx]:<11} {row[best_idx]:>4} ({share:.0%})")
    p("")

    # ----- F. Off-island record (Thera, Mycenae, Miletos) -----
    p("=" * 80)
    p("F. OFF-ISLAND FINDS  (Aegean diaspora, contextual only)")
    p("=" * 80)
    p("")
    off_lang: dict[str, Counter] = defaultdict(Counter)
    for fam, ctr in family_site_counts.items():
        lang = STRICT_FAMILY_LANGUAGE[fam][0]
        for site_label, n in ctr.items():
            if site_label.startswith("OFFISLAND:"):
                site = site_label.split(":", 1)[1]
                off_lang[site][lang] += n
    if off_lang:
        for site, ctr in sorted(off_lang.items(), key=lambda kv: -sum(kv[1].values())):
            p(f"  {site:<20}")
            for lang, n in sorted(ctr.items(), key=lambda kv: -kv[1]):
                p(f"      {lang:<11} {n:>3}")
        p("")
    else:
        p("  (no off-island attestations among R158 STRICT families)")
        p("")

    # ----- G. Trade-network interpretation -----
    p("=" * 80)
    p("G. TRADE-NETWORK INTERPRETATION")
    p("=" * 80)
    p("")
    p("Known BA contact patterns:")
    p("  - East Crete (Zakros / Palaikastro / Petras) <-> Cilicia / Levant")
    p("    --> Luwian, Hittite, Hurrian, Akkadian expected.")
    p("  - North Crete (Knossos, Khania) <-> Cycladic / Anatolian coast")
    p("    (Miletus, Iasos) --> Luwian, Pre-Greek expected.")
    p("  - South Crete (HT, Phaistos) <-> Egypt / Levant")
    p("    --> Egyptian / Akkadian / Hurrian expected;")
    p("        also closest to inland palace network (admin focus).")
    p("  - Peak/cave sanctuaries (Iouktas, Psykhro, Arkalochori, Syme)")
    p("    --> Hattic & Pre-Greek theonyms expected (ritual loanwords).")
    p("")
    # Verdict logic
    east_idx = next((i for i, r in enumerate(region_labels) if "East" in r), None)
    south_idx = next((i for i, r in enumerate(region_labels) if "South-central" in r), None)

    def share(row: list[int], lang: str) -> float:
        t = sum(row)
        return row[LANGUAGES.index(lang)] / t if t else 0.0

    east_share_anatolian = 0.0
    south_share_pg = 0.0
    if east_idx is not None:
        er = region_rows[east_idx]
        east_share_anatolian = share(er, "Hittite") + share(er, "Luwian") + share(er, "Hattic")
    if south_idx is not None:
        sr = region_rows[south_idx]
        south_share_pg = share(sr, "Pre-Greek")

    p(f"  East-Crete share of Anatolian (Hittite + Luwian + Hattic) :"
      f" {east_share_anatolian:.0%}")
    p(f"  South-Crete share of Pre-Greek                            :"
      f" {south_share_pg:.0%}")
    p("")

    # ----- H. Honest verdict -----
    p("=" * 80)
    p("H. HONEST VERDICT")
    p("=" * 80)
    p("")
    if pvalr < 0.05 and (Rr * Cr - small_r) >= 0.7 * Rr * Cr:
        verdict = ("REJECT H_0 at region level (p < 0.05 with adequate "
                   "cell counts).  L2 heterogeneity shows real "
                   "geographic stratification.")
    elif pval < 0.05:
        verdict = ("REJECT H_0 at site level (p < 0.05), but many cells "
                   "have expected < 5.  Geographic stratification "
                   "plausible but undersampled.")
    else:
        verdict = ("FAIL TO REJECT H_0.  L2 substrate languages are "
                   "distributed roughly uniformly across find-sites.  "
                   "No directional trade-route signature in this slice.")
    p(f"  {verdict}")
    p("")

    # Diagnostic note on N
    total_atts = sum(sum(r) for r in table_rows)
    p(f"  Total attestation count in contingency table: {total_atts}")
    p(f"  Distinct retained sites in main table        : {len(used_sites)}")
    p(f"  STRICT families analysed                     : "
      f"{len(STRICT_FAMILY_LANGUAGE)}")
    p("")
    p("  CAVEAT.  The corpus is mass-dominated by Hagia Triada (admin")
    p("  tablets); other sites contribute fewer inscriptions and often")
    p("  fewer theonyms.  A 'dominant language' at a sanctuary site")
    p("  with N<10 attestations is descriptive, not statistically")
    p("  decisive.  The region-level table is the more honest test.")
    p("")
    p("=" * 80)
    p("END R161")
    p("=" * 80)

    OUT_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"WROTE  {OUT_PATH}  ({len(lines)} lines)")


if __name__ == "__main__":
    main()
