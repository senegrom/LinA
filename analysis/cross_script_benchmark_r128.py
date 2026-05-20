"""
CROSS-SCRIPT DECIPHERMENT BENCHMARK  --  ROUND 128
====================================================

Question: Where does Linear A's current state (R113, 12% HIGH aggregate,
H_NEO 67% MIDLINE, no bilingual) sit in the comparative landscape of
script-decipherment progress?

Method:
  1. Encode quantitative state for 10 scripts (LA + 9 comparators).
  2. Build the comparative table.
  3. Place LA on the lexeme-reading continuum (0% = Rongorongo -> 85% = LB).
  4. Compute closest analogue by Euclidean distance over normalized features.
  5. Examine what TIPPED the analogues (LB 1948->1953, Maya 1980s->2000s).
  6. Apply that pattern to LA's R97 roadmap.
  7. Honest assessment of LA's likely trajectory.

Constraints:
  - Stdlib only.
  - No PYTHONIOENCODING. No emojis. Plain ASCII output.
  - Citations per script entry.

Citations:
  - Robinson 2002 "Lost Languages: The Enigma of the World's Undeciphered
    Scripts" -- master comparative source for Rongorongo, Indus, Olmec,
    Phaistos Disc, Etruscan, LB, LA.
  - Coe 1992 "Breaking the Maya Code" -- canonical Maya decipherment
    narrative (Knorozov 1952 phonetic insight -> Schele/Mathews 1986
    Palenque round table -> Coe-Stuart-Houston 2000s ~85% reading).
  - Steele 2013 "A Linguistic History of Ancient Cyprus" and Steele 2018
    "Writing and Society in Ancient Cyprus" -- recent CM scholarship.
  - Bonfante & Bonfante 2002 "The Etruscan Language: An Introduction" --
    Etruscan epigraphy/Lemnos stele 1885.
  - Chadwick 1958 "The Decipherment of Linear B" -- canonical LB narrative.
  - Parpola 1994 "Deciphering the Indus Script" -- Indus state of the art.
  - Pope 1995 "The Story of Decipherment" -- general comparative.
"""

from __future__ import annotations
import math
from typing import Dict, List, Tuple


# =============================================================================
# 1. SCRIPT-STATE DATABASE
# =============================================================================
# Per-script fields:
#   inscriptions    : best-published catalogue count
#   signs           : sign-inventory size
#   parent_id       : 'Y' / 'N' / 'PARTIAL'
#   bilingual       : 'Y' / 'N' / 'WEAK'
#   reading_pct     : (low, high) % lexeme reading, conservative range
#   last_progress   : decade of most-recent significant decipherment progress
#   status          : 'decipherment' / 'plateau' / 'stalled' / 'breakthrough'
#   citation        : compact source label
#   note            : qualitative context

