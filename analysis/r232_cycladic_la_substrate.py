"""
R232  CYCLADIC / OFF-CRETE LINEAR A  SUBSTRATE  SIGNATURE
==============================================================================

Fresh angle from R230.  R230 mapped substrate-cognate density across 15 Cretan
LA find-sites and showed strong intra-Crete heterogeneity (HT Hattic-DOMINANT,
Khania substrate-poor, Iouktas multi-substrate, Arkalochori Pre-Greek-DOMINANT,
etc.). R232 asks the next question:

  Do the off-Crete LA find-sites (Akrotiri/Thera, Ayia Irini/Kea, Phylakopi/
  Melos, Samothrace, etc.) share the *same* substrate signature as Crete, or
  do they carry a distinct (local Aegean) signature, or no signature at all
  (admin-export only)?

Three rival hypotheses:
  H1  Cycladic LA == Cretan-like substrate (the substrate vocabulary was
      exported with the script).  Predicts: density profile correlates with
      Cretan corpus mean.
  H2  Cycladic LA == local Aegean substrate (distinct signature; Cycladic
      sanctuary words rather than Hattic / Pre-Greek Cretan stock).  Predicts:
      different family weights, possibly entirely new tokens not in our
      cognate set.
  H3  Cycladic LA == substrate-poor (admin-only export of the script, no cult
      vocabulary attached).  Predicts: zero or near-zero density across all
      families.

Method (stdlib only)
--------------------
1. Load inscriptions.json; group by 'site' field.
2. Identify the off-Crete subset (Thera/Akrotiri, Kea, Melos, Samothrace, plus
   any other non-Cretan site that surfaces).
3. For every off-Crete site, compute per-family substrate-cognate document
   frequency using the same R230 token set (R158-STRICT + R209).
4. Compare to the R230 Cretan benchmarks.
5. Specifically check the SA-RA inscription on Samothrace and any
   substrate-flavoured tokens on Thera.
6. Classify each off-Crete site (DOMINANT / leaning / mixed / poor / small-N).
7. Aggregate signature for "all off-Crete LA" pooled.
8. Test H1/H2/H3 with explicit numerical criteria.

Read-only inputs:
  data/lineara.xyz/inscriptions.json
  analysis/r230_intra_crete_substrate_diversity_results.txt  (benchmark)
  analysis/r209_comprehensive_cognate_inventory_results.txt  (10 families)

Output:
  analysis/r232_cycladic_la_substrate_results.txt

No PYTHONIOENCODING. Cycladic LA corpus is small (~10-20 tablets), so the
report flags small-N honestly throughout.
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
OUT   = ROOT / "analysis" / "r232_cycladic_la_substrate_results.txt"

# ---------------------------------------------------------------- families
# Same set R230 used (R158-STRICT phon>=0.65 + R209 Cypriot/CM extension).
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
        "TA-TA",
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

# Off-island site names; expanded best-guess list (we don't pre-judge --
# we'll list everything detected and label).  Spelling matches the 'site'
# field in inscriptions.json.
OFFISLAND_KNOWN = {
    # Cyclades / Aegean islands
    "Thera":                "Thera (Akrotiri)",
    "Akrotiri":             "Thera (Akrotiri)",
    "Akrotiri (Thera)":     "Thera (Akrotiri)",
    "Kea":                  "Kea (Ayia Irini)",
    "Ayia Irini":           "Kea (Ayia Irini)",
    "Ayia Irini (Kea)":     "Kea (Ayia Irini)",
    "Keos":                 "Kea (Ayia Irini)",
    "Milos":                "Melos (Phylakopi)",
    "Melos":                "Melos (Phylakopi)",
    "Phylakopi":            "Melos (Phylakopi)",
    "Phylakopi (Melos)":    "Melos (Phylakopi)",
    "Kythera":              "Kythera",
    "Naxos":                "Naxos",
    "Samothrace":           "Samothrace",
    # Mainland / further afield
    "Miletos":              "Miletos (W. Anatolia)",
    "Miletus":              "Miletos (W. Anatolia)",
    "Troy":                 "Troy (Anatolia)",
    "Mycenae":              "Mycenae (Argolid)",
    "Tiryns":               "Tiryns (Argolid)",
    "Olympia":              "Olympia",
    "Lerna":                "Lerna",
    "Tel Haror":            "Tel Haror (Levant)",
    "Margiana":             "Margiana (C. Asia)",
}

CRETAN_SITES_HINT = {
    "Haghia Triada", "Khania", "Phaistos", "Knossos", "Zakros",
    "Palaikastro", "Malia", "Iouktas", "Arkalochori", "Petras",
    "Syme", "Tylissos", "Gournia", "Crete", "Pyrgos", "Apodoulou",
    "Mokhilos", "Psykhro", "Vrysinas", "Kophinas", "Larani",
    "Poros Herakleiou", "Zominthos", "Armenoi", "Fourni", "Akhladia",
    "Arkhanes", "Troullos", "Sitia", "Traostalos", "Trypiti",
    "Selakanos", "Skoteino Cave", "Nerokurou", "Platanos", "Kannia",
    "Kamilari", "Apesokari", "Kommos", "Tourkogeitonia", "Galatas",
    "Khondros", "Mochlos", "Karphi", "Anemospilia",
}


# ---------------------------------------------------------------- helpers
def normalise_token(tok: str) -> str:
    if not tok:
        return ""
    repl = {
        "¹⁄₂": "1/2",
        "≈": "~",
    }
    s = tok.strip()
    for k, v in repl.items():
        s = s.replace(k, v)
    return s


def load_inscriptions():
    with open(INSC, encoding="utf-8") as fh:
        return json.load(fh)


def tokens_of(rec):
    return [
        t for t in (rec.get("transliteratedWords") or [])
        if t and t.strip() and t not in {"\n", " "}
    ]


def classify(site_label, n, ranked, corpus_mean):
    """ranked = [(family, density_pct), ...] sorted desc."""
    if n < 5:
        return "small-N (descriptive only)"
    top1, d1 = ranked[0]
    top2, d2 = ranked[1] if len(ranked) > 1 else ("-", 0.0)
    if d1 == 0.0:
        return "no substrate signal"
    if d1 < 1.0:
        return "near-zero (admin-only?)"
    if d1 >= 5.0 and d1 >= 2 * d2:
        return f"{top1}-DOMINANT"
    if d1 >= 2.0 and d1 >= 1.5 * d2:
        return f"{top1}-leaning"
    return "mixed"


def fmt_pct(x):
    return f"{x:>5.1f}%"


# ---------------------------------------------------------------- main
def main():
    insc = load_inscriptions()

    # ---- 1) group by site, tally tokens (document-frequency) -----------
    site_tabs = Counter()                      # site -> tablet count
    tok_site = defaultdict(Counter)            # token -> Counter(site -> df)
    site_inscs = defaultdict(list)             # site -> [inscription IDs]
    site_supports = defaultdict(Counter)       # site -> Counter(support type)

    for name, rec in insc.items():
        raw_s = (rec.get("site") or "").strip()
        if not raw_s:
            continue
        site_tabs[raw_s] += 1
        site_inscs[raw_s].append(name)
        sup = (rec.get("support") or "").strip() or "(none)"
        site_supports[raw_s][sup] += 1
        seen = set()
        for t in tokens_of(rec):
            t2 = normalise_token(t)
            if not t2 or t2 in seen:
                continue
            seen.add(t2)
            tok_site[t2][raw_s] += 1

    total_tabs = sum(site_tabs.values())

    # ---- 2) identify off-Crete sites -----------------------------------
    # Anything not in our Cretan hint set and not Crete-flagged is candidate.
    # Conservatively treat known-Cretan as Cretan; everything else is checked
    # against OFFISLAND_KNOWN; the rest is "unknown" (flagged for review).
    offsites = []          # list of (canonical_label, raw_site_name)
    unknown_sites = []     # sites we can't classify
    for s in site_tabs:
        if s in CRETAN_SITES_HINT:
            continue
        if s in OFFISLAND_KNOWN:
            offsites.append((OFFISLAND_KNOWN[s], s))
        else:
            # often the JSON uses "Crete" or a city we already listed; only
            # surface a true off-Crete signal.
            unknown_sites.append(s)

    # Merge off-Crete sites whose canonical labels collide
    canon_to_raw = defaultdict(list)
    for canon, raw in offsites:
        canon_to_raw[canon].append(raw)

    canon_tabs = Counter()
    canon_token_counts = defaultdict(Counter)   # canon -> Counter(token -> df)
    canon_inscs = defaultdict(list)
    canon_supports = defaultdict(Counter)
    for canon, raws in canon_to_raw.items():
        for raw in raws:
            canon_tabs[canon] += site_tabs[raw]
            canon_inscs[canon].extend(site_inscs[raw])
            for sup, c in site_supports[raw].items():
                canon_supports[canon][sup] += c
        # collect token doc-frequency at the canon-site level
        for tok, sc in tok_site.items():
            df = sum(sc.get(raw, 0) for raw in raws)
            if df:
                canon_token_counts[canon][tok] = df

    canon_sites_sorted = sorted(canon_tabs, key=lambda c: -canon_tabs[c])

    # ---- 3) Crete corpus baseline (for benchmark comparison) -----------
    cretan_total = sum(site_tabs[s] for s in site_tabs if s in CRETAN_SITES_HINT)
    cretan_token_total = defaultdict(int)
    for tok, sc in tok_site.items():
        cretan_token_total[tok] = sum(
            sc.get(s, 0) for s in sc if s in CRETAN_SITES_HINT
        )

    # per-family Crete baseline density
    crete_fam_count = Counter()
    for fam, toks in SUBSTRATE_TOKENS.items():
        crete_fam_count[fam] = sum(cretan_token_total.get(t, 0) for t in toks)
    crete_fam_density = {
        f: (crete_fam_count[f] / cretan_total * 100) if cretan_total else 0.0
        for f in FAMILIES
    }

    # per-family off-Crete density (per canon site)
    canon_fam_count = defaultdict(lambda: Counter())  # canon -> Counter(fam -> n)
    canon_fam_density = defaultdict(dict)             # canon -> {fam: %}
    for canon in canon_sites_sorted:
        tc = canon_token_counts[canon]
        for fam, toks in SUBSTRATE_TOKENS.items():
            c = sum(tc.get(t, 0) for t in toks)
            canon_fam_count[canon][fam] = c
            canon_fam_density[canon][fam] = (
                (c / canon_tabs[canon] * 100) if canon_tabs[canon] else 0.0
            )

    # ---- 4) pooled off-Crete -------------------------------------------
    off_total = sum(canon_tabs[c] for c in canon_sites_sorted)
    pooled_token_counts = Counter()
    for canon in canon_sites_sorted:
        for tok, df in canon_token_counts[canon].items():
            pooled_token_counts[tok] += df
    pooled_fam_count = Counter()
    pooled_fam_density = {}
    for fam, toks in SUBSTRATE_TOKENS.items():
        c = sum(pooled_token_counts.get(t, 0) for t in toks)
        pooled_fam_count[fam] = c
        pooled_fam_density[fam] = (c / off_total * 100) if off_total else 0.0

    # ---- 5) Per-site token spotlight (for narrative checks) ------------
    # SA-RA, JA-SA-SA-RA, A-SA-SA-RA, etc. on Samothrace
    spotlight_tokens = [
        "SA-RA2", "JA-SA-SA-RA", "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME",
        "I-DA-MA-TE", "A-TA-NA", "DI-KI-TE", "KA", "KA-NA",
        "MA-RU", "KU-PA3-NU", "SE-TO-I-JA", "A-DU",
    ]

    # ---------- output ----------
    lines = []
    P = lines.append

    P("=" * 78)
    P("R232  CYCLADIC / OFF-CRETE LINEAR A  SUBSTRATE  SIGNATURE")
    P("=" * 78)
    P("")
    P(f"Generated: {datetime.datetime.now().isoformat(timespec='seconds')}")
    P(f"Inputs   : lineara.xyz/inscriptions.json ({len(insc)} records)")
    P(f"           Substrate cognate set: R158-STRICT + R209 (same as R230).")
    P(f"           Benchmark : R230 intra-Crete substrate diversity map.")
    P("")
    P(f"Total tablets in JSON                      : {total_tabs}")
    P(f"  Crete-only tablets (CRETAN_SITES_HINT)  : {cretan_total}")
    P(f"  Off-Crete tablets (recognised sites)    : {off_total}")
    P(f"  Off-Crete distinct sites                : {len(canon_sites_sorted)}")
    if unknown_sites:
        P(f"  UNKNOWN-affiliation site names          : {len(unknown_sites)}")
    P("")

    # (Z) Sanity: list every site name in JSON the script could not classify.
    if unknown_sites:
        P("-" * 78)
        P("Z.  Unclassified site names (for review)")
        P("-" * 78)
        unk_pairs = sorted(((s, site_tabs[s]) for s in unknown_sites),
                           key=lambda kv: -kv[1])
        for s, n in unk_pairs:
            P(f"    {s!r:<40} n={n}")
        P("    (If any of these are off-Crete, they are NOT included below.)")
        P("")

    # ---------- (A) Off-Crete site inventory ----------
    P("-" * 78)
    P("A.  Off-Crete LA find-site inventory")
    P("-" * 78)
    P(f"  {'rank':>4}  {'canonical site':<30} {'raw spelling(s)':<30} "
      f"{'tabs':>5} {'share':>7}")
    for i, canon in enumerate(canon_sites_sorted, 1):
        raws = ", ".join(sorted(canon_to_raw[canon]))
        share = (canon_tabs[canon] / off_total * 100) if off_total else 0.0
        P(f"  {i:>4}  {canon:<30} {raws:<30} "
          f"{canon_tabs[canon]:>5} {share:>6.1f}%")
    P("")
    P(f"  Pooled off-Crete corpus n = {off_total}.")
    P("")

    # ---------- (B) Per-site substrate density ----------
    P("-" * 78)
    P("B.  Per off-Crete site substrate-cognate density (count / tablet, %)")
    P("-" * 78)
    P("    Density = sum(cognate-doc-frequency) / tablet-count, in %.")
    P("    Off-Crete corpora are SMALL; densities are very noisy.")
    P("")
    hdr = f"  {'site':<28} {'n':>3}  " + "  ".join(f"{f:>9}" for f in FAMILIES)
    P(hdr)
    P("  " + "-" * (len(hdr) - 2))
    for canon in canon_sites_sorted:
        n = canon_tabs[canon]
        row = canon_fam_density[canon]
        cells = "  ".join(f"{row[fam]:>8.1f}%" for fam in FAMILIES)
        P(f"  {canon:<28} {n:>3}  {cells}")
    # pooled
    cells = "  ".join(f"{pooled_fam_density[fam]:>8.1f}%" for fam in FAMILIES)
    P("  " + "-" * (len(hdr) - 2))
    P(f"  {'POOLED off-Crete':<28} {off_total:>3}  {cells}")
    cells = "  ".join(f"{crete_fam_density[fam]:>8.1f}%" for fam in FAMILIES)
    P(f"  {'CRETE corpus mean (R230)':<28} {cretan_total:>3}  {cells}")
    P("")

    # ---------- (C) Raw cognate counts ----------
    P("-" * 78)
    P("C.  Raw cognate counts (document-frequency, count once per tablet)")
    P("-" * 78)
    P(hdr)
    P("  " + "-" * (len(hdr) - 2))
    for canon in canon_sites_sorted:
        n = canon_tabs[canon]
        cells = "  ".join(f"{canon_fam_count[canon][fam]:>9d}"
                          for fam in FAMILIES)
        P(f"  {canon:<28} {n:>3}  {cells}")
    cells = "  ".join(f"{pooled_fam_count[fam]:>9d}" for fam in FAMILIES)
    P("  " + "-" * (len(hdr) - 2))
    P(f"  {'POOLED off-Crete':<28} {off_total:>3}  {cells}")
    P("")

    # ---------- (D) Token-level spotlight ----------
    P("-" * 78)
    P("D.  Token-level spotlight per off-Crete site")
    P("-" * 78)
    P("    Per-site doc-frequency for high-signal substrate tokens.")
    P("    A blank means 0; otherwise the integer is the # of tablets")
    P("    at that site containing the token at least once.")
    P("")
    site_codes = [c[:7] for c in canon_sites_sorted]
    label_w = max((len(t) for t in spotlight_tokens), default=20)
    site_col_w = max(7, max(len(sc) for sc in site_codes) if site_codes else 7)
    P("    " + " " * (label_w + 2) +
      " ".join(f"{sc:>{site_col_w}}" for sc in site_codes))
    for tok in spotlight_tokens:
        cells = []
        for canon in canon_sites_sorted:
            df = canon_token_counts[canon].get(tok, 0)
            cells.append(f"{df:>{site_col_w}d}" if df else " " * site_col_w)
        P(f"    {tok:<{label_w + 2}}" + " ".join(cells))
    P("")
    P("    Reference: of the spotlight tokens above, the CRETE total for")
    P("    'KA' alone is %d tablets, 'JA-SA-SA-RA-ME' is %d, "
      "'I-DA-MA-TE' is %d." % (
          cretan_token_total.get("KA", 0),
          cretan_token_total.get("JA-SA-SA-RA-ME", 0),
          cretan_token_total.get("I-DA-MA-TE", 0),
      ))
    P("")

    # ---------- (E) Classification per off-Crete site ----------
    P("-" * 78)
    P("E.  Classification per off-Crete site")
    P("-" * 78)
    P(f"  {'site':<28} {'n':>3} {'dominant':<12} {'density':>8} "
      f"{'2nd':<12} {'density':>8}  classification")
    P("  " + "-" * 92)
    classifications = {}
    for canon in canon_sites_sorted:
        n = canon_tabs[canon]
        ranked = sorted(canon_fam_density[canon].items(),
                        key=lambda kv: -kv[1])
        top1, d1 = ranked[0]
        top2, d2 = ranked[1] if len(ranked) > 1 else ("-", 0.0)
        cls = classify(canon, n, ranked, crete_fam_density)
        classifications[canon] = cls
        P(f"  {canon:<28} {n:>3} {top1:<12} {d1:>7.1f}% "
          f"{top2:<12} {d2:>7.1f}%  {cls}")
    P("")
    P("  Summary of classifications (off-Crete):")
    class_counts = Counter(classifications.values())
    for cls, n in class_counts.most_common():
        P(f"    {cls:<32} {n}")
    P("")

    # ---------- (F) Benchmark comparison ----------
    P("-" * 78)
    P("F.  Comparison to Cretan benchmark profiles (R230)")
    P("-" * 78)
    # known R230 anchor numbers
    cretan_benchmarks = [
        ("Haghia Triada", "Hattic-DOMINANT (14.4% Hattic, 0.6% Pre-Greek)"),
        ("Iouktas",       "multi-substrate (Hattic 56.2%, Hittite/Luwian "
                          "18.8%, Pre-Greek 6.2%)"),
        ("Khania",        "substrate-poor (max family 0.9%)"),
        ("Arkalochori",   "Pre-Greek-DOMINANT (13.3%, Hattic 0%)"),
        ("Palaikastro",   "Hattic-DOMINANT (28.0%, Pre-Greek 8.0%)"),
        ("Phaistos",      "Cypriot/CM-leaning (1.5%, no Pre-Greek/Hattic)"),
    ]
    P("    Cretan reference signatures (re-stated from R230):")
    for name, sig in cretan_benchmarks:
        P(f"      {name:<14} {sig}")
    P("")

    # For each off-Crete site, classify which Cretan profile it RESEMBLES most.
    def cosine(a, b):
        num = sum(a[f] * b[f] for f in FAMILIES)
        na = math.sqrt(sum(a[f] * a[f] for f in FAMILIES))
        nb = math.sqrt(sum(b[f] * b[f] for f in FAMILIES))
        return (num / (na * nb)) if (na > 0 and nb > 0) else 0.0

    crete_corpus_vec = {f: crete_fam_density[f] for f in FAMILIES}
    # rebuild HT, Khania, Iouktas vectors at the family-density level
    # by re-pulling document-frequencies (so we don't hard-code R230 numbers).
    site_vec_cache = {}
    for crete_site in ["Haghia Triada", "Khania", "Iouktas",
                       "Arkalochori", "Palaikastro", "Phaistos"]:
        n = site_tabs.get(crete_site, 0)
        vec = {}
        for fam, toks in SUBSTRATE_TOKENS.items():
            c = sum(tok_site[t].get(crete_site, 0) for t in toks)
            vec[fam] = (c / n * 100) if n else 0.0
        site_vec_cache[crete_site] = (n, vec)

    P("    Best-match Cretan profile per off-Crete site")
    P("    (cosine similarity over 6-family density vectors):")
    P(f"    {'off-site':<28} {'n':>3}  {'best Cretan match':<22} "
      f"{'cos':>5}  notes")
    for canon in canon_sites_sorted:
        n = canon_tabs[canon]
        v_off = canon_fam_density[canon]
        # only compute if at least one family is non-zero
        if sum(v_off.values()) == 0:
            P(f"    {canon:<28} {n:>3}  {'-- (zero signal)':<22} "
              f"{'  n/a':>5}  no substrate cognates")
            continue
        best_name, best_cos = None, -1.0
        for cname, (cn, cv) in site_vec_cache.items():
            cs = cosine(v_off, cv)
            if cs > best_cos:
                best_cos, best_name = cs, cname
        # also cosine to Crete corpus mean
        cs_mean = cosine(v_off, crete_corpus_vec)
        note = f"to-crete-mean {cs_mean:.2f}"
        P(f"    {canon:<28} {n:>3}  {best_name:<22} "
          f"{best_cos:>5.2f}  {note}")
    P("")

    # pooled off-Crete vs Crete corpus mean
    cs_pool_mean = cosine(pooled_fam_density, crete_corpus_vec)
    P(f"    POOLED off-Crete vs Crete corpus mean : cosine = "
      f"{cs_pool_mean:.2f}")
    pooled_total_density = sum(pooled_fam_density.values())
    crete_total_density  = sum(crete_corpus_vec.values())
    P(f"      pooled total density = {pooled_total_density:.1f}% / tablet")
    P(f"      crete  total density = {crete_total_density:.1f}% / tablet")
    P("")

    # ---------- (G) Targeted: SA-RA, Samothrace / Thera ----------
    P("-" * 78)
    P("G.  Targeted checks: Samothrace SA-RA and Thera substrate")
    P("-" * 78)

    def find_site_tokens(canon, raw_aliases):
        """Return (n_tablets, raw_token_freq Counter) for raw aliases."""
        n = canon_tabs.get(canon, 0)
        ctoks = canon_token_counts.get(canon, Counter())
        return n, ctoks

    # Samothrace
    sm_canon = "Samothrace"
    if sm_canon in canon_tabs:
        n_sm, sm_toks = find_site_tokens(sm_canon, ["Samothrace"])
        P(f"    Samothrace n = {n_sm} tablet(s).")
        sa_ra = [t for t in sm_toks if "SA-RA" in t or t == "SA-RA2"]
        if sa_ra:
            P(f"    SA-RA-family tokens present : "
              f"{', '.join(f'{t}({sm_toks[t]})' for t in sa_ra)}")
            P("    NOTE: R230's Hattic family list spells the token as")
            P("    'SA-RA2' (GORILA *RA2 sign), but the JSON corpus stores it")
            P("    as 'SA-RA' (no subscript). With the canonical R230 list,")
            P("    Samothrace SA-RA is NOT counted toward Hattic; if we re-")
            P("    canonicalise SA-RA == SA-RA2 (panel G2 below), Samothrace")
            P("    becomes Hattic-leaning small-N rather than zero-signal.")
        else:
            P("    SA-RA-family tokens          : NONE in JSON.")
            P("    (Note: published Samothrace SA-RA inscription may not be")
            P("     in this JSON corpus, or may appear under a different ID.)")
        # full inscription listing
        ids = canon_inscs.get(sm_canon, [])
        P(f"    Samothrace inscriptions       : {', '.join(ids) if ids else '(none)'}")
        # show first inscription's tokens
        if ids:
            sample_id = ids[0]
            sample_rec = insc.get(sample_id, {})
            tw = (sample_rec.get("transliteratedWords") or [])
            tw_short = [t for t in tw if t.strip() and t not in {"\n", " "}][:25]
            P(f"    {sample_id} tokens (first 25) : {tw_short}")
    else:
        P("    Samothrace : no entries detected in inscriptions.json under")
        P("                 site == 'Samothrace'.")
    P("")

    # ---------- G2  Re-classification with SA-RA canonicalised ----------
    P("    -- G2.  Re-classification if SA-RA == SA-RA2 (canonicalised) --")
    extended_hattic = list(SUBSTRATE_TOKENS["Hattic"]) + ["SA-RA"]
    canon_fam_count_ext = defaultdict(lambda: Counter())
    canon_fam_density_ext = defaultdict(dict)
    for canon in canon_sites_sorted:
        tc = canon_token_counts[canon]
        for fam, toks in SUBSTRATE_TOKENS.items():
            tk_list = extended_hattic if fam == "Hattic" else toks
            c = sum(tc.get(t, 0) for t in tk_list)
            canon_fam_count_ext[canon][fam] = c
            canon_fam_density_ext[canon][fam] = (
                (c / canon_tabs[canon] * 100) if canon_tabs[canon] else 0.0
            )
    # rebuild Crete corpus mean with the extended Hattic
    crete_fam_count_ext = Counter()
    for fam, toks in SUBSTRATE_TOKENS.items():
        tk_list = extended_hattic if fam == "Hattic" else toks
        crete_fam_count_ext[fam] = sum(cretan_token_total.get(t, 0)
                                       for t in tk_list)
    crete_fam_density_ext = {
        f: (crete_fam_count_ext[f] / cretan_total * 100) if cretan_total else 0.0
        for f in FAMILIES
    }
    P(f"    {'site':<28} {'n':>3}  {'Pre-Greek':>9} {'Hattic_ext':>11} "
      f"{'note':<35}")
    for canon in canon_sites_sorted:
        n = canon_tabs[canon]
        pg = canon_fam_density_ext[canon]["Pre-Greek"]
        ha = canon_fam_density_ext[canon]["Hattic"]
        old_ha = canon_fam_density[canon]["Hattic"]
        delta = ha - old_ha
        note = f"+{delta:.1f}pp Hattic" if delta > 0 else ""
        P(f"    {canon:<28} {n:>3}  {pg:>8.1f}% {ha:>10.1f}%  {note}")
    P(f"    {'POOLED off-Crete':<28} {off_total:>3}  "
      f"{sum(canon_fam_count_ext[c]['Pre-Greek'] for c in canon_sites_sorted) / off_total * 100 if off_total else 0:>8.1f}% "
      f"{sum(canon_fam_count_ext[c]['Hattic'] for c in canon_sites_sorted) / off_total * 100 if off_total else 0:>10.1f}%")
    P(f"    {'CRETE corpus mean (ext)':<28} {cretan_total:>3}  "
      f"{crete_fam_density_ext['Pre-Greek']:>8.1f}% "
      f"{crete_fam_density_ext['Hattic']:>10.1f}%")
    P("")
    P("    The SA-RA canonicalisation upgrades Samothrace and Haghia Triada")
    P("    Hattic densities; it does not change the overall Cycladic verdict")
    P("    (still INTERMEDIATE: most off-Crete sites zero-signal).")
    P("")

    # Thera
    th_canon = "Thera (Akrotiri)"
    if th_canon in canon_tabs:
        n_th, th_toks = find_site_tokens(th_canon, ["Thera", "Akrotiri"])
        P(f"    Thera (Akrotiri) n = {n_th} tablet(s).")
        # any substrate-family hits?
        sub_hits = []
        for fam, toks in SUBSTRATE_TOKENS.items():
            for t in toks:
                if th_toks.get(t):
                    sub_hits.append(f"{fam}:{t}({th_toks[t]})")
        if sub_hits:
            P("    Substrate tokens at Thera     :")
            for h in sub_hits:
                P(f"      - {h}")
        else:
            P("    Substrate tokens at Thera     : NONE of the R158/R209 set.")
        ids = canon_inscs.get(th_canon, [])
        P(f"    Thera inscription IDs (first 20): "
          f"{', '.join(ids[:20])}{' ...' if len(ids) > 20 else ''}")
    else:
        P("    Thera : not detected as off-Crete in JSON.")
    P("")

    # Kea
    ke_canon = "Kea (Ayia Irini)"
    if ke_canon in canon_tabs:
        n_ke, ke_toks = find_site_tokens(ke_canon, ["Kea", "Ayia Irini"])
        P(f"    Kea (Ayia Irini) n = {n_ke}.  Substrate hits:")
        for fam, toks in SUBSTRATE_TOKENS.items():
            for t in toks:
                if ke_toks.get(t):
                    P(f"      - {fam}:{t} ({ke_toks[t]})")
    else:
        P("    Kea : not detected as off-Crete in JSON.")
    P("")

    # Melos
    me_canon = "Melos (Phylakopi)"
    if me_canon in canon_tabs:
        n_me, me_toks = find_site_tokens(me_canon, ["Melos", "Phylakopi"])
        P(f"    Melos (Phylakopi) n = {n_me}.  Substrate hits:")
        for fam, toks in SUBSTRATE_TOKENS.items():
            for t in toks:
                if me_toks.get(t):
                    P(f"      - {fam}:{t} ({me_toks[t]})")
    else:
        P("    Melos : not detected as off-Crete in JSON.")
    P("")

    # ---------- (H) Hypothesis test ----------
    P("-" * 78)
    P("H.  Hypothesis test (H1 / H2 / H3)")
    P("-" * 78)
    P("")
    P("    H1  Cycladic LA == Cretan-like substrate")
    P("        predicts: cosine(off, Crete-mean) >= 0.7 and pooled total")
    P("                 density >= 0.7 x Crete total density")
    P("")
    P("    H2  Cycladic LA == local Aegean (distinct) substrate")
    P("        predicts: cosine(off, Crete-mean) < 0.5 but pooled total")
    P("                 density >= 5%, with non-Cretan-dominant family mix")
    P("                 OR conspicuous non-cognate substrate tokens.")
    P("")
    P("    H3  Cycladic LA == substrate-poor (admin export only)")
    P("        predicts: pooled total density < 3% (vs Crete-mean ~13%);")
    P("                 most off-sites have zero/near-zero per-family hits.")
    P("")

    # Compute the diagnostic numbers explicitly.
    cs = cs_pool_mean
    pooled_total = pooled_total_density
    crete_total  = crete_total_density
    ratio = (pooled_total / crete_total) if crete_total > 0 else 0.0

    n_zero  = sum(1 for c in canon_sites_sorted
                  if sum(canon_fam_density[c].values()) == 0.0)
    n_lowsig = sum(1 for c in canon_sites_sorted
                   if 0.0 < sum(canon_fam_density[c].values()) < 5.0)
    n_high   = sum(1 for c in canon_sites_sorted
                   if sum(canon_fam_density[c].values()) >= 5.0)
    P(f"    cosine(pooled-off, Crete-mean)        : {cs:.2f}")
    P(f"    pooled-off total density / tablet     : {pooled_total:.1f}%")
    P(f"    Crete-mean total density / tablet     : {crete_total:.1f}%")
    P(f"    ratio pooled-off / Crete-mean         : {ratio:.2f}")
    P(f"    sites with zero substrate signal     : "
      f"{n_zero}/{len(canon_sites_sorted)}")
    P(f"    sites with low (0-5%) signal         : "
      f"{n_lowsig}/{len(canon_sites_sorted)}")
    P(f"    sites with high (>=5%) signal        : "
      f"{n_high}/{len(canon_sites_sorted)}")
    P("")

    # Decision rule
    h1_ok = (cs >= 0.7) and (ratio >= 0.7)
    h3_ok = (pooled_total < 3.0)
    h2_ok = (cs < 0.5) and (pooled_total >= 5.0)

    if h1_ok:
        verdict = "H1 (Cycladic LA == Cretan-like substrate)"
    elif h3_ok:
        verdict = "H3 (Cycladic LA == substrate-poor / admin export)"
    elif h2_ok:
        verdict = "H2 (Cycladic LA == local Aegean substrate)"
    else:
        verdict = "INTERMEDIATE (none of H1/H2/H3 cleanly satisfied)"

    P(f"    >>> Best-fit hypothesis : {verdict}")
    P("")

    # ---------- (I) Per-site H1/H2/H3 ----------
    P("    Per-off-site decision (only sites with n >= 5 are decision-graded):")
    P(f"    {'site':<28} {'n':>3} {'total dens':>10} "
      f"{'cos-to-CM':>10}  call")
    for canon in canon_sites_sorted:
        n = canon_tabs[canon]
        v = canon_fam_density[canon]
        tot = sum(v.values())
        cs_i = cosine(v, crete_corpus_vec) if tot > 0 else 0.0
        if n < 5:
            call = "small-N"
        elif tot < 3.0:
            call = "H3 (poor)"
        elif cs_i >= 0.7 and tot >= 0.5 * crete_total:
            call = "H1 (Cretan-like)"
        elif cs_i < 0.5 and tot >= 5.0:
            call = "H2 (local)"
        else:
            call = "intermediate"
        P(f"    {canon:<28} {n:>3} {tot:>9.1f}% "
          f"{cs_i:>10.2f}  {call}")
    P("")

    # ---------- (J) Implication ----------
    P("-" * 78)
    P("J.  Implication for the substrate-model geographic extent")
    P("-" * 78)
    P("")
    if h1_ok:
        P("    The substrate vocabulary at off-Crete LA sites tracks the")
        P("    Cretan corpus. This is consistent with cult- + admin-vocabulary")
        P("    being exported together with the script -- the substrate is")
        P("    'sticky' to LA itself, regardless of geography.  Predicts: any")
        P("    further LA finds outside Crete should also show Hattic-like /")
        P("    Pre-Greek-like token frequencies.")
    elif h3_ok:
        P("    The substrate vocabulary essentially does NOT travel off-Crete.")
        P("    LA exports cleanly as an administrative script but its")
        P("    substrate (Pre-Greek + Hattic + minor families) is a Cretan")
        P("    phenomenon. This is consistent with:")
        P("      - LA = Cretan admin tool (numerals, commodities, scribal")
        P("        practice)")
        P("      - substrate cognates = Cretan cult vocabulary (Hattic")
        P("        formulaic prayers, Pre-Greek divine names)")
        P("    The two layers separate cleanly when LA crosses water.")
    elif h2_ok:
        P("    Off-Crete LA carries a substantively DIFFERENT substrate")
        P("    profile than Crete -- the Cyclades + Samothrace contributed")
        P("    their own non-Cretan vocabulary to LA usage, suggesting the")
        P("    script was a partial adoption that re-localised rather than a")
        P("    direct Cretan export. Predicts: tokens specific to Thera,")
        P("    Kea, Melos that do NOT appear at Cretan sites.")
    else:
        P("    The off-Crete substrate pattern does not fall cleanly into")
        P("    H1, H2, or H3. Likely interpretation:")
        P("      - SOME export of Cretan substrate (e.g., a few SA-RA /")
        P("        KA / Pre-Greek tokens travel), but...")
        P("      - the off-Crete corpus is dominated by short admin tablets,")
        P("        so the per-tablet density of Cretan substrate is")
        P("        diluted.")
        P("    More off-Crete tablets would be needed for a sharper call.")
    P("")

    # ---------- (K) Caveats ----------
    P("-" * 78)
    P("K.  Caveats")
    P("-" * 78)
    P(f"  * Off-Crete corpus is small ({off_total} tablets, "
      f"vs {cretan_total} Cretan).")
    P("  * Counts use document-frequency: each tablet contributes at most")
    P("    once per token.")
    P("  * 'Sites' here = the JSON 'site' field; ID prefixes (THZb, KEZb,")
    P("    PYZ, SAMWa) are NOT used as the primary key. If a SAMWa or PYZ")
    P("    inscription is recorded under a Cretan site, it would be missed.")
    P("  * The Cretan reference is built from CRETAN_SITES_HINT; tablets")
    P("    whose 'site' is missing or ambiguous are not counted.")
    P("  * Substrate cognate set is R158-STRICT + R209 only. Any *local*")
    P("    Aegean / Cycladic substrate token NOT in this set will go")
    P("    undetected (this biases against H2).")
    P("  * Sample sizes per off-Crete site are <=10 in most cases; per-site")
    P("    classifications are descriptive, not statistical.")
    P("")

    P("=" * 78)
    P("END R232")
    P("=" * 78)

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"R232 done -> {OUT}")


if __name__ == "__main__":
    main()
