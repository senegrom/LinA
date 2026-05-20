"""
R169 -- LA HEAVY SUBSTRATE CHRONOLOGY AUDIT
============================================
When did the PG + Hattic substrate enter Linear A?

For each R158-STRICT HEAVY substrate family, tally per-inscription
chronological tags (MM IIA -> LM IB) and compare to admin-control
families.  Chi-square test on period x family-class.

Inputs (read-only):
  - data/lineara.xyz/inscriptions.json  (1721 records w/ 'context' tag)
  - r158_final_fair_bayesian_results.txt
  - r161_l2_geography_by_findsite_results.txt
  - r163_la_heavy_lb_continuity_results.txt

Output:
  - r169_substrate_chronology_results.txt

Stdlib only.
"""

import json
import math
import re
from collections import defaultdict, Counter
from datetime import datetime

# ---------------------------------------------------------------------------
# File paths
# ---------------------------------------------------------------------------
INSCRIPTIONS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r169_substrate_chronology_results.txt"

# ---------------------------------------------------------------------------
# R158 STRICT family -> language affiliation
#   * HEAVY substrate (focus): PG + Hattic = 5 families
#   * Other STRICT (Hittite, Sumerian, Luwian): control group for substrate vs admin
# ---------------------------------------------------------------------------
SUBSTRATE_FAMILIES = {
    # Pre-Greek
    "A-TA-NA family":      {"lang": "Pre-Greek", "tokens": ["A-TA-NA", "A-TA-NA-TE", "A-TA-NA-JE"]},
    "DI-KI-TE family":     {"lang": "Pre-Greek", "tokens": ["DI-KI-TE", "JA-DI-KI-TE", "JA-DI-KI-TU", "A-DI-KI-TE", "A-DI-KI-TE-TE"]},
    # Hattic
    "SA-SA-RA family":     {"lang": "Hattic", "tokens": [
        "SA-SA-RA", "SA-SA-RA-ME", "JA-SA-SA-RA", "JA-SA-SA-RA-ME",
        "JA-SA-SA-RA-MA", "A-SA-SA-RA", "A-SA-SA-RA-ME",
    ]},
    "KA-NA family":        {"lang": "Hattic", "tokens": [
        "KA-NA", "U-NA-KA-NA", "U-NA-KA-NA-SI", "U-NA-RU-KA-NA",
        "U-NA-RU-KA-NA-SI", "U-NA-RU-KA-NA-TI", "JA-SA-U-NA-KA-NA-SI",
        "KA-NA-NI-TI",
    ]},
    "TA-NA-RA-TE-U-TI-NU": {"lang": "Hattic", "tokens": ["TA-NA-RA-TE-U-TI-NU"]},
}

CONTROL_FAMILIES = {
    # Hittite
    "SE-KA-NA-SI":  {"lang": "Hittite", "tokens": ["SE-KA-NA-SI"]},
    "SI-RU-TE":     {"lang": "Hittite", "tokens": ["SI-RU-TE"]},
    "TA-NU-MU-TI":  {"lang": "Hittite", "tokens": ["TA-NU-MU-TI"]},
    # Sumerian
    "SI-RU":        {"lang": "Sumerian", "tokens": ["SI-RU"]},
    "MA-RU":        {"lang": "Sumerian", "tokens": ["MA-RU"]},
    "MU-RU":        {"lang": "Sumerian", "tokens": ["MU-RU"]},
    "TA-NU-NI-KI-NA": {"lang": "Sumerian", "tokens": ["TA-NU-NI-KI-NA"]},
    # Luwian
    "A-TA-I-WA-JA family": {"lang": "Luwian", "tokens": [
        "A-TA-I-WA-JA", "A-TA-I-*301-WA-JA", "TA-NA-I-U-TI-NU",
        "JA-TA-I-U-JA", "A-NA-TI-WA-JA",
    ]},
}

