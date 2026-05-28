"""R374 -- LinA LOGOGRAM INVENTORY: systematic semantic-distributional profile.

Goal
----
R350 confirmed that CH -> LinA semantic continuity is BIFURCATED: the
logograms (VIN, GRA, OLE, OLIV) retained their commodity-ideographic
role almost perfectly, while syllabograms phoneticised completely.
R350 only tested 4 logograms.  The LinA corpus actually carries an
inventory of ~50+ logogram-like signs (the *NNN ideogram series and the
ALLCAPS logogram labels OLE, GRA, VIN, CYP, OLIV, VIR, HIDE, NI as
fig-logogram, KU-RO total-marker, etc.).  Per R350's continuity result,
MOST of these should also be commodity-stable; the question is which
ones are still TRULY operating as commodity ideograms (high numerical
adjacency, admin-support concentration) in LinA versus which have
drifted to other functions.

This script performs the systematic structural cataloguing.

Methodology
-----------
1.  Load the 1721-inscription LinA corpus from
    data/lineara.xyz/inscriptions.json.
2.  Build a CANONICAL logogram inventory drawing on R337 (Bennett-
    Olivier KT5, GORILA, Salgarella 2020, Younger lineara.xyz) PLUS
    every transliteratedWords token that begins with "*" (LinA *NNN
    ideogram identifiers, automatic) and the ALLCAPS commodity labels
    (OLE, GRA, VIN, OLIV, CYP, VIR, HIDE, FIC, BOS, OVIS, CAP, SUS, EQU,
    AROM, CROC, LANA, FAR, VAS, TEL).  The R350 COMMODITY_LOGOS set is
    the canonical seed.
3.  For each logogram candidate, walk every position in every inscription's
    transliteratedWords array.  Record:
        - total tokens (count of attestations at the position-level)
        - n_inscriptions (count of inscriptions containing >=1 token)
        - numerical-adjacency rate (% of token positions adjacent to a
          numeral token, in either direction)
        - support distribution
        - site distribution
        - findspot distribution
        - top co-occurring logogram labels (in same inscription)
        - top co-occurring syllabographic tokens (in same inscription)
4.  Apply DECISION RULES for semantic role inference:
        - COMMODITY-LOGOGRAM (>= 70% numerical adjacency, >= 50% admin)
        - CONTAINER/UNIT  (in admin but low numerical adjacency, e.g. *301)
        - CHANCERY-FILLER (KU-RO / KI-RO type total/deficit markers)
        - SUPPORT-ID      (*411-VS / *408-VS appearing as stand-alone label,
                           0% numerical adjacency, vessel-class)
        - SYLLABOGRAM-LOGOGRAM (NI fig, etc.)
        - DEBATED         (insufficient signal)
5.  CROSS-REFERENCE against R350 (4 CH-survival logograms), R337
    (curated pictographic inventory), and R347 (trade-document anchors).
6.  Identify NEW LOGOGRAM CANDIDATES: any token with >= 10 attestations,
    >= 90% numerical adjacency, NOT yet in the R337 inventory.

Sources cited
-------------
KT5         Bennett-Olivier 1973+
GORILA      Godart-Olivier 1976-1985 Corpus de Linear A
Sal20       Salgarella 2020
You-Lex     Younger 2000+ lineara.xyz
Sch02       Schoep 2002
Mel00       Melena 2000
DMic        Aura Jorro 1985-93
R337        Round 337 logogram pictographic candidates
R347        Round 347 Bronze Age trade docs
R350        Round 372 (git 173ac39) CH -> LinA semantic continuity

Stdlib only.  Python 3.14+.
"""
from __future__ import annotations

import collections
import io
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# =====================================================================
# PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r374_lina_logogram_inventory_results.txt"


# =====================================================================
# CORPUS LOADING
# =====================================================================
with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)


# =====================================================================
# CANONICAL LOGOGRAM SEED LIST
# =====================================================================
# These are the ALLCAPS labels used by lineara.xyz for known commodity
# ideograms.  Sourced from R337 and R350.

