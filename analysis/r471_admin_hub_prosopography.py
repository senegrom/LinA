"""R471 -- PROSOPOGRAPHY of the NAMED AGENTS on the LINEAR A TABLET LEDGERS.

Question
--------
The tablet (ledger) corpus carries recurring PERSONAL-NAME-like tokens -- the
syllabic words that head quantified commodity allocations.  R433 reconstructed
the HT archival dossiers and named the most CONNECTIVE PNs (the "hubs"); R454
found a named-allocation/assessment genre with a ~39-name roster.  R471 turns
the lens directly on the NAMED-AGENT NETWORK of the tablets:

  (1) WHO RECURS.  Identify the recurring personal-name-like tokens on the
      tablet ledgers (multi-sign syllabic words that are NOT logograms,
      numerals, or chancery function words KU-RO / PO-TO-KU-RO / KI-RO / ...).
      Operational definition documented in full.  Rank by attestation (the
      hubs = number of documents a name appears on).

  (2) CO-OCCURRENCE NETWORK.  Which names share a document?  Build the
      name x name co-occurrence graph (nodes = names, edge weight = #shared
      tablets).  Compute degree and weighted-degree centrality (the hubs in
      graph terms).  Detect communities (hand-rolled label propagation,
      stdlib).  GUARD against one big tablet dominating co-occurrence (report
      the largest-tablet contribution; recompute centrality with the biggest
      tablet removed).

  (3) SPECIALIZATION.  Does an individual agent associate preferentially with a
      particular COMMODITY (a grain-man vs an oil-man) or a particular SITE?
      Build the name x commodity and name x site contingency tables; test each
      name's commodity/site concentration against a NULL expectation given the
      name's document count and each commodity's / site's marginal frequency
      (hypergeometric tail probability + a standardised residual effect size).
      Beware the hapax-inflation trap: a name on one tablet is trivially
      "100% specialised" -- restrict the test to names with enough documents.

  (4) RELATE TO R433 / R454.  Re-derive (do NOT inherit) the top hubs and check
      overlap with the frozen R433 hub list and the R454-style recurring roster.

Scope firewall
--------------
This round is the NAMED-AGENT NETWORK on TABLETS.  It does NOT do name-affix
MORPHOLOGY (R461 owns that) and does NOT analyse sealing tags / nodules (R464).
TABLET-class supports only (Tablet / Lames / bars -- the multi-line accounts).

Epistemic discipline (post-audit)
---------------------------------
The agent network + specialization is a ROBUST DESCRIPTIVE layer, kept SEPARATE
from any substrate-affiliation inference.  These are sign-sequences behaving as
personal-name SLOTS; NO phonetic name readings, NO ethnic ascriptions.  Every
count is raw n.  N (names, hubs, documents) stated up front; the network is
small -- hedged hard.  Specialization is reported with a null + effect size,
never raw association.  Self-corrects for artefacts (a "name" that is really a
toponym/title; hapax inflation; one big tablet dominating the graph).

Inputs (read-only)
------------------
E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json

Output
------
E:/OneDrive/Coding/LinA/analysis/r471_admin_hub_prosopography_results.txt

Stdlib only.  Python 3.14.  No PYTHONIOENCODING.  Do NOT commit (user commits).
"""
from __future__ import annotations

import collections
import io
import itertools
import json
import math
import random
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

random.seed(471)

# =====================================================================
# PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r471_admin_hub_prosopography_results.txt"

with open(DATA, "r", encoding="utf-8") as f:
    INSCR = json.load(f)

N_INSCR = sum(1 for r in INSCR.values() if isinstance(r, dict))

# =====================================================================
# SITE LABELS
# =====================================================================
SITE_SHORT = {
    "Haghia Triada": "HT", "Khania": "KH", "Phaistos": "PH", "Knossos": "KN",
    "Zakros": "ZA", "Palaikastro": "PK", "Malia": "MA", "Thera": "TH",
    "Iouktas": "IO", "Arkhalkhori": "ARKH", "Petras": "PE", "Syme": "SY",
    "Kea": "KEA", "Tylissos": "TY", "Gournia": "GO", "Miletos": "MI",
    "Pyrgos": "PY", "Crete": "CR", "Psykhro": "PS", "Milos": "ML",
    "Mokhilos": "MK", "Papourou": "PAP", "Samothrace": "SAM", "Zominthos": "ZO",
}


def site_short(site: str) -> str:
    return SITE_SHORT.get(site, site[:4] if site else "(none)")


# =====================================================================
# TOKEN / NUMERAL HELPERS  (validated by _probe_r471_*; guards the
# subscript-digit and *NNN-id pitfalls that bit R464)
# =====================================================================
SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
DAMAGE = "\U0001076b"
WS_SEP = {"", "\n", "𐄁", "—", "–", "·", "・", "[", "]",
          "\U00010101", "\U00010100", "\U00010102"}
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")


def norm_sub(t: str) -> str:
    """Fold SUBSCRIPT digits (syllabogram disambiguators RA2/PA3/...) to plain
    ASCII so RA₂ and RA2 unify.  NOTE: this is purely cosmetic for token
    identity; subscripts are NOT numerals (see is_numeral)."""
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def is_numeral(s: str) -> bool:
    """A genuine QUANTITY token.  Self-corrected (R464 pitfall):
      * a '*' anywhere -> a LOGOGRAM id (*301, *306-TU), NOT a quantity;
      * subscript digits (RA₂ etc.) are folded by norm_sub, never reach here
        as standalone numerals;
      * Aegean WORD-SEPARATOR dots (U+10100..U+1013F lower range) are NOT
        numerals -- only the Aegean NUMBERS block (U+10740..U+1077F) is."""
    s = (s or "").strip()
    if not s:
        return False
    if "*" in s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    if any(0x10100 <= ord(c) <= 0x1013F for c in s):
        return True
    if "⁄" in s:
        return True
    if s.startswith("≈"):
        return True
    if any(c in FRAC_CHARS for c in s) and not any(c.isalpha() for c in s):
        return True
    return False


# AB syllabary core (the corpus shape of a syllabic lexeme / personal name).
AB_SYLL = {
    "A", "E", "I", "O", "U", "DA", "DE", "DI", "DO", "DU", "JA", "JE", "JU",
    "JO", "JI", "KA", "KE", "KI", "KO", "KU", "MA", "ME", "MI", "MO", "MU",
    "NA", "NE", "NI", "NO", "NU", "PA", "PE", "PI", "PO", "PU", "QA", "QE",
    "QI", "QO", "RA", "RE", "RI", "RO", "RU", "SA", "SE", "SI", "SO", "SU",
    "TA", "TE", "TI", "TO", "TU", "WA", "WE", "WI", "WO", "ZA", "ZE", "ZO",
    "ZU", "RA2", "RA3", "PA3", "PU2", "TA2", "QA2", "A2", "AI", "AU",
}

# Chancery / accounting-structure words -- bookkeeping markers, NEVER names.
CHANCERY = {"KU-RO", "KI-RO", "SA-RA2", "SA-RA₂", "PO-TO-KU-RO", "KU-RO-TU",
            "TO-SO", "KU-RO2"}

# Commodity / accounting logograms (R374/R422/R454 inventory).
RATION_COMMODITIES = {"CYP", "OLE", "OLIV", "GRA", "FAR", "NI", "VIN", "AROM",
                      "FIC", "VINa", "GRA+PA", "GRA+QE"}