# CLEAN-CORE admin tokens: commonly attested LA admin words that are NOT in
# the L2 substrate set.  Used as a baseline for "admin chronology".
ADMIN_CONTROL_TOKENS = [
    "KI-RO",          # 'owed' / deficit
    "KU-RO",          # 'total'
    "PO-TO-KU-RO",    # 'grand total'
    "JA-DI",          # admin verb
    "U-MI-NA-SI",     # admin
    "DA-DU-MA-TA",    # admin
    "I-NA-JA-PA-QA",  # admin
    "MA-KA-RI-TE",    # admin
    "A-DU",           # admin
    "PA-I-TO",        # toponym Phaistos
    "SU-PU",          # admin
    "KI-RA",          # admin
]

# ---------------------------------------------------------------------------
# Chronological tag normalization
# ---------------------------------------------------------------------------
PERIOD_ORDER = [
    "MM IIA",    # 1900-1800
    "MM IIB",    # 1800-1750
    "MM IIIA",   # 1750-1700
    "MM IIIB",   # 1700-1650
    "MM III",    # MM IIIA/B unspecified
    "LM IA",     # 1650-1550
    "LM IB",     # 1550-1450
    "LM I",      # LM IA/B unspecified
    "LM II",     # 1450-1400 (rare for LA)
    "MM",        # MM unspecified
    "LM",        # LM unspecified
    "MM-LM",     # straddling
    "undated",
]

def normalize_period(raw):
    """Map raw 'context' field to a normalized period bucket."""
    if not raw:
        return "undated"
    s = str(raw).strip().upper()
    if not s or s in ("?", "UNDATED", "UNKNOWN", "NONE"):
        return "undated"
    # Strip whitespace, dots
    s = s.replace(".", "").replace(" ", "")
    # Common forms: LMIA, LMIB, MMIIB, MMIIIA, MMIII, etc.
    # Strict: longest-first match.
    # Note: also "LMI" vs "LMIA".
    explicit = [
        ("MMIIIA",  "MM IIIA"),
        ("MMIIIB",  "MM IIIB"),
        ("MMIII",   "MM III"),
        ("MMIIA",   "MM IIA"),
        ("MMIIB",   "MM IIB"),
        ("MMII",    "MM IIB"),  # MM II in palatial Crete = ~MM IIB
        ("LMIA",    "LM IA"),
        ("LMIB",    "LM IB"),
        ("LMII",    "LM II"),
        ("LMI",     "LM I"),
        ("LM",      "LM"),
        ("MM",      "MM"),
    ]
    # Handle hyphenated/comma-separated: take the *latest* mentioned period
    # for safety (latest=lower bound on when inscribed).
    if "-" in s or "/" in s or "," in s:
        parts = re.split(r"[\-/,]", s)
        mapped = []
        for p in parts:
            p = p.strip()
            for pat, lbl in explicit:
                if p.startswith(pat):
                    mapped.append(lbl)
                    break
        if mapped:
            # If both MM and LM present -> straddling
            has_mm = any(m.startswith("MM") for m in mapped)
            has_lm = any(m.startswith("LM") for m in mapped)
            if has_mm and has_lm:
                return "MM-LM"
            # Else take latest in PERIOD_ORDER
            idx = max(PERIOD_ORDER.index(m) for m in mapped if m in PERIOD_ORDER)
            return PERIOD_ORDER[idx]
    # Single tag
    for pat, lbl in explicit:
        if s.startswith(pat):
            return lbl
    return "undated"


# ---------------------------------------------------------------------------
# Load inscriptions and build per-token chronological index
# ---------------------------------------------------------------------------
def load_inscriptions():
    with open(INSCRIPTIONS, "r", encoding="utf-8") as f:
        d = json.load(f)
    return d


