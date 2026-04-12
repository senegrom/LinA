"""
Approaches A+F: Structural Parsing + Network Analysis

Parses all tablets into header/entry/total structure, verifies KU-RO
arithmetic, builds word co-occurrence network, and runs community detection.
"""
import json
import re
from collections import Counter, defaultdict

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"

LOGOGRAMS = {
    "GRA", "OLE", "VIN", "NI", "CYP", "OLIV", "VIR", "OVIS", "CAP", "BOS",
    "SUS", "TELA", "GAL", "AROM", "HIDE", "VAS", "CAPm", "BOSm",
}

def load_corpus():
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)

def is_number(token):
    """Check if token is a number (integer or fraction)."""
    t = token.strip()
    if not t:
        return False
    # Pure digits
    if re.match(r'^\d+$', t):
        return True
    # Fractions like ¹⁄₂, ³⁄₄, etc.
    if re.match(r'^[¹²³⁴⁵⁶⁷⁸⁹⁰⁄₁₂₃₄₅₆₇₈₉₀]+$', t):
        return True
    # Mixed like "3 ¹⁄₂"
    return False

def is_logogram(token):
    """Check if token contains a logogram."""
    parts = re.split(r'[+\-]', token)
    for p in parts:
        p = p.strip()
        if p in LOGOGRAMS or p.startswith("*") and not re.match(r'^\*\d+$', p):
            return True
        if any(p.startswith(l) for l in LOGOGRAMS):
            return True
    return False

def parse_number(token):
    """Try to parse a number token into a float."""
    t = token.strip()
    # Simple integer
    m = re.match(r'^(\d+)$', t)
    if m:
        return float(m.group(1))
    return None

def parse_tablet(insc):
    """Parse a tablet into structured entries."""
    words = insc.get("transliteratedWords", [])
    lines = []
    current_line = []
    for w in words:
        if w == "\n":
            if current_line:
                lines.append(current_line)
            current_line = []
        else:
            current_line.append(w)
    if current_line:
        lines.append(current_line)

    entries = []
    has_kuro = False
    kuro_value = None
    has_kiro = False
    kiro_value = None
    has_po_to_kuro = False
    po_to_kuro_value = None

    for line in lines:
        line_text = " ".join(line)
        line_norm = line_text.replace("₂", "2").replace("₃", "3").upper()

        # Check for KU-RO (total)
        if "KU-RO" in line_norm and "PO-TO-KU-RO" not in line_norm:
            has_kuro = True
            # Try to extract the number after KU-RO
            for i, tok in enumerate(line):
                tn = tok.replace("₂", "2").replace("₃", "3").upper()
                if "KU-RO" in tn:
                    # Look for number after
                    for j in range(i + 1, min(i + 3, len(line))):
                        n = parse_number(line[j])
                        if n is not None:
                            kuro_value = n
                            break
                    # Also check if number is in the same token
                    m = re.search(r'KU-RO\s+(\d+)', line_text, re.IGNORECASE)
                    if m:
                        kuro_value = float(m.group(1))

        if "PO-TO-KU-RO" in line_norm:
            has_po_to_kuro = True
            m = re.search(r'PO-TO-KU-RO\s+(\d+)', line_text, re.IGNORECASE)
            if m:
                po_to_kuro_value = float(m.group(1))

        if "KI-RO" in line_norm and "KU" not in line_norm.replace("KI-RO", ""):
            has_kiro = True

        # Extract entry: look for name + logogram + number pattern
        names_in_line = []
        numbers_in_line = []
        logograms_in_line = []

        for tok in line:
            if is_number(tok):
                n = parse_number(tok)
                if n is not None:
                    numbers_in_line.append(n)
            elif is_logogram(tok) or any(tok.startswith(l) for l in LOGOGRAMS):
                logograms_in_line.append(tok)
            elif tok not in ("𐄁", "𐝫", "—", "None", "/", ""):
                tn = tok.replace("₂", "2").replace("₃", "3").upper()
                if tn not in ("KU-RO", "PO-TO-KU-RO", "KI-RO"):
                    names_in_line.append(tok)

        entries.append({
            "names": names_in_line,
            "logograms": logograms_in_line,
            "numbers": numbers_in_line,
        })

    return {
        "entries": entries,
        "has_kuro": has_kuro,
        "kuro_value": kuro_value,
        "has_kiro": has_kiro,
        "has_po_to_kuro": has_po_to_kuro,
        "po_to_kuro_value": po_to_kuro_value,
    }

def verify_arithmetic(parsed):
    """Check if entry numbers sum to KU-RO total."""
    if not parsed["has_kuro"] or parsed["kuro_value"] is None:
        return None

    # Sum all numbers from non-total entries
    all_numbers = []
    for entry in parsed["entries"]:
        all_numbers.extend(entry["numbers"])

    if not all_numbers:
        return None

    total = sum(all_numbers)
    kuro = parsed["kuro_value"]

    # The kuro value itself is in the list, so subtract it
    if kuro in all_numbers:
        total_without_kuro = total - kuro
    else:
        total_without_kuro = total

    return {
        "kuro": kuro,
        "sum_entries": total_without_kuro,
        "matches": abs(total_without_kuro - kuro) < 0.5,
        "difference": total_without_kuro - kuro,
    }

