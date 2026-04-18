"""
Tablet Pairs & Clusters: Deep Cross-Referencing of Linear A Administrative Records

Systematic analysis of tablet pairs, groups, and clusters in the Linear A corpus.
Focuses on:
  1. All tablet pairs sharing 3+ syllabographic words
  2. Deep side-by-side comparison of HT 86 / HT 95 (same administrative district)
  3. Vocabulary-based tablet clusters (grain, wine, personnel)
  4. Personnel tracking across multiple tablets
  5. Temporal inference from scribe assignments
  6. Reconstruction of the Hagia Triada administrative system
"""

import json
import re
import sys
from collections import Counter, defaultdict
from itertools import combinations

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUTPUT = "E:/OneDrive/Coding/LinA/analysis/tablet_pairs_results.txt"

# ---------------------------------------------------------------------------
# Logograms & commodity categories
# ---------------------------------------------------------------------------

# Multi-character logograms: safe to detect in compounds (GRA+PA, OLE+KI)
LOGOGRAMS_MULTI = {
    "GRA", "OLE", "VIN", "NI", "CYP", "OLIV", "VIR", "OVIS", "CAP", "BOS",
    "SUS", "TELA", "GAL", "AROM", "HIDE", "VAS", "FIC",
}

# Single/short logograms: ONLY match when the ENTIRE token is this string.
# Do NOT match these as components of hyphenated syllabographic words.
# E.g. "SA" is a logogram (flax), but "SA-RU" is a place name, not a logogram.
LOGOGRAMS_EXACT = {
    "SA", "MU", "AU", "QI", "WA", "MI", "JE", "JU", "L",
}

# Union for simple membership checks
LOGOGRAMS = LOGOGRAMS_MULTI | LOGOGRAMS_EXACT

COMMODITY_MAP = {
    "GRA":  "grain",     "OLE":  "olive oil",  "VIN":  "wine",
    "CYP":  "cyperus",   "OLIV": "olives",     "NI":   "figs",
    "FIC":  "figs",      "VIR":  "men/labor",  "OVIS": "sheep",
    "CAP":  "goat",      "BOS":  "cattle",     "SUS":  "pig",
    "TELA": "textile",   "GAL":  "helmet/?liquid",
    "AROM": "aromatic",  "HIDE": "hide/leather", "VAS": "vessel",
    "SA":   "flax",      "MU":   "bovine",     "AU":   "pig",
    "QI":   "sheep",     "WA":   "cloth",      "MI":   "liquid?",
    "JU":   "flour",
}

# Function / administrative words (not place names or personal names)
FUNCTION_WORDS = {
    "KU-RO", "KI-RO", "PO-TO-KU-RO",
    "A-DU", "A-KA-RU", "DA-DU-MA-TA",
    "TE", "TA-I", "KA-PA", "DA-I",
    "A-PA-RA-NE", "TE-KE", "U-MI-NA-SI",
    "KA-I-RO", "KI-RA", "KU-RA", "KU-PA",
    "E-*82", "DA-I",
}

# Known place names (from scholarly consensus)
KNOWN_PLACES = {
    "PA-I-TO":     "Phaistos",
    "KU-NI-SU":    "Knossos/Kunisu",
    "KU-DO-NI":    "Kydonia (Chania)",
    "SU-KI-RI-TA": "Sybrita",
    "SE-TO-I-JA":  "Archanes/Ioukhtas?",
    "I-DA":        "Mt Ida",
    "I-TI-NI-SA":  "Itanos",
}

# Commodity logogram readable names (with subtypes)
COMMODITY_NAMES = {
    "GRA": "grain", "GRA+K+L": "grain(K+L)", "GRA+B": "grain(B)",
    "GRA+PA": "grain(PA)", "GRA+QE": "grain(QE)", "GRA+DA": "grain(DA)",
    "GRA+F": "grain(F)", "GRA+KU": "grain(KU)", "GRA+E": "grain(E)",
    "GRA+H": "grain(H)",
    "OLE": "olive oil", "OLE+U": "oil(U)", "OLE+KI": "oil(KI)",
    "OLE+DI": "oil(DI)", "OLE+MI": "oil(MI)", "OLE+NE": "oil(NE)",
    "OLE+A": "oil(A)", "OLE+E": "oil(E)", "OLE+TU": "oil(TU)",
    "OLE+RA": "oil(RA)", "OLE+RI": "oil(RI)", "OLE+TA": "oil(TA)",
    "VIN": "wine", "VIN+KA": "wine(KA)", "VIN+RA": "wine(RA)",
    "VIN+SA": "wine(SA)", "VIN+TE": "wine(TE)", "VIN+WA": "wine(WA)",
    "NI": "figs", "CYP": "cyperus",
    "VIR": "men", "VIR+KA": "men(KA)",
    "OLIV": "olives", "AROM": "spice",
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def load_corpus():
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)


def is_number(token):
    """Check if token is a numeric value (including fractions)."""
    t = token.strip()
    if not t:
        return False
    if re.match(r'^\d+$', t):
        return True
    # Fractions and fraction-like strings
    if re.match(r'^[\d\s/\u00b9\u00b2\u00b3\u2074-\u2079\u2070\u2044'
                r'\u2081-\u2089\u2080\u00bd\u2153\u2154\u00bc\u00be'
                r'\u2248\u2260]+$', t):
        return True
    if t in ("double mina",):
        return True
    return False


def is_logogram_or_compound(token):
    """Check if a token is a logogram or logogram compound (GRA+PA, OLE+KI, etc.)."""
    t = token.strip()
    if not t:
        return False
    # Direct logogram
    base = t.split("+")[0].split("-")[0].strip()
    if base in LOGOGRAMS:
        return True
    # Compound with logogram component
    parts = re.split(r'[+\-]', t)
    for p in parts:
        p = p.strip()
        if p in LOGOGRAMS:
            return True
    # Ideogram numbers (*21F, *304, etc.)
    if re.match(r'^\*\d+', t):
        return True
    # VIR+KA etc.
    if t.startswith("VIR") or t.startswith("VIN") or t.startswith("GRA"):
        return True
    return False