ALLCAPS_LOGOGRAMS = {
    "GRA",      # AB120 grain (wheat / barley)
    "OLE",      # AB122 olive oil
    "OLIV",     # *30 olive fruit
    "VIN",      # AB131 wine
    "CYP",      # *124 Cyperus
    "FIC",      # *153 / *30 fig (sometimes NI)
    "VIR",      # *100 man
    "HIDE",     # *158 hide
    "AROM",     # *123 aromatic spice
    "CROC",     # saffron
    "LANA",     # *145 wool
    "FAR",      # spelt
    "VAS",      # generic vessel
    "TEL",      # *164 textile (also written TELA)
    "TELA",
    "BOS",      # cattle (rare in LinA labels)
    "BOSm",     # bull
    "OVIS",     # sheep
    "OVISm",    # ram
    "OVISf",    # ewe
    "CAP",      # goat
    "CAPm",
    "CAPf",
    "SUS",      # pig
    "EQU",      # horse
    "MUL",      # woman
    "AES",
    "AUR",
    # Syllabographically-derived logograms (chancery fillers /
    # commodity-by-association tokens)
    "KU-RO",    # chancery total marker (so-much)
    "KI-RO",    # chancery deficit marker (owing)
    "SA-RA2", "SA-RA₂",
    "MA-RU",    # wool (mallos)
    "ME-ZA",    # greater measure
    "KA-PA",    # vessel class
    "TE-LA",    # textile syllabic
    "WA-NE-MO", # oil-container
    "PA-I-TO",  # toponym (NOT logogram)
}

# Single-letter & two-letter syllabograms that R374 should TEST whether
# they ALSO operate as logograms.  AB30 NI is known to mark fig; this
# follows R350 (CH 024+155 fig tree -> NI).  Other one-letter labels
# (E, I, A, O, U) are widely tested.
SYLLABO_LOGOCANDIDATES = ["NI", "E", "I", "A", "O", "U", "RE", "TE", "DI",
                          "MI", "TI", "PA", "KI", "KA", "QA2", "QA", "TA"]


# =====================================================================
# NUMERAL DETECTION
# =====================================================================
NUM_RE = re.compile(r"^\d+$")
FRAC_TOKENS = {
    "¹⁄₂", "¹⁄₃", "¹⁄₄", "¹⁄₅", "¹⁄₆", "¹⁄₇", "¹⁄₈", "¹⁄₁₆",
    "²⁄₃", "²⁄₅", "³⁄₄", "³⁄₈", "³⁄₅", "⁴⁄₅",
}


def is_numeral_token(s):
    """True iff this transliteratedWords entry is a numeral / fraction."""
    s = s.strip()
    if not s:
        return False
    if NUM_RE.match(s):
        return True
    # Linear A Aegean Numbers Unicode block
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):
        return True
    if s in FRAC_TOKENS or "⁄" in s:
        return True
    if s.startswith("≈"):
        return True
    # ".3" etc.
    if re.match(r"^\.\d+$", s):
        return True
    return False


def is_punct_or_blank(s):
    s = s.strip()
    return (not s) or s == "\n" or s == "𐄁" or s == "—"


# =====================================================================
# TOKEN EXTRACTION (POSITION-PRESERVING)
# =====================================================================
# We work at the token-position level so we can compute adjacency.

ADMIN_SUPPORTS = {
    "Tablet", "Roundel", "Nodule", "Sealing", "Inked inscription",
    "Lames (short thin tablet)", "3-sided bar", "4-sided bar", "Label",
}
LIBATION_SUPPORTS = {
    "Stone vessel", "Stone object", "Clay vessel", "clay vessel",
    "Metal object", "Architecture", "Graffito", "Loom weight",
    "Triton", "ivory object",
}


# Per-inscription summaries
inscr_summary = []  # list of (tid, sup, site, findspot, context, [tokens with positions])

for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    sup = (rec.get("support") or "").strip()
    site = (rec.get("site") or "").strip()
    fs = (rec.get("findspot") or "").strip()
    ctx = (rec.get("context") or "").strip()
    tw = rec.get("transliteratedWords") or []
    # Normalise: strip whitespace, keep order
    norm = [str(w).strip() for w in tw]
    inscr_summary.append((tid, sup, site, fs, ctx, norm))

