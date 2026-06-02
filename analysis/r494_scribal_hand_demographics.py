#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================================
R494 -- SCRIBAL-HAND ARCHIVE DEMOGRAPHICS  (the human scale of the bureaucracy)
==============================================================================

Consolidates the piecemeal scribal-hand evidence (R381, R398, R420, R460,
R464) into ONE archive-demographics estimate: how many administrative hands
ran the SURVIVING Linear A archive, how concentrated their output is, how the
attributed hands split across sites / supports / series, and whether they
specialise -- tested FRESH against a within-hand null rather than inheriting
R420's verdict.

WHERE HAND DATA LIVES (probed first; see _probe_r494_*.py)
  * The lineara.xyz schema carries exactly ONE hand field: `scribe`
    (a GORILA-style string, e.g. "HT Scribe 9", "HT Wa Scribe 10",
    "KH Wc Scribe 54").  No `hand`/`scribalHand`/`gorila`/`hands` field.
  * The scribe-id encodes THREE things: a SITE prefix (HT/KH/ZA/AR/ARKH/PS),
    a SERIES sub-archive (Wa = sealing nodules, Wc = roundels, blank = tablets
    / inscribed objects), and a number.  The SAME number under different
    prefixes is a DIFFERENT hand (HT Scribe 10 != HT Wa Scribe 10 != HT Wc
    Scribe 10) -- so the FULL STRING is the hand id.  Confirmed: series maps
    ~1:1 onto support (Wa->Nodule 370, Wc->Roundel 40, blank->Tablet 151 +
    stone/metal objects 28); exactly ONE hand spans >1 support.

COVERAGE (the headline caveat, flagged everywhere)
  * Only 592/1721 records (34.4%) carry a non-empty scribe.  By support:
    Nodule 41.8%, Tablet 38.7%, Roundel 27.8%, Stone vessel 24.3%, ALL OTHER
    support classes 0%.  By site: HT 43%, ZA 47%, ARKH 47%, KH 35%, PS ~tiny;
    Phaistos / Knossos / Malia / Palaikastro / Zakros-minor sites ... ZERO.
  * EVERY hand count below is therefore a LOWER BOUND on the true number of
    administrators, computed on an ATTRIBUTION-BIASED sample (HT-heavy,
    nodule/tablet-heavy).  We never present "N hands" as the administrator
    count; we report "N attributed hands [a floor]".

TESTS (all DESCRIPTIVE; no phonetic reading)
  0. Field inventory + attribution coverage (overall / support / site).
  1. Distinct-hand census: overall, per site, per support, per series/genre.
  2. Output distribution: docs-per-hand, Gini, top-k share, Lorenz, the
     dominant master-scribe per site.
  3. SCALE: administrator floor; HT vs minor sites; relate to R474 (1453 VIR
     counted workforce) and R475 (O(10^3) economic scale).
  4. SPECIALISATION re-verified FRESH:
       (a) GENRE/support purity (do hands stick to one document class?)
       (b) within-hand COMMODITY-concentration null (R416/R420 discipline):
           does a hand carry its top commodity more than a same-size random
           draw from the corpus commodity pool would?  with a minimum-
           attestation calibration.
       (c) office/site vs individual: is specialisation a SITE/SERIES fact or
           an individual-hand fact?
  5. Bottom line.

R464 NUMERAL PITFALL GUARDED: subscript syllabogram digits (I-RA2's '2' =
U+2082) and *NNN logogram-ID digits are NOT quantities; only plain ASCII
integers, Aegean-number-block glyphs, and fraction glyphs count.  (Numerals
are not load-bearing here, but the commodity detector must not mistake a
sign-number for a commodity, so the guard is kept.)

