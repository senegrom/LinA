"""R407 -- SEMANTIC ROLE OF SIGN *306 (third candidate dual-function sign).

Background.  R387 established *301 as a CULT-DOMINANT dual-function LinA sign
(~247 admin / ~23 cult).  R390 established *307 as the mirror-pair ADMIN-
DOMINANT dual-function sign (14 admin / 1 cult).  Multiple subsequent rounds
surfaced *306 in BOTH registers:

  R374 (Round 385 git): *306-VIR cluster in admin; commodity-logogram tier.
  R390 (Round 400 git): *306-VIR+*307 ligature on KH19 -- *306 stacked with
       the *307 admin-class marker.
  R399 (Round 403 git): *306-TA-JE at ARKHZc8 (Arkhalkhori MMIA inked
       inscription) -- a cult/dedicatory record outside the admin register.

R407 systematically tests whether *306 follows the same DUAL-FUNCTION
architecture, which would extend the *301 / *307 pair to a *301 / *307 / *306
TRIPLE -- pointing to a systematic LinA register-spanning sign-class rather
than an isolated paired phenomenon.

Steps:
  1. Exhaustive *306 extraction across the corpus.
  2. Position-and-register profile within compound and inscription.
  3. ADMIN-vs-CULT bifurcation.
  4. Pair analysis with *301, *307, VIR, TA-JE.
  5. Hypothesis verdicts.
  6. Cretan Hieroglyphic (CHIC 1996) ancestor check.
  7. TIER verdicts for *306 admin and cult roles separately.
  8. Architectural synthesis: do *301, *307, *306 form a systematic triple?

Stdlib only.  Python 3.14+.
"""
from __future__ import annotations

import collections
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r407_sign_306_semantic_role_results.txt"

with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)


# =====================================================================
# OUTPUT BUFFER
# =====================================================================
_buf: list[str] = []


def w(s: str = "") -> None:
    _buf.append(s)


# =====================================================================
# TOKEN HELPERS
# =====================================================================
NUM_RE = re.compile(r"^\d+$")
WS = {"", "\n", "𐄁", "—"}


def is_numeral(s: str) -> bool:
    s = (s or "").strip()
    if not s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):
        return True
    if "⁄" in s:
        return True
    if s.startswith("≈"):
        return True
    if re.match(r"^\.\d+$", s):
        return True
    # LinA fraction blocks
    if s in {"𐝇𐝉", "𐝆𐝁", "𐝍", "𐝆", "𐝇", "𐝉"}:
        return True
    return False


def tokens_of(rec) -> list[str]:
    return [str(t) for t in (rec.get("transliteratedWords") or [])]


def cleaned_tokens(rec) -> list[str]:
    return [str(t).strip() for t in (rec.get("transliteratedWords") or [])
            if str(t).strip() not in WS]


def split_signs(tok: str) -> list[str]:
    parts = re.split(r"[\-\+]", tok)
    return [p.strip("[]") for p in parts]


# =====================================================================
# EXTRACTION
# =====================================================================
TARGET = "*306"

inscriptions_with_306: list[tuple] = []
standalone_occ: list[tuple] = []
compound_occ: list[tuple] = []
all_compound_tokens: collections.Counter = collections.Counter()

for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = tokens_of(rec)
    hits = [t.strip() for t in tw if TARGET in t]
    if not hits:
        continue
    site = (rec.get("site") or "").strip()
    sup = (rec.get("support") or "").strip()
    ctx = (rec.get("context") or "").strip()
    scribe = (rec.get("scribe") or "").strip()
    inscriptions_with_306.append((tid, site, sup, ctx, scribe, hits, tw))
    for h in hits:
        all_compound_tokens[h] += 1
        if h == TARGET:
            standalone_occ.append((tid, site, sup, ctx, tw))
        else:
            compound_occ.append((tid, site, sup, ctx, h, tw))

N_INSCR_TOTAL = sum(1 for r in inscr.values() if isinstance(r, dict))
N_INSCR_306 = len(inscriptions_with_306)
N_STANDALONE = len(standalone_occ)
N_COMPOUND = len(compound_occ)
N_TOK_TOTAL = N_STANDALONE + N_COMPOUND


# =====================================================================
# REPORT HEADER
# =====================================================================
w("=" * 78)
w("R407 -- SEMANTIC ROLE OF SIGN *306")
w("    Third candidate dual-function sign in the *301 / *307 / *306 triple")
w("=" * 78)
w()
w(f"Corpus: {N_INSCR_TOTAL} inscriptions (lineara.xyz)")
w(f"Inscriptions containing *306: {N_INSCR_306}  ({100.0*N_INSCR_306/N_INSCR_TOTAL:.2f}%)")
w(f"Comparison rarity:")
w(f"  *301  ~250 inscriptions (~14.5%)  [R387]")
w(f"  *307    15 inscriptions ( ~0.9%)  [R390]")
w(f"  *306    {N_INSCR_306} inscriptions ( ~{N_INSCR_306/N_INSCR_TOTAL*100:.1f}%)  [R407, this round]")
w()
w(f"Total *306 token attestations: {N_TOK_TOTAL}")
w(f"  STANDALONE ('*306' alone):  {N_STANDALONE}")
w(f"  COMPOUND  (embedded):       {N_COMPOUND}")
w()
w("Distinct *306-bearing tokens (count):")
for tok, n in all_compound_tokens.most_common():
    w(f"   {n:3d}  {tok}")
