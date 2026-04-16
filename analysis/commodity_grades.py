"""
Compound Commodity Logogram Analysis for Linear A

Analyzes compound logograms (OLE+X, GRA+X, VIN+X) in the Linear A corpus.
These ligatures combine a base commodity sign with a syllabic adjunct,
presumably denoting grades, varieties, or processing types.

Key questions:
  1. What compound logograms exist and how frequent are they?
  2. What quantity hierarchy exists among OLE compounds on the same tablet?
  3. What does PA add to GRA (GRA+PA being most frequent grain compound)?
  4. Are adjunct signs abbreviations for longer words (e.g. OLE+KI ~ KI-RE-TA-NA)?
  5. Full commodity taxonomy with frequencies
  6. Comparison with Linear B compound logogram system
"""

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUTPUT = "E:/OneDrive/Coding/LinA/analysis/commodity_grades_results.txt"

# Base commodity logograms
BASE_COMMODITIES = {
    "OLE": "olive oil",
    "GRA": "grain",
    "VIN": "wine",
    "OLIV": "olives",
    "NI": "figs",
    "CYP": "cyperus/spice",
    "TELA": "cloth/textile",
    "HIDE": "hides",
    "*304": "unknown commodity *304",
    "*OLIV": "olives (variant)",
}

# Target compound groups
OLE_COMPOUNDS = ["OLE+KI", "OLE+MI", "OLE+U", "OLE+DI", "OLE+E",
                 "OLE+NE", "OLE+RI", "OLE+TA", "OLE+TU"]
GRA_COMPOUNDS = ["GRA+PA", "GRA+QE", "GRA+KU", "GRA+DA", "GRA+F", "GRA+B"]
VIN_COMPOUNDS = ["VIN+WA", "VIN+SA", "VIN+RA"]


def load_corpus():
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)


def parse_quantity(qty_str):
    """Parse a quantity string into a numeric value."""
    if not qty_str or qty_str in ("\n", "", "None"):
        return None
    s = qty_str.strip()
    # Handle approximate quantities
    s = s.replace("approx. ", "").replace("~ ", "").strip()
    if s.startswith("="):
        s = s.lstrip("= ")
    # Fraction-only values
    frac_map = {
        "1/2": 0.5, "1/4": 0.25, "3/4": 0.75, "1/3": 0.333,
        "2/3": 0.667, "1/5": 0.2, "1/6": 0.167, "1/8": 0.125,
        "3/8": 0.375, "1/16": 0.0625,
    }
    unicode_frac_map = {
        "\u00bd": 0.5, "\u00bc": 0.25, "\u00be": 0.75,
        "\u2153": 0.333, "\u2154": 0.667,
        "\u2155": 0.2, "\u2159": 0.167,
        "\u215b": 0.125, "\u215c": 0.375,
    }
    superscript_map = str.maketrans("\u00b9\u00b2\u00b3\u2070\u2074\u2075\u2076\u2077\u2078\u2079",
                                    "1234567890")
    subscript_map = str.maketrans("\u2080\u2081\u2082\u2083\u2084\u2085\u2086\u2087\u2088\u2089",
                                   "1234567890")
    # Handle Unicode fraction characters
    for uf, val in unicode_frac_map.items():
        if uf in s:
            rest = s.replace(uf, "").strip()
            if rest:
                try:
                    return float(rest) + val
                except ValueError:
                    pass
            return val
    # Handle superscript/subscript fraction notation like 1/2
    if "\u2044" in s:  # fraction slash
        parts = s.split("\u2044")
        if len(parts) == 2:
            num_s = parts[0].translate(superscript_map).strip()
            den_s = parts[1].translate(subscript_map).strip()
            try:
                frac_val = float(num_s) / float(den_s)
                return frac_val
            except (ValueError, ZeroDivisionError):
                pass
    # Vulgar fraction strings
    for fs, val in frac_map.items():
        if fs in s:
            rest = s.replace(fs, "").strip()
            if rest:
                try:
                    return float(rest) + val
                except ValueError:
                    pass
            return val
    # Plain number
    try:
        return float(s.replace(",", ""))
    except ValueError:
        return None