SCRIPTS: Dict[str, Dict] = {
    "Linear B (Ventris-Chadwick 1952/53)": {
        "inscriptions": 5000,
        "signs": 87,
        "parent_id": "Y",
        "bilingual": "WEAK",   # PY personal names == Homeric Greek
        "reading_pct": (80.0, 85.0),
        "last_progress": "1950s",
        "status": "decipherment",
        "citation": "Chadwick 1958; Ventris-Chadwick 1956 'Documents in Mycenaean Greek'",
        "note": "Pylos 1939 doubled corpus; Kober 1948 tripod; Ventris 1952 Greek ID.",
    },
    "Linear B (Kober 1948 state)": {
        "inscriptions": 1300,   # pre-Pylos + Pylos = ~1300 by 1948
        "signs": 87,
        "parent_id": "N",
        "bilingual": "N",
        "reading_pct": (3.0, 7.0),
        "last_progress": "1940s",
        "status": "stalled",
        "citation": "Kober 1948 AJA 'The Minoan Scripts: Fact and Theory'",
        "note": "Tripod paradigm + sign-grid scaffolding; no parent language.",
    },
    "Etruscan": {
        "inscriptions": 13000,
        "signs": 26,         # alphabetic, derived from Western Greek
        "parent_id": "Y",    # Tyrsenian-isolate identified after Lemnos stele 1885
        "bilingual": "WEAK", # Pyrgi gold tablets (Etruscan + Phoenician), 1964
        "reading_pct": (10.0, 30.0),
        "last_progress": "1960s",  # Pyrgi 1964 was last needle-mover
        "status": "plateau",
        "citation": "Bonfante & Bonfante 2002; Robinson 2002 ch.5",
        "note": "~150-year plateau since Lemnian stele (1885) confirmed Tyrsenian.",
    },
    "Linear A": {
        "inscriptions": 1721,
        "signs": 302,         # full pictographic inventory; ~75 syllabograms
        "parent_id": "N",     # MIDLINE H_NEO 67%, family not language
        "bilingual": "N",
        "reading_pct": (10.0, 14.0),    # R113 12.0% HIGH +- band
        "last_progress": "2020s",       # R109 cross-source M6
        "status": "plateau",            # candidate for breakthrough if Stage B/C/D land
        "citation": "STATE_R113; R97 roadmap; R109 non-B14 cross-source",
        "note": "Stratified model (CORE+L1+L2); 36 falsifiers; sign-grid 65% complete.",
    },
    "Cypro-Minoan (CM)": {
        "inscriptions": 250,
        "signs": 85,
        "parent_id": "N",
        "bilingual": "N",
        "reading_pct": (0.0, 5.0),
        "last_progress": "2010s",   # Steele's redefinition of CM1/2/3 subsystems
        "status": "stalled",
        "citation": "Steele 2013, 2018; Ferrara 2012 'Cypro-Minoan Inscriptions'",
        "note": "Script-form continuity with LA (R49 BF >> 10^4) but no language ID.",
    },
    "Phaistos Disc": {
        "inscriptions": 1,
        "signs": 45,                # 45 distinct, 241 tokens, 30 word-groups
        "parent_id": "N",
        "bilingual": "N",
        "reading_pct": (0.0, 2.0),
        "last_progress": "1900s",   # Pernier excavation 1908; no progress since
        "status": "stalled",
        "citation": "Robinson 2002 ch.10; Pernier 1909 (excavation report)",
        "note": "Single inscription; no genuine reading despite 100+ proposals.",
    },
    "Indus script": {
        "inscriptions": 5000,
        "signs": 400,           # ~400 distinct; some count up to 700
        "parent_id": "N",
        "bilingual": "N",
        "reading_pct": (0.0, 3.0),
        "last_progress": "1990s",  # Parpola/Mahadevan corpus consolidations
        "status": "stalled",
        "citation": "Parpola 1994; Robinson 2002 ch.9; Mahadevan 1977 corpus",
        "note": "~100 years; ~400 signs; mean text length 5 -- structurally hard.",
    },
    "Rongorongo": {
        "inscriptions": 25,
        "signs": 800,
        "parent_id": "PARTIAL",   # Rapa Nui Polynesian assumed but unproven
        "bilingual": "N",
        "reading_pct": (0.0, 2.0),
        "last_progress": "1990s",  # Fischer's lunar-calendar hypothesis on item I
        "status": "stalled",
        "citation": "Fischer 1997 'Rongorongo: The Easter Island Script'; Robinson 2002 ch.11",
        "note": "25 tablets; possible mnemonic not phonetic script.",
    },
    "Olmec / Cascajal": {
        "inscriptions": 25,
        "signs": 28,            # Cascajal block alone has 28 unique signs in 62 tokens
        "parent_id": "N",
        "bilingual": "N",
        "reading_pct": (0.0, 2.0),
        "last_progress": "2000s",  # Cascajal block published 2006
        "status": "stalled",
        "citation": "Rodriguez Martinez et al. 2006 Science 313:1610",
        "note": "Ancestor of Mesoamerican scripts? Too small a corpus to test.",
    },
    "Maya (pre-1980)": {
        "inscriptions": 10000,   # rough monumental + ceramic count
        "signs": 800,
        "parent_id": "PARTIAL",  # Mayan family identified, dialect contested
        "bilingual": "WEAK",     # Landa's 16th-c. Spanish-Maya alphabet, distorted
        "reading_pct": (3.0, 7.0),
        "last_progress": "1950s",  # Knorozov 1952 phonetic hypothesis
        "status": "stalled",      # was stalled through 1970s J.Eric Thompson era
        "citation": "Coe 1992 'Breaking the Maya Code' ch.6-8; Knorozov 1952",
        "note": "Knorozov phonetic decipherment rejected by Anglophone Mayanists.",
    },
    "Maya (2000s)": {
        "inscriptions": 10000,
        "signs": 800,
        "parent_id": "Y",         # Ch'olan-Yucatecan branch identified
        "bilingual": "WEAK",      # Landa + modern Mayan-speaker collaboration
        "reading_pct": (80.0, 90.0),
        "last_progress": "2000s",
        "status": "breakthrough",
        "citation": "Coe 1992; Stuart 2005 'The Order of Days'; Houston-Stuart-Taube 2006",
        "note": "1986 Palenque round table -> 1990s broad acceptance -> 2000s ~85%.",
    },
}