def is_syllabographic(word):
    """Check if a word is syllabographic (a real Minoan word, not logogram/number/separator)."""
    w = word.strip()
    if not w:
        return False
    if w in ("\n", "---", "--", "-", "/", "?", "", "\u2014"):
        return False
    # Unicode oddities
    if len(w) <= 2 and not re.search(r'[A-Z]', w):
        return False
    if is_number(w):
        return False
    if re.match(r'^\*\d+', w):
        return False
    if is_logogram_or_compound(w):
        return False
    if not re.search(r'[A-Z]', w):
        return False
    # Single separator character
    if w == "\u10101" or w == "\u1076b":
        return False
    # Must have at least 2 Latin characters to be a real word
    if len(re.findall(r'[A-Z]', w)) < 2:
        return False
    return True


def extract_commodity(token):
    """Return commodity name for a logogram token, or None."""
    t = token.strip()
    # Direct match
    if t in COMMODITY_NAMES:
        return COMMODITY_NAMES[t]
    # Check base before + or -
    base = t.split("+")[0].split("-")[0].strip()
    if base in COMMODITY_MAP:
        return COMMODITY_MAP[base]
    # Check all parts
    parts = re.split(r'[+\-]', t)
    for p in parts:
        p = p.strip()
        if p in COMMODITY_MAP:
            return COMMODITY_MAP[p]
    return None


def parse_number(token):
    """Try to parse a numeric token to a float. Return None on failure."""
    t = token.strip()
    if not t:
        return None
    # Simple integer
    try:
        return float(int(t))
    except ValueError:
        pass
    # Known fractions
    frac_map = {
        "\u00bd": 0.5, "\u2153": 1/3, "\u2154": 2/3,
        "\u00bc": 0.25, "\u00be": 0.75,
        "1/2": 0.5, "1/3": 1/3, "2/3": 2/3, "1/4": 0.25, "3/4": 0.75,
        "1/5": 0.2, "1/6": 1/6, "1/16": 1/16,
    }
    for fk, fv in frac_map.items():
        if fk in t:
            # Could be "N frac" like "3 1/2"
            remainder = t.replace(fk, "").strip()
            if remainder:
                try:
                    return float(int(remainder)) + fv
                except ValueError:
                    pass
            return fv
    # Approximate sign
    t2 = t.replace("\u2248", "").replace("\u2260", "").strip()
    if t2:
        try:
            return float(t2)
        except ValueError:
            pass
    return None


def parse_lines(entry):
    """Parse an inscription into lines: each line is a list of tokens."""
    words = entry.get("transliteratedWords", [])
    lines = []
    current = []
    for w in words:
        if w == "\n":
            if current:
                lines.append(current)
            current = []
        else:
            current.append(w)
    if current:
        lines.append(current)
    return lines


def get_syllabographic_words(entry):
    """Extract the set of syllabographic words from an inscription."""
    words = entry.get("transliteratedWords", [])
    return {w.strip() for w in words if is_syllabographic(w)}


def get_commodities(entry):
    """Extract the set of commodities mentioned in an inscription."""
    words = entry.get("transliteratedWords", [])
    comms = set()
    for w in words:
        c = extract_commodity(w)
        if c:
            comms.add(c)
    return comms


def get_word_quantity_pairs(entry):
    """Extract (word, quantity, commodity) tuples from an inscription.

    In Linear A tablets, the pattern is typically:
        WORD [COMMODITY] NUMBER
    """
    words = entry.get("transliteratedWords", [])
    pairs = []
    i = 0
    while i < len(words):
        w = words[i]
        if w == "\n" or w == "\u2014" or w == "---":
            i += 1
            continue
        if is_syllabographic(w):
            # Look ahead for commodity and number
            commodity = None
            quantity = None
            j = i + 1
            while j < len(words) and words[j] != "\n":
                if is_logogram_or_compound(words[j]):
                    commodity = extract_commodity(words[j])
                    if commodity is None:
                        commodity = words[j]
                elif is_number(words[j]):
                    q = parse_number(words[j])
                    if q is not None:
                        quantity = q
                    break
                elif is_syllabographic(words[j]):
                    break
                j += 1
            pairs.append((w.strip(), quantity, commodity))
        i += 1
    return pairs


def format_qty(q):
    """Format a quantity for display."""
    if q is None:
        return "?"
    if q == int(q):
        return str(int(q))
    return f"{q:.2f}"


# ---------------------------------------------------------------------------
# Analysis 1: Tablet pairs sharing 3+ syllabographic words
# ---------------------------------------------------------------------------

def find_tablet_pairs(data, min_shared=3):
    """Find all pairs of tablets sharing min_shared or more syllabographic words."""
    # Filter to tablets with enough words
    tablet_words = {}
    for name, entry in data.items():
        # Skip sealings and single-word items
        syl = get_syllabographic_words(entry)
        if len(syl) >= min_shared:
            tablet_words[name] = syl

    pairs = []
    names = sorted(tablet_words.keys())
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            n1, n2 = names[i], names[j]
            shared = tablet_words[n1] & tablet_words[n2]
            if len(shared) >= min_shared:
                pairs.append((n1, n2, shared))

    pairs.sort(key=lambda x: -len(x[2]))
    return pairs