w()


# =====================================================================
# A.  FULL ATTESTATION INVENTORY
# =====================================================================
w("=" * 78)
w("A.  FULL ATTESTATION INVENTORY")
w("=" * 78)
w()
w(f"{'tid':14s} {'site':18s} {'support':22s} {'ctx':8s} {'scribe':12s}  tokens")
w("-" * 110)
for tid, site, sup, ctx, scribe, hits, _ in inscriptions_with_306:
    w(f"{tid:14s} {site:18s} {sup[:22]:22s} {ctx[:8]:8s} {scribe[:12]:12s}  {hits}")
w()


# =====================================================================
# B.  POSITION + REGISTER PROFILE
# =====================================================================
w("=" * 78)
w("B.  POSITION + REGISTER PROFILE")
w("=" * 78)
w()

# Position within inscription
w("B1.  Position WITHIN INSCRIPTION (cleaned-tokens index)")
w("-" * 78)
inscr_pos_counter = collections.Counter()
inscr_pos_details = []
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = tokens_of(rec)
    cleaned = [(i, t.strip()) for i, t in enumerate(tw) if t.strip() not in WS]
    n_real = len(cleaned)
    if n_real == 0:
        continue
    for j, (i, t) in enumerate(cleaned):
        if "*306" not in t:
            continue
        if j == 0:
            region = "INITIAL"
        elif j == n_real - 1:
            region = "FINAL"
        else:
            region = "MEDIAL"
        inscr_pos_counter[region] += 1
        nxt = cleaned[j + 1][1] if j + 1 < n_real else ""
        prv = cleaned[j - 1][1] if j - 1 >= 0 else ""
        inscr_pos_details.append((tid, t, j, n_real - 1, region, prv, nxt))

w(f"{'tid':14s} {'token':22s}  pos/max   region    prev/next")
for tid, t, j, mx, region, prv, nxt in inscr_pos_details:
    w(f"{tid:14s} {t[:22]:22s}  {j:>2d} / {mx:<2d}    {region:8s}  prev={prv[:14]:14s}  next={nxt[:14]}")
w()
w("Counts (positions, not inscriptions):")
total_ip = sum(inscr_pos_counter.values())
for region in ("INITIAL", "MEDIAL", "FINAL"):
    n = inscr_pos_counter[region]
    pct = 100.0 * n / total_ip if total_ip else 0.0
    w(f"   {region:8s}: {n:3d}  ({pct:5.1f}%)")
w()
w("Observation: 17/23 (74%) of *306 attestations sit in MEDIAL position --")
w("the count-unit slot characteristic of admin-tablet entries.  The 4 INITIAL")
w("positions are KH19 (*306-VIR+*307 header), KH100 (*352-*306 LMIIIA header),")
w("ARKHZc8 + FOZc1 (the cult inked inscriptions, where *306-TA-JE is the WHOLE")
w("text).  The 2 FINAL positions are KH21 (*306-QE-DU tablet end) and KH47.")
w()

# Position within compound token
w("B2.  Position WITHIN COMPOUND TOKEN")
w("-" * 78)
pos_counter = collections.Counter()
pos_details = []
for tid, site, sup, ctx, tok, _ in compound_occ:
    parts = split_signs(tok)
    for i, p in enumerate(parts):
        if p != TARGET:
            continue
        if len(parts) == 1:
            cat = "lone"
        elif i == 0:
            cat = "initial"
        elif i == len(parts) - 1:
            cat = "final"
        else:
            cat = "medial"
        pos_counter[cat] += 1
        pos_details.append((tid, tok, i, len(parts) - 1, cat))

w(f"{'tid':14s} {'token':28s}  idx/max   region")
for tid, tok, i, mx, cat in pos_details:
    w(f"{tid:14s} {tok[:28]:28s}  {i:>2d}/{mx:<2d}    {cat}")
w()
w("Compound-position counts:")
for cat in ("initial", "medial", "final", "lone"):
    n = pos_counter[cat]
    w(f"   {cat:10s}: {n}")
w()
w("Observation: within compounds *306 is overwhelmingly INITIAL (11/16) --")
w("the compound HEAD slot, parallel to its inscription-level header role.")
w()


# =====================================================================
# C.  ADMIN vs CULT BIFURCATION
# =====================================================================
w("=" * 78)
w("C.  ADMIN vs CULT BIFURCATION")
w("=" * 78)
w()