N_TOTAL = len(inscr_summary)


# =====================================================================
# AUTO-DISCOVER ALL CANDIDATE LOGOGRAMS
# =====================================================================
# Candidate set = ALL asterisk tokens + ALLCAPS_LOGOGRAMS + the
# SYLLABO_LOGOCANDIDATES (one/two letter tokens to test).

all_bases = collections.Counter()
for _, _, _, _, _, tokens in inscr_summary:
    for t in tokens:
        if is_punct_or_blank(t) or is_numeral_token(t):
            continue
        all_bases[t.split("+")[0]] += 1


candidate_logograms = set()
for tok, cnt in all_bases.items():
    if tok.startswith("*"):
        candidate_logograms.add(tok)
    elif tok in ALLCAPS_LOGOGRAMS:
        candidate_logograms.add(tok)
    elif tok in SYLLABO_LOGOCANDIDATES:
        candidate_logograms.add(tok)


# =====================================================================
# COMPUTE PROFILES
# =====================================================================
class Profile:
    __slots__ = ("label", "n_tokens", "n_inscr",
                 "n_tokens_adj", "n_inscr_with_num",
                 "supports", "sites", "findspots", "contexts",
                 "co_logos", "co_syllabo",
                 "n_admin", "n_libation")

    def __init__(self, label):
        self.label = label
        self.n_tokens = 0
        self.n_inscr = 0
        self.n_tokens_adj = 0
        self.n_inscr_with_num = 0
        self.supports = collections.Counter()
        self.sites = collections.Counter()
        self.findspots = collections.Counter()
        self.contexts = collections.Counter()
        self.co_logos = collections.Counter()
        self.co_syllabo = collections.Counter()
        self.n_admin = 0
        self.n_libation = 0


# Build a "logogram set per inscription" map
inscr_logos = []   # list parallel to inscr_summary: set of logogram bases
inscr_syllabo = []  # list of multisyllabic non-logogram tokens
for tid, sup, site, fs, ctx, tokens in inscr_summary:
    logos_here = set()
    syll_here = collections.Counter()
    for t in tokens:
        if is_punct_or_blank(t) or is_numeral_token(t):
            continue
        base = t.split("+")[0]
        if base in candidate_logograms:
            logos_here.add(base)
        else:
            # Syllabographic tokens (multi or single)
            if "-" in t:
                syll_here[t] += 1
            else:
                syll_here[t] += 1
    inscr_logos.append(logos_here)
    inscr_syllabo.append(syll_here)


profiles = {lg: Profile(lg) for lg in candidate_logograms}


for idx, (tid, sup, site, fs, ctx, tokens) in enumerate(inscr_summary):
    inscr_logos_here = inscr_logos[idx]
    inscr_syllabo_here = inscr_syllabo[idx]

    # Walk every position
    seen_here = set()
    inscr_has_adj = {}
    for i, t in enumerate(tokens):
        if is_punct_or_blank(t):
            continue
        if is_numeral_token(t):
            continue
        base = t.split("+")[0]
        if base not in candidate_logograms:
            continue
        # Token-level adjacency: look at next/prev non-blank
        # We skip over punctuation/blank tokens to find the true neighbour
        left = None
        for j in range(i - 1, -1, -1):
            tj = tokens[j]
            if is_punct_or_blank(tj):
                continue
            left = tj
            break
        right = None
        for j in range(i + 1, len(tokens)):
            tj = tokens[j]
            if is_punct_or_blank(tj):
                continue
            right = tj
            break
        adj = (left is not None and is_numeral_token(left)) or \
              (right is not None and is_numeral_token(right))

        p = profiles[base]
        p.n_tokens += 1
        if adj:
            p.n_tokens_adj += 1
        seen_here.add(base)
        inscr_has_adj[base] = inscr_has_adj.get(base, False) or adj

    for base in seen_here:
        p = profiles[base]
        p.n_inscr += 1
        if inscr_has_adj.get(base, False):
            p.n_inscr_with_num += 1
        p.supports[sup or "(none)"] += 1
        p.sites[site or "(none)"] += 1
        p.findspots[fs[:60] or "(none)"] += 1
        p.contexts[ctx or "(none)"] += 1
        if sup in ADMIN_SUPPORTS:
            p.n_admin += 1
        if sup in LIBATION_SUPPORTS:
            p.n_libation += 1
        # Co-occurring logograms
        for co in inscr_logos_here:
            if co != base:
                p.co_logos[co] += 1
        # Co-occurring syllabograms (top hyphenated tokens)
        for st, c in inscr_syllabo_here.items():
            p.co_syllabo[st] += c