def analyze_pair(data, n1, n2, shared_words):
    """Detailed comparison of a tablet pair."""
    e1, e2 = data[n1], data[n2]
    result = []

    # Basic info
    s1 = e1.get("scribe", "") or "(unknown)"
    s2 = e2.get("scribe", "") or "(unknown)"
    f1 = e1.get("findspot", "") or "?"
    f2 = e2.get("findspot", "") or "?"
    same_scribe = (s1 == s2 and s1 != "(unknown)")

    result.append(f"  {n1}: scribe={s1}, findspot={f1}")
    result.append(f"  {n2}: scribe={s2}, findspot={f2}")
    result.append(f"  Same scribe: {'YES' if same_scribe else 'NO' if s1 != '(unknown)' and s2 != '(unknown)' else 'UNKNOWN'}")
    result.append(f"  Shared words ({len(shared_words)}): {', '.join(sorted(shared_words))}")

    # Commodities
    c1 = get_commodities(e1)
    c2 = get_commodities(e2)
    shared_comm = c1 & c2
    if shared_comm:
        result.append(f"  Shared commodities: {', '.join(sorted(shared_comm))}")
    if c1 - c2:
        result.append(f"  Commodities only in {n1}: {', '.join(sorted(c1 - c2))}")
    if c2 - c1:
        result.append(f"  Commodities only in {n2}: {', '.join(sorted(c2 - c1))}")

    # Compare quantities for shared words
    pairs1 = {w: (q, c) for w, q, c in get_word_quantity_pairs(e1)}
    pairs2 = {w: (q, c) for w, q, c in get_word_quantity_pairs(e2)}
    qty_same = 0
    qty_diff = 0
    for w in sorted(shared_words):
        if w in pairs1 and w in pairs2:
            q1, c1_ = pairs1[w]
            q2, c2_ = pairs2[w]
            match = "SAME" if q1 == q2 and q1 is not None else "DIFF" if q1 is not None and q2 is not None else "?"
            if match == "SAME":
                qty_same += 1
            elif match == "DIFF":
                qty_diff += 1
            result.append(f"    {w:20s}  {n1}={format_qty(q1):>6s}  {n2}={format_qty(q2):>6s}  [{match}]")
    if qty_same > 0 or qty_diff > 0:
        result.append(f"  Quantity comparison: {qty_same} same, {qty_diff} different")

    return result


# ---------------------------------------------------------------------------
# Analysis 2: Deep comparison of HT 86 / HT 95
# ---------------------------------------------------------------------------

def deep_ht86_ht95(data):
    """Side-by-side deep analysis of HT 86a+b and HT 95a+b."""
    out = []
    out.append("=" * 80)
    out.append("DEEP ANALYSIS: HT 86a+b vs HT 95a+b")
    out.append("=" * 80)
    out.append("")

    # Collect all sides
    ht86_sides = {}
    ht95_sides = {}
    for suffix in ("a", "b"):
        k86 = f"HT86{suffix}"
        k95 = f"HT95{suffix}"
        if k86 in data:
            ht86_sides[suffix] = data[k86]
        if k95 in data:
            ht95_sides[suffix] = data[k95]

    # Basic metadata
    out.append("METADATA")
    out.append("-" * 40)
    for suffix in ("a", "b"):
        k86 = f"HT86{suffix}"
        k95 = f"HT95{suffix}"
        if k86 in data:
            e = data[k86]
            out.append(f"  {k86}: scribe={e.get('scribe','?') or '(unknown)'}, findspot={e.get('findspot','?')}")
        if k95 in data:
            e = data[k95]
            out.append(f"  {k95}: scribe={e.get('scribe','?') or '(unknown)'}, findspot={e.get('findspot','?')}")
    out.append("")

    # Side-by-side line comparison for each side
    for suffix in ("a", "b"):
        k86 = f"HT86{suffix}"
        k95 = f"HT95{suffix}"
        out.append(f"--- Side {suffix.upper()} comparison ---")
        out.append("")

        if k86 in data and k95 in data:
            lines86 = parse_lines(data[k86])
            lines95 = parse_lines(data[k95])

            out.append(f"  {'Line':5s}  {'HT 86' + suffix:40s}  {'HT 95' + suffix:40s}")
            out.append(f"  {'----':5s}  {'-----':40s}  {'-----':40s}")

            maxlines = max(len(lines86), len(lines95))
            for i in range(maxlines):
                l86 = " ".join(lines86[i]) if i < len(lines86) else "(no line)"
                l95 = " ".join(lines95[i]) if i < len(lines95) else "(no line)"
                out.append(f"  {i+1:5d}  {l86:40s}  {l95:40s}")
            out.append("")
        else:
            out.append(f"  (missing {k86} or {k95})")
            out.append("")

    # Vocabulary comparison
    out.append("VOCABULARY COMPARISON")
    out.append("-" * 40)
    words86 = set()
    words95 = set()
    for suffix in ("a", "b"):
        k86 = f"HT86{suffix}"
        k95 = f"HT95{suffix}"
        if k86 in data:
            words86 |= get_syllabographic_words(data[k86])
        if k95 in data:
            words95 |= get_syllabographic_words(data[k95])

    shared = words86 & words95
    only86 = words86 - words95
    only95 = words95 - words86
    out.append(f"  Shared words ({len(shared)}): {', '.join(sorted(shared))}")
    out.append(f"  Only in HT 86 ({len(only86)}): {', '.join(sorted(only86))}")
    out.append(f"  Only in HT 95 ({len(only95)}): {', '.join(sorted(only95))}")
    out.append("")

    # Quantity comparison across both sides
    out.append("QUANTITY COMPARISON (combined a+b sides)")
    out.append("-" * 40)

    # Build word->quantity maps for each tablet, combining both sides
    qty86 = {}
    qty95 = {}
    for suffix in ("a", "b"):
        k86 = f"HT86{suffix}"
        k95 = f"HT95{suffix}"
        if k86 in data:
            for w, q, c in get_word_quantity_pairs(data[k86]):
                if w in shared or w in only86:
                    if w not in qty86:
                        qty86[w] = []
                    qty86[w].append((q, c, k86))
        if k95 in data:
            for w, q, c in get_word_quantity_pairs(data[k95]):
                if w in shared or w in only95:
                    if w not in qty95:
                        qty95[w] = []
                    qty95[w].append((q, c, k95))

    out.append(f"  {'Place/Word':20s}  {'HT 86':>10s}  {'HT 95':>10s}  {'Ratio 86/95':>12s}  Notes")
    out.append(f"  {'----------':20s}  {'------':>10s}  {'------':>10s}  {'-----------':>12s}  -----")

    all_words = sorted(shared | only86 | only95)
    total86 = 0
    total95 = 0
    for w in all_words:
        if w in FUNCTION_WORDS:
            continue
        q86_list = qty86.get(w, [])
        q95_list = qty95.get(w, [])
        # Sum quantities per tablet
        s86 = sum(q for q, c, src in q86_list if q is not None)
        s95 = sum(q for q, c, src in q95_list if q is not None)
        total86 += s86
        total95 += s95

        s86_str = format_qty(s86) if q86_list else "-"
        s95_str = format_qty(s95) if q95_list else "-"

        ratio = ""
        notes = ""
        if s86 > 0 and s95 > 0:
            r = s86 / s95
            ratio = f"{r:.2f}"
            if abs(r - 2.0) < 0.1:
                notes = "HT 86 = 2x HT 95"
            elif abs(r - 1.0) < 0.01:
                notes = "IDENTICAL"
            elif r > 1:
                notes = f"HT 86 is {r:.1f}x more"
            else:
                notes = f"HT 95 is {1/r:.1f}x more"
        elif s86 > 0 and not q95_list:
            notes = "only in HT 86"
        elif s95 > 0 and not q86_list:
            notes = "only in HT 95"

        out.append(f"  {w:20s}  {s86_str:>10s}  {s95_str:>10s}  {ratio:>12s}  {notes}")

    ratio_str = f"{total86/total95:.2f}" if total95 > 0 else "?"
    out.append(f"  {'TOTAL':20s}  {format_qty(total86):>10s}  {format_qty(total95):>10s}  {ratio_str:>12s}")
    out.append("")

    # Header analysis
    out.append("HEADER ANALYSIS: A-KA-RU vs DA-DU-MA-TA")
    out.append("-" * 40)
    out.append("  HT 86a header: A-KA-RU (separator) [then place-commodity-quantity entries]")
    out.append("  HT 86a second section: A-DU (separator) [then more entries with GRA+B]")
    out.append("  HT 95a header: DA-DU-MA-TA (separator) GRA [then place-quantity entries]")
    out.append("  HT 95b header: A-DU (separator) [then place-quantity entries]")
    out.append("")
    out.append("  INTERPRETATION:")
    out.append("  Both tablets record the SAME administrative district (same 6 places).")
    out.append("  They share A-DU as a section header (translated as 'assessment?').")
    out.append("  HT 86a uses A-KA-RU where HT 95a uses DA-DU-MA-TA.")
    out.append("")
    out.append("  Hypothesis 1: Different transaction types")
    out.append("    A-KA-RU = one kind of levy/assessment (perhaps 'delivery')")
    out.append("    DA-DU-MA-TA = another kind ('grain contributions', per corpus translation)")
    out.append("    A-DU = 'assessment' (a standardized/target amount?)")
    out.append("    HT 86 might record ACTUAL deliveries; HT 95 the EXPECTED amounts.")
    out.append("")
    out.append("  Hypothesis 2: Different time periods")
    out.append("    Same district, different recording periods.")
    out.append("    HT 86 scribe = HT Scribe 6; HT 95 scribe = unknown.")
    out.append("    Different scribes -> possibly different administrative sessions.")
    out.append("")
    out.append("  Hypothesis 3: Different commodity grades")
    out.append("    HT 86a specifies GRA+K+L (a specific grain grade)")
    out.append("    HT 86a second section uses GRA+B (a different grain grade)")
    out.append("    HT 95a specifies plain GRA")
    out.append("    A-KA-RU and DA-DU-MA-TA may denote grain type/quality.")
    out.append("")

    # The ratios tell us about the relationship
    out.append("  QUANTITY RATIO ANALYSIS:")
    out.append("  If HT 86 quantities are consistently 2x HT 95, then one is")
    out.append("  the actual amount and the other is a half-year assessment.")
    out.append("  If quantities differ unpredictably, they record different transactions.")
    out.append("")

    return out