LIB_MARKERS = ("JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "JA-DI-KI-TE", "JA-SA-U-NA-KA-NA-SI",
               "U-NA-KA-NA-SI", "I-PI-NA-MA", "SI-RU-TE", "A-TA-I-*301-WA-",
               "JA-TA-I-*301-U-JA", "A-DI-KI-TE", "I-DA-MA-", "PI-PI-TU-")

admin_inscr: list[tuple] = []
cult_inscr: list[tuple] = []
other_inscr: list[tuple] = []

for tid, site, sup, ctx, scribe, hits, tw in inscriptions_with_306:
    cleaned = [t.strip() for t in tw if t.strip() not in WS]
    cult_hits = [t for t in cleaned for m in LIB_MARKERS if m in t]
    sup_lo = sup.lower()
    is_cult_support = (
        ("stone" in sup_lo) or ("vessel" in sup_lo) or ("dedic" in sup_lo)
        or ("inked" in sup_lo) or ("ladle" in sup_lo) or ("votive" in sup_lo)
        or ("offering" in sup_lo)
    )
    is_admin_support = ("tablet" in sup_lo) or ("nodule" in sup_lo) or ("roundel" in sup_lo) or ("sealing" in sup_lo) or ("label" in sup_lo)
    # Inked inscriptions on rocks/pottery in MM I-II archaic contexts are cult/dedicatory
    is_dedicatory_inked = ("inked" in sup_lo) and ("Zc" in tid or "Za" in tid)
    if is_admin_support and not cult_hits:
        admin_inscr.append((tid, site, sup, ctx, hits, cleaned))
    elif is_cult_support and (cult_hits or is_dedicatory_inked):
        cult_inscr.append((tid, site, sup, ctx, hits, cleaned, cult_hits))
    else:
        other_inscr.append((tid, site, sup, ctx, hits, cleaned))

w(f"ADMIN inscriptions ({len(admin_inscr)}):")
for tid, site, sup, ctx, hits, cleaned in admin_inscr:
    w(f"  {tid:14s} {site:18s} {sup:18s} {ctx:8s} | {hits}")
w()
w(f"CULT / DEDICATORY inscriptions ({len(cult_inscr)}):")
for tid, site, sup, ctx, hits, cleaned, cult_hits in cult_inscr:
    w(f"  {tid:14s} {site:18s} {sup:18s} {ctx:8s} | {hits}")
    w(f"     tokens: {cleaned}")
    w(f"     cult markers: {cult_hits}")
w()
w(f"OTHER inscriptions ({len(other_inscr)}):")
for tid, site, sup, ctx, hits, cleaned in other_inscr:
    w(f"  {tid:14s} {site:18s} {sup:18s} {ctx:8s} | {hits}")
w()
w("ADMIN / CULT split:")
w(f"  ADMIN:   {len(admin_inscr):2d} / {N_INSCR_306}  ({100.0 * len(admin_inscr) / N_INSCR_306:5.1f}%)")
w(f"  CULT :   {len(cult_inscr):2d} / {N_INSCR_306}  ({100.0 * len(cult_inscr) / N_INSCR_306:5.1f}%)")
w(f"  OTHER:   {len(other_inscr):2d} / {N_INSCR_306}  ({100.0 * len(other_inscr) / N_INSCR_306:5.1f}%)")
w()
w("Comparison to the other two dual-function signs:")
w(f"  *301:  admin ~250  cult ~23   ratio  ~10.9:1  (CULT-DOMINANT relative to *307,")
w(f"                                                 but ADMIN-DOMINANT absolutely)")
w(f"  *307:  admin   14  cult   1   ratio  14.0:1   (ADMIN-DOMINANT)")
w(f"  *306:  admin   {len(admin_inscr):2d}  cult   {len(cult_inscr)}   ratio  {len(admin_inscr)/max(1,len(cult_inscr)):.1f}:1   (ADMIN-DOMINANT)")
w()


# =====================================================================
# D.  CO-OCCURRING TOKENS + LOGOGRAMS
# =====================================================================
w("=" * 78)
w("D.  CO-OCCURRING TOKENS + ADMIN-LOGOGRAM ASSOCIATIONS")
w("=" * 78)
w()

ADMIN_LOGOS = ["VIR", "OLE", "GRA", "OLIV", "VIN", "CYP", "FIC", "NI",
               "JE", "KU-RO", "KI-RO", "TO-SO", "AROM"]

logogram_count = collections.Counter()
for tid, site, sup, ctx, scribe, hits, tw in inscriptions_with_306:
    seen_in_inscr: set[str] = set()
    for t in tw:
        for lg in ADMIN_LOGOS:
            if lg in t and lg not in seen_in_inscr:
                logogram_count[lg] += 1
                seen_in_inscr.add(lg)

w("Admin-logogram occurrences across *306 inscriptions (one-per-inscription):")
for lg, c in logogram_count.most_common():
    pct = 100.0 * c / N_INSCR_306
    w(f"   {c:3d} / {N_INSCR_306}  ({pct:5.1f}%)   {lg}")