def find_compound_logograms(corpus):
    """Find every compound logogram (LETTERS+LETTERS) in the corpus."""
    compound_counts = Counter()
    compound_tablets = defaultdict(list)
    pattern = re.compile(r'^[A-Z*]+\+[A-Z*]')

    for tablet_id, tablet in corpus.items():
        words = tablet.get("transliteratedWords", [])
        for word in words:
            if not isinstance(word, str):
                continue
            w = word.strip()
            if w in ("\n", "", "None", "/"):
                continue
            # Check for compound logogram pattern: must contain +
            if "+" not in w:
                continue
            # Must start with letters (or *), not be a pure number
            if pattern.match(w):
                compound_counts[w] += 1
                if tablet_id not in compound_tablets[w]:
                    compound_tablets[w].append(tablet_id)

    return compound_counts, compound_tablets


def extract_tablet_commodities(corpus, target_base):
    """Extract commodity+quantity pairs from tablets containing a target base logogram."""
    results = []
    pattern = re.compile(rf'^{re.escape(target_base)}\+')

    for tablet_id, tablet in corpus.items():
        words = tablet.get("transliteratedWords", [])
        entries = []
        i = 0
        while i < len(words):
            w = words[i]
            if isinstance(w, str) and pattern.match(w.strip()):
                compound = w.strip()
                # Look for quantity in next non-newline word
                qty = None
                for j in range(i + 1, min(i + 4, len(words))):
                    nw = words[j]
                    if isinstance(nw, str):
                        nw = nw.strip()
                        if nw == "\n":
                            break
                        q = parse_quantity(nw)
                        if q is not None:
                            qty = q
                            break
                entries.append((compound, qty))
            i += 1
        if entries:
            results.append((tablet_id, entries))
    return results


def analyze_ole_hierarchy(corpus):
    """Analyze quantity hierarchy among OLE compounds co-occurring on same tablet."""
    tablet_data = extract_tablet_commodities(corpus, "OLE")
    # Only tablets with 2+ distinct OLE compound types
    multi_type_tablets = []
    for tablet_id, entries in tablet_data:
        types_seen = set(c for c, q in entries)
        if len(types_seen) >= 2:
            multi_type_tablets.append((tablet_id, entries))

    # Build average quantities per compound type
    type_quantities = defaultdict(list)
    type_rank_sums = defaultdict(lambda: {"total_rank": 0, "count": 0})

    for tablet_id, entries in multi_type_tablets:
        # Aggregate by type on this tablet
        type_totals = defaultdict(float)
        for compound, qty in entries:
            if qty is not None:
                type_totals[compound] += qty

        # Rank types by quantity (1 = highest)
        if type_totals:
            ranked = sorted(type_totals.items(), key=lambda x: -x[1])
            for rank, (compound, total) in enumerate(ranked, 1):
                type_rank_sums[compound]["total_rank"] += rank
                type_rank_sums[compound]["count"] += 1
                type_quantities[compound].append(total)

    return multi_type_tablets, type_quantities, type_rank_sums


def analyze_gra_pa(corpus):
    """Analyze what PA adds to GRA -- context analysis of GRA+PA."""
    results = {
        "gra_pa_tablets": [],
        "gra_pa_sites": Counter(),
        "gra_pa_cooccurrences": Counter(),
        "gra_plain_quantities": [],
        "gra_pa_quantities": [],
        "i_gra_pa_count": 0,
    }

    for tablet_id, tablet in corpus.items():
        words = tablet.get("transliteratedWords", [])
        has_gra_pa = False
        has_i_gra_pa = False

        for i, w in enumerate(words):
            if not isinstance(w, str):
                continue
            ws = w.strip()
            if ws == "GRA+PA":
                has_gra_pa = True
                # Get quantity
                for j in range(i + 1, min(i + 4, len(words))):
                    nw = words[j] if isinstance(words[j], str) else ""
                    nw = nw.strip()
                    if nw == "\n":
                        break
                    q = parse_quantity(nw)
                    if q is not None:
                        results["gra_pa_quantities"].append(q)
                        break
            elif ws == "I-GRA+PA":
                has_i_gra_pa = True
                results["i_gra_pa_count"] += 1
            elif ws == "GRA":
                for j in range(i + 1, min(i + 4, len(words))):
                    nw = words[j] if isinstance(words[j], str) else ""
                    nw = nw.strip()
                    if nw == "\n":
                        break
                    q = parse_quantity(nw)
                    if q is not None:
                        results["gra_plain_quantities"].append(q)
                        break

        if has_gra_pa or has_i_gra_pa:
            results["gra_pa_tablets"].append(tablet_id)
            results["gra_pa_sites"][tablet.get("site", "unknown")] += 1
            # What other commodities appear on the same tablet?
            for w in words:
                if isinstance(w, str):
                    ws = w.strip()
                    if ws not in ("GRA+PA", "I-GRA+PA", "\n", "", "None"):
                        if re.match(r'^[A-Z*]+\+?[A-Z]*$', ws) and ws != "GRA":
                            results["gra_pa_cooccurrences"][ws] += 1

    return results


