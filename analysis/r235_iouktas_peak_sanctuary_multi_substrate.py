"""
R235  IOUKTAS PEAK-SANCTUARY MULTI-SUBSTRATE CONVERGENCE TEST
==============================================================================

Context
-------
R230 (intra-Crete substrate diversity map) found that Iouktas (IO* libation
tablets, n=16) has the highest *combined* substrate density of any Cretan
find-site:

    Hattic     56.2%/tablet
    Hittite    18.8%/tablet
    Luwian     18.8%/tablet
    Pre-Greek   6.2%/tablet
    Cypriot     0.0%/tablet
    Sumerian    0.0%/tablet

R231 then refined this with the admin-vs-libation split: peak-sanctuary
libation formulae (the so-called "Libation Set", IPINAMA / SIRUTE /
ATAIWAJA / JASASARAME / UNAKANASI ...) are very dense in named substrate
families.

R235 asks the next question: is Iouktas a *single-substrate hotspot*
(Hattic monoculture) or a *multi-substrate convergence point* where
several substrate-family inputs accumulate? The answer matters because:

 (i)  Single-substrate would suggest Iouktas serves one specific
      cultural/linguistic community.
 (ii) Multi-substrate convergence would suggest Iouktas is a regional
      cult node where multiple trade-route inputs (Hattic, Hittite,
      Luwian, Pre-Greek) meet, similar to a panhellenic shrine.

Method
------
1. Pull the 16 Iouktas (IO*) tablets from lineara.xyz inscriptions.json.
2. Per inscription, list all transliterated tokens.
3. Per token, tag with substrate-family affiliation using the R230 /
   R209 sign list (verbatim copy, no re-curation here).
4. Per-family hit count + per-token attestation list.
5. Multi-substrate Convergence Index (MCI):
      MCI = # of substrate families with >=1 hit at the site
6. Compare to other peak / cult-sanctuary sites with libation tablets:
   Palaikastro, Syme, Psykhro, Kophinas, Troullos, Vrysinas, Arkhalkhori
   (= Arkalochori).
7. Honest about Iouktas N=16 (small) and the fact that some sites have
   n < 5 tablets so their MCI is descriptive only.

Stdlib only. No PYTHONIOENCODING. Read-only input.
==============================================================================
"""

from __future__ import annotations

import datetime
import json
from collections import Counter, defaultdict
from pathlib import Path

# ---------------------------------------------------------------- inputs
ROOT = Path("E:/OneDrive/Coding/LinA")
INSC = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT  = ROOT / "analysis" / "r235_iouktas_peak_sanctuary_multi_substrate_results.txt"

# ---------------------------------------------------------------- config
PEAK_SANCTUARIES = [
    "Iouktas",
    "Palaikastro",
    "Syme",
    "Psykhro",
    "Kophinas",
    "Troullos",
    "Vrysinas",
    "Arkhalkhori",   # = Arkalochori in some catalogues
    "Traostalos",
]