# ---------------------------------------------------------------------------
# Analysis 3: Tablet clusters
# ---------------------------------------------------------------------------

def find_clusters(data, min_shared=3, min_cluster_size=3):
    """Find clusters of tablets sharing vocabulary.

    Uses a simple approach: starting from pairs, build connected components
    where each tablet shares min_shared words with at least one other in the cluster.
    """
    # Build adjacency from pairs
    pairs = find_tablet_pairs(data, min_shared=min_shared)
    adjacency = defaultdict(set)
    for n1, n2, shared in pairs:
        adjacency[n1].add(n2)
        adjacency[n2].add(n1)

    # Find connected components
    visited = set()
    clusters = []
    for node in sorted(adjacency.keys()):
        if node in visited:
            continue
        # BFS
        cluster = set()
        queue = [node]
        while queue:
            current = queue.pop(0)
            if current in visited:
                continue
            visited.add(current)
            cluster.add(current)
            for neighbor in adjacency[current]:
                if neighbor not in visited:
                    queue.append(neighbor)
        if len(cluster) >= min_cluster_size:
            clusters.append(sorted(cluster))

    return clusters


def characterize_cluster(data, members):
    """Characterize a cluster: what vocabulary and commodities unite them."""
    # Find words shared by at least 2 members
    word_counts = Counter()
    for name in members:
        syl = get_syllabographic_words(data[name])
        for w in syl:
            word_counts[w] += 1

    shared_vocab = {w: c for w, c in word_counts.items() if c >= 2}

    # Commodities
    all_commodities = Counter()
    for name in members:
        for c in get_commodities(data[name]):
            all_commodities[c] += 1

    # Scribes
    scribes = Counter()
    for name in members:
        s = data[name].get("scribe", "").strip()
        if s:
            scribes[s] += 1

    # Findspots
    findspots = Counter()
    for name in members:
        f = data[name].get("findspot", "").strip()
        if f:
            findspots[f] += 1

    return shared_vocab, all_commodities, scribes, findspots