# =============================================================================
# 2. PRINT THE COMPARATIVE TABLE
# =============================================================================

def fmt_pct_range(lo: float, hi: float) -> str:
    if lo == hi:
        return f"{lo:.0f}%"
    return f"{lo:.0f}-{hi:.0f}%"


def print_table(out: List[str]) -> None:
    out.append("=" * 110)
    out.append("1.  COMPARATIVE TABLE  -- 11 SCRIPT-STATES")
    out.append("=" * 110)
    out.append("")
    headers = ["Script", "Inscr.", "Signs", "Read%", "Parent", "Bil.", "LastProg", "Status"]
    widths = [44, 7, 6, 10, 7, 5, 9, 14]

    def row(cells):
        return "  ".join(str(c).ljust(w) for c, w in zip(cells, widths))

    out.append(row(headers))
    out.append("-" * 110)
    for name, d in SCRIPTS.items():
        out.append(row([
            name[:44],
            f"{d['inscriptions']:>5}",
            f"{d['signs']:>4}",
            fmt_pct_range(*d["reading_pct"]),
            d["parent_id"],
            d["bilingual"],
            d["last_progress"],
            d["status"],
        ]))
    out.append("")
    out.append("Legend: Parent Y=specific language ID, PARTIAL=family only.")
    out.append("        Bil.   Y=full bilingual, WEAK=quasi-bilingual, N=none.")
    out.append("        Read%  best-published lexeme-level reading rate range.")
    out.append("")


# =============================================================================
# 3.  LEXEME-READING CONTINUUM AND LA'S PLACEMENT
# =============================================================================

def print_continuum(out: List[str]) -> None:
    out.append("=" * 110)
    out.append("2.  LEXEME-READING CONTINUUM  --  WHERE DOES LA SIT?")
    out.append("=" * 110)
    out.append("")
    out.append("Continuum (midpoint of reading_pct range), ascending:")
    out.append("")
    items: List[Tuple[str, float]] = []
    for name, d in SCRIPTS.items():
        mid = (d["reading_pct"][0] + d["reading_pct"][1]) / 2.0
        items.append((name, mid))
    items.sort(key=lambda t: t[1])

    # ASCII bar plot
    max_pct = max(m for _, m in items)
    bar_width = 60
    for name, mid in items:
        n_blocks = int(round(bar_width * mid / max_pct))
        bar = "#" * n_blocks
        marker = "  <-- LA" if name == "Linear A" else ""
        out.append(f"  {name[:42]:42s} |{bar:60s}| {mid:5.1f}%{marker}")

    out.append("")
    la_mid = (SCRIPTS["Linear A"]["reading_pct"][0]
              + SCRIPTS["Linear A"]["reading_pct"][1]) / 2.0
    # placement diagnostics
    rongo_mid = (SCRIPTS["Rongorongo"]["reading_pct"][0]
                 + SCRIPTS["Rongorongo"]["reading_pct"][1]) / 2.0
    lb_post = (SCRIPTS["Linear B (Ventris-Chadwick 1952/53)"]["reading_pct"][0]
               + SCRIPTS["Linear B (Ventris-Chadwick 1952/53)"]["reading_pct"][1]) / 2.0
    placement = (la_mid - rongo_mid) / (lb_post - rongo_mid) * 100.0
    out.append(f"  LA midpoint reading:        {la_mid:.1f}%")
    out.append(f"  Floor (Rongorongo midpoint):{rongo_mid:.1f}%")
    out.append(f"  Ceiling (LB post-1953):     {lb_post:.1f}%")
    out.append(f"  LA percentile on 0->1 continuum:  {placement:.1f}%")
    out.append("  Interpretation: LA is ~14% of the way from 'unread' to 'fully read'.")
    out.append("")