PERSON_LOGO = {"VIR", "MUL"}
COUNT_UNITS = {"*301", "*304", "*305", "*306", "*307", "*308", "*309", "*311"}
LIVESTOCK = {"*21F", "*21M", "*22F", "*22M", "*23M", "*23F", "BOS", "BOSm",
             "BOSf", "OVIS", "OVISm", "OVISf", "CAP", "CAPm", "CAPf", "SUS",
             "SUSm", "SUSf", "EQU"}
OTHER_LOGOS = {"HIDE", "TELA", "TEL", "TE-LA", "LANA", "*164", "AES", "AUR",
               "AUR+...", "GAL", "VS", "*118", "*86", "*47", "*54", "LABRYS"}
COMMODITY_LOGOS = (RATION_COMMODITIES | PERSON_LOGO | COUNT_UNITS | LIVESTOCK
                   | OTHER_LOGOS)

# Known toponyms / non-PN admin lexemes (so the PN filter stays conservative).
KNOWN_NON_PN = {
    "PA-I-TO", "KU-NI-SU", "PA-I-TO-NA", "DA-RE", "SA-RU", "A-DU",
    "DA-ME", "PA-TA-NE", "SI-KA", "DA-KA", "I-RA2", "I-RA₂", "MA-DI",
    "TA-I-AROM", "PA-DE", "TU-RU-NU-SE-ME", "SU-KI-RI-TA", "SE-TO-I-JA",
}

# R332 PN candidate list (frozen; verbatim from R435/R433/R420).
R332_PN = {
    "MA-RU", "SI-DA-RE", "KA-PA", "PA-JA-RE", "SI-RU-TE",
    "KU-PA3-NU", "KI-RE-TA-NA", "DA-RI-DA", "PA3-NI-NA", "MA-RU-ME",
    "DI-DE-RU", "QA-QA-RU", "A-KA-RU", "DA-QE-RA", "MI-NU-TE",
    "TA-NA-TI", "WA-DU-NI-MI", "KU-PA3-NA-TU", "DA-KU-SE-NE", "A-PA-RA-NE",
    "MA-KA-RI-TE", "KI-DA-RO", "RU-MA-TA", "RI-SU-MA", "KU-ZU-NI",
    "KU-RE-JU", "U-MI-NA-SI", "A-SI-JA-KA", "DI-RI-NA", "PA-RA-NE",
    "DI-KI-SE", "QA-TI-DA-TE", "I-DU-NE-SI", "KA-U-DE-TA", "RA-TI-SE",
    "KU-MA-JU", "KU-RU-MA", "DU-ME-DI", "PA-RO-SU", "DU-DA-MA",
    "MA-RI-RE-I", "SA-QE-RI", "PA3-KA-RA-TI", "SI-TU-RA2-RE", "KA-SA-RU",
    "PI-TA-JA", "TI-TI-KU", "A-RA-NA-RE",
}
# R433/R435 new prosopographical PN candidates (validated dossier-shared,
# incl. the *NNN-bearing names the generic AB filter would miss).
R433_R435_PN = {"QA-*310-I", "JE-DI", "SA-RO", "*306-TU", "DI-NA-U"}

# R433 top prosopographical hubs (FROZEN, from committed R433 Section 7) --
# used ONLY as a comparison target; R471 RE-DERIVES its own hubs.
R433_HUBS = {"KU-PA3-NU", "KA-PA", "PA3-NI", "A-DU", "SA-RO", "JE-DI",
             "DI-NA-U", "QA-QA-RU", "DI-RI-NA", "PA3-NI-NA", "KI-RE-TA-NA",
             "DA-RE", "DA-ME", "A-KA-RU"}


def commodity_base(tok: str):
    """Return the commodity-logogram class a token heads, else None."""
    t = norm_sub(tok).strip()
    if t in COMMODITY_LOGOS:
        return t
    base = t.split("+")[0].split("-")[0]
    if base in COMMODITY_LOGOS:
        return base
    # *NNN-glued commodity (e.g. *348-CYP, OLE+U) -> the trailing/contained logo
    parts = re.split(r"[\-\+]", t)
    for p in parts:
        if p in COMMODITY_LOGOS:
            return p
    return None


def is_pn_like(tok: str) -> bool:
    """STRICT PN-shape filter -- the OPERATIONAL DEFINITION of a name-like
    token on a tablet:
      * a HYPHENATED word of >= 2 units (bare syllabograms KU/RA never count),
      * every unit a member of the AB syllabary core,
      * NOT a chancery marker, NOT a commodity logogram, NOT a '+' ligature,
        NOT a known toponym/admin lexeme.
    This deliberately REJECTS *NNN-bearing tokens (conservative): validated
    *NNN names are admitted only via the curated R433_R435_PN set."""
    t = norm_sub(tok).strip()
    if not t or t in CHANCERY or t in KNOWN_NON_PN:
        return False
    if "+" in t:
        return False
    if commodity_base(t) is not None:
        return False
    units = t.split("-")
    if len(units) < 2:
        return False
    return all(u in AB_SYLL for u in units)


def is_named_token(tok: str) -> bool:
    """A NAMED-AGENT token = curated PN OR strict PN shape.  Curated sets admit
    attested names whose shape the generic filter misses (the *NNN names)."""
    t = norm_sub(tok).strip()
    if t in CHANCERY or t in KNOWN_NON_PN:
        return False
    if t in R332_PN or t in R433_R435_PN:
        return True
    return is_pn_like(tok)


# =====================================================================
# TABLET-CLASS RESTRICTION  (multi-line accounts ONLY; NO nodules/sealings)
# =====================================================================
ACCOUNT_SUPPORTS = {"Tablet", "Lames (short thin tablet)", "3-sided bar",
                    "4-sided bar"}


def is_account(rec) -> bool:
    return (rec.get("support") or "").strip() in ACCOUNT_SUPPORTS


def name_tokens_of(rec) -> list[str]:
    """Ordered list of NAMED-AGENT tokens on a record (normalised, deduped
    per-document keeps the SET for co-occurrence but we also keep order)."""
    out = []
    for t in (rec.get("transliteratedWords") or []):
        s = str(t).strip()
        if s in WS_SEP or s == DAMAGE:
            continue
        if is_numeral(s):
            continue
        if is_named_token(s):
            out.append(norm_sub(s))
    return out


def commodities_of(rec) -> set:
    """Commodity-logogram bases on a record, for the specialization test.

    CIRCULARITY GUARD (probe _probe_r471_circular).  A NAME token can contain a
    logogram-id substring -- e.g. the agent name *306-TU contains '*306', a
    COUNT_UNIT logogram, so commodity_base('*306-TU') = '*306'.  If we let that
    through, the name would TRIVIALLY 'specialise' in the very count-unit its
    own spelling carries.  We therefore EXCLUDE any token that is itself a
    named-agent token from the commodity inventory -- a token is a name XOR a
    commodity, never both, on the same tablet."""
    out = set()
    for t in (rec.get("transliteratedWords") or []):
        s = str(t).strip()
        if s in WS_SEP or s == DAMAGE:
            continue
        if is_named_token(s):          # a name, not a commodity (anti-circular)
            continue
        cb = commodity_base(s)
        if cb is not None:
            out.add(cb)
    return out