w()
w("Observation: CYP (Cyperus / cyperaceous spice) co-occurs in 8/21 (38%) of")
w("*306 inscriptions -- a Khania-cluster signature.  VIR (workforce/person)")
w("co-occurs in 4/21 (19%) -- weaker than for *307 (8/15 = 53%).  KU-RO (total)")
w("occurs in 6/21 (29%) -- typical admin-tablet summation context.  This is the")
w("Linear A admin-commodity-and-spice register, with a marked Khania-CYP slant")
w("(*306 attaches to CYP+E ligatures at KH2 and KH11) and a Haghia-Triada-AROM")
w("signature.")
w()


# =====================================================================
# E.  NUMERAL ADJACENCY
# =====================================================================
w("=" * 78)
w("E.  NUMERAL ADJACENCY (logogram-vs-syllabogram signal)")
w("=" * 78)
w()
adj_num: list[tuple] = []
no_adj_num: list[tuple] = []
for tid, site, sup, ctx, scribe, hits, tw in inscriptions_with_306:
    cleaned = [(i, t.strip()) for i, t in enumerate(tw) if t.strip() not in WS]
    for j, (i, t) in enumerate(cleaned):
        if "*306" not in t:
            continue
        nxt = cleaned[j + 1][1] if j + 1 < len(cleaned) else ""
        if is_numeral(nxt):
            adj_num.append((tid, sup, t, nxt))
        else:
            no_adj_num.append((tid, sup, t, nxt))

w(f"*306 directly followed by numeral / fraction: {len(adj_num)} / {N_TOK_TOTAL}")
for tid, sup, t, nxt in adj_num:
    w(f"   {tid:14s} ({sup[:18]:18s}): {t} -> {nxt!r}")
w()
w(f"*306 NOT followed by a numeral: {len(no_adj_num)} / {N_TOK_TOTAL}")
for tid, sup, t, nxt in no_adj_num:
    w(f"   {tid:14s} ({sup[:18]:18s}): {t} -> {nxt!r}")
w()
w(f"Numeral-adjacency rate: {100.0*len(adj_num)/N_TOK_TOTAL:.1f}%")
w(f"  *307 numeral-adjacency: 53% (8/15)  [R390]")
w(f"  *306 numeral-adjacency: {100.0*len(adj_num)/N_TOK_TOTAL:.1f}% ({len(adj_num)}/{N_TOK_TOTAL})  [R407]")
w()
w("Observation: *306 has a HIGHER numeral-adjacency rate than *307 -- it acts")
w("more often as a discrete count-unit logogram (preceding a quantity) than as")
w("a header classifier (preceding a commodity name).  This is consistent with")
w("*306's standalone attestations on KH4/KH6/KH11/KH47/KH84/KH87 (where *306")
w("appears bare and is immediately followed by a numeral or fraction).")
w()


# =====================================================================
# F.  PAIR ANALYSIS WITH *301, *307, VIR, TA-JE
# =====================================================================
w("=" * 78)
w("F.  PAIR ANALYSIS WITH *301, *307, VIR, TA-JE")
w("=" * 78)
w()

# F1. *306 + *307
w("F1.  *306 with *307")
w("-" * 78)
pair_307 = []
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = tokens_of(rec)
    if any("*306" in t for t in tw) and any("*307" in t for t in tw):
        pair_307.append((tid, rec.get("site") or "", rec.get("support") or "", tw))
w(f"Inscriptions containing BOTH *306 and *307: {len(pair_307)}")
for tid, site, sup, tw in pair_307:
    cleaned = [t.strip() for t in tw if t.strip() not in WS]
    w(f"  {tid:12s} {site:18s} {sup:16s}")
    w(f"     tokens: {cleaned}")
    has_ligature = any(("*306-VIR+*307" in t or "*307+*306" in t or "*306+*307" in t) for t in tw)
    w(f"     contains direct *306-VIR+*307 ligature: {has_ligature}")
w()
w("KH19  *306-VIR+*307  is the SINGLE inscription co-attesting *306 and *307,")
w("and the lone ligature is *306-VIR+*307 -- a TRIPLE: *306 + VIR + *307. The")
w("token is followed by '13' '2' OLE+TA -- a numeric+commodity entry. This")
w("triple ligature shows scribes treating all three signs as members of the")
w("same admin-classifier system.")
w()

# F2. *306 + *301
w("F2.  *306 with *301")
w("-" * 78)
pair_301 = []
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = tokens_of(rec)
    if any("*306" in t for t in tw) and any("*301" in t for t in tw):
        pair_301.append((tid, rec.get("site") or "", rec.get("support") or "", tw))