# =============================================================================
# 4.  CLOSEST ANALOGUE (EUCLIDEAN ON NORMALIZED FEATURES)
# =============================================================================

def _to_num(parent: str, bil: str) -> Tuple[float, float]:
    pmap = {"N": 0.0, "PARTIAL": 0.5, "Y": 1.0}
    bmap = {"N": 0.0, "WEAK": 0.5, "Y": 1.0}
    return pmap[parent], bmap[bil]


def closest_analogue(out: List[str]) -> str:
    """Compute Euclidean distance from LA over (log inscriptions, log signs,
    reading midpoint, parent-ID flag, bilingual flag)."""
    out.append("=" * 110)
    out.append("3.  CLOSEST ANALOGUE TO LINEAR A  --  EUCLIDEAN DISTANCE OVER FEATURES")
    out.append("=" * 110)
    out.append("")
    out.append("Features (normalized to [0,1]):")
    out.append("  f1 = log10(inscriptions) scaled to [0,1] over corpus range")
    out.append("  f2 = log10(signs)        scaled to [0,1]")
    out.append("  f3 = reading_pct midpoint / 100")
    out.append("  f4 = parent_id {N:0, PARTIAL:0.5, Y:1}")
    out.append("  f5 = bilingual {N:0, WEAK:0.5, Y:1}")
    out.append("")

    log_ins = {n: math.log10(max(d["inscriptions"], 1)) for n, d in SCRIPTS.items()}
    log_sig = {n: math.log10(max(d["signs"], 1)) for n, d in SCRIPTS.items()}
    lo_i, hi_i = min(log_ins.values()), max(log_ins.values())
    lo_s, hi_s = min(log_sig.values()), max(log_sig.values())

    def feats(name: str) -> Tuple[float, float, float, float, float]:
        d = SCRIPTS[name]
        f1 = (log_ins[name] - lo_i) / (hi_i - lo_i) if hi_i > lo_i else 0.0
        f2 = (log_sig[name] - lo_s) / (hi_s - lo_s) if hi_s > lo_s else 0.0
        f3 = ((d["reading_pct"][0] + d["reading_pct"][1]) / 2.0) / 100.0
        p, b = _to_num(d["parent_id"], d["bilingual"])
        return f1, f2, f3, p, b

    la_v = feats("Linear A")
    dists = []
    for name in SCRIPTS:
        if name == "Linear A":
            continue
        v = feats(name)
        d2 = sum((a - b) ** 2 for a, b in zip(la_v, v))
        dists.append((name, math.sqrt(d2), v))
    dists.sort(key=lambda t: t[1])

    out.append(f"LA feature vector: f1={la_v[0]:.2f} f2={la_v[1]:.2f} "
               f"f3={la_v[2]:.2f} f4={la_v[3]:.1f} f5={la_v[4]:.1f}")
    out.append("")
    out.append("Distance ranking (smaller = more similar to LA):")
    out.append(f"  {'Script':44s}  {'dist':>6s}  {'f1':>5s} {'f2':>5s} "
               f"{'f3':>5s} {'f4':>4s} {'f5':>4s}")
    out.append("  " + "-" * 86)
    for name, dist, v in dists:
        out.append(f"  {name[:44]:44s}  {dist:6.3f}  "
                   f"{v[0]:5.2f} {v[1]:5.2f} {v[2]:5.2f} {v[3]:4.1f} {v[4]:4.1f}")
    out.append("")
    closest = dists[0][0]
    out.append(f"  Closest analogue:  {closest}  (distance {dists[0][1]:.3f})")
    out.append(f"  Runner-up:         {dists[1][0]} (distance {dists[1][1]:.3f})")
    out.append(f"  Third:             {dists[2][0]} (distance {dists[2][1]:.3f})")
    out.append("")
    return closest