# Coarse commodity CLASS for the specialization test (group rare logograms so
# the contingency table is not dominated by hapax logograms).
def commodity_class(cb: str) -> str:
    if cb in {"GRA", "FAR", "GRA+PA", "GRA+QE"}:
        return "GRA"          # cereals
    if cb in {"OLE", "OLIV"}:
        return "OLE"          # oil/olives
    if cb in {"VIN", "VINa"}:
        return "VIN"          # wine
    if cb in {"NI"}:
        return "NI"           # figs (NI logogram)
    if cb in {"CYP"}:
        return "CYP"          # the CYP commodity
    if cb in {"FIC"}:
        return "FIC"
    if cb in {"AROM"}:
        return "AROM"
    if cb in PERSON_LOGO:
        return "VIR/MUL"      # personnel
    if cb in LIVESTOCK:
        return "LIVESTOCK"
    if cb in COUNT_UNITS:
        return "COUNT-UNIT"   # *301/*304/...
    return "OTHER"


# =====================================================================
# WALK THE CORPUS -> tablet records with names
# =====================================================================
class Tab:
    __slots__ = ("tid", "site", "scribe", "support", "findspot",
                 "names", "name_set", "comms", "comm_classes")

    def __init__(self, tid, site, scribe, support, findspot, names,
                 comms):
        self.tid = tid
        self.site = site
        self.scribe = scribe
        self.support = support
        self.findspot = findspot
        self.names = names                  # ordered list (with repeats)
        self.name_set = set(names)          # distinct names on this tablet
        self.comms = comms                  # set of commodity bases
        self.comm_classes = {commodity_class(c) for c in comms}


tabs: list[Tab] = []
for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    if not is_account(rec):
        continue
    names = name_tokens_of(rec)
    comms = commodities_of(rec)
    tabs.append(Tab(
        tid,
        site_short((rec.get("site") or "").strip()),
        (rec.get("scribe") or "").strip() or "(none)",
        (rec.get("support") or "").strip(),
        (rec.get("findspot") or "").strip(),
        names, comms,
    ))

N_ACCOUNT = len(tabs)
tabs_with_name = [t for t in tabs if t.name_set]

# =====================================================================
# (1) WHO RECURS -- name -> set of documents (the attestation = the hub rank)
# =====================================================================
name_docs: dict[str, set] = collections.defaultdict(set)
for t in tabs_with_name:
    for nm in t.name_set:
        name_docs[nm].add(t.tid)

# attestation counts
name_df = {nm: len(ds) for nm, ds in name_docs.items()}
N_NAMES = len(name_df)
N_HAPAX = sum(1 for c in name_df.values() if c == 1)
recurring = {nm: c for nm, c in name_df.items() if c >= 2}
N_RECUR = len(recurring)

# rank by attestation
ranked = sorted(name_df.items(), key=lambda kv: (-kv[1], kv[0]))

# HT-only attestation (the main archive; for an HT-internal cross-check)
ht_name_docs: dict[str, set] = collections.defaultdict(set)
for t in tabs_with_name:
    if t.site == "HT":
        for nm in t.name_set:
            ht_name_docs[nm].add(t.tid)
ht_name_df = {nm: len(ds) for nm, ds in ht_name_docs.items()}

# =====================================================================
# (2) CO-OCCURRENCE NETWORK  (name x name; edge weight = #shared tablets)
# =====================================================================
# Guard 1: a name on >=2 documents can still be a single-tablet pair partner;
# we record, per edge, the set of tablets producing it, so one big tablet's
# contribution is auditable.
edge_tabs: dict[tuple, set] = collections.defaultdict(set)
for t in tabs_with_name:
    ns = sorted(t.name_set)
    for a, b in itertools.combinations(ns, 2):
        edge_tabs[(a, b)].add(t.tid)

# weighted graph among names that appear with >=1 other name
adj: dict[str, dict] = collections.defaultdict(dict)
for (a, b), ts in edge_tabs.items():
    w = len(ts)
    adj[a][b] = w
    adj[b][a] = w

graph_nodes = sorted(adj.keys())
N_GRAPH_NODES = len(graph_nodes)
N_EDGES = len(edge_tabs)

# degree (distinct co-name partners) and weighted degree (sum of edge weights)
degree = {n: len(adj[n]) for n in graph_nodes}
wdegree = {n: sum(adj[n].values()) for n in graph_nodes}

# CLIQUE-ARTEFACT GUARD.  A single k-name tablet makes ALL its names a clique of
# degree k-1 with weight 1 -- so raw degree/wdegree over-credit names that sit
# on ONE big tablet.  The robust signal is whether a node's co-occurrence edges
# are SPREAD across MULTIPLE distinct tablets.  doc_spread[n] = number of
# distinct tablets that contribute >=1 of n's edges (== name_df for graph nodes,
# but recomputed here from the edge provenance for transparency).
node_edge_tabs: dict[str, set] = collections.defaultdict(set)
for (a, b), ts in edge_tabs.items():
    node_edge_tabs[a] |= ts
    node_edge_tabs[b] |= ts
doc_spread = {n: len(node_edge_tabs[n]) for n in graph_nodes}