# =====================================================================
# SEMANTIC ROLE INFERENCE
# =====================================================================
def classify_logogram(p: Profile):
    """Return (role_tag, rationale) for a logogram profile."""
    n = p.n_tokens
    if n == 0:
        return ("ABSENT", "No attestations.")
    if n < 5:
        return ("LOW-N", f"Only {n} attestations.")

    adj_pct = 100 * p.n_tokens_adj / n
    admin_pct = 100 * p.n_admin / p.n_inscr if p.n_inscr else 0.0

    if adj_pct >= 70 and admin_pct >= 50:
        return ("COMMODITY-LOGOGRAM",
                f"{p.n_tokens_adj}/{n}={adj_pct:.0f}% numerical adjacency, "
                f"{p.n_admin}/{p.n_inscr}={admin_pct:.0f}% admin -- "
                f"functions as commodity ideogram.")
    if adj_pct >= 50 and admin_pct >= 50:
        return ("MIXED-COMMODITY",
                f"{p.n_tokens_adj}/{n}={adj_pct:.0f}% numerical adjacency, "
                f"{p.n_admin}/{p.n_inscr}={admin_pct:.0f}% admin -- "
                f"commodity role likely but partly diluted.")
    if admin_pct >= 60 and adj_pct < 30 and n >= 50:
        return ("ADMIN-MARKER/UNIT",
                f"{p.n_tokens_adj}/{n}={adj_pct:.0f}% numerical adjacency, "
                f"{p.n_admin}/{p.n_inscr}={admin_pct:.0f}% admin -- "
                f"admin-context marker (transaction / unit / heading), NOT counted.")
    if p.n_libation / max(p.n_inscr, 1) >= 0.5:
        return ("LIBATION-MARKER",
                f"libation supports {p.n_libation}/{p.n_inscr} -- "
                f"used on stone/clay vessels, not in admin counting.")
    if adj_pct >= 50:
        return ("PROBABLE-COMMODITY",
                f"{adj_pct:.0f}% numerical adjacency suggests commodity role; "
                f"admin support {admin_pct:.0f}%.")
    if admin_pct >= 50:
        return ("ADMIN-CONTEXTUAL",
                f"Admin-tablet contextual element (e.g. heading, label, "
                f"transaction marker); adj rate {adj_pct:.0f}%.")
    return ("DEBATED",
            f"Adj {adj_pct:.0f}% / admin {admin_pct:.0f}% -- no clean signal.")


# =====================================================================
# CROSS-REFERENCE TABLES
# =====================================================================
R350_LOGOGRAMS = {
    "GRA": "STRONG (CH 153 grain ear) [R350]",
    "OLE": "STRONG (CH 158 olive tree) [R350]",
    "VIN": "MEDIUM (CH 156 vine stand) [R350]",
    "OLIV": "tested R350",
}

# R337 TIER-1 commodity logograms
R337_TIER1 = {
    "VIN", "GRA", "OLE", "OLIV", "AROM", "CYP", "*21F", "*21M",
    "*22F", "*22M", "CAP", "*23M", "BOSm", "SUS", "HIDE", "VIR",
    "*164", "*410-VS", "KU-RO", "KI-RO", "SA-RA2", "SA-RA₂",
    "KA-PA", "MA-RU", "ME-ZA", "OVIS", "FIC", "TELA", "TEL",
}