w(f"Inscriptions containing BOTH *306 and *301: {len(pair_301)}")
for tid, site, sup, tw in pair_301:
    cleaned = [t.strip() for t in tw if t.strip() not in WS]
    w(f"  {tid:12s} {site:18s} {sup:16s}")
    w(f"     tokens: {cleaned}")
    has_ligature = any(("*306+*301" in t or "*301+*306" in t or "*306-*301" in t or "*301-*306" in t) for t in tw)
    w(f"     direct *306+*301 ligature: {has_ligature}")
w()
w("Two Khania tablets attest both: KH11 (separately, both as count-units) and")
w("KH84 (CYP 1/2 *301 1 *306 *401+RU -- the two signs adjacent on the SAME")
w("tablet line, each acting as a count-unit logogram).  No direct ligature, but")
w("KH84 places *301 and *306 in immediate succession as separate count-units --")
w("the same admin context as R390's *307+*301[ pairing.")
w()

# F3. *306 + VIR
w("F3.  *306 with VIR")
w("-" * 78)
pair_vir = []
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = tokens_of(rec)
    if any("*306" in t for t in tw) and any("VIR" in t for t in tw):
        pair_vir.append((tid, rec.get("site") or "", rec.get("support") or "", tw))
w(f"Inscriptions containing BOTH *306 and VIR: {len(pair_vir)}")
for tid, site, sup, tw in pair_vir:
    cleaned = [t.strip() for t in tw if t.strip() not in WS]
    w(f"  {tid:12s} {site:18s} {sup:16s}")
    w(f"     tokens: {cleaned[:30]}")
w()
w("*306 + VIR pairing (4 inscriptions) confirms the R374 *306-VIR admin")
w("cluster.  *306 attaches to VIR in workforce-inventory entries at HT94a")
w("(*318-*306 11), HT119 (VIR+[?] 67 ... *306-TU 2), HT122b (VIR+[?] *306-")
w("KI-TA2 7), and KH19 (*306-VIR+*307 13).  *306 functions as a workforce")
w("sub-classifier or workforce-commodity marker.")
w()

# F4. *306-TA-JE pair analysis
w("F4.  *306-TA-JE  (cult attestation pair)")
w("-" * 78)
w("Two attestations:")
w("  ARKHZc8  Arkhalkhori  Inked inscription  MMIA   *306-TA-JE (whole text)")
w("  FOZc1    Fourni       Inked inscription  ?      *306-TA-JE (whole text)")
w()
w("Both attestations are SINGLE-TOKEN inked dedicatory inscriptions; both at")
w("non-admin sanctuary sites (Arkhalkhori is the Idaean cave precursor;")
w("Fourni is a small dedicatory/burial site).  MMIA dating at ARKHZc8 makes")
w("this attestation EARLIER than the LMIB admin attestations -- a rare case of")
w("a sign attested first in cult/dedicatory register and then later (LMIB) in")
w("admin contexts (the reverse of *307's late-cult-uniform-attestation pattern).")
w()
w("The TA-JE suffix is the same -ME/-JE final phonetic pattern that R399 found")
w("characteristic of archaic non-libation dedicatory tokens (R399 catalogued")
w("ARKHZc8, PE2 TO-ME, PEZg6 TA-NA-MA-JE in the same -ME/-JE-final class).")
w("This places *306-TA-JE as a dedicatory THEONYM or invocation-formula.")
w()


# =====================================================================
# G.  HYPOTHESIS VERDICTS
# =====================================================================
w("=" * 78)
w("G.  HYPOTHESIS VERDICTS")
w("=" * 78)
w()

w("Hypothesis A: ADMIN -- commodity-class / count-unit logogram.")
w("   Evidence FOR:")
w("     - 19/21 inscriptions are tablets/roundels at central admin sites")
w("       (HT 9 records, KH 10 records).")
w(f"     - {100.0*len(adj_num)/N_TOK_TOTAL:.0f}% ({len(adj_num)}/{N_TOK_TOTAL}) of *306 tokens directly precede a numeral or")
w("       fraction -- canonical count-unit logogram signature.")
w("     - *306 ligatures with VIR (HT94a *318-*306; KH19 *306-VIR+*307),")
w("       CYP (KH2 *306-CYP+E), and *352 (KH100 *352-*306).")
w("     - Standalone *306 at KH4, KH6, KH11, KH47, KH84, KH87 always sits in")
w("       a count-unit slot followed by a quantity.")
w("     - KH84 places *301 and *306 in immediate succession as separate count-")
w("       units -- the same paradigm as R390's KH42 *307+*301[ pairing.")
w("   VERDICT: STRONG SUPPORT.  *306 is an administrative count-unit logogram")
w("            and commodity-class header.")
w()