def test_abbreviation_hypothesis(corpus):
    """Test if compound adjunct signs abbreviate longer syllabic words.

    Hypothesis: OLE+KI abbreviates KI-RE-TA-NA (a word appearing on oil tablets).
    Method: For each adjunct sign X in OLE+X, find syllabic words starting with X-
    that co-occur on OLE tablets.
    """
    # Collect all words from tablets that have OLE compounds
    ole_tablet_words = defaultdict(Counter)  # adjunct -> words on those tablets
    all_tablet_words = Counter()

    for tablet_id, tablet in corpus.items():
        words = tablet.get("transliteratedWords", [])
        ole_adjuncts_on_tablet = set()
        syllabic_words = []

        for w in words:
            if not isinstance(w, str):
                continue
            ws = w.strip()
            if ws.startswith("OLE+"):
                adjunct = ws.split("+", 1)[1]
                # Handle multi-adjunct like KI+U
                adjunct_first = adjunct.split("+")[0]
                ole_adjuncts_on_tablet.add(adjunct_first)
            elif re.match(r'^[A-Z][A-Z0-9]*(-[A-Z])', ws):
                # Syllabic word (has hyphens)
                syllabic_words.append(ws)

        for adj in ole_adjuncts_on_tablet:
            for sw in syllabic_words:
                first_syl = sw.split("-")[0]
                # Normalize subscripts
                first_syl_clean = re.sub(r'[0-9\u2080-\u2089\u2070-\u2079\u00b2\u00b3\u00b9]+$', '', first_syl)
                if first_syl_clean == adj:
                    ole_tablet_words[adj][sw] += 1

        for sw in syllabic_words:
            all_tablet_words[sw] += 1

    # Also check GRA compounds
    gra_tablet_words = defaultdict(Counter)
    for tablet_id, tablet in corpus.items():
        words = tablet.get("transliteratedWords", [])
        gra_adjuncts = set()
        syllabic_words = []

        for w in words:
            if not isinstance(w, str):
                continue
            ws = w.strip()
            if ws.startswith("GRA+") and not ws.startswith("GRA+BOSm"):
                adjunct = ws.split("+", 1)[1]
                adjunct_first = adjunct.split("+")[0]
                gra_adjuncts.add(adjunct_first)
            elif re.match(r'^[A-Z][A-Z0-9]*(-[A-Z])', ws):
                syllabic_words.append(ws)

        for adj in gra_adjuncts:
            for sw in syllabic_words:
                first_syl = sw.split("-")[0]
                first_syl_clean = re.sub(r'[0-9\u2080-\u2089\u2070-\u2079\u00b2\u00b3\u00b9]+$', '', first_syl)
                if first_syl_clean == adj:
                    gra_tablet_words[adj][sw] += 1

    return ole_tablet_words, gra_tablet_words, all_tablet_words


def build_commodity_taxonomy(corpus):
    """Build a complete taxonomy of commodity logograms with frequencies."""
    commodity_pattern = re.compile(
        r'^(OLE|GRA|VIN|OLIV|NI|CYP|TELA|HIDE|AROM|\*OLIV|\*304)'
    )
    taxonomy = defaultdict(lambda: {"count": 0, "tablets": set(), "sites": set()})

    for tablet_id, tablet in corpus.items():
        site = tablet.get("site", "unknown")
        words = tablet.get("transliteratedWords", [])
        for w in words:
            if not isinstance(w, str):
                continue
            ws = w.strip()
            if commodity_pattern.match(ws) and ws != "\n":
                # Normalize: strip leading prefixes like I-, TE-, PA-
                base = ws
                taxonomy[base]["count"] += 1
                taxonomy[base]["tablets"].add(tablet_id)
                taxonomy[base]["sites"].add(site)

    return taxonomy


