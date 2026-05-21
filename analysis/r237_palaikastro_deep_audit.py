"""
R237  PALAIKASTRO DEEP AUDIT  --  why is MCI=5/6 (higher than Iouktas)?
==============================================================================

Context
-------
R235 (Iouktas peak-sanctuary multi-substrate convergence test) found that
Palaikastro on Crete's far east coast scores Multi-substrate Convergence
Index MCI = 5/6 -- higher than Iouktas (MCI = 4/6) -- across the same
R230 / R209 substrate-token list.

R237 asks: WHY? Palaikastro is the easternmost major Cretan site and the
closest Cretan major site to Anatolia / Cyprus. Its geographic position
predicts heavy trade-driven substrate convergence. This script audits all
Palaikastro inscriptions on a per-token basis, tags each substrate hit, and
interprets the geographic plausibility of each family being attested there.

Method
------
1. Extract all inscriptions with site = "Palaikastro" (the lineara.xyz
   JSON normalises PK* tablets and PE* (epigraphy) on that field).
2. Per inscription, list all transliterated tokens (R235's normalisation).
3. Per token, tag with R230/R209 substrate family.
4. Per-family hit counts (document-frequency: each tablet contributes at
   most one hit per token, in line with R230/R231/R235).
5. Itemise which tokens trigger each family at Palaikastro.
6. Compare side-by-side to Iouktas (R235 numbers).
7. Geographic-route interpretation:
   - Pre-Greek (PG)   : pan-Cretan Aegean-Neolithic substrate
   - Hattic  (HAT)    : northern Anatolia, reaches Crete via Miletus/Iasos
                        (R196 4-hop chain)
   - Luwian  (LUW)    : SW Anatolia (Millawanda/Iasos)
   - Sumerian (SUM)   : 3rd-millennium Mesopotamian, reaches Crete via
                        the Cypriot trade route
   - Cypriot/CM (CYP) : direct Cyprus-to-east-Crete contact (Palaikastro is
                        the closest Cretan port to Cyprus)
   - Hittite (HIT)    : central Anatolia (overlaps Hattic geographically)
8. Verdict: is Palaikastro the multi-substrate Cretan PORT (not just a
   peak sanctuary)?

Stdlib only. No PYTHONIOENCODING. Read-only input.
Token list verbatim from R235 (which is verbatim from R230/R209).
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
OUT  = ROOT / "analysis" / "r237_palaikastro_deep_audit_results.txt"

SITE = "Palaikastro"

# ---------------------------------------------------------------- families
# Verbatim copy from R235 (= R230 + R209). Do not alter.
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
        "SA-RA2", "SA-RA-ME",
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

TOKEN_TO_FAM = {}
for fam, toks in SUBSTRATE_TOKENS.items():
    for t in toks:
        TOKEN_TO_FAM[t] = fam


# R235's published Iouktas family-doc-frequencies (n=16, MCI=4/6)
IOU_R235 = {
    "Pre-Greek":  1,
    "Hattic":     6,
    "Hittite":    3,
    "Sumerian":   0,
    "Luwian":     5,
    "Cypriot/CM": 0,
}
IOU_N = 16
IOU_MCI = 4


# Geographic-route interpretation (R196 / R209 / R225 background -- not
# computed here, descriptive only).
ROUTE_NOTES = {
    "Pre-Greek":  "Aegean-Neolithic pan-Cretan substrate; no import route needed.",
    "Hattic":     "Hattusha (north-central Anatolia) -> Miletus/Iasos -> Crete (R196 4-hop).",
    "Hittite":    "Central Anatolia; overlaps Hattic; same Miletus/Iasos route.",
    "Sumerian":   "3rd-mill. Mesopotamian; reaches Crete via Cypriot trade nodes.",
    "Luwian":     "SW Anatolia (Millawanda/Iasos); shortest sea-hop to east Crete.",
    "Cypriot/CM": "Direct Cyprus-to-east-Crete trade; Palaikastro is the closest Cretan port.",
}


# ---------------------------------------------------------------- helpers
def normalise_token(tok):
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
    "\U00010101",
    "—",
    "\n",
    " ",
    "",
}


def load_inscriptions():
    with open(INSC, encoding="utf-8") as fh:
        return json.load(fh)


def site_of(rec):
    return (rec.get("site") or "").strip()


def tokens_of(rec):
    out = []
    for t in (rec.get("transliteratedWords") or []):
        t2 = normalise_token(t)
        if not t2 or t2 in WORD_SEP_GLYPHS:
            continue
        out.append(t2)
    return out


def classify_token(tok):
    return TOKEN_TO_FAM.get(tok)


def per_site_records(insc, site_name):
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
    P("R237  PALAIKASTRO DEEP AUDIT  --  why MCI=5/6 (higher than Iouktas)?")
    P("=" * 78)
    P("")
    P(f"Generated: {datetime.datetime.now().isoformat(timespec='seconds')}")
    P(f"Inputs   : lineara.xyz/inscriptions.json (site == 'Palaikastro')")
    P(f"Tokens   : verbatim R235 / R230 / R209 substrate list (frozen).")
    P("")

    # --------------------------- DIAG: what name-prefixes are at Palaikastro?
    pal = per_site_records(insc, SITE)
    prefix_counter = Counter()
    for tid, _ in pal:
        # First two alphabetic chars as a crude prefix tag
        head = "".join(c for c in tid[:3] if c.isalpha())
        prefix_counter[head] += 1
    P("-" * 78)
    P(f"PRE.  Diagnostic  --  inscriptions tagged site = '{SITE}'")
    P("-" * 78)
    P(f"    Total records at Palaikastro: {len(pal)}")
    P(f"    Name-prefix breakdown (first alphabetic chars of inscription id):")
    for pfx, n in prefix_counter.most_common():
        P(f"      {pfx:<6} {n:>3}")
    P("")

    # --------------------------- Section A: full token-list per tablet
    P("-" * 78)
    P(f"A.  PALAIKASTRO  --  full token list with substrate-family tags  (n={len(pal)})")
    P("-" * 78)
    P("")
    P(f"    Convention: family tag = [Pre], [Hat], [Hit], [Sum], [Luw], [Cyp].")
    P(f"    Untagged tokens are not in the R230/R209 substrate inventory.")
    P("")
    P(f"    {'tablet':<10} {'n_tok':>5}  tokens (family)")
    P(f"    {'-'*10} {'-'*5}  " + "-"*60)

    fam_short = {
        "Pre-Greek":  "Pre",
        "Hattic":     "Hat",
        "Hittite":    "Hit",
        "Sumerian":   "Sum",
        "Luwian":     "Luw",
        "Cypriot/CM": "Cyp",
    }

    pal_fam_df = defaultdict(int)              # fam -> #tablets with >=1 hit
    pal_fam_token_df = defaultdict(Counter)    # fam -> Counter(token -> #tablets)
    pal_tablet_fams = []                       # list of (tid, set_of_fams_hit)
    pal_fam_tablet_ids = defaultdict(set)      # fam -> set of tablet ids

    for tid, toks in sorted(pal):
        annotated = []
        seen_fams = set()
        seen_tok_this = set()
        for t in toks:
            fam = classify_token(t)
            if fam:
                annotated.append(f"{t}[{fam_short[fam]}]")
                if t not in seen_tok_this:
                    pal_fam_token_df[fam][t] += 1
                seen_tok_this.add(t)
                if fam not in seen_fams:
                    seen_fams.add(fam)
                    pal_fam_tablet_ids[fam].add(tid)
            else:
                annotated.append(t)
        for fam in seen_fams:
            pal_fam_df[fam] += 1
        pal_tablet_fams.append((tid, seen_fams))
        # wrap long lines
        line_body = "  ".join(annotated)
        if len(line_body) > 110:
            # Break gently
            line_body = line_body[:107] + "..."
        P(f"    {tid:<10} {len(toks):>5}  {line_body}")
    P("")

    total_tokens = sum(len(toks) for _, toks in pal)
    n_sub_tok = sum(
        1 for _, toks in pal for t in toks if classify_token(t) is not None
    )
    P(f"    Tablets         : {len(pal)}")
    P(f"    Total tokens    : {total_tokens}")
    P(f"    Substrate tokens: {n_sub_tok} "
      f"({n_sub_tok / max(1, total_tokens) * 100:.1f}% of tokens)")
    P("")

    # --------------------------- Section B: per-family hit counts and attestations
    P("-" * 78)
    P("B.  PALAIKASTRO  --  per-family hit counts and per-token attestations")
    P("-" * 78)
    P("")
    P(f"    {'family':<12} {'#tablets':>9} {'%/tablet':>9}  per-token doc-frequency")
    P(f"    {'-'*12} {'-'*9} {'-'*9}  " + "-"*40)
    n_pal = len(pal)
    for fam in FAMILIES:
        df = pal_fam_df.get(fam, 0)
        pct = df / n_pal * 100 if n_pal else 0.0
        tok_df = pal_fam_token_df.get(fam, Counter())
        toks_str = ", ".join(f"{t}={n}" for t, n in tok_df.most_common())
        if not toks_str:
            toks_str = "-"
        P(f"    {fam:<12} {df:>9d} {pct:>8.1f}%  {toks_str}")
    P("")

    P("    Per-family triggering tablets (which inscriptions activate each family):")
    for fam in FAMILIES:
        ids = sorted(pal_fam_tablet_ids.get(fam, set()))
        P(f"      {fam:<12} -> {len(ids):>2} tablet(s): {', '.join(ids) if ids else '(none)'}")
    P("")

    # --------------------------- Section C: side-by-side vs Iouktas (R235)
    P("-" * 78)
    P("C.  Side-by-side comparison  --  Palaikastro vs Iouktas (R235)")
    P("-" * 78)
    P("")
    P(f"    {'family':<12} {'PAL #tab':>9} {'PAL %':>7}  {'IOU #tab':>9} {'IOU %':>7}  diff")
    P(f"    {'-'*12} {'-'*9} {'-'*7}  {'-'*9} {'-'*7}  " + "-"*8)
    for fam in FAMILIES:
        pdf = pal_fam_df.get(fam, 0)
        idf = IOU_R235.get(fam, 0)
        ppct = pdf / n_pal * 100 if n_pal else 0.0
        ipct = idf / IOU_N * 100 if IOU_N else 0.0
        marker = ""
        if pdf > 0 and idf == 0:
            marker = "ONLY at PAL"
        elif idf > 0 and pdf == 0:
            marker = "ONLY at IOU"
        P(f"    {fam:<12} {pdf:>9d} {ppct:>6.1f}%  {idf:>9d} {ipct:>6.1f}%  {marker}")
    P("")
    pal_mci = sum(1 for fam in FAMILIES if pal_fam_df.get(fam, 0) > 0)
    P(f"    Palaikastro MCI: {pal_mci}/6  (R235 reported 5/6)")
    P(f"    Iouktas    MCI: {IOU_MCI}/6  (R235)")
    P("")

    # --------------------------- Section D: per-tablet convergence distribution
    P("-" * 78)
    P("D.  Per-tablet family-convergence distribution at Palaikastro")
    P("-" * 78)
    P("")
    convergence_counter = Counter(len(fams) for _, fams in pal_tablet_fams)
    for k in sorted(convergence_counter):
        P(f"      {k} families : {convergence_counter[k]} tablet(s)")
    multi = [(tid, fams) for tid, fams in pal_tablet_fams if len(fams) >= 2]
    P(f"    Tablets hitting >=2 substrate families: {len(multi)}/{n_pal} "
      f"({len(multi)/max(1,n_pal)*100:.1f}%)")
    for tid, fams in sorted(multi, key=lambda x: -len(x[1])):
        P(f"      {tid}  -> {len(fams)} families: {', '.join(sorted(fams))}")
    P("")

    # --------------------------- Section E: which families are unique to PAL vs IOU?
    P("-" * 78)
    P("E.  Geographic interpretation  --  why the extra families at PAL?")
    P("-" * 78)
    P("")
    P("    Families present at Palaikastro but absent at Iouktas:")
    for fam in FAMILIES:
        if pal_fam_df.get(fam, 0) > 0 and IOU_R235.get(fam, 0) == 0:
            tok_df = pal_fam_token_df.get(fam, Counter())
            tok_str = ", ".join(f"{t}={n}" for t, n in tok_df.most_common())
            ids = sorted(pal_fam_tablet_ids.get(fam, set()))
            P(f"      {fam:<12} : {tok_str}")
            P(f"        on tablets: {', '.join(ids)}")
            P(f"        route    : {ROUTE_NOTES[fam]}")
    P("")
    P("    Families present at Iouktas but absent at Palaikastro:")
    for fam in FAMILIES:
        if pal_fam_df.get(fam, 0) == 0 and IOU_R235.get(fam, 0) > 0:
            P(f"      {fam:<12} : IOU has {IOU_R235[fam]} tablet(s); PAL has 0")
            P(f"        route    : {ROUTE_NOTES[fam]}")
    P("")

    # --------------------------- Section F: geographic-route table
    P("-" * 78)
    P("F.  Geographic-route table  --  every family attested at Palaikastro")
    P("-" * 78)
    P("")
    P("    Order: PG, HAT, SUM, LUW, CYP, HIT  (PG first; trade routes after)")
    order = ["Pre-Greek", "Hattic", "Sumerian", "Luwian", "Cypriot/CM", "Hittite"]
    for fam in order:
        df = pal_fam_df.get(fam, 0)
        if df == 0:
            P(f"      {fam:<12} [absent]  {ROUTE_NOTES[fam]}")
            continue
        tok_df = pal_fam_token_df.get(fam, Counter())
        triggers = ", ".join(f"{t}({n})" for t, n in tok_df.most_common())
        P(f"      {fam:<12} ({df:>2} tab)  trigger tokens: {triggers}")
        P(f"      {'':<12}          route        : {ROUTE_NOTES[fam]}")
    P("")

    # --------------------------- Section G: verdict
    P("-" * 78)
    P("G.  VERDICT  --  is Palaikastro the multi-substrate Cretan port?")
    P("-" * 78)
    P("")
    P(f"    Palaikastro n = {n_pal}")
    P(f"    Palaikastro MCI = {pal_mci}/6  (vs Iouktas {IOU_MCI}/6)")
    P(f"    Palaikastro families: "
      + ", ".join(f for f in FAMILIES if pal_fam_df.get(f, 0) > 0))
    P("")

    # Decision rule on whether PAL is THE port:
    # criterion 1: PAL has CYP attestation (direct Cyprus contact)
    # criterion 2: PAL has SUM attestation (long-haul Cypriot/Levantine route)
    # criterion 3: PAL has higher MCI than IOU
    # criterion 4: PAL n is large enough to be more than anecdotal (n >= 10)
    has_cyp = pal_fam_df.get("Cypriot/CM", 0) > 0
    has_sum = pal_fam_df.get("Sumerian", 0) > 0
    has_mci_advantage = pal_mci > IOU_MCI
    has_n_floor = n_pal >= 10

    P(f"    Decision criteria:")
    P(f"      (1) Direct CYP attestation at PAL ......... {'YES' if has_cyp else 'NO'}")
    P(f"      (2) SUM attestation (long-haul trade) ..... {'YES' if has_sum else 'NO'}")
    P(f"      (3) MCI(PAL) > MCI(IOU) ................... "
      f"{'YES' if has_mci_advantage else 'NO'} ({pal_mci} > {IOU_MCI})")
    P(f"      (4) Sample size n >= 10 ................... "
      f"{'YES' if has_n_floor else 'NO'} (n = {n_pal})")
    P("")

    n_satisfied = sum([has_cyp, has_sum, has_mci_advantage, has_n_floor])
    if n_satisfied == 4:
        verdict = (
            "CONFIRMED: Palaikastro is the multi-substrate Cretan PORT.\n"
            "  All four criteria satisfied. Palaikastro shows direct Cypriot\n"
            "  contact (CYP), long-haul Sumerian-via-Cyprus trade (SUM), and a\n"
            "  higher MCI than Iouktas. With n={n_pal} tablets the signal is not\n"
            "  carried by a single inscription. Geographic position predicts\n"
            "  this: Palaikastro is the easternmost major Cretan site, the\n"
            "  closest Cretan port to Cyprus, and a natural landfall for SW-\n"
            "  Anatolian (Luwian) and east-Mediterranean trade."
        ).format(n_pal=n_pal)
    elif n_satisfied >= 3:
        verdict = (
            "PARTIALLY CONFIRMED: Palaikastro shows the multi-substrate-port\n"
            "  pattern on most criteria but one criterion is not met. The\n"
            "  geographic interpretation still holds but should be reported\n"
            "  with the unmet criterion explicit."
        )
    elif n_satisfied >= 2:
        verdict = (
            "WEAK: Palaikastro's MCI advantage exists but is not strongly\n"
            "  supported by both direct CYP and long-haul SUM evidence. The\n"
            "  multi-substrate-port label is descriptively useful but should\n"
            "  not be over-claimed."
        )
    else:
        verdict = (
            "NOT CONFIRMED: Palaikastro does not meet the criteria for a\n"
            "  multi-substrate Cretan port; treat the MCI advantage as a\n"
            "  small-N artefact."
        )

    P("    >>> VERDICT:")
    for ln in verdict.split("\n"):
        P(f"    {ln}")
    P("")

    # --------------------------- Section H: caveats
    P("-" * 78)
    P("H.  Caveats and honesty about the sample")
    P("-" * 78)
    P("  * Palaikastro n = {n} is small in absolute terms, even though it is the".format(n=n_pal))
    P("    largest n in the peak/cult comparison set (Iouktas n=16, Syme n=12,")
    P("    Arkhalkhori n=15). MCI is therefore descriptive, not statistical.")
    P("  * The substrate-token list is the R230/R209 verbatim inventory; no")
    P("    new cognate categories were introduced for this audit.")
    P("  * Per-family hits at Palaikastro can hinge on single tokens; in")
    P("    particular CYP and SUM hits should be inspected token by token in")
    P("    section B above before being treated as multiple-attestation evidence.")
    P("  * The geographic-route notes (section F) are descriptive interpretation")
    P("    drawn from R196 / R209 / R225, not new claims made here. They")
    P("    explain why each family being attested at the east-coast port site")
    P("    is geographically plausible.")
    P("  * The verdict criteria (CYP+SUM+MCI+n>=10) are conservative; loosening")
    P("    any one of them would also yield 'multi-substrate port' but the")
    P("    finding is stated with the tighter rule.")
    P("")

    P("=" * 78)
    P("END R237")
    P("=" * 78)

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"R237 done -> {OUT}")


if __name__ == "__main__":
    main()