# =============================================================================
# 5.  WHAT TIPPED THE ANALOGUES?
# =============================================================================

BREAKTHROUGH_EVENTS = {
    "Linear B": [
        ("1939", "Blegen excavation at Pylos doubles the corpus (+600 tablets)."),
        ("1948", "Kober isolates 3-sign 'tripod' triplet -> inflectional paradigm."),
        ("1952", "Ventris constructs grid; identifies Greek (REJECTED previous "
                 "Etruscan/Hittite candidates)."),
        ("1953", "Ventris-Chadwick decipherment paper; PY-name onomastics as "
                 "quasi-bilingual confirmation."),
    ],
    "Maya": [
        ("1952", "Knorozov publishes phonetic hypothesis (Soviet, dismissed by "
                 "Eric Thompson)."),
        ("1958-73", "Proskouriakoff demonstrates historical content of monuments."),
        ("1973", "Mesa Redonda de Palenque -- Mathews, Schele, Lounsbury "
                 "decipher Palenque dynasty."),
        ("1986", "Palenque Round Table -> broad acceptance of phonetic "
                 "decipherment."),
        ("1990s-2000s", "Coe / Stuart / Houston extend to ~85% reading."),
    ],
    "Etruscan": [
        ("1885", "Lemnos stele discovered -> Tyrsenian family identification."),
        ("1964", "Pyrgi gold tablets (Etruscan + Phoenician) discovered at "
                 "Caere -- the ONLY substantial bilingual."),
        ("1964-present", "Plateau: ~150 years stuck despite Pyrgi. Bilingual was "
                         "too short (~40 words) to break ceiling."),
    ],
}


def print_breakthroughs(out: List[str], closest: str) -> None:
    out.append("=" * 110)
    out.append("4.  WHAT TIPPED THE ANALOGUES  --  THE EVENT SEQUENCE FOR EACH BREAKTHROUGH")
    out.append("=" * 110)
    out.append("")
    for label, events in BREAKTHROUGH_EVENTS.items():
        out.append(f"  {label}:")
        for yr, what in events:
            out.append(f"    {yr:11s}  {what}")
        out.append("")

    out.append("Pattern across all 3 case studies (Linear B, Maya, Etruscan):")
    out.append("  TIPPING events come from ONE of 3 sources:")
    out.append("    (i)   New PRIMARY DATA      (Pylos 1939, Cascajal 2006, ...)")
    out.append("    (ii)  New PARENT-LANGUAGE   hypothesis ACCEPTED (Knorozov 1952->1986,")
    out.append("                                Ventris 1952 Greek-not-Etruscan)")
    out.append("    (iii) New BILINGUAL ARTIFACT (Pyrgi 1964, Rosetta-equivalent)")
    out.append("")
    out.append("Where the tipping FAILED:")
    out.append("  Etruscan: Pyrgi (1964) was the only bilingual but too short (40 words);")
    out.append("            150-year plateau persists.")
    out.append("  Maya pre-1980: phonetic insight EXISTED since 1952 (Knorozov) but")
    out.append("                 the field REJECTED it for 30 years -- a sociological,")
    out.append("                 not evidentiary, blocker.")
    out.append("")


# =============================================================================
# 6.  APPLY PATTERN TO LA'S R97 ROADMAP
# =============================================================================

R97_STAGES = [
    ("A", "Corpus expansion (LM IB destruction-layer)", 5, 0.30, 2.0,
     "Pylos-1939 analogue"),
    ("B", "Grid anchoring (22 A-only signs via CV)",     3, 0.50, 5.0,
     "Ventris-1952 grid analogue"),
    ("C", "Parent-language ID (Pre-PA + Pre-Greek STRICT)", 4, 0.35, 20.0,
     "Ventris-1952 Greek-ID analogue / Knorozov phonetic analogue"),
    ("D", "Bilingual / quasi-bilingual artifact",         3, 0.40, 50.0,
     "Pyrgi-1964 / Rosetta analogue"),
]