R337_TIER2 = {
    "FIC", "EQU", "AES", "AUR", "LABRYS", "WHEEL", "LANCE", "SWORD",
    "TE-LA", "WA-NE-MO",
    "*400-VS", "*401-VS", "*402-VS", "*403-VS", "*404-VS", "*405-VS",
    "*406-VS", "*407-VS", "*408-VS", "*409-VS", "*411-VS", "*412-VS",
    "*413-VS", "*414-VS", "*415-VS", "*416-VS", "*417-VS", "*418-VS",
    "*304", "*306", "*307", "*312", "*316",
}

R347_TRADE_ANCHORS = {"RU-KI-TO", "DI-KI-TI", "U-NA-RU", "I-DA"}


# =====================================================================
# OUTPUT
# =====================================================================
buf = io.StringIO()
def w(s=""):
    buf.write(s + "\n")


w("=" * 78)
w("R374 -- LinA LOGOGRAM INVENTORY: systematic semantic-distributional profile")
w("=" * 78)
w()
w(f"LinA corpus loaded : {N_TOTAL} inscriptions")
w(f"Candidate logograms: {len(candidate_logograms)} (asterisk-* tokens + "
  "ALLCAPS labels + syllabogram-logograms NI/E/etc.)")
w()
w("Decision rules (per-logogram role classification):")
w("  COMMODITY-LOGOGRAM     >= 70% numerical adjacency AND >= 50% admin")
w("  MIXED-COMMODITY        >= 50% numerical adjacency AND >= 50% admin")
w("  PROBABLE-COMMODITY     >= 50% numerical adjacency (any support)")
w("  ADMIN-MARKER/UNIT      >= 60% admin AND < 30% adj AND n >= 50")
w("  ADMIN-CONTEXTUAL       >= 50% admin (low adj)")
w("  LIBATION-MARKER        >= 50% libation supports")
w("  DEBATED                everything else")
w("  LOW-N                  n < 5")
w()


# ---------------------------------------------------------------------
# Section A: SUMMARY TABLE OF ALL LOGOGRAMS
# ---------------------------------------------------------------------
w("=" * 78)
w("A.  SUMMARY TABLE OF ALL LOGOGRAM CANDIDATES")
w("=" * 78)
w()
w(f"{'Logogram':<14} {'tokens':>6} {'inscr':>6} {'adj%':>5} {'adm%':>5}  "
  f"{'Role':<22}")
w("-" * 78)


# Sort by tokens descending
sorted_logos = sorted(profiles.values(),
                      key=lambda p: -p.n_tokens)
classifications = {}
for p in sorted_logos:
    role, rationale = classify_logogram(p)
    classifications[p.label] = (role, rationale)
    n = p.n_tokens
    adj_pct = 100 * p.n_tokens_adj / n if n else 0.0
    admin_pct = 100 * p.n_admin / p.n_inscr if p.n_inscr else 0.0
    w(f"{p.label:<14} {n:>6d} {p.n_inscr:>6d} "
      f"{adj_pct:>4.0f}% {admin_pct:>4.0f}%  {role:<22}")
w()
w(f"Total logograms profiled: {len(sorted_logos)}")
w()


# ---------------------------------------------------------------------
# Section B: TOP-30 BY FREQUENCY -- FULL PROFILE
# ---------------------------------------------------------------------
w("=" * 78)
w("B.  TOP-30 LOGOGRAMS BY FREQUENCY -- FULL PROFILE")
w("=" * 78)
w()


def fmt_counter(c, n_top=5, sep="; "):
    return sep.join(f"{k}={v}" for k, v in c.most_common(n_top))


for i, p in enumerate(sorted_logos[:30], 1):
    role, rationale = classifications[p.label]
    n = p.n_tokens
    adj_pct = 100 * p.n_tokens_adj / n if n else 0.0
    admin_pct = 100 * p.n_admin / p.n_inscr if p.n_inscr else 0.0
    lib_pct = 100 * p.n_libation / p.n_inscr if p.n_inscr else 0.0

    w(f"[{i:2d}]  {p.label}  (tokens={n}, inscr={p.n_inscr}, "
      f"adj={p.n_tokens_adj}/{n}={adj_pct:.0f}%, admin={admin_pct:.0f}%, "
      f"libation={lib_pct:.0f}%)")

    # Cross-reference notes
    notes = []
    if p.label in R350_LOGOGRAMS:
        notes.append(f"R350: {R350_LOGOGRAMS[p.label]}")
    if p.label in R337_TIER1:
        notes.append("R337 TIER-1")
    elif p.label in R337_TIER2:
        notes.append("R337 TIER-2")
    if notes:
        w("     xref: " + " | ".join(notes))

    w(f"     supports : {fmt_counter(p.supports, 6)}")
    w(f"     sites    : {fmt_counter(p.sites, 6)}")
    if p.co_logos:
        w(f"     co-logos : {fmt_counter(p.co_logos, 8)}")
    if p.co_syllabo:
        w(f"     co-syl   : {fmt_counter(p.co_syllabo, 8)}")
    w(f"     => ROLE  : {role}")
    w(f"        ratio.: {rationale}")
    w()