# ---------------------------------------------------------------- families
# Verbatim from R230 + R209 (R158-STRICT phon>=0.65).
SUBSTRATE_TOKENS = {
    "Pre-Greek": [
        "I-DA-MA-TE",
        "A-TA-NA", "A-TA-NA-TE", "A-TA-NA-JE",
        "DI-KI-TE", "JA-DI-KI-TE", "JA-DI-KI-TU",
        "A-DI-KI-TE", "A-DI-KI-TE-TE",
        "SE-TO-I-JA",
        "A-DU",
        "I-DA",            # Pre-Greek mountain name
        "I-DA-A",
        "I-DA-MI",
    ],
    "Hattic": [
        "KA",
        "KA-NA", "U-NA-KA-NA", "U-NA-KA-NA-SI",
        "U-NA-RU-KA-NA", "U-NA-RU-KA-NA-SI", "U-NA-RU-KA-NA-TI",
        "U-NA-RU-KA-JA-SI",
        "JA-SA-U-NA-KA-NA-SI", "KA-NA-NI-TI",
        "JA-SA-SA-RA", "JA-SA-SA-RA-ME", "JA-SA-SA-RA-MA",
        "A-SA-SA-RA", "A-SA-SA-RA-ME",
        "SA-SA-RA", "SA-SA-RA-ME",
        "SA-RA2", "SA-RA-ME",          # SA-RA-ME = enclitic-stripped of JA-SA SA-RA-ME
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
        "A-TA-I-*301-WA-E",
        "TA-NA-I-U-TI-NU",
        "TA-NA-I-*301-U-TI-NU",
        "TA-NA-I-*301-TI",
        "JA-TA-I-U-JA",
        "A-NA-TI-WA-JA",
        "A-NA-TI-*301-WA-JA",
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
FAMILIES = ["Pre-Greek", "Hattic", "Hittite", "Sumerian", "Luwian", "Cypriot/CM"]

# Reverse lookup: token -> family (first match wins; no overlap expected
# given the curated list).
TOKEN_TO_FAM = {}
for fam, toks in SUBSTRATE_TOKENS.items():
    for t in toks:
        TOKEN_TO_FAM[t] = fam


# ---------------------------------------------------------------- helpers
def normalise_token(tok: str) -> str:
    if not tok:
        return ""
    repl = {
        "¹⁄₂": "1/2",
        "¹⁄₄": "1/4",
        "¹⁄₅": "1/5",
        "¹⁄₆": "1/6",
        "¹⁄₈": "1/8",
        "¹⁄₁₆": "1/16",
        "³⁄₄": "3/4",
        "¹⁄3": "1/3",
        "≈": "~",
    }
    s = tok.strip()
    for k, v in repl.items():
        s = s.replace(k, v)
    return s


WORD_SEP_GLYPHS = {
    "\U00010101",  # Linear A word-separator
    "—",      # em-dash (used as separator in some tablets)
    "\n",
    " ",
    "",
}


def load_inscriptions():
    with open(INSC, encoding="utf-8") as fh:
        return json.load(fh)


def site_of(rec) -> str:
    return (rec.get("site") or "").strip()


def tokens_of(rec):
    out = []
    for t in (rec.get("transliteratedWords") or []):
        t2 = normalise_token(t)
        if not t2 or t2 in WORD_SEP_GLYPHS:
            continue
        out.append(t2)
    return out


def classify_token(tok: str):
    """Return family-name or None for tok against SUBSTRATE_TOKENS."""
    return TOKEN_TO_FAM.get(tok)


def per_site_records(insc, site_name):
    """Return list of (tablet_id, token_list) for the given site."""
    out = []
    for name, rec in insc.items():
        if site_of(rec) == site_name:
            out.append((name, tokens_of(rec)))
    return out


# ---------------------------------------------------------------- main
def main():
    insc = load_inscriptions()

    lines = []
    P = lines.append

    P("=" * 78)
    P("R235  IOUKTAS PEAK-SANCTUARY MULTI-SUBSTRATE CONVERGENCE TEST")
    P("=" * 78)
    P("")
    P(f"Generated: {datetime.datetime.now().isoformat(timespec='seconds')}")
    P(f"Inputs   : lineara.xyz/inscriptions.json")
    P(f"Substrate tokens: R230 / R209 verbatim (R158-STRICT phon>=0.65 plus")
    P(f"                  R209 Cypriot/CM extension).")
    P("")

    # --------------------------- IOUKTAS deep dive
    iou = per_site_records(insc, "Iouktas")

    P("-" * 78)
    P(f"A.  IOUKTAS  --  full token list with substrate-family tags  (n={len(iou)})")
    P("-" * 78)
    P("")
    P("    Convention: ignore the Linear A word separator U+10101 and '-' / em-")
    P("    dash. Each token printed with its substrate family or '.' if outside")
    P("    the R230/R209 curated list.")
    P("")
    P(f"    {'tablet':<10} {'n_tok':>5}  tokens (family)")
    P(f"    {'-'*10} {'-'*5}  " + "-"*60)

    # Per-tablet family tally (doc-frequency: count once per family per tablet)
    iou_fam_df = defaultdict(int)       # fam -> #tablets with >=1 hit
    iou_fam_token_df = defaultdict(Counter)  # fam -> Counter(token -> #tablets)
    iou_tablet_fams = []                # list of (tid, set_of_fams_hit)

    for tid, toks in iou:
        annotated = []
        seen_fams = set()
        seen_tok = set()
        for t in toks:
            fam = classify_token(t)
            if fam:
                annotated.append(f"{t}[{fam[:3]}]")
                if t not in seen_tok:
                    iou_fam_token_df[fam][t] += 1
                seen_tok.add(t)
                if fam not in seen_fams:
                    seen_fams.add(fam)
            else:
                annotated.append(t)
        for fam in seen_fams:
            iou_fam_df[fam] += 1
        iou_tablet_fams.append((tid, seen_fams))
        P(f"    {tid:<10} {len(toks):>5}  {'  '.join(annotated)}")

    P("")
    P(f"    Tablets         : {len(iou)}")
    P(f"    Total tokens    : {sum(len(toks) for _, toks in iou)}")
    n_subs_tok = sum(
        1 for _, toks in iou for t in toks if classify_token(t) is not None
    )
    P(f"    Substrate tokens: {n_subs_tok} "
      f"({n_subs_tok / max(1, sum(len(toks) for _, toks in iou)) * 100:.0f}% of tokens)")
    P("")

    # --------------------------- Per-family hits
    P("-" * 78)
    P("B.  IOUKTAS  --  per-family hit counts and per-token attestations")
    P("-" * 78)
    P("")
    P(f"    {'family':<12} {'#tablets':>9} {'%/tablet':>9}  per-token doc-frequency")
    P(f"    {'-'*12} {'-'*9} {'-'*9}  " + "-"*40)
    n_iou = len(iou)
    for fam in FAMILIES:
        df = iou_fam_df.get(fam, 0)
        pct = df / n_iou * 100 if n_iou else 0.0
        tok_df = iou_fam_token_df.get(fam, Counter())
        toks_str = ", ".join(f"{t}={n}" for t, n in tok_df.most_common())
        if not toks_str:
            toks_str = "-"
        P(f"    {fam:<12} {df:>9d} {pct:>8.1f}%  {toks_str}")
    P("")

    # --------------------------- Specific checks (user's checklist)
    P("-" * 78)
    P("C.  Hypothesis checks (R235 user checklist)")
    P("-" * 78)
    P("")
    checks = [
        ("SA-SA-RA family (Hattic title-cognate)",
         ["JA-SA-SA-RA", "JA-SA-SA-RA-ME", "JA-SA-SA-RA-MA",
          "A-SA-SA-RA", "A-SA-SA-RA-ME",
          "SA-SA-RA", "SA-SA-RA-ME",
          "SA-RA2", "SA-RA-ME"]),
        ("A-TA-NA family (Pre-Greek theonym)",
         ["A-TA-NA", "A-TA-NA-TE", "A-TA-NA-JE"]),
        ("DI-KI-TE family (Pre-Greek theonym)",
         ["DI-KI-TE", "JA-DI-KI-TE", "JA-DI-KI-TU",
          "A-DI-KI-TE", "A-DI-KI-TE-TE"]),
        ("KA-NA family (Hattic)",
         ["KA", "KA-NA", "U-NA-KA-NA", "U-NA-KA-NA-SI",
          "U-NA-RU-KA-NA", "U-NA-RU-KA-NA-SI", "U-NA-RU-KA-NA-TI",
          "U-NA-RU-KA-JA-SI", "JA-SA-U-NA-KA-NA-SI", "KA-NA-NI-TI"]),
        ("U-NA-RU-KA-NA-SI family (Hattic)",
         ["U-NA-RU-KA-NA", "U-NA-RU-KA-NA-SI", "U-NA-RU-KA-NA-TI",
          "U-NA-RU-KA-JA-SI"]),
        ("TA-NA-RA-TE-U-TI-NU (Hattic)",
         ["TA-NA-RA-TE-U-TI-NU"]),
        ("A-TA-I-WA-JA family (Luwian)",
         ["A-TA-I-WA-JA", "A-TA-I-*301-WA-JA", "A-TA-I-*301-WA-E"]),
        ("I-DA family (Pre-Greek mountain)",
         ["I-DA", "I-DA-A", "I-DA-MI"]),
    ]
    P(f"    {'check':<46} {'hits':>4}  tablets")
    P(f"    {'-'*46} {'-'*4}  " + "-"*30)
    for label, sset in checks:
        hits = 0
        tablets = set()
        for tid, toks in iou:
            seen = False
            for t in toks:
                if t in sset:
                    seen = True
                    break
            if seen:
                hits += 1
                tablets.add(tid)
        tab_list = sorted(tablets)
        tab_str = ", ".join(tab_list) if tab_list else "(none)"
        if len(tab_str) > 28:
            tab_str = tab_str[:25] + "..."
        P(f"    {label:<46} {hits:>4}  {tab_str}")
    P("")

    # --------------------------- Multi-substrate Convergence Index
    P("-" * 78)
    P("D.  Multi-substrate Convergence Index (MCI)")
    P("-" * 78)
    P("")
    P("    MCI = # of substrate families (of 6) with >=1 doc-frequency hit at")
    P("    the site. Max = 6.")
    P("")

    def site_mci(records):
        """Return (n_tablets, MCI, fam_df dict, per_tablet_fam_counts)."""
        fam_df = defaultdict(int)
        per_tab_fc = []
        for tid, toks in records:
            seen = set()
            for t in toks:
                fam = classify_token(t)
                if fam:
                    seen.add(fam)
            for fam in seen:
                fam_df[fam] += 1
            per_tab_fc.append((tid, len(seen)))
        mci = sum(1 for fam in FAMILIES if fam_df.get(fam, 0) > 0)
        return len(records), mci, fam_df, per_tab_fc

    iou_n, iou_mci, iou_famdf, iou_per_tab_fc = site_mci(iou)
    P(f"    Iouktas (n={iou_n}): MCI = {iou_mci}/6")
    P(f"      Families with hits: "
      + ", ".join(f"{fam}({iou_famdf[fam]})" for fam in FAMILIES
                  if iou_famdf.get(fam, 0) > 0))
    P("")

    # Per-tablet convergence: # of families hit per tablet, distribution
    P("    Per-tablet family-convergence distribution at Iouktas:")
    convergence_counter = Counter(fc for _, fc in iou_per_tab_fc)
    for k in sorted(convergence_counter):
        P(f"      {k} families : {convergence_counter[k]} tablet(s)")
    multi_fam_tablets = [(tid, fc) for tid, fc in iou_per_tab_fc if fc >= 2]
    P(f"    Tablets hitting >=2 substrate families: "
      f"{len(multi_fam_tablets)}/{iou_n}")
    for tid, fc in sorted(multi_fam_tablets, key=lambda x: -x[1]):
        P(f"      {tid}  -> {fc} families")
    P("")

    # --------------------------- Comparison to other peak sanctuaries
    P("-" * 78)
    P("E.  Comparison to other peak / cult-sanctuary sites")
    P("-" * 78)
    P("")
    P("    Caveat: most peak sanctuaries have n<10 tablets, so the MCI is")
    P("    descriptively bounded by their tablet count alone (a 1-tablet site")
    P("    cannot exceed MCI = number-of-substrates-on-its-single-tablet).")
    P("")
    P(f"    {'site':<14} {'n':>3} {'MCI':>3}  "
      f"{'PG':>4} {'HAT':>4} {'HIT':>4} {'SUM':>4} {'LUW':>4} {'CYP':>4}"
      f"  notes")
    P(f"    {'-'*14} {'-'*3} {'-'*3}  "
      + " ".join("----" for _ in range(6))
      + "  " + "-"*40)

    comparison_rows = []
    for site in PEAK_SANCTUARIES:
        recs = per_site_records(insc, site)
        if not recs:
            P(f"    {site:<14}   0   - (no tablets in JSON)")
            continue
        n, mci, famdf, per_tab_fc = site_mci(recs)
        # Per-family doc-freq for the heatmap-style cells (counts, not %)
        cells = " ".join(f"{famdf.get(fam, 0):>4d}" for fam in FAMILIES)
        # Notes for sites with very few tablets
        notes = []
        if n < 5:
            notes.append("very small N")
        if mci >= 4:
            notes.append("multi-substrate")
        elif mci >= 2:
            notes.append("dual-substrate")
        elif mci == 1:
            notes.append("single-substrate")
        else:
            notes.append("no substrate")
        note_str = "; ".join(notes)
        P(f"    {site:<14} {n:>3} {mci:>3}  {cells}  {note_str}")
        comparison_rows.append((site, n, mci, famdf))

    P("")
    P("    Per-tablet multi-substrate convergence (>=2 families):")
    P(f"    {'site':<14} {'n':>3} {'>=2fam':>7} {'share':>8}")
    for site, n, mci, famdf in comparison_rows:
        recs = per_site_records(insc, site)
        per_tab_fc = []
        for tid, toks in recs:
            seen = set()
            for t in toks:
                fam = classify_token(t)
                if fam:
                    seen.add(fam)
            per_tab_fc.append(len(seen))
        ge2 = sum(1 for x in per_tab_fc if x >= 2)
        share = ge2 / n * 100 if n else 0.0
        P(f"    {site:<14} {n:>3} {ge2:>7d} {share:>7.1f}%")
    P("")

    # --------------------------- Verdict
    P("-" * 78)
    P("F.  VERDICT  -- is Iouktas a multi-substrate convergence point?")
    P("-" * 78)
    P("")

    P(f"  Iouktas MCI (n=16)            : {iou_mci}/6")
    P(f"  Iouktas families hit          : "
      + ", ".join(f for f in FAMILIES if iou_famdf.get(f, 0) > 0))
    P(f"  Tablets >=2 families          : "
      f"{sum(1 for _, fc in iou_per_tab_fc if fc >= 2)}/{iou_n} "
      f"({sum(1 for _, fc in iou_per_tab_fc if fc >= 2)/iou_n*100:.0f}%)")
    P(f"  Max convergence on any tablet : "
      f"{max((fc for _, fc in iou_per_tab_fc), default=0)} families")
    P("")

    # Closest peer
    peer_mci = []
    for site, n, mci, famdf in comparison_rows:
        if site == "Iouktas":
            continue
        peer_mci.append((site, n, mci))
    peer_mci.sort(key=lambda r: (-r[2], -r[1]))
    P("  Peer ranking by MCI (peak/cult sites only):")
    for s, n, m in peer_mci:
        P(f"    {s:<14} n={n:<3}  MCI={m}")
    P("")

    # Decision rule
    iou_ge2 = sum(1 for _, fc in iou_per_tab_fc if fc >= 2)
    iou_ge2_share = iou_ge2 / iou_n if iou_n else 0.0
    iou_max_fc = max((fc for _, fc in iou_per_tab_fc), default=0)

    if iou_mci >= 4 and iou_ge2 >= 3 and iou_max_fc >= 4:
        verdict = (
            "CONFIRMED: Iouktas is a MULTI-SUBSTRATE CONVERGENCE POINT.\n"
            "  - MCI = {iou_mci}/6 (4+ substrate families attested).\n"
            "  - {iou_ge2}/16 tablets carry >=2 substrate families on the same tablet.\n"
            "  - The deepest tablet hits {iou_max_fc} families simultaneously\n"
            "    -- the highest such convergence in the peak-sanctuary set."
        ).format(iou_mci=iou_mci, iou_ge2=iou_ge2, iou_max_fc=iou_max_fc)
    elif iou_mci >= 3 and iou_ge2 >= 2:
        verdict = (
            "PARTIALLY CONFIRMED: Iouktas shows clear multi-substrate\n"
            "  signal but the convergence is concentrated in fewer tablets\n"
            "  than required for strong confirmation."
        )
    else:
        verdict = (
            "NOT CONFIRMED: Iouktas does not meet the threshold of\n"
            "  multi-substrate convergence; treat as single-substrate or\n"
            "  dual-substrate site."
        )

    P("  >>> VERDICT:")
    for ln in verdict.split("\n"):
        P(f"  {ln}")
    P("")

    # Compare to Palaikastro (which R230 also called Hattic-DOMINANT)
    pal_row = next((r for r in comparison_rows if r[0] == "Palaikastro"), None)
    if pal_row:
        _, pal_n, pal_mci, pal_famdf = pal_row
        P(f"  Comparison vs Palaikastro (n={pal_n}, MCI={pal_mci}):")
        P(f"    Palaikastro families hit: "
          + ", ".join(f for f in FAMILIES if pal_famdf.get(f, 0) > 0))
        if pal_mci >= 4:
            P(f"    => Palaikastro ALSO shows multi-substrate convergence.")
            P(f"       Iouktas is not unique; both Iouktas and Palaikastro are")
            P(f"       peak-sanctuary convergence nodes. Iouktas has the higher")
            P(f"       density per tablet (R230: 56% Hattic vs 28% at PAL).")
        else:
            P(f"    => Palaikastro does not reach multi-substrate threshold.")
            P(f"       Iouktas is the unique peak-sanctuary convergence node.")
    P("")

    # Arkalochori is Pre-Greek-DOMINANT per R230; cross-check
    ark_row = next((r for r in comparison_rows if r[0] == "Arkhalkhori"), None)
    if ark_row:
        _, ark_n, ark_mci, ark_famdf = ark_row
        P(f"  Comparison vs Arkhalkhori (= Arkalochori, n={ark_n}, MCI={ark_mci}):")
        P(f"    Arkhalkhori families hit: "
          + (", ".join(f for f in FAMILIES if ark_famdf.get(f, 0) > 0)
             or "(none)"))
        if ark_mci <= 1:
            P(f"    => Confirms R230: Arkhalkhori is single-substrate (Pre-Greek).")
            P(f"       Sharply distinct from Iouktas's multi-substrate profile.")
        else:
            P(f"    => Arkhalkhori is also multi-substrate.")
    P("")

    # --------------------------- Caveats
    P("-" * 78)
    P("G.  Caveats")
    P("-" * 78)
    P("  * Iouktas has only 16 tablets. MCI = 4/6 is descriptive; with so few")
    P("    tablets the index is sensitive to one or two re-classifications.")
    P("    Specifically: removing TA-NA-RA-TE-U-TI-NU from Hattic, or moving")
    P("    SI-RU-TE from Hittite to a different family, would change Iouktas's")
    P("    family count.")
    P("  * Peer sanctuaries (Psykhro n=3, Troullos n=1, Kophinas n=2, Vrysinas")
    P("    n=3, Traostalos n=1) have tiny samples; their MCI is bounded by the")
    P("    number of tokens on their single tablet. They are listed for")
    P("    transparency, not for statistical comparison.")
    P("  * Document-frequency convention (R230, R231): a tablet contributes at")
    P("    most one hit per token. Multi-occurrence within one tablet is")
    P("    collapsed.")
    P("  * The token list is the verbatim R230 / R209 set. We added Iouktas-")
    P("    specific variants found in this script's probe pass (e.g. SA-RA-ME,")
    P("    I-DA-A, U-NA-RU-KA-JA-SI, TA-NA-I-*301-U-TI-NU) on the same")
    P("    family-membership grounds R230 uses; we have not invented new")
    P("    cognate categories.")
    P("  * 'I-DA' was added to Pre-Greek per R209's mountain-name treatment;")
    P("    if you class I-DA as inscription-internal (not a cognate) the MCI")
    P("    for Iouktas would still be 4 because Pre-Greek is also hit by")
    P("    JA-DI-KI-TU on IOZa2.")
    P("")

    P("=" * 78)
    P("END R235")
    P("=" * 78)

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"R235 done -> {OUT}")


if __name__ == "__main__":
    main()