def map_roadmap_to_history(out: List[str]) -> None:
    out.append("=" * 110)
    out.append("5.  R97 ROADMAP MAPPED TO HISTORICAL TIPPING-EVENT TYPES")
    out.append("=" * 110)
    out.append("")
    out.append(f"  {'Stage':6s} {'Description':52s} {'Yrs':>4s} {'P':>5s} {'BF':>5s}  {'Analogue':40s}")
    out.append("  " + "-" * 116)
    for stage, desc, yrs, p, bf, ana in R97_STAGES:
        out.append(f"  {stage:6s} {desc[:52]:52s} {yrs:>4d} {p:>5.0%} {bf:>5.1f}x  {ana[:40]:40s}")
    out.append("")

    # Bayesian combination
    expected_log_bf = sum(p * math.log10(bf) for _, _, _, p, bf, _ in R97_STAGES)
    p_none = 1.0
    for _, _, _, p, _, _ in R97_STAGES:
        p_none *= (1 - p)
    p_at_least_1 = 1 - p_none

    # P(>=2)
    from itertools import combinations
    probs = [p for _, _, _, p, _, _ in R97_STAGES]
    n = len(probs)
    p_exact = []
    for k in range(n + 1):
        s = 0.0
        for combo in combinations(range(n), k):
            term = 1.0
            for i in range(n):
                term *= probs[i] if i in combo else (1 - probs[i])
            s += term
        p_exact.append(s)
    p_at_least_2 = sum(p_exact[k] for k in range(2, n + 1))
    p_at_least_3 = sum(p_exact[k] for k in range(3, n + 1))
    p_all = p_exact[n]

    out.append("  Probability summary (R97 reproduces):")
    out.append(f"    Expected combined log10 BF : {expected_log_bf:.2f}")
    out.append(f"    Expected combined BF       : {10**expected_log_bf:.1f}x")
    out.append(f"    P(>=1 stage succeeds)      : {p_at_least_1:.1%}")
    out.append(f"    P(>=2 stages succeed)      : {p_at_least_2:.1%}")
    out.append(f"    P(>=3 stages succeed)      : {p_at_least_3:.1%}")
    out.append(f"    P(all 4 stages succeed)    : {p_all:.1%}")
    out.append("")
    out.append("  Honest mapping to historical tipping pattern:")
    out.append("    Stage A (corpus expansion):  Pylos-1939 analogue.  But LA has no")
    out.append("                                 pending palace archive equivalent.")
    out.append("                                 Historical base rate of finding such an")
    out.append("                                 archive in any given decade ~ 5-10%.")
    out.append("    Stage B (grid anchoring):    Ventris-1952 within-system grid")
    out.append("                                 completion.  Realistic without new data.")
    out.append("                                 Highest BF/year ratio (R97 0.80/yr).")
    out.append("    Stage C (parent-language):   The Ventris/Knorozov-class event.  But")
    out.append("                                 candidate parent (Pre-Greek / Pre-PA) is")
    out.append("                                 itself reconstructed not attested.")
    out.append("                                 STRUCTURALLY HARDER than LB or Maya.")
    out.append("    Stage D (bilingual):         Pyrgi-1964 analogue.  Out of project")
    out.append("                                 control; historical base rate per script")
    out.append("                                 per decade ~ 1-2%.")
    out.append("")


# =============================================================================
# 7.  HONEST ASSESSMENT
# =============================================================================