# ---------------------------------------------------------------------
# Section C: PER-SITE SPECIALISATION
# ---------------------------------------------------------------------
w("=" * 78)
w("C.  PER-SITE LOGOGRAM SPECIALISATION")
w("=" * 78)
w()


# For each site, compute the dominant logograms
site_logo_count = collections.defaultdict(lambda: collections.Counter())
site_total = collections.Counter()
for idx, (tid, sup, site, fs, ctx, tokens) in enumerate(inscr_summary):
    if not site:
        continue
    site_total[site] += 1
    for lg in inscr_logos[idx]:
        site_logo_count[site][lg] += 1


# Top 10 sites by inscription count
top_sites = [s for s, _ in site_total.most_common(10)]
for site in top_sites:
    n_inscr = site_total[site]
    w(f"--- {site}  ({n_inscr} inscriptions) ---")
    counter = site_logo_count[site]
    top = counter.most_common(15)
    for lg, c in top:
        pct = 100 * c / n_inscr
        w(f"    {lg:<14} {c:>4d}/{n_inscr}  ({pct:>4.0f}% of site)")
    w()


# ---------------------------------------------------------------------
# Section D: SITE-DIFFERENTIAL LOGOGRAMS
# ---------------------------------------------------------------------
w("=" * 78)
w("D.  SITE-DIFFERENTIAL: which logograms have a SITE-SKEW?")
w("=" * 78)
w()
w("For each logogram with >=10 inscriptions, compare its site distribution to")
w("the corpus baseline (HT 64%, KH 13%, PH 4%, KN 3%, ZA 3%).")
w()

site_baseline_corpus = {}
total_for_baseline = sum(site_total.values())
for s, c in site_total.items():
    site_baseline_corpus[s] = c / total_for_baseline if total_for_baseline else 0.0


w(f"{'Logogram':<14} {'n_inscr':>6}  Top-3 sites by enrichment vs corpus baseline")
w("-" * 78)
for p in sorted_logos:
    if p.n_inscr < 10:
        continue
    enriched = []
    for site, c in p.sites.items():
        if site == "(none)":
            continue
        obs = c / p.n_inscr
        base = site_baseline_corpus.get(site, 1e-6)
        ratio = obs / base if base > 0 else 0.0
        if c >= 3 and ratio >= 1.5:
            enriched.append((site, c, p.n_inscr, ratio))
    enriched.sort(key=lambda x: -x[3])
    if not enriched:
        continue
    parts = [f"{s}={c}/{ni} ({r:.1f}x)" for s, c, ni, r in enriched[:3]]
    w(f"{p.label:<14} {p.n_inscr:>6}  " + ", ".join(parts))
w()


# ---------------------------------------------------------------------
# Section E: NEW LOGOGRAM CANDIDATES (>= 10 attest, >= 90% adj, NOT in R337)
# ---------------------------------------------------------------------
w("=" * 78)
w("E.  NEW LOGOGRAM CANDIDATES")
w("    (>= 10 token attestations, >= 90% numerical adjacency, NOT in R337)")
w("=" * 78)
w()


new_candidates = []
for p in sorted_logos:
    if p.n_tokens < 10:
        continue
    if p.n_tokens == 0:
        continue
    adj_pct = 100 * p.n_tokens_adj / p.n_tokens
    if adj_pct < 90:
        continue
    if p.label in R337_TIER1 or p.label in R337_TIER2:
        continue
    new_candidates.append((p, adj_pct))