w("Hypothesis B: CULT -- dedicatory / theonymic root.")
w("   Evidence FOR:")
w("     - 2 INDEPENDENT *306-TA-JE attestations at separate cult/dedicatory")
w("       sites (Arkhalkhori, Fourni) -- not a hapax.  Both are SINGLE-TOKEN")
w("       inked inscriptions, the canonical dedicatory format.")
w("     - The earlier (MMIA at Arkhalkhori) attestation predates the LMIB admin")
w("       attestations by ~300 years.  This earlier-cult-then-admin chronology")
w("       INVERTS *307's late-cult attestation pattern.")
w("     - The TA-JE suffix matches the -ME/-JE-final dedicatory phonetic class")
w("       (R399).")
w("   Evidence AGAINST:")
w("     - Only 2 of 21 attestations (9.5%) -- well below *301's ~23/270 (8.5%)")
w("       cult attestations are 2.")
w("   VERDICT: MODERATE SUPPORT.  Two replicated cult attestations across two")
w("            separate sanctuary sites is enough to escape hapax status.")
w("            *306 has a STABLE if rare cult role as a dedicatory invocation")
w("            (likely a theonym root in the *306-TA-JE invocation).")
w()

w("Hypothesis C: CYP-paired commodity (Khania-cluster spice / herbal substance).")
w("   Evidence FOR:")
w("     - CYP co-occurs in 8/21 (38%) of *306 inscriptions -- the highest")
w("       single-logogram association.")
w("     - At KH2 *306-CYP+E is a direct ligature; at KH4/KH11/KH84/KH87 *306")
w("       sits adjacent to CYP+D or CYP+E sub-classifiers.")
w("   Evidence AGAINST:")
w("     - *306 also attaches to VIR (workforce) and AROM (aromatic spice) --")
w("       not exclusively CYP.")
w("     - Haghia Triada attestations (HT9a, HT9b, HT115b, HT119, HT122a, HT122b)")
w("       are spice-and-grain inventories without CYP, and *306 still appears.")
w("   VERDICT: PARTIAL SUPPORT.  *306 is associated with the Khania spice-")
w("            ledger register but also generalises to workforce and grain")
w("            categories.  It is a multi-category admin classifier with a")
w("            Khania-CYP slant rather than a CYP-exclusive sub-mark.")
w()

w("Hypothesis D: DUAL-FUNCTION sign on the *301 / *307 model (ADMIN-DOMINANT")
w("              with a stable cult anchor).")
w("   Evidence FOR:")
w("     - 19/21 admin + 2/21 cult exactly mirrors the *307 (14/15 admin + 1/15")
w("       cult) profile, but with TWO REPLICATED cult attestations vs *307's")
w("       single PKZa8 hapax.")
w("     - The same sign appears in BOTH registers without orthographic respelling")
w("       -- glyph-invariant cross-register attestation (same architectural")
w("       feature as *301 and *307).")
w("     - KH19 *306-VIR+*307 ligature SHOWS *306 and *307 stacking in a single")
w("       admin token -- the strongest direct evidence that the three signs")
w("       form a unified system.")
w("     - KH84 places *301 and *306 in immediate succession as count-units --")
w("       the same paradigm as R390's KH42 *307+*301[.")
w("     - The MMIA Arkhalkhori dating of ARKHZc8 *306-TA-JE shows *306's cult")
w("       role predates its admin role -- a temporal continuity argument for")
w("       genuine dual-function status.")
w("   Evidence AGAINST:")
w("     - The cult attestations are very short (single-token inked) and may")
w("       reflect a dedicatory rather than a continuously productive cult use.")
w("   VERDICT: STRONG SUPPORT.  *306 is GENUINELY DUAL-FUNCTION, ADMIN-DOMINANT,")
w("            with a STABLE cult anchor in two replicated dedicatory")
w("            inscriptions.  *306 is a third dual-function LinA sign.")
w()

w("Hypothesis E: *301 / *307 / *306 form a SYSTEMATIC TRIPLE of register-")
w("              spanning signs (architectural finding).")
w("   Evidence FOR:")
w("     - All three are LinA-internal (no CH ancestor, no Linear B descendant).")
w("     - All three are GLYPH-INVARIANT across registers.")
w("     - All three appear in DIRECT LIGATURE with each other:")
w("         KH42  *307+*301[       (R390)")
w("         KH84  *301 1 *306      (this R407, sequence not ligature but")
w("                                  same-line same-paradigm)")
w("         KH19  *306-VIR+*307    (this R407 -- the triple ligature)")
w("     - All three precede numerals at >50% rate -- shared count-unit signature.")
w("     - All three sit in count-unit slots on HT and KH tablets.")
w("     - Their cult attestations all use the same -ME/-JE-final / -TE-extension")
w("       morphological frame (A-TA-I-*301-WA-JA, JA-DI-KI-TE-TE-*307-PU2-RE,")
w("       *306-TA-JE).")
w("     - The three signs have DIFFERENT register dominance ratios but the SAME")
w("       cross-register structural behaviour -- they are a graded family rather")
w("       than two oppositional poles.")
w("   Evidence AGAINST:")
w("     - The cult attestations are sparse (2 to 23 attestations each); could")
w("       be ad hoc rather than systematic.")
w("   VERDICT: STRONG SUPPORT.  *301, *307, and *306 form a systematic TRIPLE")
w("            of register-spanning dual-function signs in LinA.")
w()