def honest_assessment(out: List[str], closest: str) -> None:
    out.append("=" * 110)
    out.append("6.  HONEST ASSESSMENT  --  LA's REALISTIC 10-50 YEAR TRAJECTORY")
    out.append("=" * 110)
    out.append("")
    out.append(f"  Closest comparator (by composite features): {closest}")
    out.append("")
    out.append("  Three trajectory scenarios, anchored to historical base rates:")
    out.append("")
    out.append("  --------------------------------------------------------------------")
    out.append("  TRAJECTORY 1: 'Linear B path'  --  decipherment within 10-15 years")
    out.append("  --------------------------------------------------------------------")
    out.append("    Requires: (i) parent-language identification ACCEPTED,")
    out.append("              (ii) grid completion for 22 A-only signs,")
    out.append("              (iii) a quasi-bilingual artifact (Eteocretan or new find).")
    out.append("    LB historical timeline: Kober 1948 -> Ventris 1953 = 4 years AT")
    out.append("    Pylos-doubled corpus + attested parent + onomastic quasi-bilingual.")
    out.append("    LA disadvantages vs LB: smaller corpus (1721 vs 5000), reconstructed")
    out.append("    parent (not attested), no quasi-bilingual.")
    out.append("    Base-rate estimate from R97: P(by 2036) = 15-30%.")
    out.append("    From cross-script analogue: P(by 2041) = 10-20%.")
    out.append("")
    out.append("  --------------------------------------------------------------------")
    out.append("  TRAJECTORY 2: 'Maya path'  --  delayed breakthrough 20-40 years")
    out.append("  --------------------------------------------------------------------")
    out.append("    Maya: Knorozov's phonetic insight (1952) was REJECTED for 30 years")
    out.append("    by Anglophone Mayanists (Eric Thompson era).  Acceptance came at")
    out.append("    1986 Palenque Round Table, after which reading rate climbed from")
    out.append("    ~5% to ~85% in 15-20 years.")
    out.append("    LA analogue: hierarchical-Bayesian H_NEO 67% MIDLINE is the")
    out.append("    PHONETIC-INSIGHT-EQUIVALENT (a parent-FAMILY identification).")
    out.append("    The bottleneck is field-wide ACCEPTANCE plus a wedge-event")
    out.append("    (Stage C Pre-PA cognate test, Stage D bilingual).")
    out.append("    Timeline: 20-40 years from current state (i.e. 2046-2066).")
    out.append("    P estimate: 20-35%.")
    out.append("")
    out.append("  --------------------------------------------------------------------")
    out.append("  TRAJECTORY 3: 'Etruscan plateau'  --  150-year structural underdetermination")
    out.append("  --------------------------------------------------------------------")
    out.append("    Etruscan: ~150 years of read script + identified family + Pyrgi")
    out.append("    bilingual + 13,000 inscriptions -- and STILL only 10-30% lexeme")
    out.append("    reading.  Bilingual was too short (40 words).  Corpus is large but")
    out.append("    repetitive (funerary boilerplate).")
    out.append("    LA risk: same structural ceiling.  Stratification understood,")
    out.append("    family placed, sign-grid 65% complete, BUT lexical underdetermined")
    out.append("    absent a substantial bilingual.")
    out.append("    Timeline: indefinite plateau at 10-15% reading rate.")
    out.append("    P estimate: 30-45%.")
    out.append("")
    out.append("  --------------------------------------------------------------------")
    out.append("  Composite outcome distribution (R128 forward forecast to 2036):")
    out.append("  --------------------------------------------------------------------")
    out.append("    Decipherment-strength reading (LB path)     : 15-25%")
    out.append("    Substantial progress, sub-Ventris           : 30-45%")
    out.append("    Plateau at R113 state (Etruscan-type)       : 30-50%")
    out.append("")
    out.append("  Cross-script evidence STRONGLY SUPPORTS the R97 estimate:")
    out.append("    R97 said:  P(decipherment by 2036) = 15-30%")
    out.append("    R128 says: P(decipherment by 2036) = 15-25% (consistent)")
    out.append("")
    out.append("  Cross-script evidence WEAKLY MODERATES R97 in two ways:")
    out.append("    (1) Etruscan plateau probability is higher than R97 implied.")
    out.append("        150 years of bilingual + read script + family-ID still hasn't")
    out.append("        broken the lexical ceiling on Etruscan -- and LA has WEAKER")
    out.append("        starting position than Etruscan (no read script for 22 A-only,")
    out.append("        no bilingual at all).")
    out.append("    (2) Maya path suggests a sociological-acceptance delay even if the")
    out.append("        insight is right.  R97 didn't account for this.")
    out.append("")
    out.append("  Most-leveraged actions, consistent with historical pattern:")
    out.append("    1. PARENT-LANGUAGE work (Stage C) -- Ventris/Knorozov analogue.")
    out.append("       Highest single-event expected BF.")
    out.append("    2. GRID COMPLETION (Stage B) -- structurally available without new")
    out.append("       physical finds.  Best BF/year ratio.")
    out.append("    3. ETEOCRETAN-LA formal correspondence paper (Stage D-lite) -- the")
    out.append("       project's only achievable quasi-bilingual.")
    out.append("    4. New physical finds (Stage A / D) -- outside project control;")
    out.append("       baseline 5-15% per decade.")
    out.append("")