Corpus     : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
Interpreter: D:/PyEnv/p14/Scripts/python.exe  (Python 3.14, STDLIB ONLY)
Output     : analysis/r494_scribal_hand_demographics_results.txt
Do NOT commit (user commits centrally).
==============================================================================
"""
import sys, json, re, math, random, io
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r494_scribal_hand_demographics_results.txt"
SEED = 494
N_NULL = 5000
random.seed(SEED)

# --------------------------------------------------------------------------
# COMMODITY LOGOGRAMS  (for the specialisation test).  Verbatim union of the
# R420 / R464 commodity sets; *NNN sign-numbers that double as commodity
# carriers are included, but the numeral guard keeps bare *NNN out of counts.
# --------------------------------------------------------------------------
COMMODITY_LOGOS = {
    "VIN", "GRA", "OLE", "OLIV", "AROM", "CYP", "FIC", "NI", "FAR",
    "*21F", "*21M", "*22F", "*22M", "CAP", "CAPm", "CAPf", "*23M",
    "BOS", "BOSm", "BOSf", "OVIS", "OVISm", "OVISf", "SUS", "SUSm", "SUSf",
    "EQU", "HIDE", "VIR", "MUL", "GAL",
    "TE-LA", "TELA", "TEL", "*164", "LANA", "*54",
    "AES", "AUR", "AES+", "LABRYS",
    "*400-VS", "*401-VS", "*402-VS", "*403-VS", "*404-VS", "*405-VS",
    "*406-VS", "*407-VS", "*408-VS", "*409-VS", "*410-VS", "*411-VS",
    "*412-VS", "*413-VS", "*414-VS", "*415-VS", "*416-VS", "*417-VS",
    "*418-VS",
    "*301", "*304", "*305", "*306", "*307", "*308", "*309",
    "*131B", "*131C", "*180", "*188", "*47", "*86",
    "MA-RU", "ME-ZA", "KA-PA", "TE",
}
CHANCERY = {"KU-RO", "KI-RO", "SA-RA2", "SA-RA₂", "PO-TO-KU-RO"}
SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
STRUCTURAL = {"\n", "𐄁", "—", "≈", "?", " ", "", "\U00010101"}
DAMAGE = "\U0001076b"

SITE_FULL = {
    "HT": "Haghia Triada", "KH": "Khania", "ZA": "Zakros",
    "AR": "Arkhalkhori", "ARKH": "Arkhalkhori", "PS": "Psykhro?",
}


# --------------------------------------------------------------------------
def norm_sub(t):
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def is_structural(t):
    s = (t or "").strip()
    return (not s) or s in STRUCTURAL or DAMAGE in (t or "")


def content_tokens(rec):
    out = []
    for t in rec.get("transliteratedWords") or []:
        if not isinstance(t, str):
            t = str(t)
        if is_structural(t):
            continue
        out.append(t.strip())
    return out


def logo_base(tok):
    return tok.split("+")[0]


def commodity_of(tok):
    """Return the COMMODITY_LOGOS member this token represents, or None.
    Guards the R464 pitfall: a bare *NNN sign-number not in our set is NOT a
    commodity, and subscript digits are normalised before matching."""
    raw = norm_sub(tok.strip())
    if raw in COMMODITY_LOGOS:
        return raw
    base = logo_base(raw)
    if base in COMMODITY_LOGOS:
        return base
    m = re.match(r"^(\*\d+)(?:-VS)?$", base)
    if m:
        if base in COMMODITY_LOGOS:
            return base
        if (m.group(1) + "-VS") in COMMODITY_LOGOS:
            return m.group(1) + "-VS"
        if m.group(1) in COMMODITY_LOGOS:
            return m.group(1)
    return None


def normalize_scribe(s):
    """R381/R420 typo fix: 'H Wc Scribe 54' is the Khania roundel hand
    'KH Wc Scribe 54'.  All else passes through."""
    s = (s or "").strip()
    if s == "H Wc Scribe 54":
        return "KH Wc Scribe 54"
    return s


SC_RE = re.compile(r"^([A-Za-z]+)(?:\s+(W[a-z]))?\s+Scribe\s+(\d+)$")


def site_prefix(scribe):
    m = SC_RE.match(scribe)
    return m.group(1) if m else "?"


def series_of(scribe):
    """Series sub-archive token (Wa/Wc) or 'plain' (tablets/objects)."""
    m = SC_RE.match(scribe)
    if m and m.group(2):
        return m.group(2)
    return "plain"


def gini(values):
    xs = sorted(v for v in values if v >= 0)
    n = len(xs)
    if n == 0:
        return 0.0
    s = sum(xs)
    if s == 0:
        return 0.0
    cum = sum(i * x for i, x in enumerate(xs, 1))
    return (2.0 * cum) / (n * s) - (n + 1.0) / n


def entropy(counter):
    tot = sum(counter.values())
    if tot == 0:
        return 0.0
    h = 0.0
    for v in counter.values():
        p = v / tot
        h -= p * math.log2(p)
    return h


def wrap(s, width=76):
    words, out, line = s.split(), [], ""
    for wd in words:
        if len(line) + len(wd) + 1 > width:
            out.append(line)
            line = wd
        else:
            line = (line + " " + wd) if line else wd
    if line:
        out.append(line)
    return out


# --------------------------------------------------------------------------
def main():
    with open(PATH, encoding="utf-8") as f:
        raw = json.load(f)
    records = [r for r in raw.values() if isinstance(r, dict)]
    n_total = len(records)

    # build per-record rows
    rows = []
    for docid, rec in raw.items():
        if not isinstance(rec, dict):
            continue
        sc = normalize_scribe(rec.get("scribe"))
        toks = content_tokens(rec)
        comms = set()
        for t in toks:
            c = commodity_of(t)
            if c is not None:
                comms.add(c)
        rows.append({
            "id": docid,
            "site": (rec.get("site") or "").strip() or "(none)",
            "support": (rec.get("support") or "").strip() or "(none)",
            "scribe": sc,
            "tokens": toks,
            "commodities": comms,
        })

    attributed = [r for r in rows if r["scribe"]]
    n_attr = len(attributed)

    buf = io.StringIO()

    def w(s=""):
        buf.write(s + "\n")

    BAR = "=" * 78
    SUB = "-" * 78

    # ====================================================================
    w(BAR)
    w("R494 -- SCRIBAL-HAND ARCHIVE DEMOGRAPHICS")
    w("        how many administrative hands ran the surviving LinA archive?")
    w(BAR)
    w("")
    w(f"Corpus            : {PATH}")
    w(f"Inscriptions      : {n_total}")
    w(f"Hand field        : `scribe` (the ONLY hand attribution in the schema;")
    w(f"                    no hand/scribalHand/gorila field exists)")
    w(f"RNG seed          : {SEED}   null draws: {N_NULL}")
    w("DISCIPLINE        : descriptive archive demographics ONLY. No phonetic")
    w("                    reading. Every hand count is a LOWER BOUND on a")
    w("                    34%-attributed, HT/nodule-biased sample (see Sec 0).")
    w("")

    # ====================================================================
    # 0. ATTRIBUTION COVERAGE
    # ====================================================================
    w(BAR)
    w("0.  ATTRIBUTION COVERAGE  (the headline caveat)")
    w(SUB)
    w("")
    w(f"  Records with a non-empty scribe : {n_attr}/{n_total} "
      f"({100*n_attr/n_total:.1f}%)")
    w(f"  Records WITHOUT attribution     : {n_total-n_attr}/{n_total} "
      f"({100*(n_total-n_attr)/n_total:.1f}%)")
    w("")
    w("  ATTRIBUTION RATE BY SUPPORT (where hand data actually lives):")
    sup_tot = Counter(r["support"] for r in rows)
    sup_att = Counter(r["support"] for r in attributed)
    w(f"  {'support':<28}{'attr':>6}/{'tot':<6}{'rate':>8}")
    for sup, tot in sup_tot.most_common():
        a = sup_att.get(sup, 0)
        w(f"  {sup:<28}{a:>6}/{tot:<6}{100*a/tot:>7.1f}%")
    w("")
    w("  -> Hand attribution is essentially confined to FOUR support classes")
    w("     (Nodule, Tablet, Roundel, Stone vessel). The other 15 support")
    w("     classes (74 clay vessels, 18 lames, etc.) carry NO hand at all.")
    w("")
    w("  ATTRIBUTION RATE BY SITE (top 12 by total documents):")
    site_tot = Counter(r["site"] for r in rows)
    site_att = Counter(r["site"] for r in attributed)
    w(f"  {'site':<22}{'attr':>6}/{'tot':<6}{'rate':>8}")
    for site, tot in site_tot.most_common(12):
        a = site_att.get(site, 0)
        w(f"  {site:<22}{a:>6}/{tot:<6}{100*a/tot:>7.1f}%")
    attributed_sites = sorted({r["site"] for r in attributed})
    zero_sites = sorted({r["site"] for r in rows} - set(attributed_sites))
    w("")
    w(f"  Sites WITH any attribution ({len(attributed_sites)}): "
      f"{', '.join(attributed_sites)}")
    w(f"  Sites with ZERO attribution ({len(zero_sites)}): "
      f"{', '.join(zero_sites[:14])}{' ...' if len(zero_sites)>14 else ''}")
    w("")
    w("  *** LOWER-BOUND FLAG (applies to every count below) ***")
    w("  Attribution is partial and BIASED toward Haghia Triada and toward")
    w("  nodules/tablets. Phaistos, Knossos, Malia, Palaikastro and most minor")
    w("  sites contribute ZERO attributed hands -- not because they had no")
    w("  scribes, but because the catalogue assigns none. So the distinct-hand")
    w("  totals are FLOORS, and the per-site/per-genre mix is the mix OF THE")
    w("  ATTRIBUTED SUBSET, not of the lost original administration.")
    w("")

    # ====================================================================
    # 1. DISTINCT-HAND CENSUS
    # ====================================================================
    w(BAR)
    w("1.  DISTINCT-HAND CENSUS  (lower bounds)")
    w(SUB)
    w("")
    hands = sorted({r["scribe"] for r in attributed})
    w(f"  DISTINCT ATTRIBUTED HANDS (corpus-wide) : {len(hands)}  [LOWER BOUND]")
    w(f"    (after the R381 typo merge H Wc 54 -> KH Wc 54; 102 raw strings)")
    w("")

    # per site
    w("  Distinct hands PER SITE (site-prefix of the scribe-id):")
    site_hands = defaultdict(set)
    for r in attributed:
        site_hands[site_prefix(r["scribe"])].add(r["scribe"])
    w(f"  {'site':<8}{'full name':<16}{'#hands':>7}{'#docs':>7}")
    site_docs = Counter(site_prefix(r["scribe"]) for r in attributed)
    for sp in sorted(site_hands, key=lambda s: -len(site_hands[s])):
        w(f"  {sp:<8}{SITE_FULL.get(sp, sp):<16}{len(site_hands[sp]):>7}"
          f"{site_docs[sp]:>7}")
    w("")
    # AR + ARKH both Arkhalkhori
    arkh = len(site_hands.get("AR", set())) + len(site_hands.get("ARKH", set()))
    w(f"  (AR + ARKH are both Arkhalkhori = {arkh} hands across metal+tablet.)")
    w("")

    # per support
    w("  Distinct hands PER SUPPORT (support of the documents they signed):")
    sup_hands = defaultdict(set)
    for r in attributed:
        sup_hands[r["support"]].add(r["scribe"])
    w(f"  {'support':<16}{'#hands':>7}{'#docs':>7}")
    sup_docs = Counter(r["support"] for r in attributed)
    for sup in sorted(sup_hands, key=lambda s: -len(sup_hands[s])):
        w(f"  {sup:<16}{len(sup_hands[sup]):>7}{sup_docs[sup]:>7}")
    w("")

    # per series / genre
    w("  Distinct hands PER SERIES / GENRE (from the scribe-id series token):")
    w("    Wa = sealing-nodule taggers | Wc = roundel scribes |")
    w("    plain = tablet accountants (+ inscribed stone/metal objects)")
    ser_hands = defaultdict(set)
    ser_docs = Counter()
    for r in attributed:
        ser = series_of(r["scribe"])
        ser_hands[ser].add(r["scribe"])
        ser_docs[ser] += 1
    w(f"  {'series':<10}{'#hands':>7}{'#docs':>7}  {'docs/hand':>10}")
    for ser in sorted(ser_hands, key=lambda s: -ser_docs[s]):
        nh = len(ser_hands[ser])
        w(f"  {ser:<10}{nh:>7}{ser_docs[ser]:>7}  "
          f"{ser_docs[ser]/nh:>10.1f}")
    w("")
    w("  READING: the surviving attributed administration splits into THREE")
    w("  document-class registers. The nodule register (Wa) has the MOST hands")
    w("  but the shallowest output per hand (many one-tag taggers); the tablet")
    w("  register (plain) has fewer, deeper hands (the accountants).")
    w("")

    # ====================================================================
    # 2. OUTPUT DISTRIBUTION + CONCENTRATION
    # ====================================================================
    w(BAR)
    w("2.  OUTPUT DISTRIBUTION  (docs per hand) + CONCENTRATION (Gini, top-k)")
    w(SUB)
    w("")
    hand_docs = Counter(r["scribe"] for r in attributed)
    counts = list(hand_docs.values())
    counts_desc = sorted(counts, reverse=True)
    g = gini(counts)
    w(f"  Hands                    : {len(counts)}")
    w(f"  Attributed documents     : {sum(counts)}")
    w(f"  Mean docs / hand         : {sum(counts)/len(counts):.2f}")
    w(f"  Median docs / hand       : {sorted(counts)[len(counts)//2]}")
    w(f"  Max (dominant hand)      : {max(counts)}  "
      f"({hand_docs.most_common(1)[0][0]})")
    w(f"  Hands with exactly 1 doc : "
      f"{sum(1 for c in counts if c==1)}/{len(counts)} "
      f"({100*sum(1 for c in counts if c==1)/len(counts):.0f}%)")
    w(f"  GINI (docs per hand)     : {g:.3f}  (0=equal, ->1=concentrated)")
    w("")
    # top-k share
    tot_docs = sum(counts)
    for k in (1, 3, 5, 10):
        share = 100 * sum(counts_desc[:k]) / tot_docs
        w(f"    top-{k:<2} hands carry {share:5.1f}% of attributed documents")
    w("")
    # Lorenz / decile
    w("  TOP 12 HANDS by document count:")
    w(f"  {'hand':<22}{'docs':>5}  {'site':<6}{'series':<8}{'top-commodity':<16}")
    for hand, c in hand_docs.most_common(12):
        hr = [r for r in attributed if r["scribe"] == hand]
        cc = Counter()
        for r in hr:
            for cm in r["commodities"]:
                cc[cm] += 1
        top = f"{cc.most_common(1)[0][0]}({cc.most_common(1)[0][1]})" if cc else "-"
        w(f"  {hand:<22}{c:>5}  {site_prefix(hand):<6}"
          f"{series_of(hand):<8}{top:<16}")
    w("")

    # per-site Gini + dominant master-scribe
    w("  PER-SITE concentration + dominant master-scribe:")
    w(f"  {'site':<16}{'#hands':>7}{'#docs':>7}{'Gini':>7}"
      f"  dominant hand (share)")
    for sp in sorted(site_hands, key=lambda s: -site_docs[s]):
        sh = [r for r in attributed if site_prefix(r["scribe"]) == sp]
        c2 = Counter(r["scribe"] for r in sh)
        vals = list(c2.values())
        top_hand, top_n = c2.most_common(1)[0]
        w(f"  {SITE_FULL.get(sp, sp):<16}{len(vals):>7}{sum(vals):>7}"
          f"{gini(vals):>7.3f}  {top_hand} "
          f"({100*top_n/sum(vals):.0f}%)")
    w("")
    w("  READING: output is steeply unequal corpus-wide (Gini "
      f"{g:.2f}). A few master-")
    w("  scribes -- HT Wa Scribe 10 (the nodule master), HT Wa Scribe 84/68,")
    w("  KH Scribe 1, ZA Scribe 1 -- dominate, atop a long tail of one- and")
    w("  two-document hands. The same shape recurs WITHIN each major site.")
    w("")

    # ====================================================================
    # 3. SCALE
    # ====================================================================
    w(BAR)
    w("3.  ADMINISTRATIVE SCALE  (how many people ran the surviving archive?)")
    w(SUB)
    w("")
    ht_hands = len(site_hands.get("HT", set()))
    minor = sum(len(v) for k, v in site_hands.items() if k != "HT")
    w(f"  Attributed-hand FLOOR (corpus-wide)   : {len(hands)}")
    w(f"  Haghia Triada (the bulk)              : {ht_hands} hands "
      f"({100*ht_hands/len(hands):.0f}% of attributed hands)")
    w(f"  All minor sites combined (KH/ZA/ARKH/PS): {minor} hands")
    w("")
    # HT internal split
    ht_ser = defaultdict(set)
    for r in attributed:
        if site_prefix(r["scribe"]) == "HT":
            ht_ser[series_of(r["scribe"])].add(r["scribe"])
    w("  HT internal split (where the bulk of the attributed apparatus sits):")
    for ser in sorted(ht_ser, key=lambda s: -len(ht_ser[s])):
        lab = {"Wa": "nodule taggers", "Wc": "roundel scribes",
               "plain": "tablet accountants"}.get(ser, ser)
        w(f"    HT {ser:<6} {len(ht_ser[ser]):>3} hands  ({lab})")
    w("")
    w("  INTERPRETATION (guarded):")
    for line in wrap(
        f"The surviving archive attributes {len(hands)} distinct hands -- a "
        f"FLOOR, since 66% of documents and whole sites (Phaistos, Knossos, "
        f"Malia) carry no attribution. Of the {len(hands)}, ~{ht_hands} are at "
        f"Haghia Triada, confirming HT as the administrative centre of mass; "
        f"the minor sites together field only ~{minor} attributed hands. The "
        f"order of magnitude of the surviving administrative personnel is "
        f"therefore LOW HUNDREDS of hands at most across the whole corpus, and "
        f"O(10) at any single minor site -- a small, palace/regional-scale "
        f"clerical staff, not a large imperial bureaucracy."):
        w("  " + line)
    w("")
    w("  CROSS-REFERENCE to the counted economy:")
    for line in wrap(
        "R474 found ~1453 VIR personnel recorded in the tablets (the counted "
        "WORKFORCE), and R475 put the whole economy at O(10^3) units of grain "
        "/ oil and ~1453 people -- a palace/regional scale. R494 is the "
        "ADMINISTRATIVE-PERSONNEL complement: the surviving archive that "
        "RECORDS that ~10^3-person, O(10^3)-commodity economy was itself kept "
        "by a FLOOR of ~100 attributed hands (HT-dominated), i.e. roughly an "
        "order of magnitude fewer administrators than the people/units they "
        "administered. Both figures are lower bounds on their respective "
        "axes, but the ratio (administrators : administered ~ 1 : 10) is the "
        "expected shape of a centralised redistributive palace economy."):
        w("  " + line)
    w("")

    # ====================================================================
    # 4. SPECIALISATION (re-verified fresh)
    # ====================================================================
    w(BAR)
    w("4.  SPECIALISATION -- re-verified FRESH (not inherited from R420)")
    w(SUB)
    w("")

    # ---- 4a. genre/support purity ----
    w("  (a) GENRE / SUPPORT PURITY -- does each hand stick to one document")
    w("      class?  (support set per hand)")
    hand_sup = defaultdict(Counter)
    for r in attributed:
        hand_sup[r["scribe"]][r["support"]] += 1
    pure_sup = sum(1 for c in hand_sup.values() if len(c) == 1)
    mixed_sup = [(h, dict(c)) for h, c in hand_sup.items() if len(c) > 1]
    w(f"      hands writing exactly ONE support class : "
      f"{pure_sup}/{len(hand_sup)} ({100*pure_sup/len(hand_sup):.1f}%)")
    w(f"      hands spanning >1 support class          : {len(mixed_sup)}")
    for h, c in sorted(mixed_sup):
        w(f"        {h:<22} {c}")
    w("      -> GENRE specialisation is near-total: with one exception (the")
    w("         nodule master HT Wa Scribe 10, who also signs 2 roundels + 1")
    w("         tablet), every attributed hand works a SINGLE support class.")
    w("         This is structural (the series sub-archive IS the hand's")
    w("         office), not a chance artifact.")
    w("")

    # ---- 4b. within-hand commodity-concentration null ----
    w("  (b) WITHIN-HAND COMMODITY-CONCENTRATION NULL (R416/R420 discipline)")
    w("      Statistic: of a hand's commodity-bearing docs, the share that")
    w("      carry its single most-used commodity. Null: draw the same number")
    w("      of commodity-sets from the corpus attributed pool and recompute.")
    w("      A claim SURVIVES if observed concentration is >= null 95th pct")
    w("      AND the hand clears the minimum-attestation threshold.")
    w("")
    # corpus commodity pool (attributed, commodity-bearing docs)
    pool = [frozenset(r["commodities"]) for r in attributed if r["commodities"]]
    w(f"      commodity-bearing attributed docs (pool) : {len(pool)}")

    # minimum-attestation calibration
    w("")
    w("      MIN-ATTESTATION CALIBRATION (when does a PERFECT 100% top-")
    w("      commodity concentration beat the null 95th percentile?):")
    w(f"      {'n_eff':>6}{'null_mean':>11}{'null_p95':>11}  100%>p95?")
    min_n = None
    for ne in range(2, 13):
        ns = []
        for _ in range(N_NULL):
            cc = Counter()
            for s in (random.choice(pool) for _ in range(ne)):
                for c in s:
                    cc[c] += 1
            ns.append(cc.most_common(1)[0][1] / ne if cc else 0.0)
        ns.sort()
        mu = sum(ns) / len(ns)
        p95 = ns[min(len(ns) - 1, int(0.95 * len(ns)))]
        beats = 1.0 > p95 + 1e-9
        if beats and min_n is None:
            min_n = ne
        w(f"      {ne:>6}{mu:>11.3f}{p95:>11.3f}  {'YES' if beats else 'no'}")
    w("")
    if min_n:
        w(f"      -> threshold: a hand needs n_eff >= {min_n} commodity-bearing")
        w(f"         docs before even a perfect concentration clears the null.")
    w("")

    # per-hand test
    def null_conc(n_eff):
        ns = []
        for _ in range(N_NULL):
            cc = Counter()
            for s in (random.choice(pool) for _ in range(n_eff)):
                for c in s:
                    cc[c] += 1
            ns.append(cc.most_common(1)[0][1] / n_eff if cc else 0.0)
        ns.sort()
        mu = sum(ns) / len(ns)
        p_ge = lambda obs: sum(1 for v in ns if v >= obs) / len(ns)
        return mu, p_ge

    w("      PER-HAND test (hands with >= 2 commodity-bearing docs):")
    w(f"      {'hand':<22}{'n_eff':>5}{'top':<10}{'obs':>6}{'null_mu':>8}"
      f"{'p_ge':>7}  verdict")
    w("      " + "-" * 70)
    hand_comm = defaultdict(list)
    for r in attributed:
        if r["commodities"]:
            hand_comm[r["scribe"]].append(frozenset(r["commodities"]))
    survivors, thin = [], []
    for hand in sorted(hand_comm, key=lambda h: -len(hand_comm[h])):
        docs = hand_comm[hand]
        n_eff = len(docs)
        if n_eff < 2:
            continue
        cc = Counter()
        for s in docs:
            for c in s:
                cc[c] += 1
        if not cc:
            continue
        top_comm, top_n = cc.most_common(1)[0]
        obs = top_n / n_eff
        mu, p_ge_fn = null_conc(n_eff)
        p_ge = p_ge_fn(obs)
        if p_ge <= 0.05 and (min_n is None or n_eff >= min_n):
            verdict = "SURVIVES"
            survivors.append((hand, top_comm, obs, n_eff, p_ge))
        elif p_ge <= 0.05:
            verdict = "sig-but-thin"
            thin.append((hand, top_comm, obs, n_eff, p_ge))
        else:
            verdict = "chance"
        w(f"      {hand:<22}{n_eff:>5}{top_comm:<10}{obs:>6.2f}{mu:>8.2f}"
          f"{p_ge:>7.3f}  {verdict}")
    w("")
    w(f"      SURVIVE within-hand null (p<=0.05 AND n_eff>=threshold): "
      f"{len(survivors)}")
    for hand, tc, obs, ne, p in survivors:
        w(f"        * {hand:<22} {tc} {obs:.0%} of {ne} commodity-docs "
          f"(p={p:.3f})")
    w(f"      significant but below threshold (tentative): {len(thin)}")
    for hand, tc, obs, ne, p in thin:
        w(f"        - {hand:<22} {tc} n_eff={ne} p={p:.3f}")
    w("")
    # SELF-CORRECTION: classify survivors. Under R460/R464, *301 (and *304) on
    # Wa nodules is a single-sign CLASSIFIER / count-unit seal-tag, NOT a
    # measured commodity -- so a Wa hand "specialising in *301" is just its
    # genre purity restated, not an independent commodity specialisation. The
    # GENUINE tablet/roundel commodity offices are the non-*301 survivors.
    tag_classifiers = {"*301", "*304"}
    genuine = [s for s in survivors
               if s[1] not in tag_classifiers or series_of(s[0]) == "plain"]
    tag_only = [s for s in survivors
                if s[1] in tag_classifiers and series_of(s[0]) != "plain"]
    w("      SURVIVOR BREAKDOWN (self-correction, R460/R464):")
    w(f"        genuine tablet/roundel COMMODITY offices : {len(genuine)}")
    for hand, tc, obs, ne, p in genuine:
        w(f"           {hand:<22} {tc} ({series_of(hand)})")
    w(f"        Wa hands whose 'commodity' is the *301/*304 seal-TAG (= their")
    w(f"          genre purity restated, not an independent commodity) : "
      f"{len(tag_only)}")
    for hand, tc, obs, ne, p in tag_only:
        w(f"           {hand:<22} {tc} (nodule seal-tag, not a measured good)")
    w("")

    # ---- 4c. office/site vs individual ----
    w("  (c) OFFICE/SITE vs INDIVIDUAL -- is commodity specialisation a SITE")
    w("      fact or an individual-hand fact?")
    w("")
    # site-level commodity profile: which commodities each site's hands carry
    site_comm = defaultdict(Counter)
    for r in attributed:
        sp = site_prefix(r["scribe"])
        for c in r["commodities"]:
            site_comm[sp][c] += 1
    for sp in sorted(site_comm, key=lambda s: -site_docs[s]):
        top = ", ".join(f"{c}:{n}" for c, n in site_comm[sp].most_common(5))
        w(f"      {SITE_FULL.get(sp, sp):<16} top commodities: {top}")
    w("")
    for line in wrap(
        f"VERDICT: GENRE/support specialisation is near-total at the INDIVIDUAL "
        f"level ({100*pure_sup/len(hand_sup):.0f}% of hands write one support "
        f"class) -- but that is the office structure itself (a Wa hand IS a "
        f"nodule office). COMMODITY specialisation, by contrast, mostly does "
        f"NOT survive a within-hand null: of {len(survivors)} hands that beat "
        f"chance, {len(tag_only)} are Wa-nodule hands whose 'commodity' is just "
        f"the *301/*304 seal-TAG (their genre purity restated), leaving only "
        f"{len(genuine)} GENUINE individual commodity offices -- and those are "
        f"the deep KH tablet/roundel hands (KH Scribe 1/2 = CYP, KH Wc Scribe "
        f"54/55 = vessel/textile *411-VS/*164). Most apparent single-hand "
        f"'specialisation' is the expected behaviour of small single-commodity "
        f"nodule batches. The robust commodity signal lives at the SITE/SERIES "
        f"(office) level, not the individual level -- confirming R420 against a "
        f"fresh null rather than inheriting it."):
        w("      " + line)
    w("")

    # ====================================================================
    # 5. BOTTOM LINE
    # ====================================================================
    w(BAR)
    w("5.  BOTTOM LINE")
    w(SUB)
    w("")
    bl = (
        f"The lineara.xyz corpus encodes scribal hand in a single `scribe` "
        f"field, populated on only {n_attr}/{n_total} ({100*n_attr/n_total:.0f}%)"
        f" records and biased toward Haghia Triada and toward nodules/tablets "
        f"(Phaistos, Knossos, Malia and most minor sites carry ZERO "
        f"attribution). On that partial, biased sample the surviving archive "
        f"attributes {len(hands)} distinct hands -- a FLOOR on the true number "
        f"of administrators, not the administrator count. Output is steeply "
        f"concentrated (Gini {g:.2f}): the top hand (the nodule master HT Wa "
        f"Scribe 10) alone carries {100*counts_desc[0]/tot_docs:.0f}% and the "
        f"top 10 hands ~{100*sum(counts_desc[:10])/tot_docs:.0f}% of attributed "
        f"documents, atop a long tail of one-document hands "
        f"({sum(1 for c in counts if c==1)}/{len(counts)} hands sign just one "
        f"document). Haghia Triada dominates with ~{ht_hands} of the {len(hands)}"
        f" hands; every minor site fields only O(10). The apparatus is "
        f"document-class-stratified into three registers -- nodule taggers "
        f"(series Wa), roundel scribes (Wc) and tablet accountants (plain) -- "
        f"and GENRE specialisation is near-total at the individual level "
        f"({100*pure_sup/len(hand_sup):.0f}% of hands write a single support "
        f"class, the lone exception being the nodule master). COMMODITY "
        f"specialisation, re-tested against a fresh within-hand null, is "
        f"office/site-level rather than individual: of {len(survivors)} hands "
        f"that beat chance, {len(tag_only)} are Wa-nodule hands whose "
        f"'commodity' is merely the *301/*304 seal-tag (genre purity restated), "
        f"leaving just {len(genuine)} genuine individual commodity offices (the "
        f"deep KH tablet/roundel hands). As the administrative-personnel "
        f"complement to R474's "
        f"~1453 counted VIR workforce and R475's O(10^3) economy, the surviving "
        f"archive was kept by a FLOOR of ~100 attributed hands -- roughly an "
        f"order of magnitude fewer administrators than the people and units "
        f"they recorded, the expected shape of a small palace/regional "
        f"redistributive bureaucracy, NOT an imperial one. Every count here is "
        f"a lower bound on an attribution-biased subset."
    )
    for line in wrap(bl, 76):
        w(line)
    w("")
    w(BAR)
    w("END R494")
    w(BAR)

    text = buf.getvalue()
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(text)
    print(text)


if __name__ == "__main__":
    main()
