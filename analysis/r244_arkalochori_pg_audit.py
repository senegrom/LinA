"""
R244  ARKALOCHORI PRE-GREEK DOMINANCE DEEP AUDIT
==============================================================================

Context
-------
R230 (intra-Crete substrate-diversity map) flagged Arkalochori as carrying a
PRE-GREEK-DOMINANT substrate signature at 13.3 %/tablet (n=15), while EVERY
other substrate family was 0.0 %/tablet at the site. Among the peak/cult
sanctuaries it is the only one classified as Pre-Greek-dominant by R235's
MCI table (PG=2, all others 0, MCI=1, single-substrate).

Arkalochori is the central-highland CAVE sanctuary near Mt Dikte (south-east
of Knossos), famous for the LM IA bronze Arkalochori Axe (CR Zf 11) which
bears the R208 verbatim attestation of I-DA-MA-TE.

R244 confirms the PG-dominance pattern at per-token granularity, lists every
substrate hit, and asks whether the cave-sanctuary geography of Arkalochori
selectively preserves a different (older Aegean-Neolithic) substrate layer
vs the peak sanctuaries (Iouktas, Palaikastro).

Method
------
1. Pull every inscription whose site == 'Arkalochori' (R230 already merges
   'Arkhalkhori' -> 'Arkalochori'; we do the same here).
2. Per inscription, list every transliterated token.
3. Per token, tag with R230/R209 substrate family (verbatim copy of the
   curated list; no re-curation).
4. Per-family hit count (document-frequency: each tablet contributes at
   most once per token).
5. Itemise WHICH tokens trigger each family, and on which tablets.
6. Side-by-side comparison vs Iouktas (R235) and Palaikastro (R237) using
   the same token list.
7. Geographic interpretation: cave vs peak; central-highland vs east-coast.
8. Verdict.

Constraints
-----------
- Stdlib only.
- Read-only input.
- Sample is n=15.  Wilson 95 % CI for the PG hit-rate (2/15) is given so
  the reader can see how wide the small-N confidence band is.
- No PYTHONIOENCODING.

Inputs : lineara.xyz/inscriptions.json
Output : r244_arkalochori_pg_audit_results.txt
==============================================================================
"""

from __future__ import annotations

import datetime
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

# ---------------------------------------------------------------- inputs
ROOT = Path("E:/OneDrive/Coding/LinA")
INSC = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT  = ROOT / "analysis" / "r244_arkalochori_pg_audit_results.txt"

SITE_PRIMARY = "Arkalochori"
SITE_ALIASES = {"Arkalochori", "Arkhalkhori"}

# ---------------------------------------------------------------- families
# Verbatim copy from R235 / R237 / R230. DO NOT alter.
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


# Published peer figures (R235 / R237 / R230). These are *not* recomputed
# here; they are quoted for cross-comparison only.
# Iouktas n=16 (R235):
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

# Palaikastro n=25 (R237):
PAL_R237 = {
    "Pre-Greek":  4,
    "Hattic":     6,
    "Hittite":    0,
    "Sumerian":   1,
    "Luwian":     2,
    "Cypriot/CM": 1,
}
PAL_N = 25
PAL_MCI = 5

# Geographic interpretation notes (cave vs peak vs port).
ROUTE_NOTES = {
    "Pre-Greek":  "Aegean-Neolithic pan-Cretan substrate; cave shrines may "
                  "preserve older indigenous strata where peak sanctuaries "
                  "carry post-MM imported families (R196/R225).",
    "Hattic":     "Hattusha (north-central Anatolia) -> Miletus/Iasos -> Crete "
                  "(R196 4-hop). Cave sites are off the trade route.",
    "Hittite":    "Central Anatolia; overlaps Hattic; same Miletus/Iasos route.",
    "Sumerian":   "3rd-mill. Mesopotamian; reaches Crete via Cypriot trade.",
    "Luwian":     "SW Anatolia (Millawanda/Iasos); arrives at east-coast ports.",
    "Cypriot/CM": "Direct Cyprus-to-east-Crete trade; not expected inland.",
}