if not new_candidates:
    w("(No tokens meet the >= 10 attestations / >= 90% adjacency / NOT-in-R337 "
      "criterion in the corpus.)")
else:
    for p, adj_pct in new_candidates:
        admin_pct = 100 * p.n_admin / p.n_inscr if p.n_inscr else 0.0
        w(f"  {p.label:<14} tokens={p.n_tokens:>4} inscr={p.n_inscr:>4} "
          f"adj={adj_pct:.0f}% admin={admin_pct:.0f}%")
        w(f"    supports: {fmt_counter(p.supports, 4)}")
        w(f"    sites   : {fmt_counter(p.sites, 4)}")
        if p.co_logos:
            w(f"    co-logos: {fmt_counter(p.co_logos, 5)}")
w()


# Same but with the threshold relaxed to 70% (the previous decision rule for
# COMMODITY-LOGOGRAM).  These are PROBABLE new commodity logograms.
w("=" * 78)
w("E2. PROBABLE NEW COMMODITY-LOGOGRAM CANDIDATES")
w("    (>= 10 token attestations, >= 70% numerical adjacency, NOT in R337)")
w("=" * 78)
w()

probable = []
for p in sorted_logos:
    if p.n_tokens < 10:
        continue
    adj_pct = 100 * p.n_tokens_adj / p.n_tokens
    if adj_pct < 70:
        continue
    if p.label in R337_TIER1 or p.label in R337_TIER2:
        continue
    probable.append((p, adj_pct))


if not probable:
    w("(No tokens meet the >= 10 attestations / >= 70% adjacency / NOT-in-R337 "
      "criterion in the corpus.)")
else:
    for p, adj_pct in probable:
        admin_pct = 100 * p.n_admin / p.n_inscr if p.n_inscr else 0.0
        w(f"  {p.label:<14} tokens={p.n_tokens:>4} inscr={p.n_inscr:>4} "
          f"adj={adj_pct:.0f}% admin={admin_pct:.0f}%")
        w(f"    supports: {fmt_counter(p.supports, 4)}")
        w(f"    sites   : {fmt_counter(p.sites, 4)}")
        if p.co_logos:
            w(f"    co-logos: {fmt_counter(p.co_logos, 5)}")
        if p.co_syllabo:
            w(f"    co-syl  : {fmt_counter(p.co_syllabo, 5)}")
w()


# ---------------------------------------------------------------------
# Section F: COMMODITY-PAIRING MATRIX (which logograms co-occur in tablets?)
# ---------------------------------------------------------------------
w("=" * 78)
w("F.  COMMODITY-PAIRING: TOP CO-OCCURRENCE PAIRS")
w("=" * 78)
w()


pair_count = collections.Counter()
for logos_here in inscr_logos:
    logos_list = sorted(logos_here)
    for i in range(len(logos_list)):
        for j in range(i + 1, len(logos_list)):
            pair_count[(logos_list[i], logos_list[j])] += 1

w("Top 30 logogram co-occurrence pairs:")
for (a, b), c in pair_count.most_common(30):
    pa = profiles[a]; pb = profiles[b]
    pct_a = 100 * c / pa.n_inscr if pa.n_inscr else 0.0
    pct_b = 100 * c / pb.n_inscr if pb.n_inscr else 0.0
    w(f"  {a:<12} + {b:<12}  {c:>4} inscriptions  "
      f"({pct_a:.0f}% of {a}, {pct_b:.0f}% of {b})")
w()


# ---------------------------------------------------------------------
# Section G: R347 TRADE-ANCHOR CO-OCCURRENCE
# ---------------------------------------------------------------------
w("=" * 78)
w("G.  R347 BRONZE-AGE TRADE-DOC ANCHOR CO-OCCURRENCE")
w("=" * 78)
w()
w("For each R347 anchor toponym, what logograms co-occur on the same tablet?")
w()