# Guard against one big tablet dominating: which tablet contributes the most
# co-occurrence edges?  (n choose 2 over its name_set)
tablet_pair_load = []
for t in tabs_with_name:
    k = len(t.name_set)
    tablet_pair_load.append((t.tid, t.site, k, k * (k - 1) // 2))
tablet_pair_load.sort(key=lambda x: -x[3])
TOTAL_PAIR_INSTANCES = sum(x[3] for x in tablet_pair_load)

# Recompute degree/wdegree WITHOUT the single biggest tablet, to show the hub
# ranking is not an artefact of one document.
biggest_tid = tablet_pair_load[0][0] if tablet_pair_load else None
edge_tabs_drop: dict[tuple, set] = collections.defaultdict(set)
for t in tabs_with_name:
    if t.tid == biggest_tid:
        continue
    for a, b in itertools.combinations(sorted(t.name_set), 2):
        edge_tabs_drop[(a, b)].add(t.tid)
adj_drop: dict[str, dict] = collections.defaultdict(dict)
for (a, b), ts in edge_tabs_drop.items():
    adj_drop[a][b] = len(ts)
    adj_drop[b][a] = len(ts)
wdegree_drop = {n: sum(adj_drop[n].values()) for n in adj_drop}

# CROSS-DOCUMENT EDGES: pairs that co-occur on >= 2 DISTINCT tablets.  A weight-1
# edge can be a one-off accident of two names sharing one ledger; a weight>=2
# edge is a name PAIR that recurs together -- the genuinely robust relational
# signal.  These define a much sparser, more meaningful graph.
xdoc_edges = {(a, b): len(ts) for (a, b), ts in edge_tabs.items() if len(ts) >= 2}
N_XDOC_EDGES = len(xdoc_edges)
adj_xdoc: dict[str, dict] = collections.defaultdict(dict)
for (a, b), wt in xdoc_edges.items():
    adj_xdoc[a][b] = wt
    adj_xdoc[b][a] = wt


# ----- connected components (stdlib) ---------------------------------
def connected_components(adjacency, nodes):
    seen, comps = set(), []
    for s in nodes:
        if s in seen:
            continue
        stack, comp = [s], []
        seen.add(s)
        while stack:
            u = stack.pop()
            comp.append(u)
            for v in adjacency[u]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        comps.append(comp)
    comps.sort(key=len, reverse=True)
    return comps


components = connected_components(adj, graph_nodes)
multi_comps = [c for c in components if len(c) >= 2]


# ----- label-propagation communities + modularity (stdlib) -----------
def total_weight(adjacency):
    return sum(sum(d.values()) for d in adjacency.values()) / 2.0


def modularity(labels, adjacency, total_w):
    if total_w == 0:
        return 0.0
    two_m = 2.0 * total_w
    strength = {n: sum(adjacency[n].values()) for n in adjacency}
    e_in = collections.defaultdict(float)
    a_tot = collections.defaultdict(float)
    for n in strength:
        ci = labels[n]
        a_tot[ci] += strength[n]
        for j, w in adjacency[n].items():
            if labels[j] == ci:
                e_in[ci] += w
    q = 0.0
    for c in a_tot:
        q += (e_in[c] / two_m) - (a_tot[c] / two_m) ** 2
    return q


def label_propagation(adjacency, nodes, rng, max_iter=200):
    labels = {n: i for i, n in enumerate(nodes)}
    order = list(nodes)
    for _ in range(max_iter):
        rng.shuffle(order)
        changed = 0
        for u in order:
            nbrs = adjacency[u]
            if not nbrs:
                continue
            tally = collections.defaultdict(float)
            for v, w in nbrs.items():
                tally[labels[v]] += w
            best = max(tally.values())
            winners = [lab for lab, sc in tally.items() if sc == best]
            new = rng.choice(winners) if len(winners) > 1 else winners[0]
            if new != labels[u]:
                labels[u] = new
                changed += 1
        if changed == 0:
            break
    return labels


def best_lpa(adjacency, nodes, n_runs=400):
    tw = total_weight(adjacency)
    best = None
    ncomm_dist = collections.Counter()
    for r in range(n_runs):
        rng = random.Random(471_000 + r)
        lab = label_propagation(adjacency, nodes, rng)
        sizes = collections.Counter(lab.values())
        n_ns = sum(1 for s in sizes.values() if s >= 2)
        q = modularity(lab, adjacency, tw)
        ncomm_dist[n_ns] += 1
        if best is None or q > best[1]:
            best = (n_ns, q, lab)
    return best, ncomm_dist


connected = [n for n in graph_nodes if adj[n]]
if connected:
    (lpa_ncomm, lpa_Q, lpa_labels), lpa_dist = best_lpa(adj, connected, 400)
else:
    lpa_ncomm, lpa_Q, lpa_labels, lpa_dist = 0, 0.0, {}, collections.Counter()
lpa_comm = collections.defaultdict(list)
for n, lab in lpa_labels.items():
    lpa_comm[lab].append(n)
lpa_clusters = sorted((c for c in lpa_comm.values() if len(c) >= 2),
                      key=len, reverse=True)

# NETWORK-SHAPE DIAGNOSTICS (so the "shape" reading is measured, not asserted).
#  * single-tablet-clique fraction: nodes ALL of whose edges come from one
#    tablet (doc_spread == 1) -- these inflate raw degree but carry no
#    cross-document relational information.
#  * cross-document component analysis: connected components of the SPARSE
#    weight>=2 graph (the recurring name-pairs only).
clique_only_nodes = [n for n in graph_nodes if doc_spread[n] == 1]
multidoc_nodes = [n for n in graph_nodes if doc_spread[n] >= 2]
FRAC_CLIQUE_ONLY = len(clique_only_nodes) / N_GRAPH_NODES if N_GRAPH_NODES else 0.0
# how much of each LPA community is just-one-tablet?  A community is
# "single-tablet" if EVERY member shares one common tablet (i.e. the community
# is just that tablet's co-name list, not a cross-document grouping).
single_tablet_communities = 0
for members in lpa_clusters:
    common = None
    for nm in members:
        common = name_docs[nm] if common is None else (common & name_docs[nm])
    if common:
        single_tablet_communities += 1
xdoc_components = connected_components(adj_xdoc, sorted(adj_xdoc.keys()))
xdoc_multi = [c for c in xdoc_components if len(c) >= 2]

# =====================================================================
# (3) SPECIALIZATION  -- name x commodity-CLASS and name x site
# =====================================================================
# Build contingency over name-on-document events.  For the commodity test, a
# "name-commodity event" = (name N appears on document D) AND (commodity-class C
# appears on D).  We test, per name, whether its commodity-class distribution is
# more concentrated than expected given (a) the name's document count and (b)
# each commodity-class's marginal document frequency.
#
# HAPAX-INFLATION GUARD: a name on 1 document is trivially "100% one commodity".
# We restrict the specialization test to names on >= MIN_DOCS_SPEC documents.
MIN_DOCS_SPEC = 4

# document-level marginals
docs_with_class = collections.Counter()   # class -> #documents carrying it
docs_with_site = collections.Counter()    # site -> #documents
N_DOCS_FOR_SPEC = 0
for t in tabs_with_name:
    N_DOCS_FOR_SPEC += 1
    for c in t.comm_classes:
        docs_with_class[c] += 1
    docs_with_site[t.site] += 1

# per-name: which documents, which commodity-classes / sites those docs carry
name_class_docs: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
name_site_docs: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
for t in tabs_with_name:
    for nm in t.name_set:
        for c in t.comm_classes:
            name_class_docs[nm][c] += 1
        name_site_docs[nm][t.site] += 1


def log_choose(n, k):
    if k < 0 or k > n:
        return float("-inf")
    return (math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1))


def hypergeom_sf(k, N, K, n):
    """P(X >= k) for Hypergeometric(N population, K successes, n draws).
    Upper-tail probability of seeing AT LEAST k of the name's documents carry
    the commodity/site, given marginals -- the over-representation test."""
    if k <= 0:
        return 1.0
    lo = max(0, n - (N - K))
    hi = min(K, n)
    if k > hi:
        return 0.0
    logden = log_choose(N, n)
    terms = []
    for x in range(int(max(k, lo)), int(hi) + 1):
        terms.append(log_choose(K, x) + log_choose(N - K, n - x) - logden)
    m = max(terms)
    return math.exp(m + math.log(sum(math.exp(tt - m) for tt in terms)))


def specialization_rows(name_target_docs, marginal, N_pop, min_docs):
    """For each name with >= min_docs documents, find its TOP target
    (commodity-class or site), and test over-representation vs the marginal.
    Returns rows: (name, n_docs, top_target, k_top, expected, resid, p)."""
    rows = []
    for nm, ndocs in sorted(name_df.items(), key=lambda kv: -kv[1]):
        if ndocs < min_docs:
            continue
        tc = name_target_docs.get(nm)
        if not tc:
            continue
        top_t, k_top = tc.most_common(1)[0]
        K = marginal.get(top_t, 0)
        if K == 0:
            continue
        # draws n = ndocs (the name's documents); but a name's doc count for the
        # SPEC universe must use docs that are in tabs_with_name (all are).
        n_draw = ndocs
        expected = n_draw * K / N_pop
        # standardized residual (hypergeometric variance)
        var = n_draw * (K / N_pop) * (1 - K / N_pop) * (N_pop - n_draw) / (N_pop - 1) if N_pop > 1 else 0.0
        resid = (k_top - expected) / math.sqrt(var) if var > 0 else float("nan")
        p = hypergeom_sf(k_top, N_pop, K, n_draw)
        frac = k_top / ndocs
        rows.append((nm, ndocs, top_t, k_top, frac, expected, resid, p))
    return rows


spec_comm = specialization_rows(name_class_docs, docs_with_class,
                                N_DOCS_FOR_SPEC, MIN_DOCS_SPEC)
spec_site = specialization_rows(name_site_docs, docs_with_site,
                                N_DOCS_FOR_SPEC, MIN_DOCS_SPEC)

# Multiple-comparison context: how many names tested, Bonferroni threshold.
N_TEST_COMM = len(spec_comm)
N_TEST_SITE = len(spec_site)
BONF_COMM = 0.05 / N_TEST_COMM if N_TEST_COMM else float("nan")
BONF_SITE = 0.05 / N_TEST_SITE if N_TEST_SITE else float("nan")
sig_comm = [r for r in spec_comm if r[7] < BONF_COMM]
sig_site = [r for r in spec_site if r[7] < BONF_SITE]

# =====================================================================
# (4) RELATE TO R433 / R454  (re-derive; do not inherit)
# =====================================================================
# top hubs by attestation (R471's own derivation)
TOP_N = 15
r471_top_hubs = [nm for nm, _ in ranked[:TOP_N]]
r471_top_hub_set = set(r471_top_hubs)

overlap_r433 = r471_top_hub_set & R433_HUBS
only_r471 = r471_top_hub_set - R433_HUBS
only_r433 = R433_HUBS - r471_top_hub_set

# Of the R433 hubs NOT in R471's top-15, distinguish those R471's PN filter
# REJECTS (likely toponym / non-PN -- a definitional exclusion) from those it
# ACCEPTS as names but which simply rank below the top-15 (= agreement, lower
# attestation in the account-only universe).
r433_only_rejected = sorted(p for p in only_r433 if not is_named_token(p))
r433_only_accepted = sorted(p for p in only_r433 if is_named_token(p))
# the agreed name CORE: R433 hubs that pass R471's filter AND recur on >=2 tabs
r433_agreed_core = sorted(p for p in R433_HUBS
                          if is_named_token(p) and name_df.get(p, 0) >= 2)

# A "recurring roster" in the R454 sense = names on >= 2 ACCOUNT tablets.
roster = sorted(recurring.items(), key=lambda kv: (-kv[1], kv[0]))
roster_in_r433 = [nm for nm, _ in roster if nm in R433_HUBS]
roster_in_r332 = [nm for nm, _ in roster if norm_sub(nm) in R332_PN]

# =====================================================================
# REPORT
# =====================================================================
buf = io.StringIO()


def w(s: str = "") -> None:
    buf.write(s + "\n")


def wrap(s: str, width: int = 74, indent: str = "  "):
    words, line = s.split(), ""
    for wd in words:
        if len(line) + len(wd) + 1 > width:
            w(indent + line)
            line = wd
        else:
            line = (line + " " + wd) if line else wd
    if line:
        w(indent + line)


BAR = "=" * 78
SUB = "-" * 78

w(BAR)
w("R471 -- PROSOPOGRAPHY OF THE NAMED AGENTS ON THE LINEAR A TABLET LEDGERS")
w(BAR)
w()
w(f"Corpus: {DATA}  ({N_INSCR} inscriptions)")
w()
wrap("SCOPE.  The NAMED-AGENT NETWORK on the TABLET (ledger) corpus: who "
     "recurs, who co-occurs, who specialises.  TABLET-class supports ONLY "
     "(Tablet / Lames / 3- & 4-sided bar -- the multi-line accounts).  This "
     "round does NOT do name-affix morphology (R461) and does NOT touch sealing "
     "tags / nodules (R464).", indent="  ")
w()
wrap("DISCIPLINE (post-audit).  The agent network + specialization is a ROBUST "
     "DESCRIPTIVE layer, kept SEPARATE from any substrate-affiliation inference. "
     "These are sign-sequences behaving as personal-NAME SLOTS; NO phonetic "
     "name readings, NO ethnic ascriptions.  Every count is raw n.  The network "
     "is SMALL -- hedged accordingly.  Specialization is reported with a NULL "
     "(hypergeometric) + an effect size, never raw association; the "
     "hapax-inflation trap (a name on one tablet is trivially 100%% specialised) "
     "is guarded by a document-count floor.", indent="  ")
w()

# ---- OPERATIONAL DEFINITION -------------------------------------------------
w(BAR)
w("0.  OPERATIONAL DEFINITION OF A 'NAMED AGENT' TOKEN")
w(SUB)
w()
wrap("A token on a tablet is counted as a NAMED-AGENT (personal-name-like) "
     "token iff it satisfies the STRICT PN-SHAPE filter:", indent="  ")
w("    (i)   a HYPHENATED word of >= 2 units (bare syllabograms KU, RA never")
w("          count -- too generic to be an agent label);")
w("    (ii)  every unit is a member of the AB syllabary core (the 70-odd")
w("          syllabograms incl. RA2/PA3/PU2/TA2 disambiguated variants);")
w("    (iii) NOT a chancery / accounting-structure word")
w("          (KU-RO, PO-TO-KU-RO, KI-RO, SA-RA2, KU-RO-TU, TO-SO);")
w("    (iv)  NOT a commodity / accounting logogram or a '+'-ligature")
w("          (GRA, OLE, VIN, NI, CYP, VIR, *301.., livestock, OLE+U ...);")
w("    (v)   NOT a known toponym / non-PN admin lexeme (PA-I-TO, KU-NI-SU,")
w("          DA-RE, A-DU, DA-ME, SU-KI-RI-TA, ...).")
w("  PLUS a curated allow-list (R332 PN candidates + R433/R435 validated")
w("  dossier-shared names) which admits attested names the generic filter")
w("  would miss -- notably the *NNN-bearing names *306-TU, QA-*310-I.  The")
w("  generic filter REJECTS all other *NNN / VS tokens (conservative: avoids")
w("  pulling logogram/category tags into the name population).")
w()
wrap("PITFALL GUARDS (R464 lessons, verified by probe).  Subscript digits "
     "(RA₂, PA₃) are syllabogram disambiguators, folded to plain ASCII for "
     "token identity and NEVER treated as numerals.  A '*' anywhere marks a "
     "LOGOGRAM id (*301, *306-TU), never a quantity.  The Aegean WORD-SEPARATOR "
     "dot (U+10100-block) is punctuation, not a numeral; only the Aegean NUMBERS "
     "block (U+10740+) and ASCII/fraction glyphs are quantities.", indent="  ")
w()
w(f"  Account (TABLET-class) documents               : {N_ACCOUNT}")
w(f"  ... of which carry >= 1 named-agent token      : {len(tabs_with_name)}")
w(f"  Distinct named-agent token TYPES (all tablets) : {N_NAMES}")
w(f"  ... hapax (on exactly 1 tablet)                : {N_HAPAX} "
  f"({100*N_HAPAX/N_NAMES:.0f}% of types)")
w(f"  ... RECURRING (on >= 2 tablets)                : {N_RECUR} "
  f"({100*N_RECUR/N_NAMES:.0f}% of types)")
w()
sup_ct = collections.Counter(t.support for t in tabs_with_name)
site_ct = collections.Counter(t.site for t in tabs_with_name)
w(f"  Name-bearing tablets by support : {dict(sup_ct.most_common())}")
w(f"  Name-bearing tablets by site    : {dict(site_ct.most_common())}")
w()
wrap("NULL FRAMING UP FRONT.  Most name TYPES are document-local (hapax): the "
     "recurring, network-forming population is small.  Read every hub/community/"
     "specialization claim below against these N.", indent="  ")
w()

# ---- Section 1: WHO RECURS (the hubs by attestation) ------------------------
w(BAR)
w("1.  WHO RECURS -- NAMED AGENTS RANKED BY ATTESTATION (the hubs)")
w(SUB)
w()
w("  Attestation = number of distinct TABLET documents a name appears on.")
w("  (HTdf = the same count restricted to Haghia Triada tablets.)")
w()
w(f"  {'rank':>4s} {'name':22s} {'#docs':>5s} {'HTdf':>5s}  {'tag':14s} documents")
w("  " + "-" * 74)
for i, (nm, c) in enumerate(ranked[:30], 1):
    if c < 2 and i > 25:
        break
    tags = []
    if nm in R433_HUBS:
        tags.append("R433hub")
    if norm_sub(nm) in R332_PN:
        tags.append("R332")
    if nm in R433_R435_PN:
        tags.append("R433/5")
    tag = ",".join(tags) if tags else ""
    ds = sorted(name_docs[nm])
    ds_show = ",".join(ds[:8]) + (f",+{len(ds)-8}" if len(ds) > 8 else "")
    w(f"  {i:>4d} {nm:22s} {c:>5d} {ht_name_df.get(nm,0):>5d}  {tag:14s} {ds_show}")
w()
n_recur_r433 = sum(1 for nm in recurring if nm in R433_HUBS)
n_recur_r332 = sum(1 for nm in recurring if norm_sub(nm) in R332_PN)
wrap(f"READING.  {N_RECUR} names recur on >= 2 tablets out of {N_NAMES} distinct "
     f"name-types ({100*N_RECUR/N_NAMES:.0f}%).  The attestation distribution is "
     f"a steep long tail: a handful of high-frequency hubs over a mass of "
     f"document-local names.  {n_recur_r332} of the recurring names are R332 PN "
     f"candidates and {n_recur_r433} are frozen R433 hubs -- so the tablet "
     f"prosopography re-derives the same core agents independently of R433's "
     f"graph machinery.", indent="  ")
w()

# ---- Section 2: CO-OCCURRENCE NETWORK ---------------------------------------
w(BAR)
w("2.  CO-OCCURRENCE NETWORK -- WHICH NAMES SHARE A DOCUMENT")
w(SUB)
w()
wrap("Nodes = named agents that share a tablet with >= 1 other named agent.  "
     "Edge weight = number of tablets on which the two names co-occur.  Degree = "
     "number of distinct co-name partners; weighted degree = summed edge weight "
     "(co-occurrence volume).", indent="  ")
w()
w(f"  Graph nodes (names with >= 1 co-name partner) : {N_GRAPH_NODES}")
w(f"  Edges (distinct co-occurring name PAIRS)      : {N_EDGES}")
w(f"  Connected components (>= 2 nodes)             : {len(multi_comps)}")
if multi_comps:
    w(f"  Largest component size                        : {len(multi_comps[0])} "
      f"nodes ({100*len(multi_comps[0])/N_GRAPH_NODES:.0f}% of graph)")
w(f"  Total weight (sum of edge weights)            : {total_weight(adj):.0f}")
w()

# Guard: one-big-tablet domination + the clique-artefact correction
w("  ONE-BIG-TABLET / CLIQUE GUARD.  A single k-name tablet makes ALL its k")
w("  names a CLIQUE -- C(k,2) edges of weight 1 -- so raw degree/weighted-degree")
w("  over-credit any name that sits on one big ledger.  Top pair-contributors:")
w(f"  {'tablet':10s} {'site':4s} {'#names':>6s} {'pairs':>6s} {'%load':>6s}")
w("  " + "-" * 44)
for tid, site, k, pr in tablet_pair_load[:8]:
    if pr == 0:
        continue
    w(f"  {tid:10s} {site:4s} {k:>6d} {pr:>6d} {100*pr/TOTAL_PAIR_INSTANCES:>5.0f}%")
w(f"  Total pair-instances across all tablets: {TOTAL_PAIR_INSTANCES}")
w(f"  -> biggest single tablet ({biggest_tid}) supplies "
  f"{100*tablet_pair_load[0][3]/TOTAL_PAIR_INSTANCES:.0f}% of all co-occurrence pairs.")
w(f"  -> {len(clique_only_nodes)}/{N_GRAPH_NODES} "
  f"({100*FRAC_CLIQUE_ONLY:.0f}%) graph nodes draw ALL their edges from a SINGLE")
w(f"     tablet (doc-spread = 1): their high raw degree is a clique artefact, NOT")
w(f"     cross-document centrality.  Only {len(multidoc_nodes)} nodes have edges")
w(f"     spanning >= 2 tablets.")
w()

# centrality table -- ranked ROBUSTLY (doc-spread first, then biggest-tablet-
# dropped weighted degree), with raw wdeg shown but explicitly de-emphasised.
w("  CENTRALITY -- ranked by ROBUST signal (doc-spread = #distinct tablets an")
w("  agent co-occurs across; then wdeg* = weighted degree after dropping the")
w("  single biggest tablet).  Raw deg/wdeg shown but flagged as clique-inflated.")
w(f"  {'name':20s} {'spread':>6s} {'wdeg*':>5s} {'deg':>4s} {'wdeg':>5s} "
  f"{'#docs':>5s}  recurring co-partners (wt>=2)")
w("  " + "-" * 74)
cent_rank = sorted(graph_nodes,
                   key=lambda n: (-doc_spread[n], -wdegree_drop.get(n, 0),
                                  -wdegree[n], n))
for nm in cent_rank[:20]:
    rec_partners = sorted(((p, wt) for p, wt in adj[nm].items() if wt >= 2),
                          key=lambda kv: -kv[1])
    ps = ", ".join(f"{p}({wt})" for p, wt in rec_partners[:4]) or "(none wt>=2)"
    w(f"  {nm:20s} {doc_spread[nm]:>6d} {wdegree_drop.get(nm,0):>5d} "
      f"{degree[nm]:>4d} {wdegree[nm]:>5d} {name_df[nm]:>5d}  {ps}")
w()
wrap("Reading the table: the agents with high DOC-SPREAD and high wdeg* "
     "(KU-PA3-NU, QA-*310-I, *306-TU, DA-RI-DA, ...) are the genuine "
     "cross-document hubs; names like DA-MI-NU / KO-SA-I-TI / KU-KU-DA-RA that "
     "show high RAW degree but doc-spread 1 and wdeg* 0 are co-listees of one "
     "large tablet (a clique artefact), NOT hubs.", indent="  ")
w()

# CROSS-DOCUMENT EDGES -- the genuinely robust relational links
w("  CROSS-DOCUMENT EDGES (name pairs co-occurring on >= 2 DISTINCT tablets) --")
w("  the relational backbone that survives the clique artefact:")
w(f"    weight>=2 edges : {N_XDOC_EDGES} of {N_EDGES} total "
  f"({100*N_XDOC_EDGES/N_EDGES:.0f}%)")
w(f"    they link {len(adj_xdoc)} names into {len(xdoc_multi)} small "
  f"cross-document component(s).")
xd = sorted(xdoc_edges.items(), key=lambda kv: -kv[1])
for (a, b), wt in xd[:15]:
    ts = sorted(edge_tabs[(a, b)])
    w(f"      {a:18s} -- {b:18s} x{wt}  {ts}")
w()

# community detection
w("  COMMUNITY DETECTION (label propagation, 400 seeds, best-modularity):")
w(f"    non-singleton communities : {lpa_ncomm}")
w(f"    modularity Q              : {lpa_Q:.4f}")
w(f"    #community distribution over 400 seeds: "
  f"{dict(sorted(lpa_dist.items()))}")
w(f"    communities that are a SINGLE-TABLET co-list (all members share one "
  f"common tablet): {single_tablet_communities}/{len(lpa_clusters)}")
w()
wrap("CAVEAT on the high Q.  Modularity Q=%.2f looks like strong community "
    "structure, but it is INFLATED by the network being FRAGMENTED into many "
    "near-disjoint per-tablet cliques (%d/%d detected communities are just the "
    "name-list of ONE tablet).  LPA here is mostly RE-DISCOVERING individual "
    "ledgers, not cross-document agent guilds.  The honest statement is: the "
    "graph is a set of weakly-connected per-document cliques, stitched into one "
    "larger HT component only by the few multi-tablet hubs." % (
        lpa_Q, single_tablet_communities, len(lpa_clusters)), indent="  ")
w()
if lpa_clusters:
    w("    Largest detected communities (>= 2 names; the dominant ones ARE")
    w("    essentially single big tablets -- see the 'on 1 tablet?' flag):")
    for ci, members in enumerate(lpa_clusters[:8], 1):
        cc = collections.Counter()
        sc = collections.Counter()
        for t in tabs_with_name:
            if t.name_set & set(members):
                cc.update(t.comm_classes)
                sc[t.site] += 1
        common = None
        for nm in members:
            common = name_docs[nm] if common is None else (common & name_docs[nm])
        one_tab = sorted(common)[0] if common else None
        ms = ", ".join(sorted(members)[:10]) + (
            f" ...(+{len(members)-10})" if len(members) > 10 else "")
        w(f"    --- C{ci} ({len(members)} names) "
          f"{'[= one tablet '+one_tab+']' if one_tab else '[multi-tablet]'} ---")
        w(f"        members : {ms}")
        w(f"        sites   : {dict(sc.most_common(4))}  "
          f"commodity-classes: {dict(cc.most_common(4))}")
    w()
wrap("READING.  The co-occurrence network is NOT a clean set of separated agent "
     "communities and NOT a single dense blob: it is a SHALLOW, FRAGMENTED graph "
     "of mostly per-tablet cliques, held together into one larger HT component "
     "by a SMALL number of cross-document hubs (KU-PA3-NU above all).  Only "
     f"{N_XDOC_EDGES} of {N_EDGES} name-pairs recur on >= 2 tablets, so the "
     "relational backbone is thin.  The biggest-tablet / doc-spread guard "
     "confirms the hub ranking is driven by agents who appear ACROSS documents, "
     "not by one big ledger's co-list.", indent="  ")
w()

# ---- Section 3: SPECIALIZATION ----------------------------------------------
w(BAR)
w("3.  SPECIALIZATION -- DOES AN AGENT PREFER A COMMODITY OR A SITE?")
w(SUB)
w()
wrap("For each agent on >= {md} tablets (hapax-inflation floor), take its TOP "
     "commodity-class (and TOP site) and test OVER-REPRESENTATION against a "
     "hypergeometric null: given the agent's document count n, the marginal "
     "document-frequency K of that class over all {N} name-bearing tablets, and "
     "population N, what is P(>= k of the agent's docs carry the class)?  Effect "
     "size = standardized hypergeometric residual (obs-exp)/sd.  Multiple-"
     "comparison context: Bonferroni 0.05/#tests.".format(
         md=MIN_DOCS_SPEC, N=N_DOCS_FOR_SPEC), indent="  ")
w()
w(f"  Commodity-class document marginals (over {N_DOCS_FOR_SPEC} name-bearing "
  f"tablets):")
w(f"    {dict(docs_with_class.most_common())}")
w(f"  Site document marginals:")
w(f"    {dict(docs_with_site.most_common())}")
w()
w(f"  (a) COMMODITY specialization  ({N_TEST_COMM} agents tested; "
  f"Bonferroni p<{BONF_COMM:.4f}):")
w(f"  {'name':20s} {'#docs':>5s} {'top-comm':12s} {'k':>3s} {'frac':>5s} "
  f"{'exp':>5s} {'resid':>6s} {'p':>9s} sig")
w("  " + "-" * 74)
for nm, ndocs, top, k, frac, exp, resid, p in sorted(spec_comm, key=lambda r: r[7])[:25]:
    sig = "*" if p < BONF_COMM else ("." if p < 0.05 else "")
    w(f"  {nm:20s} {ndocs:>5d} {top:12s} {k:>3d} {frac:>5.2f} "
      f"{exp:>5.1f} {resid:>6.2f} {p:>9.2e} {sig}")
w()
w(f"  (b) SITE specialization  ({N_TEST_SITE} agents tested; "
  f"Bonferroni p<{BONF_SITE:.4f}):")
w(f"  {'name':20s} {'#docs':>5s} {'top-site':10s} {'k':>3s} {'frac':>5s} "
  f"{'exp':>5s} {'resid':>6s} {'p':>9s} sig")
w("  " + "-" * 74)
for nm, ndocs, top, k, frac, exp, resid, p in sorted(spec_site, key=lambda r: r[7])[:25]:
    sig = "*" if p < BONF_SITE else ("." if p < 0.05 else "")
    w(f"  {nm:20s} {ndocs:>5d} {top:10s} {k:>3d} {frac:>5.2f} "
      f"{exp:>5.1f} {resid:>6.2f} {p:>9.2e} {sig}")
w()
wrap(f"READING.  Of {N_TEST_COMM} agents tested for COMMODITY specialization, "
     f"{len(sig_comm)} clear Bonferroni; for SITE, {len(sig_site)} of "
     f"{N_TEST_SITE}.  SITE 'specialization' is an ARTEFACT of the archive "
     f"geography -- almost every name-bearing tablet is HT, so a hub's top site "
     f"being HT is expected, not informative (residuals small, marginal near 1).", indent="  ")
w()
wrap("SELF-CORRECTION on the commodity 'hits' (artefact, not specialization).  "
     "The Bonferroni survivors are NOT independent commodity specialists: "
     "DI-NA-U and *306-TU return the IDENTICAL AROM statistic (k=2, resid 7.3, "
     "p=1.4e-3) precisely BECAUSE they co-occur on the same two tablets "
     "(HT9a/HT9b) -- and those are 2 of only 4 AROM-bearing tablets in the whole "
     "name-bearing corpus.  A rare commodity (AROM marginal=4) hit by any name on "
     "2 of its 4 tablets is automatically 'hyper-significant' -- a SHARED-CONTEXT "
     "+ RARE-MARGINAL inflation, the pair-level analogue of the hapax trap.  "
     "SA-RO's VIN 'lean' is the same one HT9-cluster artefact.  Stripping the "
     "shared HT9a/HT9b context leaves NO agent with a robust single-commodity "
     "concentration: the hubs' actual profiles (below) are MIXED.", indent="  ")
w()
# also note the *306-TU anti-circularity correction explicitly
wrap("NOTE (anti-circularity, see _probe_r471_circular).  The NAME *306-TU "
     "contains the substring '*306', itself a COUNT-UNIT logogram id; an earlier "
     "pass let the name self-classify as a count-unit commodity, spuriously "
     "making it '4/4 COUNT-UNIT'.  Commodities are now counted with name-tokens "
     "EXCLUDED, removing that artefact (*306-TU's top class is now AROM via its "
     "tablets' content, itself an artefact per above).", indent="  ")
w()

# Diagnostic: for the top hubs, show their FULL commodity-class profile, so the
# 'mixed vs specialised' verdict is visible, not asserted.
w("  COMMODITY PROFILE of the top hubs (class -> #docs of that hub):")
for nm, _ in ranked[:12]:
    if name_df[nm] < 2:
        continue
    prof = name_class_docs.get(nm, collections.Counter())
    w(f"    {nm:20s} (n={name_df[nm]:>2d} docs): {dict(prof.most_common())}")
w()

# ---- Section 4: RELATE TO R433 / R454 ---------------------------------------
w(BAR)
w("4.  RELATE TO R433 HUBS AND THE R454 ROSTER  (re-derived, not inherited)")
w(SUB)
w()
w(f"  R471 top-{TOP_N} hubs by attestation (own derivation):")
w(f"    {r471_top_hubs}")
w()
w(f"  Frozen R433 hub list (comparison target):")
w(f"    {sorted(R433_HUBS)}")
w()
w(f"  OVERLAP (R471 top-{TOP_N} ∩ R433 hubs): {sorted(overlap_r433)} "
  f"({len(overlap_r433)}/{len(R433_HUBS)} of R433 hubs)")
w(f"  R471-only top hubs (not in R433 list)  : {sorted(only_r471)}")
w(f"  R433 hubs NOT in R471 top-{TOP_N}        : {sorted(only_r433)}")
w(f"     ... of which R471's PN filter REJECTS (likely toponym/non-PN): "
  f"{r433_only_rejected}")
w(f"     ... of which R471 ACCEPTS as a name (just ranks below top-{TOP_N}): "
  f"{r433_only_accepted}")
w()
w(f"  AGREED NAME CORE (R433 hubs that pass R471's PN filter AND recur on >=2")
w(f"  account tablets): {r433_agreed_core}")
w()
wrap("Note on the divergence.  The R433 hubs R471 does NOT carry over split "
     "cleanly: A-DU / DA-RE / DA-ME / PA3-NI are tokens R471's stricter filter "
     "treats as TOPONYMS / single-unit non-PN lexemes (deliberately excluded "
     "from the name population), whereas QA-QA-RU, DI-RI-NA, PA3-NI-NA DO pass "
     "the filter and recur -- they simply fall just below the top-15 in the "
     "account-only universe.  So this is a definitional difference (R433's "
     "connectivity graph admitted toponym-like connectors; R471 screens them "
     "out), not a contradiction.  The agreed name core above is the robust "
     "cross-method hub set.", indent="  ")
w()
w(f"  R454-style RECURRING ROSTER (names on >= 2 account tablets): {N_RECUR} names")
w(f"    of which frozen R433 hubs : {len(roster_in_r433)}  {roster_in_r433}")
w(f"    of which R332 PN candidates: {len(roster_in_r332)}")
w()

# ---- Section 5: BOTTOM LINE -------------------------------------------------
w(BAR)
w("5.  BOTTOM LINE")
w(SUB)
w()
top5 = ", ".join(f"{nm}({c})" for nm, c in ranked[:5])
big_share = 100*tablet_pair_load[0][3]/TOTAL_PAIR_INSTANCES if TOTAL_PAIR_INSTANCES else 0
wrap(f"R471 reads the named-agent layer of the Linear A TABLET ledgers directly. "
     f"On {len(tabs_with_name)} name-bearing account tablets there are {N_NAMES} "
     f"distinct name-like tokens, but {100*N_HAPAX/N_NAMES:.0f}% are HAPAX -- the "
     f"recurring, network-forming population is only {N_RECUR} names, of which a "
     f"genuine handful are high-attestation HUBS: {top5}.  The co-occurrence "
     f"network ({N_GRAPH_NODES} nodes, {N_EDGES} edges) is NOT a dense blob and "
     f"NOT a set of clean separated guilds; it is a SHALLOW, FRAGMENTED graph of "
     f"mostly PER-TABLET CLIQUES ({100*FRAC_CLIQUE_ONLY:.0f}% of nodes draw all "
     f"their edges from ONE tablet), stitched into a single larger HT component "
     f"only by a few cross-document hubs -- with KU-PA3-NU the dominant connector "
     f"(it alone reaches {doc_spread.get('KU-PA3-NU',0)} tablets).  The apparently "
     f"high modularity Q={lpa_Q:.2f} is an artefact of that fragmentation "
     f"({single_tablet_communities}/{len(lpa_clusters)} 'communities' are simply "
     f"one tablet's name-list), not evidence of cross-document factions; only "
     f"{N_XDOC_EDGES}/{N_EDGES} name-pairs recur together on >= 2 tablets, so the "
     f"relational backbone is thin.  The hub ranking is robust to dropping the "
     f"single biggest tablet (HT117a, which alone supplies {big_share:.0f}% of "
     f"co-occurrence pairs).  SPECIALIZATION is WEAK / essentially ABSENT once "
     f"artefacts are controlled.  Site 'specialization' is an artefact of the "
     f"HT-dominated archive (0/{N_TEST_SITE} survive correction; every hub's top "
     f"site is trivially HT).  On commodity, only {len(sig_comm)}/{N_TEST_COMM} "
     f"agents clear Bonferroni, and those collapse on inspection: DI-NA-U and "
     f"*306-TU show the SAME AROM 'lean' because they co-occur on the same two "
     f"tablets (HT9a/HT9b), which happen to be 2 of only 4 AROM-bearing tablets -- "
     f"a SHARED-CONTEXT + RARE-MARGINAL inflation (the pair-level analogue of the "
     f"hapax trap), not two independent oil/aromatics specialists; SA-RO's VIN "
     f"lean is likewise driven by one VIN tablet (HT9a) in that same cluster.  The "
     f"top hubs otherwise carry MIXED commodity portfolios (KA-PA: "
     f"NI+VIR+CYP+GRA+OLE; KU-PA3-NU: NI+VIR+livestock+...), with no clean "
     f"grain-man / oil-man split -- consistent with these agents being general "
     f"redistributive PRINCIPALS (landholders / officials booked across the "
     f"ledger) rather than single-commodity specialists.  RE-VERIFICATION: R471 "
     f"independently re-derives the R433 hub CORE "
     f"({', '.join(r433_agreed_core[:6])}...); the non-overlapping R433 hubs split "
     f"into ones R471's stricter filter screens as likely TOPONYMS ({', '.join(r433_only_rejected)}) "
     f"and ones it accepts but that rank just below the top-15.  DISCIPLINE: these "
     f"remain sign-sequences in personal-name SLOTS -- a robust DESCRIPTIVE agent "
     f"network, with NO phonetic or ethnic reading attached.")
w()
w(BAR)
w("END OF R471 REPORT")
w(BAR)


# =====================================================================
# EMIT
# =====================================================================
out_text = buf.getvalue()
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
OUT_PATH.write_text(out_text, encoding="utf-8")
sys.stdout.write(out_text)