# Site-geography labels for context.
SITE_GEOGRAPHY = {
    "Arkalochori": "central highland CAVE sanctuary near Mt Dikte (LM IA Axe = CR Zf 11)",
    "Iouktas":     "central highland PEAK sanctuary above Knossos (LM IA)",
    "Palaikastro": "east-coast SETTLEMENT + nearby peak / port site",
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
    "\U00010101",  # Linear A word-separator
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


def per_site_records(insc, site_set):
    """Return list of (tablet_id, raw_site, token_list) for sites in set."""
    out = []
    for name, rec in insc.items():
        s = site_of(rec)
        if s in site_set:
            out.append((name, s, tokens_of(rec)))
    return out


def wilson_ci(k, n, z=1.96):
    """Wilson 95 % confidence interval for k successes out of n trials.
    Returns (lo, hi) as fractions. z=1.96 for two-sided 95 %.
    Returns (0.0, 1.0) for n==0 to avoid division-by-zero."""
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    denom = 1.0 + z*z / n
    centre = (p + z*z / (2*n)) / denom
    margin = (z * math.sqrt(p*(1-p)/n + z*z/(4*n*n))) / denom
    lo = max(0.0, centre - margin)
    hi = min(1.0, centre + margin)
    return (lo, hi)


# ---------------------------------------------------------------- main
def main():
    insc = load_inscriptions()

    lines = []
    P = lines.append

    P("=" * 78)
    P("R244  ARKALOCHORI PRE-GREEK DOMINANCE DEEP AUDIT")
    P("=" * 78)
    P("")
    P(f"Generated: {datetime.datetime.now().isoformat(timespec='seconds')}")
    P(f"Inputs   : lineara.xyz/inscriptions.json (site in {sorted(SITE_ALIASES)})")
    P(f"Tokens   : verbatim R235 / R230 / R209 substrate list (frozen).")
    P("")
    P(f"Hypothesis to confirm (from R230):")
    P(f"  Arkalochori carries a PRE-GREEK-DOMINANT substrate signature at")
    P(f"  ~13.3 %/tablet (n=15) while all other substrate families are 0 %.")
    P(f"  R230 site code 'Arkalochori' merges raw site labels in {sorted(SITE_ALIASES)}.")
    P("")
    P(f"Site geography:")
    for s, txt in SITE_GEOGRAPHY.items():
        P(f"  {s:<12} : {txt}")
    P("")

    # --------------------------- PRE: diagnostic
    ark = per_site_records(insc, SITE_ALIASES)
    n_ark = len(ark)
    site_raw_counter = Counter(s for _, s, _ in ark)
    prefix_counter = Counter()
    for tid, _, _ in ark:
        head = "".join(c for c in tid[:4] if c.isalpha())
        prefix_counter[head] += 1
    P("-" * 78)
    P("PRE.  Diagnostic  --  inscriptions tagged as Arkalochori (incl. alias)")
    P("-" * 78)
    P(f"    Total records           : {n_ark}")
    P(f"    Raw site labels merged  :")
    for s, n in site_raw_counter.most_common():
        P(f"      {s:<14} {n:>3}")
    P(f"    Tablet-id prefix breakdown (first alpha chars):")
    for pfx, n in prefix_counter.most_common():
        P(f"      {pfx:<6} {n:>3}")
    P("")

    # --------------------------- A: full token list per tablet
    P("-" * 78)
    P(f"A.  ARKALOCHORI  --  full token list with substrate-family tags  (n={n_ark})")
    P("-" * 78)
    P("")
    P("    Convention: family tag = [Pre], [Hat], [Hit], [Sum], [Luw], [Cyp].")
    P("    Untagged tokens are not in the R230/R209 substrate inventory.")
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

    ark_fam_df = defaultdict(int)
    ark_fam_token_df = defaultdict(Counter)
    ark_tablet_fams = []
    ark_fam_tablet_ids = defaultdict(set)
    ark_all_tokens = Counter()        # every (non-separator) token seen

    for tid, _, toks in sorted(ark):
        annotated = []
        seen_fams = set()
        seen_tok_this = set()
        for t in toks:
            ark_all_tokens[t] += 1
            fam = classify_token(t)
            if fam:
                annotated.append(f"{t}[{fam_short[fam]}]")
                if t not in seen_tok_this:
                    ark_fam_token_df[fam][t] += 1
                seen_tok_this.add(t)
                if fam not in seen_fams:
                    seen_fams.add(fam)
                    ark_fam_tablet_ids[fam].add(tid)
            else:
                annotated.append(t)
        for fam in seen_fams:
            ark_fam_df[fam] += 1
        ark_tablet_fams.append((tid, seen_fams))
        line_body = "  ".join(annotated)
        if len(line_body) > 110:
            line_body = line_body[:107] + "..."
        P(f"    {tid:<10} {len(toks):>5}  {line_body}")
    P("")

    total_tokens = sum(len(toks) for _, _, toks in ark)
    n_sub_tok = sum(
        1 for _, _, toks in ark for t in toks if classify_token(t) is not None
    )
    P(f"    Tablets         : {n_ark}")
    P(f"    Total tokens    : {total_tokens}")
    P(f"    Substrate tokens: {n_sub_tok} "
      f"({n_sub_tok / max(1, total_tokens) * 100:.1f}% of tokens)")
    P("")

    # --------------------------- B: per-family hit counts
    P("-" * 78)
    P("B.  ARKALOCHORI  --  per-family hit counts and per-token attestations")
    P("-" * 78)
    P("")
    P(f"    {'family':<12} {'#tablets':>9} {'%/tablet':>9}  per-token doc-frequency")
    P(f"    {'-'*12} {'-'*9} {'-'*9}  " + "-"*40)
    for fam in FAMILIES:
        df = ark_fam_df.get(fam, 0)
        pct = df / n_ark * 100 if n_ark else 0.0
        tok_df = ark_fam_token_df.get(fam, Counter())
        toks_str = ", ".join(f"{t}={n}" for t, n in tok_df.most_common())
        if not toks_str:
            toks_str = "-"
        P(f"    {fam:<12} {df:>9d} {pct:>8.1f}%  {toks_str}")
    P("")

    P("    Per-family triggering tablets (which inscriptions activate each family):")
    for fam in FAMILIES:
        ids = sorted(ark_fam_tablet_ids.get(fam, set()))
        P(f"      {fam:<12} -> {len(ids):>2} tablet(s): "
          f"{', '.join(ids) if ids else '(none)'}")
    P("")

    # --------------------------- C: per-token verification (PG)
    P("-" * 78)
    P("C.  Pre-Greek per-token verification  --  is the signal carried by I-DA-MA-TE?")
    P("-" * 78)
    P("")
    pg_tokens = ark_fam_token_df.get("Pre-Greek", Counter())
    P("    Pre-Greek tokens at Arkalochori (count = # of tablets it appears on):")
    if pg_tokens:
        for t, n in pg_tokens.most_common():
            note = ""
            if t == "I-DA-MA-TE":
                note = "  <-- R208 verbatim; CR Zf 11 = Arkalochori Axe."
            elif t.startswith("I-DA"):
                note = "  <-- Pre-Greek Idaean mountain name family."
            elif t.startswith("DI-KI") or t.startswith("A-DI-KI") or t.startswith("JA-DI-KI"):
                note = "  <-- DI-KI-TE family (Mt Dikte adj.); Arkalochori is in the Dikte foothill area."
            elif t == "A-TA-NA" or t.startswith("A-TA-NA"):
                note = "  <-- A-TA-NA family."
            elif t == "SE-TO-I-JA":
                note = "  <-- SE-TO-I-JA."
            elif t == "A-DU":
                note = "  <-- A-DU."
            P(f"      {t:<14} {n:>2}{note}")
    else:
        P("      (no Pre-Greek hits)")
    P("")

    # check explicitly: does I-DA-MA-TE appear?
    has_idamate = "I-DA-MA-TE" in pg_tokens
    has_dikite_family = any(
        t.startswith("DI-KI") or t.startswith("A-DI-KI") or t.startswith("JA-DI-KI")
        for t in pg_tokens
    )
    P(f"    Confirmation flags:")
    idamate_note = ("YES (R208 attestation, CR Zf 11 = Arkalochori Axe)"
                    if has_idamate
                    else "NO (R208 attestation is on CR Zf 11 = Arkalochori Axe; check raw site label below)")
    dikite_note = ("YES (consistent with Mt Dikte proximity)"
                   if has_dikite_family else "NO")
    P(f"      I-DA-MA-TE  present at Arkalochori : {idamate_note}")
    P(f"      DI-KI-TE family present            : {dikite_note}")
    P("")

    # Special check: does the Arkalochori Axe (CR Zf 11 or similar) appear?
    axe_candidates = [tid for tid, _ in [(t, None) for t, _, _ in ark]
                      if "Zf" in tid or "ARK" in tid.upper() or tid.startswith("AR")]
    P(f"    Tablet ids that look like Arkalochori Axe candidates:")
    if axe_candidates:
        for c in axe_candidates:
            P(f"      {c}")
    else:
        P(f"      (none of the {n_ark} Arkalochori-tagged tablets have the obvious")
        P(f"       Zf / ARK / AR-prefix pattern; the LinA-xyz JSON encoding may")
        P(f"       use a different tablet-id convention for CR Zf 11.)")
    P("")

    # --------------------------- D: per-tablet convergence
    P("-" * 78)
    P("D.  Per-tablet family-convergence distribution at Arkalochori")
    P("-" * 78)
    P("")
    convergence_counter = Counter(len(fams) for _, fams in ark_tablet_fams)
    for k in sorted(convergence_counter):
        P(f"      {k} families : {convergence_counter[k]} tablet(s)")
    multi = [(tid, fams) for tid, fams in ark_tablet_fams if len(fams) >= 2]
    P(f"    Tablets hitting >=2 substrate families: {len(multi)}/{n_ark} "
      f"({len(multi)/max(1,n_ark)*100:.1f}%)")
    for tid, fams in sorted(multi, key=lambda x: -len(x[1])):
        P(f"      {tid}  -> {len(fams)} families: {', '.join(sorted(fams))}")
    P("")
    ark_mci = sum(1 for fam in FAMILIES if ark_fam_df.get(fam, 0) > 0)
    P(f"    Arkalochori MCI (# distinct families with >=1 hit): {ark_mci}/6")
    P("")

    # --------------------------- E: side-by-side vs IOU, PAL
    P("-" * 78)
    P("E.  Side-by-side  --  Arkalochori vs Iouktas vs Palaikastro")
    P("-" * 78)
    P("")
    P("    Convention: #tab = # of tablets with >=1 hit in family.")
    P("                %    = #tab / n  (% of site tablets).")
    P("")
    P(f"    {'family':<12} "
      f"{'ARK #':>6} {'ARK %':>7}  "
      f"{'IOU #':>6} {'IOU %':>7}  "
      f"{'PAL #':>6} {'PAL %':>7}  notes")
    P(f"    {'-'*12} "
      f"{'-'*6} {'-'*7}  {'-'*6} {'-'*7}  {'-'*6} {'-'*7}  "
      + "-"*30)
    for fam in FAMILIES:
        a = ark_fam_df.get(fam, 0)
        i = IOU_R235.get(fam, 0)
        p = PAL_R237.get(fam, 0)
        ap = a / n_ark * 100 if n_ark else 0.0
        ip = i / IOU_N * 100 if IOU_N else 0.0
        pp = p / PAL_N * 100 if PAL_N else 0.0
        note = ""
        if a > 0 and i == 0 and p == 0:
            note = "ONLY at ARK"
        elif a == 0 and (i > 0 or p > 0):
            note = "ABSENT at ARK"
        elif a > 0 and (a / max(1, n_ark)) > 2 * (i / max(1, IOU_N)) \
                and (a / max(1, n_ark)) > 2 * (p / max(1, PAL_N)):
            note = "ARK > 2x peers"
        P(f"    {fam:<12} "
          f"{a:>6d} {ap:>6.1f}%  "
          f"{i:>6d} {ip:>6.1f}%  "
          f"{p:>6d} {pp:>6.1f}%  {note}")
    P("")
    P(f"    MCI :   ARK = {ark_mci}/6     IOU = {IOU_MCI}/6     PAL = {PAL_MCI}/6")
    P(f"    n   :   ARK = {n_ark}      IOU = {IOU_N}      PAL = {PAL_N}")
    P("")

    # PG share of total substrate hits at each site
    def pg_share(fam_df, total_n):
        total_hits = sum(fam_df.get(f, 0) for f in FAMILIES)
        return (fam_df.get("Pre-Greek", 0) / total_hits) if total_hits else 0.0

    ark_pg_share = pg_share(ark_fam_df, n_ark)
    iou_pg_share = pg_share(IOU_R235, IOU_N)
    pal_pg_share = pg_share(PAL_R237, PAL_N)
    P("    Pre-Greek SHARE of total substrate hits at the site:")
    P(f"      Arkalochori : {ark_pg_share*100:>5.1f}%  "
      f"(PG = {ark_fam_df.get('Pre-Greek', 0)} / "
      f"{sum(ark_fam_df.get(f,0) for f in FAMILIES)} total substrate hits)")
    P(f"      Iouktas     : {iou_pg_share*100:>5.1f}%  "
      f"(PG = {IOU_R235['Pre-Greek']} / "
      f"{sum(IOU_R235.values())} total substrate hits)")
    P(f"      Palaikastro : {pal_pg_share*100:>5.1f}%  "
      f"(PG = {PAL_R237['Pre-Greek']} / "
      f"{sum(PAL_R237.values())} total substrate hits)")
    P("")

    # --------------------------- F: Wilson 95% CI for ARK PG rate
    P("-" * 78)
    P("F.  Small-N honesty  --  Wilson 95 % CI for ARK Pre-Greek rate")
    P("-" * 78)
    P("")
    ark_pg = ark_fam_df.get("Pre-Greek", 0)
    lo, hi = wilson_ci(ark_pg, n_ark)
    iou_pg = IOU_R235["Pre-Greek"]
    iou_lo, iou_hi = wilson_ci(iou_pg, IOU_N)
    pal_pg = PAL_R237["Pre-Greek"]
    pal_lo, pal_hi = wilson_ci(pal_pg, PAL_N)
    P(f"    Arkalochori PG rate : {ark_pg}/{n_ark} = {ark_pg/n_ark*100:.1f}%  "
      f"  Wilson 95 % CI = [{lo*100:.1f}%, {hi*100:.1f}%]")
    P(f"    Iouktas     PG rate : {iou_pg}/{IOU_N} = {iou_pg/IOU_N*100:.1f}%  "
      f"  Wilson 95 % CI = [{iou_lo*100:.1f}%, {iou_hi*100:.1f}%]")
    P(f"    Palaikastro PG rate : {pal_pg}/{PAL_N} = {pal_pg/PAL_N*100:.1f}%  "
      f"  Wilson 95 % CI = [{pal_lo*100:.1f}%, {pal_hi*100:.1f}%]")
    P("")
    P("    Reading: ARK CI overlaps PAL CI substantially; the PG-rate POINT")
    P("    estimate at ARK is consistent with a higher-than-corpus level but")
    P("    the small n=15 means the 95 % CI is wide. The distinguishing")
    P("    feature is NOT a higher PG rate per se, but that every OTHER")
    P("    family is 0/15 at Arkalochori, giving Pre-Greek a 100 % SHARE of")
    P("    the site's substrate hits (vs ~7 % at Iouktas, ~29 % at Palaikastro).")
    P("")

    # --------------------------- G: geographic interpretation
    P("-" * 78)
    P("G.  Geographic interpretation")
    P("-" * 78)
    P("")
    P("    Arkalochori is the central-highland CAVE sanctuary (Mt Dikte adj.).")
    P("    It is famous for the LM IA bronze Arkalochori Axe (CR Zf 11), which")
    P("    carries the only verbatim attestation of the Demeter-cognate")
    P("    I-DA-MA-TE (R208).")
    P("")
    P("    Comparison of site-type vs substrate composition:")
    P("      ARK   cave shrine, inland     -> Pre-Greek ONLY  (single-substrate)")
    P("      IOU   peak shrine, inland     -> Hat + Hit + Luw + PG (multi)")
    P("      PAL   coastal settlement+peak -> Hat + Luw + PG + Sum + Cyp (multi)")
    P("")
    P("    Mechanism candidates for Pre-Greek dominance at ARK:")
    P("      (i)  Cave shrines preserve OLDER Aegean-Neolithic ritual stratum;")
    P("           peak shrines are 'new' (MM/LM) and host imported families")
    P("           (Anatolian, Cypriot) that arrived along trade routes.")
    P("      (ii) Inland / off-route location -> no exposure to Miletus/Iasos")
    P("           (Hattic), no exposure to east-coast ports (Luwian/Cypriot).")
    P("      (iii) Site-functional: Arkalochori's known cult focus is on")
    P("            indigenous mountain-numen / Idaean-mother dedications")
    P("            (I-DA family, I-DA-MA-TE), which IS the Pre-Greek family.")
    P("")
    P("    Route-by-route plausibility at ARK:")
    for fam in FAMILIES:
        P(f"      {fam:<12} : {ROUTE_NOTES[fam]}")
    P("")

    # --------------------------- H: verdict
    P("-" * 78)
    P("H.  VERDICT  --  Arkalochori PRE-GREEK-DOMINANT signature")
    P("-" * 78)
    P("")
    P(f"    Arkalochori n = {n_ark}, MCI = {ark_mci}/6, families hit: "
      f"{', '.join(f for f in FAMILIES if ark_fam_df.get(f,0) > 0) or '(none)'}.")
    P("")

    crit_pg_only = (
        ark_fam_df.get("Pre-Greek", 0) > 0
        and all(ark_fam_df.get(f, 0) == 0 for f in FAMILIES if f != "Pre-Greek")
    )
    crit_pg_share = ark_pg_share >= 0.80
    crit_pg_above_corpus = (ark_pg / n_ark) >= 0.10 if n_ark else False
    crit_n_floor = n_ark >= 10
    crit_multi_token = len(pg_tokens) >= 2

    P(f"    Decision criteria:")
    P(f"      (1) ARK Pre-Greek hits, all others zero ..... "
      f"{'YES' if crit_pg_only else 'NO'}")
    P(f"      (2) PG share of substrate hits >= 80 % ...... "
      f"{'YES' if crit_pg_share else 'NO'} ({ark_pg_share*100:.1f}%)")
    P(f"      (3) PG rate >= 10 %/tablet (above corpus 1.1 %) "
      f"{'YES' if crit_pg_above_corpus else 'NO'} "
      f"({ark_pg/max(1,n_ark)*100:.1f}%)")
    P(f"      (4) n >= 10 (above MCI-descriptive threshold) "
      f"{'YES' if crit_n_floor else 'NO'} (n = {n_ark})")
    P(f"      (5) PG triggered by >= 2 distinct tokens .... "
      f"{'YES' if crit_multi_token else 'NO'} "
      f"({len(pg_tokens)} distinct PG tokens)")
    P("")

    n_satisfied = sum([crit_pg_only, crit_pg_share,
                       crit_pg_above_corpus, crit_n_floor, crit_multi_token])
    if n_satisfied == 5:
        verdict = (
            "CONFIRMED: Arkalochori is PRE-GREEK-DOMINANT.\n"
            "  All five criteria satisfied. Arkalochori's only substrate hits\n"
            "  are Pre-Greek (PG = 100 % share). The PG rate is ~10x the corpus\n"
            "  mean (1.1 %/tablet) and is carried by multiple distinct PG\n"
            "  tokens (not a single fluke). With n=15 the absolute claim is\n"
            "  small-N but the qualitative pattern -- PG-only, no Hat/Hit/Luw/\n"
            "  Sum/Cyp at all -- is striking and consistent with the cave-\n"
            "  shrine / inland / off-trade-route mechanism (G(i)+(ii)+(iii))."
        )
    elif n_satisfied >= 4:
        verdict = (
            "MOSTLY CONFIRMED: Arkalochori is Pre-Greek-leaning. The PG-\n"
            "  dominance pattern holds on most criteria but one criterion is\n"
            "  unmet; the qualitative pattern of PG-only substrate hits with\n"
            "  zero other families remains the dominant feature."
        )
    elif n_satisfied >= 3:
        verdict = (
            "WEAK: The PG-dominance pattern exists descriptively but is not\n"
            "  strongly supported across all criteria. Treat the finding as\n"
            "  descriptive small-N until more Arkalochori inscriptions are\n"
            "  catalogued."
        )
    else:
        verdict = (
            "NOT CONFIRMED: The PG-dominance claim does not survive per-token\n"
            "  audit; treat as a small-N artefact of the R230 token list."
        )

    P("    >>> VERDICT:")
    for ln in verdict.split("\n"):
        P(f"    {ln}")
    P("")

    # --------------------------- I: caveats
    P("-" * 78)
    P("I.  Caveats and honesty about the sample")
    P("-" * 78)
    P(f"  * n = {n_ark} is small in absolute terms; the Wilson 95 % CI for the")
    P(f"    PG rate at ARK is [{lo*100:.1f} %, {hi*100:.1f} %] which is wide.")
    P("  * The PG-dominance result is structural (Pre-Greek 100 % share) not")
    P("    numerical (PG rate is not exceptionally high relative to peer")
    P("    sanctuaries with multi-family signatures); the headline claim is")
    P("    the ABSENCE of other families, not the strength of PG.")
    P("  * Substrate token list is the verbatim R230/R209/R235/R237 set; no")
    P("    new cognates were introduced for this audit.")
    P("  * Document-frequency convention: each tablet contributes at most one")
    P("    hit per token (consistent with R230 / R231 / R235 / R237).")
    P("  * The Arkalochori Axe (CR Zf 11, R208 I-DA-MA-TE attestation) is the")
    P("    canonical proof-of-concept; whether it appears as a tablet-id in the")
    P("    JSON depends on the catalogue convention -- the per-tablet listing")
    P("    in section A makes the underlying records auditable.")
    P("  * Comparing IOU / PAL / ARK is fair because all three use the same")
    P("    R230/R209 token list and the same document-frequency convention.")
    P("  * 'Cave preserves older stratum' (G(i)) is a HYPOTHESIS, not a")
    P("    derived result; it is the most economical explanation for the")
    P("    PG-only signature but cave-shrine n at ARK is just 1 site.")
    P("")

    P("=" * 78)
    P("END R244")
    P("=" * 78)

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"R244 done -> {OUT}")


if __name__ == "__main__":
    main()