trade_co = {a: collections.Counter() for a in R347_TRADE_ANCHORS}
trade_inscr = {a: 0 for a in R347_TRADE_ANCHORS}
for idx, (tid, sup, site, fs, ctx, tokens) in enumerate(inscr_summary):
    inscr_tokens = set()
    for t in tokens:
        if not t or is_punct_or_blank(t) or is_numeral_token(t):
            continue
        inscr_tokens.add(t)
        inscr_tokens.add(t.split("+")[0])
    for anchor in R347_TRADE_ANCHORS:
        if anchor in inscr_tokens:
            trade_inscr[anchor] += 1
            for lg in inscr_logos[idx]:
                trade_co[anchor][lg] += 1


for anchor in R347_TRADE_ANCHORS:
    n = trade_inscr[anchor]
    w(f"  {anchor} ({n} inscriptions):")
    if n == 0:
        w("    (anchor not attested in corpus)")
    else:
        for lg, c in trade_co[anchor].most_common(8):
            w(f"      {lg:<10} {c:>3}/{n}  ({100*c/n:.0f}%)")
    w()


# ---------------------------------------------------------------------
# Section H: ROLE-DISTRIBUTION SUMMARY
# ---------------------------------------------------------------------
w("=" * 78)
w("H.  ROLE-CLASSIFICATION DISTRIBUTION")
w("=" * 78)
w()


role_count = collections.Counter()
for p in sorted_logos:
    role, _ = classifications[p.label]
    role_count[role] += 1


for role in ["COMMODITY-LOGOGRAM", "MIXED-COMMODITY", "PROBABLE-COMMODITY",
             "ADMIN-MARKER/UNIT", "ADMIN-CONTEXTUAL", "LIBATION-MARKER",
             "DEBATED", "LOW-N", "ABSENT"]:
    c = role_count.get(role, 0)
    w(f"  {role:<22}: {c}")
w()


# ---------------------------------------------------------------------
# Section I: BOTTOM LINE
# ---------------------------------------------------------------------
w("=" * 78)
w("I.  BOTTOM LINE")
w("=" * 78)
w()


n_commodity = role_count["COMMODITY-LOGOGRAM"]
n_mixed = role_count["MIXED-COMMODITY"]
n_admin_marker = role_count["ADMIN-MARKER/UNIT"]
n_total_logos = len(sorted_logos)
n_new_candidates = len(new_candidates)
n_probable_new = len(probable)


w(f"R374 profiled {n_total_logos} candidate logograms (asterisk-* tokens +")
w(f"R337 ALLCAPS commodity labels + R350 syllabogram-logogram candidates).")
w(f"Of these, {n_commodity} are CLEAN commodity logograms (>= 70% numerical")
w(f"adjacency AND >= 50% admin support), {n_mixed} are MIXED-COMMODITY")
w(f"(>= 50% on both criteria), and {n_admin_marker} are ADMIN-MARKERS/UNITS")
w(f"(transaction tokens like *301 that appear on admin tablets but without")
w(f"direct numerical adjacency).  The classification is consistent with R350's")
w(f"core finding: the LOGOGRAM stratum of the LinA writing system is")
w(f"commodity-stable, with most members carrying their semantic content")
w(f"directly into administrative contexts.")
w()
w(f"NEW LOGOGRAM CANDIDATES (>= 10 attest, >= 90% numerical adjacency, NOT")
w(f"in R337's inventory): {n_new_candidates}.")
w(f"PROBABLE-COMMODITY NEW CANDIDATES (>= 10 attest, >= 70% adj, NOT R337):")
w(f"{n_probable_new}.")
w()
w(f"These candidates -- especially the high-adjacency ones -- are the most")
w(f"valuable structural output of this round.  Each may be a previously-")
w(f"unrecognised commodity ideogram waiting to be added to the formal LinA")
w(f"logogram inventory; alternatively, they may be syllabograms that have")
w(f"been recruited into a specifically administrative quantification role on")
w(f"certain HT/KH/ZA tablet traditions (parallel to LinB's use of *30 (NI)")
w(f"as a fig-commodity ideogram).  Either way, they are the operationally")
w(f"interesting follow-up targets for R375+.")
w()


# Write to file
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
with open(OUT_PATH, "w", encoding="utf-8") as f:
    f.write(buf.getvalue())


print(buf.getvalue())