def build_token_period_index(records):
    """
    Build: token -> list of (inscr_id, period, site)
    Token attestations come from 'transliteratedWords' field.
    """
    idx = defaultdict(list)
    period_counter = Counter()
    n_total = 0
    n_dated = 0
    for ins_id, rec in records.items():
        if not isinstance(rec, dict):
            continue
        n_total += 1
        ctx = rec.get("context", "")
        period = normalize_period(ctx)
        if period != "undated":
            n_dated += 1
        period_counter[period] += 1
        site = rec.get("site", "")
        words = rec.get("transliteratedWords", []) or []
        for w in words:
            if not isinstance(w, str):
                continue
            tok = w.strip().upper()
            if not tok or tok in ("\n",):
                continue
            # Skip pure numbers / ideograms
            if re.fullmatch(r"[\d]+", tok):
                continue
            # Skip transliteration separators
            if tok in ("ဈ1", "𐄁"):
                continue
            idx[tok].append((ins_id, period, site, ctx))
    return idx, period_counter, n_total, n_dated


# ---------------------------------------------------------------------------
# Family-level aggregation
# ---------------------------------------------------------------------------
def family_period_dist(family_dict, token_idx):
    """For each family, return Counter of period -> attestation count.
    Also return per-token detail rows."""
    out = {}
    for fam, info in family_dict.items():
        period_ct = Counter()
        rows = []
        for tok in info["tokens"]:
            tok_u = tok.upper()
            hits = token_idx.get(tok_u, [])
            for (ins_id, period, site, ctx) in hits:
                period_ct[period] += 1
                rows.append({"tok": tok_u, "ins": ins_id, "period": period, "site": site, "ctx_raw": ctx})
        out[fam] = {"lang": info["lang"], "period": period_ct, "rows": rows,
                    "total": sum(period_ct.values())}
    return out