# =============================================================================
# 8.  ONE-PARAGRAPH BOTTOM LINE
# =============================================================================

def bottom_line(out: List[str]) -> None:
    out.append("=" * 110)
    out.append("7.  ONE-PARAGRAPH BOTTOM LINE")
    out.append("=" * 110)
    out.append("")
    out.append("Linear A at 12% HIGH aggregate sits at approximately the 14th percentile")
    out.append("of the 0%-85% script-decipherment continuum -- well above Indus, Olmec,")
    out.append("Phaistos Disc, Rongorongo, Cypro-Minoan (all in the 0-5% band), and")
    out.append("approximately at parity with Etruscan's 10-30% post-Pyrgi plateau.")
    out.append("By composite features (corpus size, sign-inventory, parent-ID, bilingual,")
    out.append("reading-rate), LA's nearest neighbour is INDUS (distance 0.174) because")
    out.append("both have ~thousands of inscriptions, hundreds of signs, no parent ID,")
    out.append("and no bilingual.  But the interpretively more useful analogue is the")
    out.append("LINEAR B 1948 KOBER-STATE (runner-up at distance 0.371), because LA at")
    out.append("12% has the sign-grid in place and the stratified framework ready, just")
    out.append("as LB did in 1948.  Etruscan (post-Pyrgi 1964, 150-year plateau) and")
    out.append("pre-1980 Maya (30-year sociological-rejection plateau) round out the")
    out.append("reference set.  Historical precedent says the LB-style 4-year")
    out.append("Kober->Ventris breakthrough was an OUTLIER enabled by an attested parent")
    out.append("language, a quasi-bilingual onomasticon, and a doubled corpus -- none of")
    out.append("which LA has.  The Maya path (30-year delay even when the insight is")
    out.append("right) and the Etruscan plateau (150 years without breakthrough despite")
    out.append("a bilingual) are EQUALLY plausible LA futures.  The Indus-style outcome")
    out.append("(100 years of stall, no breakthrough in sight) is the worst-case ceiling")
    out.append("that LA structurally avoids only because it has a known sign-grid and a")
    out.append("substrate-family identification.  The cross-script evidence supports R97's")
    out.append("P(decipherment by 2036) = 15-30% as honestly calibrated, with the lower")
    out.append("end (15%) being the more historically defensible value.  LA's most-")
    out.append("leveraged action is the same that worked for LB and Maya: parent-language")
    out.append("identification at decipherment strength (Stage C of the R97 roadmap).")
    out.append("")


# =============================================================================
# DRIVER
# =============================================================================

def main() -> None:
    out: List[str] = []
    out.append("=" * 110)
    out.append("CROSS-SCRIPT DECIPHERMENT BENCHMARK  (R128)")
    out.append("=" * 110)
    out.append("")
    out.append("Question: where does Linear A (R113, 12% HIGH, H_NEO 67% MIDLINE,")
    out.append("no bilingual) sit in the comparative landscape of undeciphered and")
    out.append("recently-deciphered scripts?")
    out.append("")

    print_table(out)
    print_continuum(out)
    closest = closest_analogue(out)
    print_breakthroughs(out, closest)
    map_roadmap_to_history(out)
    honest_assessment(out, closest)
    bottom_line(out)

    # write
    out_path = ("E:/OneDrive/Coding/LinA/analysis/"
                "cross_script_benchmark_r128_results.txt")
    with open(out_path, "w", encoding="utf-8") as f:
        for line in out:
            f.write(line + "\n")
    print(f"Wrote {out_path}")
    # also print a quick summary
    print()
    print(f"Closest analogue to Linear A: {closest}")


if __name__ == "__main__":
    main()