def build_cooccurrence_network(data):
    """Build word co-occurrence network from tablets."""
    # Extract syllabographic words from each tablet
    tablet_words = {}
    for name, insc in data.items():
        support = insc.get("support", "")
        if support not in ("Tablet", ""):
            continue
        words = insc.get("transliteratedWords", [])
        syl_words = set()
        for w in words:
            if w == "\n" or not w.strip():
                continue
            if is_number(w) or w in ("𐄁", "𐝫", "—", "None"):
                continue
            if is_logogram(w):
                continue
            # Must have at least 2 syllables to be interesting
            if "-" in w:
                syl_words.add(w)
        if len(syl_words) >= 2:
            tablet_words[name] = syl_words

    # Build co-occurrence counts
    cooc = Counter()
    word_freq = Counter()
    for name, words in tablet_words.items():
        word_list = sorted(words)
        for w in word_list:
            word_freq[w] += 1
        for i in range(len(word_list)):
            for j in range(i + 1, len(word_list)):
                pair = (word_list[i], word_list[j])
                cooc[pair] += 1

    return cooc, word_freq, tablet_words

def find_communities(cooc, word_freq, min_freq=3):
    """Simple community detection by connected components with thresholding."""
    # Keep only words with min_freq occurrences
    frequent = {w for w, c in word_freq.items() if c >= min_freq}

    # Build adjacency list for frequent words
    adj = defaultdict(set)
    edge_weights = {}
    for (w1, w2), count in cooc.items():
        if w1 in frequent and w2 in frequent and count >= 2:
            adj[w1].add(w2)
            adj[w2].add(w1)
            edge_weights[(w1, w2)] = count

    # Find connected components (simple BFS)
    visited = set()
    communities = []
    for word in frequent:
        if word not in visited and word in adj:
            # BFS
            component = set()
            queue = [word]
            while queue:
                current = queue.pop(0)
                if current in visited:
                    continue
                visited.add(current)
                component.add(current)
                for neighbor in adj[current]:
                    if neighbor not in visited:
                        queue.append(neighbor)
            if len(component) >= 2:
                communities.append(component)

    return communities, adj, edge_weights

def classify_words_by_position(data):
    """Classify words by their structural position in tablets."""
    header_words = Counter()  # Words in header position (first line, no number)
    entry_words = Counter()   # Words before a logogram+number
    total_markers = Counter() # Words in total lines

    for name, insc in data.items():
        words = insc.get("transliteratedWords", [])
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

        for li, line in enumerate(lines):
            line_text = " ".join(line)
            line_norm = line_text.replace("₂", "2").replace("₃", "3").upper()

            if "KU-RO" in line_norm or "PO-TO-KU-RO" in line_norm:
                for tok in line:
                    if "-" in tok and not is_number(tok) and not is_logogram(tok):
                        total_markers[tok] += 1
            elif li == 0:
                # First line = potential header
                for tok in line:
                    if "-" in tok and not is_number(tok) and not is_logogram(tok):
                        header_words[tok] += 1
            else:
                for tok in line:
                    if "-" in tok and not is_number(tok) and not is_logogram(tok):
                        entry_words[tok] += 1

    return header_words, entry_words, total_markers

def cross_site_words(data):
    """Find words that appear at multiple sites."""
    word_sites = defaultdict(set)
    for name, insc in data.items():
        site = insc.get("site", "unknown")
        words = insc.get("transliteratedWords", [])
        for w in words:
            if w == "\n" or not w.strip() or is_number(w):
                continue
            if w in ("𐄁", "𐝫", "—", "None"):
                continue
            if "-" in w:  # Multi-syllable = interesting
                word_sites[w].add(site)
    return word_sites