def find_thematic_clusters(data):
    """Find specific thematic clusters: grain district, wine, personnel."""
    out = []

    # 1. Grain district cluster: tablets mentioning KU-NI-SU, SA-RU, DI-DE-RU
    grain_district_words = {"KU-NI-SU", "SA-RU", "DI-DE-RU"}
    grain_district = []
    for name, entry in data.items():
        syl = get_syllabographic_words(entry)
        overlap = syl & grain_district_words
        if len(overlap) >= 2:
            grain_district.append((name, overlap, syl))

    out.append("GRAIN DISTRICT CLUSTER (tablets with 2+ of: KU-NI-SU, SA-RU, DI-DE-RU)")
    out.append("-" * 60)
    if grain_district:
        for name, overlap, syl in sorted(grain_district):
            e = data[name]
            out.append(f"  {name}: overlap={sorted(overlap)}, scribe={e.get('scribe','?') or '?'}")
            out.append(f"    all words: {sorted(syl)}")
            out.append(f"    commodities: {sorted(get_commodities(e))}")
    else:
        out.append("  (no tablets found)")
    out.append("")

    # 2. Wine cluster: tablets recording wine (VIN) with place names
    wine_tablets = []
    for name, entry in data.items():
        comms = get_commodities(entry)
        if "wine" in comms:
            syl = get_syllabographic_words(entry)
            if len(syl) >= 3:
                wine_tablets.append((name, syl))

    out.append(f"WINE CLUSTER (tablets with VIN and 3+ syllabographic words: {len(wine_tablets)} tablets)")
    out.append("-" * 60)
    # Find most common words across wine tablets
    wine_word_counts = Counter()
    for name, syl in wine_tablets:
        for w in syl:
            if w not in FUNCTION_WORDS:
                wine_word_counts[w] += 1
    out.append("  Most frequent words across wine tablets:")
    for w, c in wine_word_counts.most_common(20):
        out.append(f"    {w:25s}  {c} tablets")
    out.append("")
    # List the wine tablets
    for name, syl in sorted(wine_tablets)[:20]:
        e = data[name]
        out.append(f"  {name}: scribe={e.get('scribe','?') or '?'}, words={sorted(syl - FUNCTION_WORDS)}")
    if len(wine_tablets) > 20:
        out.append(f"  ... and {len(wine_tablets) - 20} more")
    out.append("")

    # 3. Personnel cluster: tablets listing many persons (all quantities = 1)
    personnel_tablets = []
    for name, entry in data.items():
        wqp = get_word_quantity_pairs(entry)
        if len(wqp) >= 4:
            qty1_count = sum(1 for w, q, c in wqp if q == 1.0)
            if qty1_count >= 3 and qty1_count / len(wqp) >= 0.5:
                syl = get_syllabographic_words(entry)
                personnel_tablets.append((name, syl, qty1_count))

    out.append(f"PERSONNEL CLUSTER (tablets where most entries have quantity=1: {len(personnel_tablets)} tablets)")
    out.append("-" * 60)
    personnel_word_counts = Counter()
    for name, syl, _ in personnel_tablets:
        for w in syl:
            if w not in FUNCTION_WORDS:
                personnel_word_counts[w] += 1
    out.append("  Most frequent names in personnel lists:")
    for w, c in personnel_word_counts.most_common(25):
        out.append(f"    {w:25s}  {c} tablets")
    out.append("")
    for name, syl, qty1 in sorted(personnel_tablets)[:20]:
        e = data[name]
        out.append(f"  {name}: {qty1} persons listed, scribe={e.get('scribe','?') or '?'}")
    if len(personnel_tablets) > 20:
        out.append(f"  ... and {len(personnel_tablets) - 20} more")
    out.append("")

    return out


# ---------------------------------------------------------------------------
# Analysis 4: Personnel tracking
# ---------------------------------------------------------------------------

def track_personnel(data):
    """Find personal names appearing on 2+ tablets and analyze their patterns."""
    out = []
    out.append("=" * 80)
    out.append("PERSONNEL TRACKING: Names Appearing on Multiple Tablets")
    out.append("=" * 80)
    out.append("")

    # Collect every syllabographic word and which tablets it appears on
    # plus associated quantity and commodity
    word_tablets = defaultdict(list)  # word -> [(tablet, quantity, commodity)]
    for name, entry in data.items():
        # Only HT tablets (main archive)
        if not name.startswith("HT"):
            continue
        # Skip sealings, roundels with single words
        syl = get_syllabographic_words(entry)
        if len(syl) < 2:
            continue
        wqp = get_word_quantity_pairs(entry)
        for w, q, c in wqp:
            if w in FUNCTION_WORDS or w in KNOWN_PLACES:
                continue
            word_tablets[w].append((name, q, c, entry.get("scribe", "") or "?"))

    # Filter to words on 2+ tablets
    multi_tablet = {w: entries for w, entries in word_tablets.items() if len(entries) >= 2}

    # Sort by number of attestations
    by_count = sorted(multi_tablet.items(), key=lambda x: -len(x[1]))

    out.append(f"Words appearing on 2+ HT tablets: {len(multi_tablet)}")
    out.append("")

    # Detailed analysis of top 30
    out.append("TOP 30 MULTI-TABLET WORDS (possible personal names or place names)")
    out.append("-" * 70)

    for word, entries in by_count[:30]:
        out.append(f"\n  {word} ({len(entries)} attestations)")
        quantities = [q for _, q, _, _ in entries if q is not None]
        commodities = [c for _, _, c, _ in entries if c is not None]
        scribes = [s for _, _, _, s in entries]

        # Classify: all-qty-1 = probably personal name, large quantities = place name
        avg_qty = sum(quantities) / len(quantities) if quantities else 0
        is_person = all(q <= 2 for q in quantities) if quantities else False
        is_place = any(q >= 10 for q in quantities) if quantities else False

        classification = "PERSONAL NAME?" if is_person and avg_qty <= 2 else \
                         "PLACE NAME?" if is_place else \
                         "AMBIGUOUS"

        out.append(f"    Classification: {classification}")
        out.append(f"    Avg quantity: {avg_qty:.1f}, range: {min(quantities) if quantities else '?'}-{max(quantities) if quantities else '?'}")
        if commodities:
            comm_counts = Counter(commodities)
            out.append(f"    Commodities: {dict(comm_counts)}")
        scribe_counts = Counter(scribes)
        out.append(f"    Scribes: {dict(scribe_counts)}")
        out.append(f"    Tablets: {', '.join(t for t, _, _, _ in entries)}")

    # Focused analysis of KU-PA3-NU and DA-RE
    out.append("")
    out.append("=" * 60)
    out.append("FOCUSED PERSONNEL PROFILES")
    out.append("=" * 60)

    for target in ["KU-PA\u2083-NU", "DA-RE", "PA\u2083-NI", "SA-RA\u2082",
                    "DA-RI-DA", "KU-ZU-NI", "RE-ZA", "TE-TU"]:
        if target in multi_tablet:
            entries = multi_tablet[target]
            out.append(f"\n  --- {target} ({len(entries)} attestations) ---")
            for tablet, qty, comm, scr in entries:
                out.append(f"    {tablet:15s}  qty={format_qty(qty):>6s}  commodity={comm or '?':15s}  scribe={scr}")

            quantities = [q for _, q, _, _ in entries if q is not None]
            if quantities:
                out.append(f"    Quantity summary: min={min(quantities)}, max={max(quantities)}, "
                           f"avg={sum(quantities)/len(quantities):.1f}, total={sum(quantities)}")
                if max(quantities) <= 5:
                    out.append(f"    -> Small quantities suggest PERSONAL NAME (individual allotment)")
                elif min(quantities) >= 10:
                    out.append(f"    -> Large quantities suggest PLACE NAME (community levy)")
                else:
                    out.append(f"    -> Mixed quantities: could be both a person and a place, or "
                               f"the same entity in different roles")

    return out