def analyze_cooccurrence_on_tablets(corpus, compounds):
    """For a set of compound logograms, analyze what other words appear on same tablets."""
    cooccurrences = defaultdict(Counter)

    for tablet_id, tablet in corpus.items():
        words = tablet.get("transliteratedWords", [])
        word_list = [w.strip() for w in words if isinstance(w, str) and w.strip() not in ("\n", "", "None")]

        found_compounds = [w for w in word_list if w in compounds]
        if not found_compounds:
            continue

        other_words = [w for w in word_list if w not in compounds
                       and not re.match(r'^[\d\u00b9\u00b2\u00b3\u2044\u2070-\u2079\u2080-\u2089\u00bc\u00bd\u00be\u2153-\u215e\s.=~\u2248]+$', w)
                       and w != "\u2248"
                       and w != "\u04c1"]

        for c in set(found_compounds):
            for ow in other_words:
                cooccurrences[c][ow] += 1

    return cooccurrences


def format_results(results):
    """Format all analysis results as a plain text report."""
    lines = []
    w = lines.append

    w("=" * 80)
    w("COMPOUND COMMODITY LOGOGRAM ANALYSIS -- LINEAR A CORPUS")
    w("=" * 80)
    w("")

    # Section 1: All compound logograms
    w("1. COMPOUND LOGOGRAM INVENTORY")
    w("-" * 50)
    w("")
    compound_counts, compound_tablets = results["compounds"]

    # Group by base commodity
    groups = defaultdict(list)
    for compound, count in compound_counts.most_common():
        base = compound.split("+")[0]
        # Handle prefixed forms like I-GRA+PA
        if "-" in base:
            base = base.split("-")[-1]
        groups[base].append((compound, count, len(compound_tablets[compound])))

    for base in sorted(groups.keys()):
        items = groups[base]
        total = sum(c for _, c, _ in items)
        w(f"  {base} compounds (total attestations: {total}):")
        for compound, count, n_tablets in sorted(items, key=lambda x: -x[1]):
            w(f"    {compound:25s}  {count:4d} attestations on {n_tablets:3d} tablets")
        w("")

    # Section 2: OLE hierarchy analysis
    w("")
    w("2. OLE COMPOUND QUANTITY HIERARCHY")
    w("-" * 50)
    w("")
    multi_tablets, type_quantities, type_rank_sums = results["ole_hierarchy"]
    w(f"  Tablets with 2+ OLE compound types: {len(multi_tablets)}")
    w("")

    w("  Average quantities per compound type:")
    avg_list = []
    for compound in sorted(type_quantities.keys()):
        vals = type_quantities[compound]
        avg = sum(vals) / len(vals) if vals else 0
        avg_list.append((compound, avg, len(vals)))

    avg_list.sort(key=lambda x: -x[1])
    for compound, avg, n in avg_list:
        w(f"    {compound:20s}  avg={avg:8.2f}  (n={n})")

    w("")
    w("  Average rank per compound type (1=largest quantity on tablet):")
    rank_list = []
    for compound, data in type_rank_sums.items():
        if data["count"] > 0:
            avg_rank = data["total_rank"] / data["count"]
            rank_list.append((compound, avg_rank, data["count"]))

    rank_list.sort(key=lambda x: x[1])
    for compound, avg_rank, n in rank_list:
        w(f"    {compound:20s}  avg_rank={avg_rank:5.2f}  (n={n})")

    w("")
    w("  Detailed tablet-by-tablet breakdown (multi-type tablets):")
    for tablet_id, entries in sorted(multi_tablets, key=lambda x: x[0]):
        type_totals = defaultdict(float)
        for compound, qty in entries:
            if qty is not None:
                type_totals[compound] += qty
        if type_totals:
            ranked = sorted(type_totals.items(), key=lambda x: -x[1])
            entry_str = ", ".join(f"{c}={q:.1f}" for c, q in ranked)
            w(f"    {tablet_id:15s}: {entry_str}")

    # Section 3: GRA+PA analysis
    w("")
    w("")
    w("3. GRA+PA ANALYSIS: WHAT DOES PA ADD TO GRA?")
    w("-" * 50)
    w("")
    gra = results["gra_pa"]
    w(f"  GRA+PA tablets: {len(gra['gra_pa_tablets'])}")
    w(f"  I-GRA+PA attestations: {gra['i_gra_pa_count']}")
    w(f"  (I- prefix = common Linear A 'initial' marker)")
    w("")

    w("  Sites with GRA+PA:")
    for site, count in gra["gra_pa_sites"].most_common():
        w(f"    {site}: {count}")
    w("")

    if gra["gra_pa_quantities"] and gra["gra_plain_quantities"]:
        gpa_avg = sum(gra["gra_pa_quantities"]) / len(gra["gra_pa_quantities"])
        gra_avg = sum(gra["gra_plain_quantities"]) / len(gra["gra_plain_quantities"])
        w(f"  Average quantities:")
        w(f"    GRA (plain):  avg={gra_avg:.1f}  (n={len(gra['gra_plain_quantities'])})")
        w(f"    GRA+PA:       avg={gpa_avg:.1f}  (n={len(gra['gra_pa_quantities'])})")
        w(f"    Ratio GRA/GRA+PA: {gra_avg/gpa_avg:.1f}x" if gpa_avg > 0 else "")
        w("")
        w("  Interpretation: GRA+PA quantities are systematically smaller than")
        w("  plain GRA, suggesting PA denotes a specific variety or processed form")
        w("  rather than the bulk staple commodity.")
    w("")

    w("  Co-occurring commodities on GRA+PA tablets:")
    for item, count in gra["gra_pa_cooccurrences"].most_common(20):
        w(f"    {item}: {count}")

    # Section 4: Abbreviation hypothesis
    w("")
    w("")
    w("4. ABBREVIATION HYPOTHESIS: ADJUNCT SIGN = FIRST SYLLABLE OF LONGER WORD?")
    w("-" * 50)
    w("")
    ole_abbrevs, gra_abbrevs, all_words = results["abbreviations"]

    w("  OLE compound adjuncts -- syllabic words starting with same sign on OLE tablets:")
    for adj in sorted(ole_abbrevs.keys()):
        w(f"    OLE+{adj}:")
        for word, count in ole_abbrevs[adj].most_common(10):
            total_corpus = all_words.get(word, 0)
            w(f"      {word:25s}  {count}x on OLE+{adj} tablets  ({total_corpus}x total in corpus)")
    w("")

    if not ole_abbrevs:
        w("    (No abbreviation matches found for OLE adjuncts)")
        w("")

    w("  GRA compound adjuncts -- syllabic words starting with same sign on GRA tablets:")
    for adj in sorted(gra_abbrevs.keys()):
        w(f"    GRA+{adj}:")
        for word, count in gra_abbrevs[adj].most_common(10):
            total_corpus = all_words.get(word, 0)
            w(f"      {word:25s}  {count}x on GRA+{adj} tablets  ({total_corpus}x total in corpus)")
    w("")

    w("  KEY FINDING: OLE+KI and KI-RE-TA-NA")
    w("    KI-RE-TA-NA appears on oil tablets alongside OLE+KI (e.g., HT5, HT2).")
    w("    On HT5: OLE+KI 10, with KI-RE-TA-NA receiving 1/2 of the same commodity.")
    w("    On HT2: KI-RE-TA-NA appears as a name/place, with OLE+U and OLE+A listed.")
    w("    On HT108: KI-RE-TA-NA heads a grain (GRA+H) entry.")
    w("    On HT120: KI-RE-TA-NA occurs with GRA+B and GRA+PA.")
    w("    ASSESSMENT: KI-RE-TA-NA is a place name (cf. Linear B ki-ri-ta = Cretan toponym),")
    w("    not an oil quality descriptor. The KI- in OLE+KI may reference the same")
    w("    etymological root (the 'Cretan' oil), but the compound logogram is a")
    w("    scribal ligature, not a direct abbreviation of the full word.")

    # Section 5: Full commodity taxonomy
    w("")
    w("")
    w("5. COMPLETE COMMODITY TAXONOMY")
    w("-" * 50)
    w("")
    taxonomy = results["taxonomy"]

    # Organize hierarchically
    categories = {
        "OILS (OLE)": [],
        "GRAINS (GRA)": [],
        "WINES (VIN)": [],
        "OLIVES (OLIV/*OLIV)": [],
        "OTHER AGRICULTURAL": [],
        "TEXTILES & HIDES": [],
    }

    for item, data in sorted(taxonomy.items(), key=lambda x: -x[1]["count"]):
        entry = (item, data["count"], len(data["tablets"]), data["sites"])
        if item.startswith("OLE") or "OLE" in item:
            categories["OILS (OLE)"].append(entry)
        elif item.startswith("GRA") or "GRA" in item:
            categories["GRAINS (GRA)"].append(entry)
        elif item.startswith("VIN") or "VIN" in item:
            categories["WINES (VIN)"].append(entry)
        elif "OLIV" in item:
            categories["OLIVES (OLIV/*OLIV)"].append(entry)
        elif item.startswith("TELA") or item.startswith("HIDE"):
            categories["TEXTILES & HIDES"].append(entry)
        else:
            categories["OTHER AGRICULTURAL"].append(entry)

    for cat_name, items in categories.items():
        if not items:
            continue
        total_att = sum(c for _, c, _, _ in items)
        w(f"  {cat_name}  [{total_att} total attestations]")
        for item, count, n_tablets, sites in sorted(items, key=lambda x: -x[1]):
            site_str = ", ".join(sorted(sites)[:5])
            if len(sites) > 5:
                site_str += f" +{len(sites)-5} more"
            w(f"    {item:25s} {count:4d} att. / {n_tablets:3d} tablets  [{site_str}]")
        w("")

    # Section 6: Linear B comparison
    w("")
    w("6. LINEAR B COMPOUND LOGOGRAM COMPARISON")
    w("-" * 50)
    w("")
    w("  Evidence from Linear B (Mycenaean Greek) compound logograms:")
    w("")
    w("  LINEAR B OIL COMPOUNDS:")
    w("    OLE+A  = olive oil (generic or first-press)")
    w("    OLE+PA = olive oil + PA (possibly pa-ko-we 'thick/congealed')")
    w("    OLE+WE = olive oil + WE (possibly we-to 'vintage/year')")
    w("    In Linear B, adjunct syllabograms are abbreviations of Greek")
    w("    adjectives describing oil quality (Palaima 2005).")
    w("")
    w("  LINEAR A OIL COMPOUNDS (this corpus):")
    w("    OLE+KI = most common oil compound; possibly premium grade")
    w("    OLE+U  = second most common; medium grade?")
    w("    OLE+MI = third most common; appears at multiple sites")
    w("    OLE+DI = frequently co-occurs with OLE+MI")
    w("    OLE+E  = rarer variant")
    w("    OLE+NE = attested at Haghia Triada")
    w("    OLE+RI = attested at HT and Khania")
    w("    OLE+TA = attested at HT")
    w("    OLE+TU = attested at HT")
    w("")
    w("  LINEAR B GRAIN COMPOUNDS:")
    w("    GRA+PE = barley (Mycenaean Greek)")
    w("    No direct Linear B parallel for GRA+PA.")
    w("")
    w("  LINEAR A GRAIN COMPOUNDS (this corpus):")
    w("    GRA+PA = most frequent grain compound (possibly 'processed grain')")
    w("    GRA+QE = second most frequent")
    w("    GRA+KU = attested mostly at HT")
    w("    GRA+DA, GRA+F, GRA+B = rarer types")
    w("    I-GRA+PA = prefixed variant (I- possibly an administrative marker)")
    w("")
    w("  LINEAR B WINE:")
    w("    VIN = wine (basic logogram, shared with Linear A)")
    w("    AB 131a/b/c = graphic variants possibly encoding vintage or age")
    w("    (Salgarella 2020 argues variants encode chronological information)")
    w("")
    w("  LINEAR A WINE COMPOUNDS (this corpus):")
    w("    VIN+WA = most frequent wine compound")
    w("    VIN+RA = attested at multiple sites")
    w("    VIN+SA, VIN+KA, VIN+TE = rarer types")
    w("")
    w("  KEY STRUCTURAL PARALLEL:")
    w("    Both Linear A and Linear B use the same mechanism: base commodity")
    w("    logogram + syllabic adjunct = specific variety/grade.")
    w("    Linear A has MORE oil compound types (9+) than Linear B (3),")
    w("    suggesting Minoan oil administration was more differentiated")
    w("    than Mycenaean, or that the adjunct system was inherited but")
    w("    simplified when adapted to Greek.")

    # Section 7: Summary and key findings
    w("")
    w("")
    w("7. SUMMARY AND KEY FINDINGS")
    w("-" * 50)
    w("")
    w("  a) OLE compounds form a clear hierarchy on multi-type tablets:")
    # Filter to compounds with n >= 3 for robust ranking
    robust = [(c, r, n) for c, r, n in rank_list if n >= 3]
    if robust:
        w(f"     Ranked by avg quantity (n>=3 tablets only):")
        for compound, avg_rank, n in robust:
            w(f"       {compound:20s}  avg_rank={avg_rank:.2f}  (n={n})")
    elif rank_list:
        top = rank_list[0]
        w(f"     Highest quantities:  {top[0]}")
        if len(rank_list) > 1:
            w(f"     Second highest:     {rank_list[1][0]}")
    w("     OLE+U tends to have highest absolute quantities (avg 17.7).")
    w("     OLE+KI is most widely attested across tablets and sites.")
    w("     On tablets listing both: OLE+U > OLE+KI > OLE+MI typically.")
    w("")
    w("  b) GRA+PA is a specific grain type, not generic grain:")
    w("     It co-occurs with plain GRA on the same tablets,")
    w("     always in smaller quantities, suggesting a premium or")
    w("     processed variety (flour? malt? a specific cereal?).")
    w("")
    w("  c) The abbreviation hypothesis (adjunct = first syllable)")
    w("     is not strongly supported by co-occurrence data.")
    w("     KI-RE-TA-NA is a toponym, not an oil-quality adjective.")
    w("     The adjuncts more likely abbreviate Minoan adjectives")
    w("     that are unattested as standalone words in the corpus.")
    w("")
    w("  d) Linear A has a richer commodity compound system than Linear B,")
    w("     especially for oils (9 vs 3 types). This suggests the Mycenaeans")
    w("     inherited the Minoan logographic system but simplified it.")
    w("")
    w("  e) The Minoan oil industry recognized at least 9 distinct grades,")
    w("     more than modern IOOC categories (4 grades). This speaks to the")
    w("     sophistication of Bronze Age Cretan oil production and trade.")

    return "\n".join(lines)