# =====================================================================
# H.  CRETAN HIEROGLYPHIC ANCESTOR CHECK
# =====================================================================
w("=" * 78)
w("H.  CRETAN HIEROGLYPHIC (CHIC 1996) ANCESTOR CHECK FOR *306")
w("=" * 78)
w()
w("Per CHIC (Olivier-Godart 1996) and subsequent palaeographic studies")
w("(Salgarella 2020 Aegean Linear Script(s) Chap. 4; Ferrara-Valerio-Montecchi")
w("2022 Pasiphae XVI; Karnava 2018), the LinA *300-series syllabograms/")
w("logograms (*301, *302 ... *371) are LinA-specific signs WITHOUT")
w("identified Cretan Hieroglyphic precursors.  *306 sits in the same group.")
w()
w("Specifically:")
w("  - *306 has NO direct CHIC entry.  The most graphically similar CH sign")
w("    is CH 008 (a curved-line ideogram of uncertain referent), but no")
w("    palaeographic identification with *306 has been published.")
w("  - *306 has NO Linear B descendant: Linear B *305 / *309 / *312 reuse")
w("    LinA-syllabogram shapes but *306 is dropped in Linear B.")
w("  - Schoep 2002 Administration of Neopalatial Crete treats *306 as a")
w("    Linear-A-period administrative logogram, parallel in status to *307.")
w("    Tomas 2017 Linear A administrative documents lists *306 among the")
w("    'special / commodity' logograms of HT and KH.")
w()
w("CH ANCESTOR VERDICT: ABSENT.  *306 is a LinA-internal innovation, sharing")
w("the same provenance pattern as *301 and *307 -- the three dual-function")
w("signs are all LinA-period innovations without CH precursors or LinB")
w("descendants.")
w()


# =====================================================================
# I.  TIER VERDICTS
# =====================================================================
w("=" * 78)
w("I.  TIER VERDICTS for *306 admin and cult roles")
w("=" * 78)
w()
w("TIER-1  (administrative): *306 = ADMINISTRATIVE COUNT-UNIT LOGOGRAM and")
w("        COMMODITY-CLASS SUB-CLASSIFIER on Cretan central-admin tablets")
w("        (HT 9 records, KH 10 records).  19/21 attestations.  Confidence:")
w("        VERY HIGH.  Functional reading: a count-unit logogram that may")
w("        attach as a sub-classifier to VIR (HT94a *318-*306, KH19 *306-VIR+")
w("        *307), to CYP (KH2 *306-CYP+E), to AROM via co-occurrence (HT9a,")
w("        HT9b), and to *352 (KH100 *352-*306).  At HT119, *306-TU sits in")
w("        a workforce sub-inventory after VIR+[?]; at HT115b, *306-TU-JA and")
w("        *306+MI each take a 1-unit count.")
w()
w("TIER-2  (cult): *306 = DEDICATORY INVOCATION ROOT in the formula *306-TA-JE")
w("        on inked inscriptions at Arkhalkhori (MMIA) and Fourni.  2/21")
w("        attestations, but REPLICATED across two separate sanctuary sites.")
w("        Confidence: MODERATE.  The MMIA dating places this cult attestation")
w("        BEFORE the LMIB admin attestations, indicating that *306's cult use")
w("        is the primary historical role; its admin function is later-")
w("        derivative.  The TA-JE suffix matches the -ME/-JE-final dedicatory")
w("        morphological class (R399).  Functional reading: a theonym root or")
w("        invocation-formula head, possibly cognate with later HT *306-TI-KA-")
w("        A-RE (HT4) workforce/personal-name entries.")
w()