# ---------------------------------------------------------------------------
# Analysis 5: Temporal inference from scribe assignments
# ---------------------------------------------------------------------------

def temporal_inference(data):
    """Infer temporal relationships from scribe assignments."""
    out = []
    out.append("=" * 80)
    out.append("TEMPORAL INFERENCE: Scribal Evidence for Administrative Sessions")
    out.append("=" * 80)
    out.append("")

    # Group HT tablets by scribe
    scribe_tablets = defaultdict(list)
    for name, entry in data.items():
        if not name.startswith("HT"):
            continue
        s = entry.get("scribe", "").strip()
        if s and not s.startswith("HT Wa") and not s.startswith("HT Wc"):
            scribe_tablets[s].append(name)

    # For each scribe, check if their tablets share vocabulary (same session?)
    out.append("SCRIBE SESSIONS")
    out.append("-" * 40)
    for scribe in sorted(scribe_tablets.keys()):
        tablets = scribe_tablets[scribe]
        if len(tablets) < 2:
            continue
        out.append(f"\n  {scribe} ({len(tablets)} tablets)")

        # What rooms/findspots?
        findspots = Counter()
        for t in tablets:
            f = data[t].get("findspot", "").strip()
            if f:
                findspots[f] += 1
        out.append(f"    Findspots: {dict(findspots)}")

        # What commodities?
        all_comms = Counter()
        for t in tablets:
            for c in get_commodities(data[t]):
                all_comms[c] += 1
        if all_comms:
            out.append(f"    Commodities: {dict(all_comms)}")

        # Vocabulary overlap between tablets
        vocab_sets = {}
        for t in tablets:
            vocab_sets[t] = get_syllabographic_words(data[t])

        # Find tablets with shared vocab -> same session
        session_pairs = []
        for i in range(len(tablets)):
            for j in range(i+1, len(tablets)):
                shared = vocab_sets[tablets[i]] & vocab_sets[tablets[j]]
                shared_content = shared - FUNCTION_WORDS
                if len(shared_content) >= 2:
                    session_pairs.append((tablets[i], tablets[j], shared_content))

        if session_pairs:
            out.append(f"    Probable same-session tablets:")
            for t1, t2, shared in session_pairs:
                out.append(f"      {t1} + {t2}: shared {sorted(shared)}")

    # Cross-scribe analysis: same district, different scribes
    out.append("")
    out.append("CROSS-SCRIBE DISTRICT COVERAGE")
    out.append("-" * 40)
    out.append("  (Tablets about the same places but by different scribes = different sessions)")
    out.append("")

    # Find groups of tablets sharing place names but by different scribes
    place_tablets = defaultdict(list)  # place -> [(tablet, scribe)]
    for name, entry in data.items():
        if not name.startswith("HT"):
            continue
        syl = get_syllabographic_words(entry)
        s = entry.get("scribe", "").strip()
        for w in syl:
            if w in KNOWN_PLACES or w in {"SA-RU", "DI-DE-RU", "DA-ME", "MI-NU-TE",
                                           "QE-RA\u2082-U", "QA-RA\u2082-WA",
                                           "DA-RI-DA", "RE-ZA", "TE-TU", "KU-ZU-NI",
                                           "SI-MI-TA", "RU-SA"}:
                place_tablets[w].append((name, s or "(unknown)"))

    for place in sorted(place_tablets.keys()):
        entries = place_tablets[place]
        if len(entries) >= 2:
            scribes = set(s for _, s in entries)
            if len(scribes) >= 2:
                out.append(f"  {place}: attested by {len(scribes)} different scribes")
                for tablet, scribe in sorted(entries):
                    out.append(f"    {tablet:15s}  {scribe}")
                out.append(f"    -> Different scribes = likely different administrative sessions/periods")
                out.append("")

    return out


# ---------------------------------------------------------------------------
# Analysis 6: Hagia Triada administrative reconstruction
# ---------------------------------------------------------------------------