def main():
    data = load_corpus()

    output = []
    output.append("=" * 80)
    output.append("APPROACHES A+F: STRUCTURAL PARSING + NETWORK ANALYSIS")
    output.append("=" * 80)

    # ── APPROACH A: STRUCTURAL PARSING ──
    output.append("\n" + "=" * 80)
    output.append("A. STRUCTURAL PARSING OF TABLETS")
    output.append("=" * 80)

    tablets_only = {k: v for k, v in data.items() if v.get("support") == "Tablet"}
    output.append(f"\nTotal tablets: {len(tablets_only)}")

    kuro_tablets = []
    kiro_tablets = []
    potokuro_tablets = []

    for name, insc in sorted(tablets_only.items()):
        parsed = parse_tablet(insc)
        if parsed["has_kuro"]:
            kuro_tablets.append((name, insc, parsed))
        if parsed["has_kiro"]:
            kiro_tablets.append((name, insc, parsed))
        if parsed["has_po_to_kuro"]:
            potokuro_tablets.append((name, insc, parsed))

    output.append(f"Tablets with KU-RO (total):      {len(kuro_tablets)}")
    output.append(f"Tablets with KI-RO (deficit?):   {len(kiro_tablets)}")
    output.append(f"Tablets with PO-TO-KU-RO:        {len(potokuro_tablets)}")

    # Arithmetic verification
    output.append(f"\n{'─' * 60}")
    output.append("ARITHMETIC VERIFICATION (KU-RO tablets)")
    output.append(f"{'─' * 60}")

    verified = 0
    failed = 0
    unverifiable = 0

    for name, insc, parsed in kuro_tablets:
        result = verify_arithmetic(parsed)
        if result is None:
            unverifiable += 1
            continue
        if result["matches"]:
            verified += 1
        else:
            failed += 1
            if abs(result["difference"]) > 1:
                output.append(f"\n  {name}: KU-RO = {result['kuro']:.0f}, "
                            f"sum = {result['sum_entries']:.0f}, "
                            f"diff = {result['difference']:+.0f}")

    output.append(f"\n  Verified (sums match):  {verified}")
    output.append(f"  Failed (sums differ):   {failed}")
    output.append(f"  Unverifiable:           {unverifiable}")

    # ── WORD CLASSIFICATION BY POSITION ──
    output.append(f"\n{'=' * 80}")
    output.append("WORD CLASSIFICATION BY STRUCTURAL POSITION")
    output.append("=" * 80)

    header_words, entry_words, total_markers = classify_words_by_position(data)

    output.append(f"\nTop 20 HEADER words (appear in first line, likely place names / transaction types):")
    for w, c in header_words.most_common(20):
        also_entry = entry_words.get(w, 0)
        ratio = c / (c + also_entry) if (c + also_entry) > 0 else 0
        label = "← HEADER-DOMINANT" if ratio > 0.6 else ""
        output.append(f"  {w:25s} header={c:3d}  entry={also_entry:3d}  {label}")

    output.append(f"\nTop 20 ENTRY words (appear in data lines, likely personal names):")
    for w, c in entry_words.most_common(20):
        also_header = header_words.get(w, 0)
        ratio = c / (c + also_header) if (c + also_header) > 0 else 0
        label = "← ENTRY-DOMINANT" if ratio > 0.6 else ""
        output.append(f"  {w:25s} entry={c:3d}  header={also_header:3d}  {label}")

    # ── CROSS-SITE WORDS ──
    output.append(f"\n{'=' * 80}")
    output.append("CROSS-SITE WORDS (appear at 2+ sites — likely place names or widespread terms)")
    output.append("=" * 80)

    word_sites = cross_site_words(data)
    multi_site = {w: sites for w, sites in word_sites.items() if len(sites) >= 2}

    output.append(f"\nWords appearing at 2+ sites: {len(multi_site)}")
    output.append(f"\nTop cross-site words:")
    for w, sites in sorted(multi_site.items(), key=lambda x: -len(x[1]))[:30]:
        output.append(f"  {w:25s} {len(sites)} sites: {', '.join(sorted(sites))}")

    # ── APPROACH F: NETWORK ANALYSIS ──
    output.append(f"\n{'=' * 80}")
    output.append("F. WORD CO-OCCURRENCE NETWORK")
    output.append("=" * 80)

    cooc, word_freq, tablet_words = build_cooccurrence_network(data)

    output.append(f"\nTablets with 2+ syllabographic words: {len(tablet_words)}")
    output.append(f"Unique multi-syllable words: {len(word_freq)}")
    output.append(f"Co-occurrence pairs: {len(cooc)}")

    output.append(f"\nTop 30 co-occurring word pairs:")
    output.append(f"{'Word 1':25s} {'Word 2':25s} {'Co-occ':>8}")
    output.append(f"{'─'*25} {'─'*25} {'─'*8}")
    for (w1, w2), count in cooc.most_common(30):
        output.append(f"{w1:25s} {w2:25s} {count:>8}")

    # Community detection
    communities, adj, edge_weights = find_communities(cooc, word_freq, min_freq=3)
    output.append(f"\n{'─' * 60}")
    output.append(f"WORD COMMUNITIES (connected components, min freq=3, min co-occ=2)")
    output.append(f"{'─' * 60}")
    output.append(f"\nCommunities found: {len(communities)}")

    for i, community in enumerate(sorted(communities, key=len, reverse=True)[:10]):
        output.append(f"\n  Community {i+1} ({len(community)} words):")
        for w in sorted(community, key=lambda x: -word_freq[x]):
            output.append(f"    {w:30s} (freq={word_freq[w]})")

    # Hub words (highest degree in network)
    output.append(f"\n{'─' * 60}")
    output.append(f"HUB WORDS (most connections — likely place names or common terms)")
    output.append(f"{'─' * 60}")

    degrees = {w: len(neighbors) for w, neighbors in adj.items()}
    output.append(f"\nTop 20 hub words:")
    for w, deg in sorted(degrees.items(), key=lambda x: -x[1])[:20]:
        output.append(f"  {w:30s} connections={deg:3d}  freq={word_freq[w]:3d}")

    result = "\n".join(output)
    with open("E:/OneDrive/Coding/LinA/analysis/af_results.txt", "w", encoding="utf-8") as f:
        f.write(result)
    print(f"Done. {len(tablets_only)} tablets parsed, {len(communities)} communities found. Results in af_results.txt")

if __name__ == "__main__":
    main()