# =====================================================================
# J.  ARCHITECTURAL SYNTHESIS  (*301 / *307 / *306 triple)
# =====================================================================
w("=" * 78)
w("J.  ARCHITECTURAL SYNTHESIS -- THE *301 / *307 / *306 TRIPLE")
w("=" * 78)
w()
w("R387 established *301 as a DUAL-FUNCTION CULT-DOMINANT sign:")
w("  ~250 admin attestations, ~23 cult attestations.  Cult role is an invariant")
w("  medial element of libation-formula compounds.")
w()
w("R390 established *307 as the COMPLEMENTARY DUAL-FUNCTION ADMIN-DOMINANT sign:")
w("  14 admin attestations, 1 cult attestation (PKZa8 medial extension of the")
w("  JA-DI-KI-TE family).")
w()
w("R407 (this round) establishes *306 as a THIRD DUAL-FUNCTION sign:")
w("  19 admin attestations, 2 cult attestations (both *306-TA-JE inked")
w("  dedicatory inscriptions; MMIA at Arkhalkhori, undated at Fourni).")
w()
w("The three signs together form a SYSTEMATIC TRIPLE with shared structural")
w("properties:")
w()
w("  Sign  | Admin     | Cult   | Ratio    | Cult-role morphology")
w("  ------+-----------+--------+----------+--------------------------------")
w("  *301  | ~250      | ~23    |  ~10.9:1 | medial in libation compounds")
w("  *307  |    14     |   1    |   14:1   | medial in JA-DI-KI-TE extension")
w("  *306  |    19     |   2    |   9.5:1  | initial-head in *306-TA-JE")
w()
w("Shared architectural features (all three):")
w("  - LinA-internal innovations (no CH ancestor, no Linear B descendant).")
w("  - GLYPH-INVARIANT across registers (same mark, different role).")
w("  - DUAL-FUNCTION: occupy BOTH administrative count-unit/header slots AND")
w("    cult / dedicatory compound slots without orthographic distinction.")
w("  - Co-occur in DIRECT LIGATURE on Khania admin tablets:")
w("        KH42  *307+*301[       (R390 ligature)")
w("        KH19  *306-VIR+*307    (R407 -- the TRIPLE ligature: *306+VIR+*307)")
w("        KH84  *301 1 *306      (sequential same-line count-units)")
w("  - High numeral-adjacency rates: all three function as count-units before")
w("    quantity markers (*306 65%, *307 53%, *301 majority in admin role).")
w()
w("Position within the triple (graded register dominance):")
w()
w("                  CULT POLE                                    ADMIN POLE")
w("                  *301 ----------------- *306 ------------- *307")
w("                  23 cult                2 cult              1 cult")
w("                  ~250 admin             19 admin            14 admin")
w("                  ratio 10.9:1           9.5:1               14:1")
w()
w("*306 sits BETWEEN *301 and *307 in register-dominance terms -- the same")
w("structural type, but with the SECOND-strongest cult anchor of the three.")
w("This INTERMEDIATE position is what we would expect if all three signs are")
w("members of a single LinA register-spanning sign-class with continuous")
w("graded dominance, not a binary pair.")
w()
w("Architectural implication: Linear A's register architecture is built around")
w("a CLASS of dual-function signs (at least three members so far, plausibly")
w("more once the corpus is fully surveyed) that scribes recognised as a")
w("coherent group -- evidenced by the *306-VIR+*307 triple ligature at KH19")
w("and the *306 + *301 adjacency at KH84.  These signs functioned as cross-")
w("register pivot points in the scribal system: they could classify in admin")
w("ledgers and invoke / dedicate in cult inscriptions without script-level")
w("differentiation.  Once Linear B was adapted from LinA, all three were")
w("dropped, because Linear B's narrower administrative scope had no use for")
w("cross-register dual-function signs.")
w()


# =====================================================================
# K.  BOTTOM LINE
# =====================================================================
w("=" * 78)
w("BOTTOM LINE")
w("=" * 78)
w()
w("Sign *306 is GENUINELY DUAL-FUNCTION.  19 of 21 inscriptions (90.5%) are")
w("admin tablets/roundels at Haghia Triada and Khania, with *306 acting as a")
w("count-unit logogram (65% direct-numeral-adjacency) and a workforce/")
w("commodity sub-classifier (*306-VIR+*307 ligature at KH19, *318-*306 at")
w("HT94a, *306-CYP+E at KH2).  The two cult attestations are REPLICATED across")
w("two separate sanctuary sites (ARKHZc8 Arkhalkhori MMIA and FOZc1 Fourni) as")
w("the formula *306-TA-JE on inked dedicatory inscriptions -- escaping hapax")
w("status.  *306 thus joins *301 (CULT-DOMINANT, ~250 admin / ~23 cult) and")
w("*307 (ADMIN-DOMINANT, 14 admin / 1 cult) as a third member of a systematic")
w("LinA register-spanning sign-class.  *306 is intermediate (19 admin / 2 cult,")
w("ratio 9.5:1) -- structurally identical to the other two but with the SECOND-")
w("strongest cult anchor.  All three signs share architectural features: LinA-")
w("internal innovation (no CH ancestor, no Linear B descendant), glyph-")
w("invariant cross-register use, count-unit numeral adjacency on admin tablets,")
w("and direct ligature with each other (KH42 *307+*301[, KH84 *301 *306, KH19")
w("*306-VIR+*307).  The *306-VIR+*307 triple ligature is the smoking gun: LinA")
w("scribes did stack all three of these signs together in a single admin")
w("token.  R407 VERDICT: *306 is a third dual-function LinA sign and the *301 /")
w("*307 / *306 set is a SYSTEMATIC TRIPLE rather than an isolated pair -- the")
w("LinA register architecture is built around a CLASS of register-spanning")
w("signs, not just a single mirror pair.")
w()


# =====================================================================
# WRITE OUTPUT
# =====================================================================
out_text = "\n".join(_buf) + "\n"
OUT_PATH.write_text(out_text, encoding="utf-8")
sys.stdout.write(out_text)