# ---------------------------------------------------------------------------
# Chi-square test (stdlib, no scipy)
# ---------------------------------------------------------------------------
def chi_square(contingency):
    """contingency: dict of dicts -> rows[col]=count.  Return (chi2, df, p)."""
    row_keys = list(contingency.keys())
    col_keys = sorted({c for r in contingency.values() for c in r.keys()})
    grand = sum(contingency[r].get(c, 0) for r in row_keys for c in col_keys)
    if grand == 0:
        return 0.0, 0, 1.0, 0, 0
    row_tot = {r: sum(contingency[r].get(c, 0) for c in col_keys) for r in row_keys}
    col_tot = {c: sum(contingency[r].get(c, 0) for r in row_keys) for c in col_keys}
    chi2 = 0.0
    low_exp = 0
    total_cells = 0
    for r in row_keys:
        for c in col_keys:
            obs = contingency[r].get(c, 0)
            exp = row_tot[r] * col_tot[c] / grand if grand else 0.0
            total_cells += 1
            if exp < 5:
                low_exp += 1
            if exp > 0:
                chi2 += (obs - exp) ** 2 / exp
    df = (len(row_keys) - 1) * (len(col_keys) - 1)
    if df <= 0:
        return chi2, df, 1.0, low_exp, total_cells
    # Wilson-Hilferty cube-root approximation for chi^2 -> normal
    x = chi2 / df
    z = ((x) ** (1.0/3.0) - (1.0 - 2.0/(9.0*df))) / math.sqrt(2.0/(9.0*df))
    # one-tail upper p:
    # standard normal upper tail via erfc
    p = 0.5 * math.erfc(z / math.sqrt(2.0))
    return chi2, df, p, low_exp, total_cells


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    records = load_inscriptions()
    idx, period_counter, n_total, n_dated = build_token_period_index(records)

    sub_dist  = family_period_dist(SUBSTRATE_FAMILIES,  idx)
    ctrl_dist = family_period_dist(CONTROL_FAMILIES,    idx)
    admin_dist = {}
    for tok in ADMIN_CONTROL_TOKENS:
        admin_dist[tok] = {"lang": "Admin (CLEAN-CORE)", "period": Counter(),
                           "rows": [], "total": 0}
        hits = idx.get(tok.upper(), [])
        for (ins_id, period, site, ctx) in hits:
            admin_dist[tok]["period"][period] += 1
            admin_dist[tok]["rows"].append({"tok": tok, "ins": ins_id, "period": period, "site": site, "ctx_raw": ctx})
        admin_dist[tok]["total"] = sum(admin_dist[tok]["period"].values())

    # ---------- Aggregate distributions ----------
    sub_agg = Counter()
    for fam, info in sub_dist.items():
        sub_agg.update(info["period"])
    sub_agg_pg = Counter()
    sub_agg_hat = Counter()
    for fam, info in sub_dist.items():
        if info["lang"] == "Pre-Greek":
            sub_agg_pg.update(info["period"])
        else:
            sub_agg_hat.update(info["period"])

    ctrl_agg = Counter()
    for fam, info in ctrl_dist.items():
        ctrl_agg.update(info["period"])

    admin_agg = Counter()
    for tok, info in admin_dist.items():
        admin_agg.update(info["period"])

    # ---------- Chi-square: HEAVY substrate vs CLEAN-CORE admin x period ----------
    # Collapse periods into 4 phenomenological bins for power:
    #   EARLY  = MM IIA + MM IIB + MM IIIA + MM IIIB + MM III + MM
    #   LM_IA  = LM IA
    #   LM_IB  = LM IB + LM I + LM II + LM    (LM IB dominates LA archive)
    #   STRAD  = MM-LM   (treated separately)
    #   undated -> excluded
    def collapse(c):
        out = {"EARLY (MM)": 0, "LM IA": 0, "LM IB (+LM)": 0, "STRADDLE (MM-LM)": 0}
        for p, n in c.items():
            if p in ("MM IIA", "MM IIB", "MM IIIA", "MM IIIB", "MM III", "MM"):
                out["EARLY (MM)"] += n
            elif p == "LM IA":
                out["LM IA"] += n
            elif p in ("LM IB", "LM I", "LM II", "LM"):
                out["LM IB (+LM)"] += n
            elif p == "MM-LM":
                out["STRADDLE (MM-LM)"] += n
            # undated dropped
        return out

    sub_c    = collapse(sub_agg)
    sub_pg_c = collapse(sub_agg_pg)
    sub_hat_c = collapse(sub_agg_hat)
    ctrl_c   = collapse(ctrl_agg)
    admin_c  = collapse(admin_agg)

    contingency_admin = {
        "HEAVY substrate (PG+Hattic)": sub_c,
        "CLEAN-CORE admin"          : admin_c,
    }
    chi_a, df_a, p_a, low_a, tot_a = chi_square(contingency_admin)

    contingency_pg_hat = {
        "Pre-Greek (PG)": sub_pg_c,
        "Hattic"        : sub_hat_c,
    }
    chi_b, df_b, p_b, low_b, tot_b = chi_square(contingency_pg_hat)

    contingency_3way = {
        "HEAVY substrate (PG+Hattic)": sub_c,
        "Other STRICT (Hit/Sum/Luw)": ctrl_c,
        "CLEAN-CORE admin"          : admin_c,
    }
    chi_c, df_c, p_c, low_c, tot_c = chi_square(contingency_3way)

    # ---------- Specific checks ----------
    # SA-SA-RA at Iouktas: which periods?
    sasara_iouktas = []
    for row in sub_dist["SA-SA-RA family"]["rows"]:
        if row["site"].lower().startswith("iouktas"):
            sasara_iouktas.append(row)
    # A-TA-NA at Zakros
    atana_zakros = []
    for row in sub_dist["A-TA-NA family"]["rows"]:
        if "zakros" in row["site"].lower():
            atana_zakros.append(row)
    # MM IIB attestations of substrate?
    mmiib_sub = []
    for fam, info in sub_dist.items():
        for r in info["rows"]:
            if r["period"] in ("MM IIA", "MM IIB", "MM IIIA"):
                mmiib_sub.append((fam, r))

    # ---------- Write report ----------
    L = []
    A = L.append
    A("=" * 78)
    A("R169 -- LA HEAVY SUBSTRATE CHRONOLOGY AUDIT")
    A("When did the PG + Hattic substrate enter Linear A?")
    A("=" * 78)
    A("")
    A(f"Generated: {datetime.now().isoformat(timespec='seconds')}")
    A("")
    A("Inputs:")
    A("  - data/lineara.xyz/inscriptions.json   (1721 records w/ 'context')")
    A("  - r158_final_fair_bayesian_results.txt (R158-STRICT family list)")
    A("  - r161_l2_geography_by_findsite_results.txt (find-site data)")
    A("  - r163_la_heavy_lb_continuity_results.txt   (LB cross-link data)")
    A("")
    A(f"Total inscriptions  : {n_total}")
    A(f"Dated (context!='') : {n_dated}  ({100.0*n_dated/n_total:.1f}%)")
    A(f"Undated             : {n_total - n_dated}  ({100.0*(n_total-n_dated)/n_total:.1f}%)")
    A("")
    A("Period composition of corpus (raw normalized 'context'):")
    for p in PERIOD_ORDER:
        n = period_counter.get(p, 0)
        if n > 0:
            A(f"  {p:<12s} : {n:5d}  ({100.0*n/n_total:5.1f}%)")
    A("")

    # ---------- A.  Per-family period distribution ----------
    A("=" * 78)
    A("A. PER-FAMILY CHRONOLOGICAL ATTESTATIONS  (HEAVY substrate)")
    A("=" * 78)
    A("")
    A("Per-family per-inscription chronological-tag tally.")
    A("Periods abbreviated:  IIA=MMIIA, IIB=MMIIB, IIIA=MMIIIA, IIIB=MMIIIB,")
    A("                      MIII=MMIII, IA=LMIA, IB=LMIB, LI=LMI, LM=LMunsp,")
    A("                      MM=MMunsp, M-L=MM-LM straddle, U=undated.")
    A("")
    cols = ["IIA", "IIB", "IIIA", "IIIB", "MIII", "IA", "IB", "LI", "LM", "MM", "M-L", "U"]
    col_keys = ["MM IIA", "MM IIB", "MM IIIA", "MM IIIB", "MM III",
                "LM IA",  "LM IB",  "LM I",    "LM",      "MM",
                "MM-LM",  "undated"]
    hdr = f"  {'family':<28s}  {'lang':<10s}  " + " ".join(f"{c:>4s}" for c in cols) + f"  {'TOT':>5s}"
    A(hdr)
    A("  " + "-" * (len(hdr) - 2))
    for fam, info in sub_dist.items():
        row = "  "
        row += f"{fam:<28s}  {info['lang']:<10s}  "
        row += " ".join(f"{info['period'].get(k,0):4d}" for k in col_keys)
        row += f"  {info['total']:5d}"
        A(row)
    A("")
    A("Per-token rows (substrate):")
    for fam, info in sub_dist.items():
        if not info["rows"]:
            A(f"  {fam} -- NO ATTESTATIONS FOUND.")
            continue
        A(f"  {fam}  [{info['lang']}, total={info['total']}]:")
        by_tok = defaultdict(Counter)
        for r in info["rows"]:
            by_tok[r["tok"]][r["period"]] += 1
        for tok, pc in by_tok.items():
            parts = ", ".join(f"{p}:{n}" for p, n in pc.most_common())
            A(f"    {tok:<24s}  {parts}")
    A("")

    # ---------- B.  Per-family period distribution -- CONTROL ----------
    A("=" * 78)
    A("B. PER-FAMILY CHRONOLOGICAL ATTESTATIONS  (CONTROL: other STRICT L2)")
    A("=" * 78)
    A("")
    A(hdr)
    A("  " + "-" * (len(hdr) - 2))
    for fam, info in ctrl_dist.items():
        row = "  "
        row += f"{fam:<28s}  {info['lang']:<10s}  "
        row += " ".join(f"{info['period'].get(k,0):4d}" for k in col_keys)
        row += f"  {info['total']:5d}"
        A(row)
    A("")

    # ---------- C.  CLEAN-CORE admin baseline ----------
    A("=" * 78)
    A("C. CLEAN-CORE ADMIN BASELINE  (period distribution of pure-admin tokens)")
    A("=" * 78)
    A("")
    admin_hdr = f"  {'token':<18s}  " + " ".join(f"{c:>4s}" for c in cols) + f"  {'TOT':>5s}"
    A(admin_hdr)
    A("  " + "-" * (len(admin_hdr) - 2))
    for tok, info in admin_dist.items():
        row = "  "
        row += f"{tok:<18s}  "
        row += " ".join(f"{info['period'].get(k,0):4d}" for k in col_keys)
        row += f"  {info['total']:5d}"
        A(row)
    A("")

    # ---------- D.  Aggregate substrate vs admin ----------
    A("=" * 78)
    A("D. AGGREGATE PERIOD DISTRIBUTION  (collapsed 4-bin)")
    A("=" * 78)
    A("")
    bins = ["EARLY (MM)", "LM IA", "LM IB (+LM)", "STRADDLE (MM-LM)"]
    rows_d = [
        ("HEAVY substrate (PG+Hattic)", sub_c),
        ("  -- Pre-Greek only",        sub_pg_c),
        ("  -- Hattic only",           sub_hat_c),
        ("Other STRICT (Hit/Sum/Luw)", ctrl_c),
        ("CLEAN-CORE admin"           , admin_c),
    ]
    bin_hdr = f"  {'class':<32s}  " + " ".join(f"{b:<18s}" for b in bins) + "  TOT"
    A(bin_hdr)
    A("  " + "-" * (len(bin_hdr) - 2))
    for label, c in rows_d:
        tot = sum(c.values())
        row = f"  {label:<32s}  "
        row += " ".join(f"{c.get(b,0):>4d} ({100.0*c.get(b,0)/tot:5.1f}%) " if tot else f"{0:>4d} (  0.0%) " for b in bins)
        row += f"  {tot:3d}"
        A(row)
    A("")

    # ---------- E.  Chi-square tests ----------
    A("=" * 78)
    A("E. CHI-SQUARE PERIOD x FAMILY-CLASS")
    A("=" * 78)
    A("")
    A("  H_0 : period distribution is independent of family class")
    A("        (substrate enters at same time as admin).")
    A("  H_1 : period distribution differs by family class")
    A("        (substrate is foundational / new / clustered).")
    A("")
    A("  -----------------------------------------------")
    A("  Test 1: HEAVY substrate vs CLEAN-CORE admin")
    A("  -----------------------------------------------")
    A(f"    chi^2 = {chi_a:7.3f}   df = {df_a}   p = {p_a:.4g}")
    A(f"    cells with expected < 5: {low_a}/{tot_a}")
    A("")
    A("  -----------------------------------------------")
    A("  Test 2: Pre-Greek vs Hattic (within HEAVY substrate)")
    A("  -----------------------------------------------")
    A(f"    chi^2 = {chi_b:7.3f}   df = {df_b}   p = {p_b:.4g}")
    A(f"    cells with expected < 5: {low_b}/{tot_b}")
    A("")
    A("  -----------------------------------------------")
    A("  Test 3: 3-way (HEAVY vs Other STRICT vs admin)")
    A("  -----------------------------------------------")
    A(f"    chi^2 = {chi_c:7.3f}   df = {df_c}   p = {p_c:.4g}")
    A(f"    cells with expected < 5: {low_c}/{tot_c}")
    A("")

    # ---------- F.  Specific cult-site cross-checks ----------
    A("=" * 78)
    A("F. SPECIFIC CULT-SITE CROSS-CHECKS")
    A("=" * 78)
    A("")
    A("F.1  SA-SA-RA family at Iouktas (peak sanctuary)")
    A("-" * 60)
    if sasara_iouktas:
        per_ct = Counter(r["period"] for r in sasara_iouktas)
        A(f"  Total at Iouktas: {len(sasara_iouktas)}")
        for p, n in per_ct.most_common():
            A(f"    {p:<12s} : {n}")
        for r in sasara_iouktas:
            A(f"      {r['ins']:<8s}  tok={r['tok']:<16s}  period={r['period']:<10s}  ctx_raw={r['ctx_raw']!r}")
    else:
        A("  (none)")
    A("")

    A("F.2  A-TA-NA family at Zakros (east-coast palace)")
    A("-" * 60)
    if atana_zakros:
        per_ct = Counter(r["period"] for r in atana_zakros)
        A(f"  Total at Zakros: {len(atana_zakros)}")
        for p, n in per_ct.most_common():
            A(f"    {p:<12s} : {n}")
        for r in atana_zakros:
            A(f"      {r['ins']:<8s}  tok={r['tok']:<16s}  period={r['period']:<10s}  ctx_raw={r['ctx_raw']!r}")
    else:
        A("  (none)")
    A("")

    A("F.3  Substrate attestations in MM (early phase)")
    A("-" * 60)
    if mmiib_sub:
        per_ct = Counter(r["period"] for fam, r in mmiib_sub)
        A(f"  Total HEAVY-substrate attestations in MM IIA/IIB/IIIA: {len(mmiib_sub)}")
        for p, n in per_ct.most_common():
            A(f"    {p:<12s} : {n}")
        for fam, r in mmiib_sub[:40]:
            A(f"      {fam:<28s} {r['ins']:<8s} tok={r['tok']:<24s} site={r['site']:<14s} period={r['period']}")
    else:
        A("  (none) -- substrate is ENTIRELY MM-III / LM (or undated).")
    A("")

    # ---------- G.  Verdict ----------
    A("=" * 78)
    A("G. VERDICT")
    A("=" * 78)
    A("")
    # Compute share of substrate in each bin
    sub_total = sum(sub_c.values())
    if sub_total > 0:
        sh_early = 100.0 * sub_c["EARLY (MM)"]      / sub_total
        sh_ia    = 100.0 * sub_c["LM IA"]           / sub_total
        sh_ib    = 100.0 * sub_c["LM IB (+LM)"]     / sub_total
        sh_strad = 100.0 * sub_c["STRADDLE (MM-LM)"] / sub_total
    else:
        sh_early = sh_ia = sh_ib = sh_strad = 0.0

    admin_total = sum(admin_c.values())
    if admin_total > 0:
        ash_early = 100.0 * admin_c["EARLY (MM)"]      / admin_total
        ash_ia    = 100.0 * admin_c["LM IA"]           / admin_total
        ash_ib    = 100.0 * admin_c["LM IB (+LM)"]     / admin_total
        ash_strad = 100.0 * admin_c["STRADDLE (MM-LM)"] / admin_total
    else:
        ash_early = ash_ia = ash_ib = ash_strad = 0.0

    A(f"  HEAVY substrate (n={sub_total}, datable):")
    A(f"    EARLY (MM)   : {sh_early:5.1f}%")
    A(f"    LM IA        : {sh_ia:5.1f}%")
    A(f"    LM IB (+LM)  : {sh_ib:5.1f}%")
    A(f"    STRADDLE     : {sh_strad:5.1f}%")
    A("")
    A(f"  CLEAN-CORE admin (n={admin_total}, datable):")
    A(f"    EARLY (MM)   : {ash_early:5.1f}%")
    A(f"    LM IA        : {ash_ia:5.1f}%")
    A(f"    LM IB (+LM)  : {ash_ib:5.1f}%")
    A(f"    STRADDLE     : {ash_strad:5.1f}%")
    A("")

    # Classification rule
    verdict = "AMBIENT"
    rationale = []
    if sub_total >= 10:
        if sh_ib >= 70.0 and sh_early < 15.0:
            verdict = "NEW (LM-clustered)"
            rationale.append(f"substrate {sh_ib:.0f}% LM-IB / {sh_early:.0f}% MM")
        elif sh_early >= 30.0:
            verdict = "FOUNDATIONAL (MM-rooted)"
            rationale.append(f"substrate {sh_early:.0f}% MM / {sh_ib:.0f}% LM-IB")
        else:
            # Compare to admin
            delta_ib    = sh_ib    - ash_ib
            delta_early = sh_early - ash_early
            if abs(delta_ib) < 10.0 and abs(delta_early) < 10.0:
                verdict = "AMBIENT (matches admin profile)"
                rationale.append(f"substrate delta-vs-admin: EARLY={delta_early:+.1f}pp, LM-IB={delta_ib:+.1f}pp")
            elif delta_early > 10.0:
                verdict = "FOUNDATIONAL (substrate over-represented in MM vs admin)"
                rationale.append(f"substrate EARLY-share +{delta_early:.1f}pp over admin")
            elif delta_ib > 10.0:
                verdict = "NEW (substrate over-represented in LM-IB vs admin)"
                rationale.append(f"substrate LM-IB-share +{delta_ib:.1f}pp over admin")
            else:
                verdict = "AMBIENT (no strong period skew)"
                rationale.append(f"substrate vs admin: EARLY {delta_early:+.1f}pp, LM-IB {delta_ib:+.1f}pp")
    else:
        verdict = "INCONCLUSIVE (n<10 datable substrate tokens)"

    A(f"  VERDICT: {verdict}")
    for r in rationale:
        A(f"    - {r}")
    if p_a < 0.05:
        A(f"    - HEAVY vs admin: SIGNIFICANT divergence (chi^2 p={p_a:.4g})")
    else:
        A(f"    - HEAVY vs admin: NOT significantly divergent (chi^2 p={p_a:.4g})")
    if p_b < 0.05:
        A(f"    - PG vs Hattic:   SIGNIFICANT internal divergence (chi^2 p={p_b:.4g})")
    else:
        A(f"    - PG vs Hattic:   not significantly divergent (chi^2 p={p_b:.4g})")
    A("")

    # ---------- H.  Implications ----------
    A("=" * 78)
    A("H. IMPLICATIONS FOR BA AEGEAN CONTACT TIMELINE")
    A("=" * 78)
    A("")
    A("  - LA corpus is overwhelmingly LM IB (~1550-1450), so any 'NEW'")
    A("    verdict may simply reflect the corpus baseline.  Compare to")
    A("    CLEAN-CORE admin which lives in the same documents.")
    A("  - If substrate share of MM-period tokens >> admin share of MM,")
    A("    the substrate has roots EARLIER than LA-as-archive (pre-palatial")
    A("    cult layer, picked up by the LA scribal system).")
    A("  - If substrate share LM-IB >> admin LM-IB, the substrate is more")
    A("    LM-clustered than admin (entered late / palatial-expansion contact).")
    A("  - Iouktas SA-SA-RA periodisation tests the libation-refrain age:")
    A("    if pre-MM-IIIA, refrain is foundational; if LM-only, refrain")
    A("    is a New-Palace import.")
    A("  - Zakros A-TA-NA periodisation tests whether the PG 'Athena'")
    A("    deity-name is a late-palatial east-coast import or older.")
    A("")
    A("  Caveats:")
    A(f"  - {100.0*(n_total-n_dated)/n_total:.1f}% of LA inscriptions have NO usable 'context' tag.")
    A("  - Cells with expected count < 5 are common; chi^2 p-values are")
    A("    only screening tools, not definitive.")
    A("  - 'MM II' in lineara.xyz often means 'late MM II / early MM III'")
    A("    palatial deposits; here normalised to MM IIB.")
    A("")
    A("=" * 78)
    A("END OF R169")
    A("=" * 78)

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print(f"Wrote: {OUT}")
    print(f"  Records: {n_total}, dated: {n_dated} ({100.0*n_dated/n_total:.1f}%)")
    print(f"  Substrate datable: {sub_total}, admin datable: {admin_total}")
    print(f"  Verdict: {verdict}")


if __name__ == "__main__":
    main()