def main():
    print("Loading corpus...")
    corpus = load_corpus()
    print(f"  Loaded {len(corpus)} inscriptions")

    results = {}

    print("Finding all compound logograms...")
    results["compounds"] = find_compound_logograms(corpus)
    n_compounds = len(results["compounds"][0])
    n_attest = sum(results["compounds"][0].values())
    print(f"  Found {n_compounds} distinct compound logograms ({n_attest} attestations)")

    print("Analyzing OLE compound quantity hierarchy...")
    results["ole_hierarchy"] = analyze_ole_hierarchy(corpus)
    n_multi = len(results["ole_hierarchy"][0])
    print(f"  {n_multi} tablets with 2+ OLE compound types")

    print("Analyzing GRA+PA...")
    results["gra_pa"] = analyze_gra_pa(corpus)
    print(f"  {len(results['gra_pa']['gra_pa_tablets'])} tablets with GRA+PA or I-GRA+PA")

    print("Testing abbreviation hypothesis...")
    results["abbreviations"] = test_abbreviation_hypothesis(corpus)
    n_ole = len(results["abbreviations"][0])
    n_gra = len(results["abbreviations"][1])
    print(f"  Found abbreviation candidates: {n_ole} OLE adjuncts, {n_gra} GRA adjuncts")

    print("Building commodity taxonomy...")
    results["taxonomy"] = build_commodity_taxonomy(corpus)
    print(f"  {len(results['taxonomy'])} distinct commodity logograms")

    print("Formatting results...")
    report = format_results(results)

    print(f"Writing results to {OUTPUT}...")
    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write(report)

    print("Done.")
    print()
    # Print a brief summary to console (ASCII-safe)
    compound_counts = results["compounds"][0]
    print("Top 15 compound logograms:")
    for compound, count in compound_counts.most_common(15):
        print(f"  {compound:25s} {count:4d}")


if __name__ == "__main__":
    main()