def reconstruct_ht_admin(data):
    """Reconstruct the Hagia Triada administrative system."""
    out = []
    out.append("=" * 80)
    out.append("RECONSTRUCTION: The Hagia Triada Administrative System")
    out.append("=" * 80)
    out.append("")

    # Filter to HT tablets only (not sealings/roundels with single words)
    ht_tablets = {}
    for name, entry in data.items():
        if entry.get("site", "") == "Haghia Triada":
            support = entry.get("support", "")
            if support in ("Tablet", "Lames (short thin tablet)", "3-sided bar", "4-sided bar"):
                syl = get_syllabographic_words(entry)
                if len(syl) >= 2:
                    ht_tablets[name] = entry

    out.append(f"Total HT administrative tablets (2+ words): {len(ht_tablets)}")
    out.append("")

    # 1. Places reporting to HT
    out.append("1. PLACES REPORTING TO HAGIA TRIADA")
    out.append("-" * 50)
    # Collect words that appear in contexts suggesting place names:
    # - listed with commodities and quantities
    # - appear on multiple tablets
    # - not function words
    place_evidence = defaultdict(lambda: {"tablets": [], "commodities": Counter(),
                                          "total_qty": 0, "qty_list": []})
    for name, entry in ht_tablets.items():
        wqp = get_word_quantity_pairs(entry)
        for w, q, c in wqp:
            if w in FUNCTION_WORDS:
                continue
            pe = place_evidence[w]
            pe["tablets"].append(name)
            if c:
                pe["commodities"][c] += 1
            if q is not None:
                pe["total_qty"] += q
                pe["qty_list"].append(q)

    # Places: words with large quantities (>= 5) on multiple tablets
    probable_places = {}
    for w, ev in place_evidence.items():
        avg_qty = ev["total_qty"] / len(ev["qty_list"]) if ev["qty_list"] else 0
        if len(ev["tablets"]) >= 2 and avg_qty >= 5:
            probable_places[w] = ev
        elif w in KNOWN_PLACES:
            probable_places[w] = ev

    out.append(f"  Probable place names sending commodities to HT: {len(probable_places)}")
    out.append("")
    out.append(f"  {'Place':25s}  {'Tablets':>8s}  {'Total Qty':>10s}  {'Avg Qty':>8s}  Commodities")
    out.append(f"  {'-----':25s}  {'-------':>8s}  {'---------':>10s}  {'-------':>8s}  -----------")

    for w in sorted(probable_places.keys(), key=lambda x: -probable_places[x]["total_qty"]):
        ev = probable_places[w]
        avg = ev["total_qty"] / len(ev["qty_list"]) if ev["qty_list"] else 0
        comms = ", ".join(f"{c}({n})" for c, n in ev["commodities"].most_common(5))
        known = f" [{KNOWN_PLACES[w]}]" if w in KNOWN_PLACES else ""
        out.append(f"  {w + known:25s}  {len(set(ev['tablets'])):>8d}  {format_qty(ev['total_qty']):>10s}  {format_qty(avg):>8s}  {comms}")
    out.append("")

    # 2. Commodity profile
    out.append("2. COMMODITY PROFILE OF HT ARCHIVE")
    out.append("-" * 50)
    total_commodity_qty = defaultdict(float)
    commodity_tablet_count = defaultdict(int)

    for name, entry in ht_tablets.items():
        comms_seen = set()
        words = entry.get("transliteratedWords", [])
        i = 0
        while i < len(words):
            w = words[i]
            c = extract_commodity(w)
            if c:
                comms_seen.add(c)
                # Try to get the quantity that follows
                j = i + 1
                while j < len(words) and words[j] != "\n":
                    if is_number(words[j]):
                        q = parse_number(words[j])
                        if q is not None:
                            total_commodity_qty[c] += q
                        break
                    j += 1
            i += 1
        for c in comms_seen:
            commodity_tablet_count[c] += 1

    out.append(f"  {'Commodity':20s}  {'Total Qty':>10s}  {'# Tablets':>10s}")
    out.append(f"  {'--------':20s}  {'---------':>10s}  {'---------':>10s}")
    for c in sorted(total_commodity_qty.keys(), key=lambda x: -total_commodity_qty[x]):
        out.append(f"  {c:20s}  {format_qty(total_commodity_qty[c]):>10s}  {commodity_tablet_count.get(c, 0):>10d}")
    out.append("")

    grand_total = sum(total_commodity_qty.values())
    out.append(f"  Grand total (all commodities): {format_qty(grand_total)}")
    out.append("")

    # 3. Scribe count and specialization
    out.append("3. ACTIVE SCRIBES AT HAGIA TRIADA")
    out.append("-" * 50)
    scribe_info = defaultdict(lambda: {"tablets": [], "commodities": Counter(),
                                       "findspots": Counter(), "vocab": Counter()})
    unknown_count = 0
    for name, entry in ht_tablets.items():
        s = entry.get("scribe", "").strip()
        if not s:
            unknown_count += 1
            continue
        if s.startswith("HT Wa") or s.startswith("HT Wc"):
            continue
        si = scribe_info[s]
        si["tablets"].append(name)
        f = entry.get("findspot", "").strip()
        if f:
            si["findspots"][f] += 1
        for c in get_commodities(entry):
            si["commodities"][c] += 1
        for w in get_syllabographic_words(entry):
            si["vocab"][w] += 1

    out.append(f"  Total tablet scribes identified: {len(scribe_info)}")
    out.append(f"  Tablets with unknown scribe: {unknown_count}")
    out.append("")

    for scribe in sorted(scribe_info.keys()):
        si = scribe_info[scribe]
        out.append(f"  {scribe} ({len(si['tablets'])} tablets)")
        out.append(f"    Findspots: {dict(si['findspots'])}")
        top_comms = si['commodities'].most_common(5)
        if top_comms:
            out.append(f"    Top commodities: {', '.join(f'{c}({n})' for c, n in top_comms)}")
        top_vocab = [w for w, c in si['vocab'].most_common(10) if w not in FUNCTION_WORDS]
        if top_vocab:
            out.append(f"    Key vocabulary: {', '.join(top_vocab[:8])}")
        out.append("")

    # 4. Scale of the economy
    out.append("4. SCALE OF THE ECONOMY")
    out.append("-" * 50)
    out.append(f"  The HT archive records at least {len(ht_tablets)} substantive tablets.")
    out.append(f"  Grand total of all recorded quantities: {format_qty(grand_total)}")
    out.append("")
    out.append("  Key commodity totals:")
    for c in ["grain", "olive oil", "wine", "figs", "men/labor", "cyperus"]:
        if c in total_commodity_qty:
            out.append(f"    {c:20s}: {format_qty(total_commodity_qty[c])}")
    out.append("")
    out.append(f"  Number of distinct place names sending commodities: {len(probable_places)}")
    out.append(f"  Number of active scribes: {len(scribe_info)}")
    out.append(f"  Findspot distribution (administrative rooms):")
    findspot_totals = Counter()
    for name, entry in ht_tablets.items():
        f = entry.get("findspot", "").strip()
        if f:
            findspot_totals[f] += 1
    for f, c in findspot_totals.most_common():
        out.append(f"    {f:40s}: {c} tablets")
    out.append("")

    # 5. Administrative geography: place -> commodity matrix
    out.append("5. PLACE-COMMODITY MATRIX (top 15 places by total quantity)")
    out.append("-" * 50)

    top_places = sorted(probable_places.keys(),
                        key=lambda x: -probable_places[x]["total_qty"])[:15]
    all_comms_seen = set()
    for w in top_places:
        all_comms_seen |= set(probable_places[w]["commodities"].keys())
    comm_list = sorted(all_comms_seen)

    # Header
    header = f"  {'Place':20s}"
    for c in comm_list:
        header += f"  {c[:8]:>8s}"
    header += f"  {'TOTAL':>8s}"
    out.append(header)
    out.append("  " + "-" * (22 + 10 * len(comm_list) + 10))

    for w in top_places:
        ev = probable_places[w]
        row = f"  {w:20s}"
        for c in comm_list:
            n = ev["commodities"].get(c, 0)
            row += f"  {n:>8d}" if n > 0 else f"  {'':>8s}"
        row += f"  {format_qty(ev['total_qty']):>8s}"
        out.append(row)
    out.append("")

    return out


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    data = load_corpus()
    out = []

    out.append("=" * 80)
    out.append("TABLET PAIRS & CLUSTERS: Cross-Referencing the Linear A Corpus")
    out.append("Generated by tablet_pairs.py")
    out.append("=" * 80)
    out.append("")

    # ===================================================================
    # SECTION 1: ALL TABLET PAIRS SHARING 3+ SYLLABOGRAPHIC WORDS
    # ===================================================================
    out.append("=" * 80)
    out.append("SECTION 1: TABLET PAIRS SHARING 3+ SYLLABOGRAPHIC WORDS")
    out.append("=" * 80)
    out.append("")

    pairs = find_tablet_pairs(data, min_shared=3)
    out.append(f"Total pairs found: {len(pairs)}")
    out.append("")

    # Show all pairs with 4+ shared words in detail, summarize the rest
    detailed_threshold = 4
    detail_pairs = [p for p in pairs if len(p[2]) >= detailed_threshold]
    summary_pairs = [p for p in pairs if len(p[2]) < detailed_threshold]

    out.append(f"Pairs with {detailed_threshold}+ shared words: {len(detail_pairs)} (detailed below)")
    out.append(f"Pairs with exactly 3 shared words: {len(summary_pairs)} (summarized)")
    out.append("")

    for n1, n2, shared in detail_pairs:
        out.append(f"--- {n1} / {n2} ({len(shared)} shared words) ---")
        out.extend(analyze_pair(data, n1, n2, shared))
        out.append("")

    # Summarize 3-word pairs
    if summary_pairs:
        out.append(f"--- Pairs with exactly 3 shared words ({len(summary_pairs)} pairs) ---")
        for n1, n2, shared in summary_pairs:
            s1 = data[n1].get("scribe", "") or "?"
            s2 = data[n2].get("scribe", "") or "?"
            out.append(f"  {n1:15s} / {n2:15s}  shared: {', '.join(sorted(shared)):50s}  scribes: {s1} / {s2}")
        out.append("")

    # ===================================================================
    # SECTION 2: DEEP HT 86 / HT 95 ANALYSIS
    # ===================================================================
    out.extend(deep_ht86_ht95(data))

    # ===================================================================
    # SECTION 3: TABLET CLUSTERS
    # ===================================================================
    out.append("=" * 80)
    out.append("SECTION 3: TABLET CLUSTERS")
    out.append("=" * 80)
    out.append("")

    # General clusters (connected components)
    clusters = find_clusters(data, min_shared=3, min_cluster_size=3)
    out.append(f"Connected clusters (3+ tablets sharing 3+ words): {len(clusters)}")
    out.append("")

    for idx, members in enumerate(clusters):
        shared_vocab, all_comms, scribes, findspots = characterize_cluster(data, members)
        out.append(f"CLUSTER {idx+1} ({len(members)} tablets)")
        out.append(f"  Members: {', '.join(members)}")
        out.append(f"  Findspots: {dict(findspots)}")
        out.append(f"  Scribes: {dict(scribes)}")
        out.append(f"  Commodities: {dict(all_comms)}")

        # Top shared vocabulary (excluding function words)
        content_vocab = {w: c for w, c in shared_vocab.items()
                         if w not in FUNCTION_WORDS and c >= 2}
        if content_vocab:
            top_words = sorted(content_vocab.items(), key=lambda x: -x[1])[:15]
            out.append(f"  Key shared vocabulary:")
            for w, c in top_words:
                out.append(f"    {w:25s}  in {c}/{len(members)} tablets")

        # Characterize cluster type
        comm_set = set(all_comms.keys())
        if "grain" in comm_set and len(comm_set) <= 3:
            out.append(f"  -> Type: GRAIN ADMINISTRATION cluster")
        elif "wine" in comm_set and "grain" not in comm_set:
            out.append(f"  -> Type: WINE ADMINISTRATION cluster")
        elif "men/labor" in comm_set:
            out.append(f"  -> Type: LABOR/PERSONNEL cluster")
        elif len(comm_set) >= 4:
            out.append(f"  -> Type: MIXED COMMODITY cluster")
        else:
            out.append(f"  -> Type: SPECIALIZED cluster")
        out.append("")

    # Thematic clusters
    out.extend(find_thematic_clusters(data))

    # ===================================================================
    # SECTION 4: PERSONNEL TRACKING
    # ===================================================================
    out.extend(track_personnel(data))

    # ===================================================================
    # SECTION 5: TEMPORAL INFERENCE
    # ===================================================================
    out.extend(temporal_inference(data))

    # ===================================================================
    # SECTION 6: HT ADMINISTRATIVE RECONSTRUCTION
    # ===================================================================
    out.extend(reconstruct_ht_admin(data))

    # Write output
    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write("\n".join(out))

    # Print safe summary to console
    print(f"Analysis complete. Results written to {OUTPUT}")
    print(f"Total pairs found: {len(pairs)}")
    print(f"Total clusters found: {len(clusters)}")


if __name__ == "__main__":
    main()
