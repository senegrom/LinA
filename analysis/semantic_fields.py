"""
Semantic Field Mapping of Linear A Vocabulary via Commodity Co-occurrence

Clusters all syllabographic words by which commodity logograms they appear
with on the same tablet. Words that always appear with GRA are likely
grain-related vocabulary; words always with OLE are oil-related; words that
appear with many commodities are likely administrative terms or personal names.

Commodity logograms searched (with variants):
  GRA  - grain (incl. GRA+QE, GRA+L2, GRA+L4+L4, GRA+KU, GRA+PA, GRA+A, etc.)
  OLE  - olive oil (incl. OLE+U, OLE+A, OLE+E, OLE+KI, OLE+MI, OLE+DI, etc.)
  VIN  - wine (incl. VIN+WA, PU-VIN, VIN+A, VIN+U)
  NI   - figs
  CYP  - cyperus
  OLIV - olives
  VIR  - person/man (incl. VIR+KA, VIR+[?], VIR+*313a, etc.)
  CAP  - goat (incl. CAPm+KU)
  AU   - pig (SUS equivalent in this corpus)
  *23M - bull (BOS equivalent in this corpus)
  TELA - textile/cloth (incl. TELA+KU, TELA+*312)
  HIDE - hide/leather (incl. HIDE+L, HIDE+SA+L, HIDE+SA+B, HIDE+B, etc.)
  WA   - cloth (translated as "cloth" in the corpus)

Methodology:
  For each tablet, collect all commodity logograms and all syllabographic words.
  Build a co-occurrence matrix: word x commodity -> count of tablets where both appear.
  Classify words by their commodity specificity and build semantic field maps.

Output: E:/OneDrive/Coding/LinA/analysis/semantic_fields_results.txt
"""
import json
import re
from collections import defaultdict, Counter

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUTPUT = "E:/OneDrive/Coding/LinA/analysis/semantic_fields_results.txt"

# ============================================================================
# Commodity logogram families
# Each key is the semantic commodity name; value is a set of logogram tokens
# that represent it (including compound/ligature forms).
# ============================================================================
COMMODITY_FAMILIES = {
    "GRA": {"GRA"},         # grain -- prefixes matched separately
    "OLE": {"OLE"},         # olive oil -- prefixes matched separately
    "VIN": {"VIN"},         # wine -- prefixes matched separately
    "NI": {"NI"},           # figs
    "CYP": {"CYP"},        # cyperus
    "OLIV": {"OLIV"},       # olives
    "VIR": {"VIR"},         # person/man
    "CAP": {"CAP"},         # goat
    "AU": {"AU"},           # pig (SUS)
    "*23M": {"*23M"},       # bull (BOS)
    "TELA": {"TELA"},       # textile
    "HIDE": {"HIDE"},       # hide/leather
}

# Display labels for semantic fields
FIELD_LABELS = {
    "GRA": "THE GRAIN WORLD",
    "OLE": "THE OIL WORLD",
    "VIN": "THE WINE WORLD",
    "NI": "THE FIG WORLD",
    "CYP": "THE CYPERUS WORLD",
    "OLIV": "THE OLIVE WORLD",
    "VIR": "THE PERSONNEL WORLD",
    "CAP": "THE GOAT/CAPRINE WORLD",
    "AU": "THE PIG/SWINE WORLD",
    "*23M": "THE CATTLE WORLD",
    "TELA": "THE TEXTILE WORLD",
    "HIDE": "THE HIDE/LEATHER WORLD",
}

# Grouped semantic super-fields for the final map
LIVESTOCK_COMMODITIES = {"CAP", "AU", "*23M"}

# Fractions -- unicode vulgar fractions and related
FRACTION_RE = re.compile(
    r"^[\d]+$"
    r"|^[0-9]*\s*[\u00BC-\u00BE\u2150-\u215E\u2189]$"
    r"|^\d+\s+[\u00BC-\u00BE\u2150-\u215E\u2189]$"
    r"|^[\u00BC-\u00BE\u2150-\u215E\u2189]+$"
)

# Known administrative logograms / non-commodity signs
ADMIN_TOKENS = {
    "KI-RO", "KU-RO",  # "owed", "total"
}

# Single-syllable tokens that are also commodity logograms -- must not be
# treated as syllabographic words.
SINGLE_LOGO = {"NI", "AU", "SI", "WA", "QI", "KI"}


def load_corpus():
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)


def is_number(token):
    """Check if a token represents a numeric value."""
    if not token or token == "\n":
        return False
    t = token.strip()
    if re.match(r"^\d+$", t):
        return True
    if FRACTION_RE.match(t):
        return True
    # Special damage/uncertain numbers
    if t.startswith("\u2248"):  # approximately
        return True
    return False


def parse_number(token):
    """Try to extract a numeric value from a token. Returns float or None."""
    if not token:
        return None
    t = token.strip()
    m = re.match(r"^(\d+)$", t)
    if m:
        return float(m.group(1))
    # Handle Unicode fractions approximately
    frac_map = {
        '\u00BC': 0.25, '\u00BD': 0.5, '\u00BE': 0.75,
        '\u2150': 0.143, '\u2151': 0.111, '\u2152': 0.1,
        '\u2153': 0.333, '\u2154': 0.667, '\u2155': 0.2,
        '\u2156': 0.4, '\u2157': 0.6, '\u2158': 0.8,
        '\u2159': 0.167, '\u215A': 0.833, '\u215B': 0.125,
        '\u215C': 0.375, '\u215D': 0.625, '\u215E': 0.875,
    }
    for ch, val in frac_map.items():
        if ch in t:
            # integer + fraction
            prefix = t.replace(ch, "").strip()
            base = float(prefix) if prefix and prefix.isdigit() else 0.0
            return base + val
    return None


def classify_token(token):
    """Classify a transliterated token.

    Returns one of:
      'commodity:<NAME>' -- a commodity logogram (may be compound)
      'number'           -- a numeric value
      'syllabographic'   -- a syllabographic word (potential vocabulary)
      'admin'            -- known administrative term (KI-RO, KU-RO)
      'separator'        -- word separator sign
      'newline'          -- line break
      'other'            -- anything else (damage markers, unknowns, etc.)
    """
    if not token:
        return "other"
    t = token.strip()
    if not t:
        return "other"
    if t == "\n":
        return "newline"

    # Word separator
    if t == "\u2014" or t == "\u2015" or t == "\u2500" or t == "|":
        return "separator"
    # The Linear A word separator sign
    if t == "\U00010D01":
        return "separator"

    # Check for commodity logogram (including compound forms)
    commodity = identify_commodity(t)
    if commodity:
        return f"commodity:{commodity}"

    # Numbers
    if is_number(t):
        return "number"

    # Administrative tokens
    if t in ADMIN_TOKENS:
        return "admin"

    # Syllabographic word: letters with hyphens, allowing subscript digits
    clean = t.replace("\u2082", "2").replace("\u2083", "3")
    if re.match(r"^[A-Z][A-Z0-9]*(-[A-Z*][A-Z0-9]*)*$", clean):
        # Exclude if it is a starred sign like *304
        if clean.startswith("*") and re.match(r"^\*\d+", clean):
            return "other"
        return "syllabographic"

    # Starred signs
    if re.match(r"^\*\d+", t):
        return "other"

    # Damage marker
    if "\U00010DAB" in t or t == "\U00010DAB":
        return "other"

    return "other"


def identify_commodity(token):
    """If the token is a commodity logogram (possibly compound), return
    the commodity family name. Otherwise return None."""
    t = token.strip()
    if not t:
        return None

    # Direct matches and prefix matches for commodity families
    # Order matters: check longer prefixes first to avoid false positives.

    # OLIV before OLE (OLIV starts with OL, OLE starts with OLE)
    if t == "OLIV" or t.startswith("OLIV+") or t.startswith("OLIV-"):
        return "OLIV"

    # OLE and variants: OLE, OLE+U, OLE+A, OLE+E, OLE+KI, etc.
    if t == "OLE" or t.startswith("OLE+") or t.startswith("OLE-"):
        return "OLE"

    # GRA and variants: GRA, GRA+QE, GRA+L2, GRA+L4+L4, GRA+KU, etc.
    if t == "GRA" or t.startswith("GRA+") or t.startswith("GRA-"):
        return "GRA"

    # VIN and variants: VIN, VIN+WA, VIN+A, PU-VIN, VIR+KA-VIN
    if t == "VIN" or t.startswith("VIN+") or t.startswith("VIN-"):
        return "VIN"
    if t == "PU-VIN":
        return "VIN"
    # VIR+KA-VIN contains VIN but is primarily a VIR+personnel compound
    # We'll treat it as VIR primarily, but note it also connects to VIN

    # VIR and variants: VIR, VIR+KA, VIR+[?], VIR+*313a, etc.
    if t == "VIR" or t.startswith("VIR+") or t.startswith("VIR-"):
        return "VIR"

    # NI (figs) -- single syllable, must be exact match
    if t == "NI":
        return "NI"

    # CYP and variants
    if t == "CYP" or t.startswith("CYP+") or t.startswith("CYP-"):
        return "CYP"

    # CAP and variants: CAP, CAPm+KU
    if t == "CAP" or t.startswith("CAP+") or t.startswith("CAPm"):
        return "CAP"

    # AU (pig/SUS) -- exact match only
    if t == "AU":
        return "AU"

    # *23M (bull/BOS)
    if t == "*23M":
        return "*23M"

    # TELA and variants: TELA, TELA+KU, TELA+*312
    if t == "TELA" or t.startswith("TELA+") or t.startswith("TELA-"):
        return "TELA"

    # HIDE and variants: HIDE, HIDE+L, HIDE+SA+L, HIDE+SA+B, HIDE+B, etc.
    if t == "HIDE" or t.startswith("HIDE+") or t.startswith("HIDE-"):
        return "HIDE"

    # FIC (figs -- alternate notation, rare)
    if t == "FIC" or t.startswith("FIC+"):
        return "NI"  # map to figs

    # LANA (wool -- related to textiles)
    if t == "LANA" or t.startswith("LANA+"):
        return "TELA"  # map to textile world

    # WA as cloth -- but WA is also a common syllable, so we cannot
    # automatically classify it as a commodity from transliteration alone.
    # The translatedWords would say "cloth", but we work from transliteratedWords.
    # Skip WA as commodity to avoid false positives.

    return None


def build_tablet_profiles(data):
    """For each tablet, extract the set of commodities and syllabographic words.

    Returns:
      tablets: dict of tablet_name -> {
        'commodities': set of commodity family names,
        'words': list of syllabographic words,
        'word_number_pairs': list of (word, number_or_None) pairs,
        'site': str,
        'support': str,
      }
    """
    tablets = {}
    for name, insc in data.items():
        tokens = insc.get("transliteratedWords", [])
        site = insc.get("site", "")
        support = insc.get("support", "")

        commodities = set()
        words = []
        word_number_pairs = []

        # Also scan translated words for commodities expressed as English
        # (like "cloth" -> WA, "pig" -> AU, "bull" -> *23M, "sheep" -> QI)
        translated = insc.get("translatedWords", [])
        translation_commodities = set()
        for tw in translated:
            tw_lower = tw.strip().lower() if tw else ""
            if tw_lower == "grain":
                translation_commodities.add("GRA")
            elif tw_lower in ("olive oil",):
                translation_commodities.add("OLE")
            elif tw_lower == "wine":
                translation_commodities.add("VIN")
            elif tw_lower == "figs":
                translation_commodities.add("NI")
            elif tw_lower == "cyperus":
                translation_commodities.add("CYP")
            elif tw_lower == "olives":
                translation_commodities.add("OLIV")
            elif tw_lower == "cloth":
                translation_commodities.add("TELA")
            elif tw_lower in ("pig",):
                translation_commodities.add("AU")
            elif tw_lower in ("bull", "ox", "cattle"):
                translation_commodities.add("*23M")
            elif tw_lower in ("goat",):
                translation_commodities.add("CAP")
            elif tw_lower in ("sheep",):
                # sheep doesn't map to our standard commodities well;
                # we don't have a specific OVIS logogram in this corpus,
                # but we should note it.  QI = sheep sign.
                pass

        # Walk transliterated tokens
        clean_tokens = [t for t in tokens if t and t.strip()]
        for i, tok in enumerate(clean_tokens):
            cls = classify_token(tok)

            if cls.startswith("commodity:"):
                comm = cls.split(":", 1)[1]
                commodities.add(comm)

            elif cls == "syllabographic":
                words.append(tok.strip())
                # Check if next non-newline token is a number
                num_val = None
                for j in range(i + 1, min(i + 3, len(clean_tokens))):
                    next_tok = clean_tokens[j].strip()
                    if next_tok == "\n":
                        continue
                    if is_number(next_tok):
                        num_val = parse_number(next_tok)
                    break
                word_number_pairs.append((tok.strip(), num_val))

        # Merge translation-derived commodities
        commodities.update(translation_commodities)

        tablets[name] = {
            "commodities": commodities,
            "words": words,
            "word_number_pairs": word_number_pairs,
            "site": site,
            "support": support,
        }

    return tablets


def build_cooccurrence(tablets):
    """Build the word-commodity co-occurrence matrix.

    Returns:
      cooccur: dict of word -> Counter(commodity -> count_of_tablets)
      word_tablets: dict of word -> set of tablet names where word appears
      commodity_tablets: dict of commodity -> set of tablet names
    """
    cooccur = defaultdict(Counter)
    word_tablets = defaultdict(set)
    commodity_tablets = defaultdict(set)

    for tname, tdata in tablets.items():
        comms = tdata["commodities"]
        for c in comms:
            commodity_tablets[c].add(tname)

        for w in set(tdata["words"]):  # deduplicate within tablet
            word_tablets[w].add(tname)
            for c in comms:
                cooccur[w][c] += 1

    return cooccur, word_tablets, commodity_tablets


def classify_words(cooccur, word_tablets, tablets):
    """Classify each word by commodity specificity.

    Returns dict of word -> {
      'primary_commodity': str or None,
      'num_commodities': int,
      'commodity_profile': Counter,
      'classification': 'COMMODITY-SPECIFIC' | 'MULTI-COMMODITY' | 'PERSONAL-NAME' | 'NO-COMMODITY'
      'total_occurrences': int,
      'avg_number': float or None,
      'max_number': float or None,
    }
    """
    results = {}

    # Gather number info per word across all tablets
    word_numbers = defaultdict(list)
    for tname, tdata in tablets.items():
        for w, num in tdata["word_number_pairs"]:
            if num is not None:
                word_numbers[w].append(num)

    for word, profile in cooccur.items():
        total_tablets = len(word_tablets[word])
        num_commodities = len(profile)

        # Primary commodity: the one with highest co-occurrence count
        primary = profile.most_common(1)[0][0] if profile else None

        # Number statistics
        nums = word_numbers.get(word, [])
        avg_num = sum(nums) / len(nums) if nums else None
        max_num = max(nums) if nums else None

        # Classification
        if num_commodities == 0:
            classification = "NO-COMMODITY"
        elif num_commodities <= 2:
            # Check if it's a personal name: small numbers + varying commodities
            if num_commodities == 2 and nums and avg_num is not None and avg_num <= 5 and max_num is not None and max_num <= 10:
                classification = "PERSONAL-NAME"
            else:
                classification = "COMMODITY-SPECIFIC"
        elif num_commodities >= 3:
            # Could be admin term, place name, or personal name
            if nums and avg_num is not None and avg_num <= 5 and max_num is not None and max_num <= 10 and total_tablets >= 2:
                classification = "PERSONAL-NAME"
            else:
                classification = "MULTI-COMMODITY"
        else:
            classification = "MULTI-COMMODITY"

        results[word] = {
            "primary_commodity": primary,
            "num_commodities": num_commodities,
            "commodity_profile": profile,
            "classification": classification,
            "total_occurrences": total_tablets,
            "avg_number": avg_num,
            "max_number": max_num,
            "numbers": nums,
        }

    return results


def extract_suffixes(words):
    """Extract final syllable (suffix) from hyphenated words."""
    suffixes = Counter()
    for w in words:
        parts = w.split("-")
        if len(parts) >= 2:
            suffixes[parts[-1]] += 1
    return suffixes


def analyse_morphology(field_words):
    """Analyse morphological patterns within a set of words.

    Returns dict with suffix frequencies, common prefixes, length distribution.
    """
    if not field_words:
        return {"suffixes": Counter(), "prefixes": Counter(), "lengths": Counter()}

    suffixes = Counter()
    prefixes = Counter()
    lengths = Counter()

    for w in field_words:
        parts = w.split("-")
        lengths[len(parts)] += 1
        if len(parts) >= 2:
            suffixes[parts[-1]] += 1
            prefixes[parts[0]] += 1
        elif len(parts) == 1:
            suffixes[w] += 1
            prefixes[w] += 1

    return {"suffixes": suffixes, "prefixes": prefixes, "lengths": lengths}


def analyse_vir_personnel(tablets, cooccur, word_classifications):
    """Special analysis: words appearing on tablets with VIR logogram.

    Identifies potential occupation terms or group categories -- words that
    precede VIR + number on the same tablet.
    """
    vir_words = []
    vir_contexts = []

    for tname, tdata in tablets.items():
        if "VIR" not in tdata["commodities"]:
            continue

        tokens = tdata["words"]
        # All syllabographic words on VIR tablets
        for w in tokens:
            vir_words.append(w)

        # Reconstruct token sequence to find words before VIR
        # Use the raw transliterated words for positional analysis
        # (tdata['words'] is deduplicated; we need order from the source)
        vir_contexts.append({
            "tablet": tname,
            "site": tdata["site"],
            "words": tokens,
        })

    return vir_words, vir_contexts


def format_commodity_profile(profile, total_tablets):
    """Format a commodity profile as a readable string."""
    parts = []
    for comm, count in profile.most_common():
        pct = 100.0 * count / total_tablets if total_tablets else 0
        parts.append(f"{comm}:{count}({pct:.0f}%)")
    return " ".join(parts)


def main():
    data = load_corpus()
    lines = []

    def out(text=""):
        lines.append(text)

    out("=" * 78)
    out("SEMANTIC FIELD MAPPING OF LINEAR A VOCABULARY")
    out("Via Commodity Co-occurrence Analysis")
    out("=" * 78)
    out()

    # ── Step 1: Build tablet profiles ──
    tablets = build_tablet_profiles(data)
    out(f"Corpus: {len(tablets)} inscriptions loaded")

    # Count tablets with at least one commodity
    tabs_with_commodity = sum(1 for t in tablets.values() if t["commodities"])
    out(f"Tablets with commodity logograms: {tabs_with_commodity}")

    # Count total unique syllabographic words
    all_words = set()
    for t in tablets.values():
        all_words.update(t["words"])
    out(f"Unique syllabographic words in corpus: {len(all_words)}")
    out()

    # ── Step 2: Commodity distribution ──
    cooccur, word_tablets, commodity_tablets = build_cooccurrence(tablets)

    out("-" * 78)
    out("COMMODITY DISTRIBUTION ACROSS CORPUS")
    out("-" * 78)
    out()
    out(f"{'Commodity':<12} {'Tablets':>8} {'Unique Words':>14} {'Label'}")
    out(f"{'─' * 12} {'─' * 8} {'─' * 14} {'─' * 30}")
    for comm in sorted(commodity_tablets, key=lambda c: len(commodity_tablets[c]), reverse=True):
        n_tabs = len(commodity_tablets[comm])
        # Count unique words on those tablets
        words_on_comm_tabs = set()
        for tname in commodity_tablets[comm]:
            words_on_comm_tabs.update(tablets[tname]["words"])
        label = FIELD_LABELS.get(comm, "")
        out(f"{comm:<12} {n_tabs:>8} {len(words_on_comm_tabs):>14} {label}")
    out()

    # ── Step 3: Classify words ──
    word_classifications = classify_words(cooccur, word_tablets, tablets)

    # Words with no commodity co-occurrence
    words_no_commodity = all_words - set(cooccur.keys())

    out("-" * 78)
    out("WORD CLASSIFICATION SUMMARY")
    out("-" * 78)
    out()

    class_counts = Counter(v["classification"] for v in word_classifications.values())
    out(f"COMMODITY-SPECIFIC (1-2 commodities):  {class_counts.get('COMMODITY-SPECIFIC', 0)}")
    out(f"MULTI-COMMODITY   (3+ commodities):    {class_counts.get('MULTI-COMMODITY', 0)}")
    out(f"PERSONAL-NAME     (small nums, varied): {class_counts.get('PERSONAL-NAME', 0)}")
    out(f"NO-COMMODITY      (no commodity assoc.): {len(words_no_commodity)}")
    out(f"TOTAL classified by co-occurrence:      {len(word_classifications)}")
    out(f"TOTAL unique syllabographic words:      {len(all_words)}")
    out()

    # ── Semantic coverage metric ──
    classified_count = len(word_classifications)
    coverage = 100.0 * classified_count / len(all_words) if all_words else 0
    out(f"SEMANTIC COVERAGE: {classified_count}/{len(all_words)} words = {coverage:.1f}%")
    out(f"  (Words appearing on at least one tablet with a commodity logogram)")
    out()

    # ── Step 4: Build semantic field maps ──
    # For each commodity, find words most strongly associated with it
    out("=" * 78)
    out("SEMANTIC FIELD MAPS")
    out("=" * 78)

    # Super-fields: group related commodities
    super_fields = [
        ("THE GRAIN WORLD", ["GRA"]),
        ("THE OIL WORLD", ["OLE"]),
        ("THE WINE WORLD", ["VIN"]),
        ("THE FIG WORLD", ["NI"]),
        ("THE CYPERUS WORLD", ["CYP"]),
        ("THE OLIVE WORLD", ["OLIV"]),
        ("THE LIVESTOCK WORLD", ["CAP", "AU", "*23M"]),
        ("THE TEXTILE WORLD", ["TELA"]),
        ("THE HIDE/LEATHER WORLD", ["HIDE"]),
        ("THE PERSONNEL WORLD", ["VIR"]),
    ]

    for field_name, commodities in super_fields:
        out()
        out("-" * 78)
        out(f"  {field_name}")
        out(f"  Commodities: {', '.join(commodities)}")
        out("-" * 78)

        # Find all words whose PRIMARY commodity is in this field
        field_exclusive = []   # words appearing ONLY with these commodities
        field_primary = []     # words whose primary commodity is in this field
        field_any = []         # any word co-occurring with these commodities

        for word, info in word_classifications.items():
            profile = info["commodity_profile"]
            primary = info["primary_commodity"]

            # Check if word co-occurs with any of the field's commodities
            overlap = sum(profile.get(c, 0) for c in commodities)
            if overlap == 0:
                continue

            total = sum(profile.values())
            specificity = overlap / total if total else 0

            field_any.append((word, info, specificity, overlap))

            if primary in commodities:
                field_primary.append((word, info, specificity, overlap))

            # Exclusive: ALL commodity co-occurrences are within this field
            if all(c in commodities for c in profile):
                field_exclusive.append((word, info, specificity, overlap))

        # Sort by co-occurrence count, then specificity
        field_exclusive.sort(key=lambda x: (-x[3], -x[2]))
        field_primary.sort(key=lambda x: (-x[3], -x[2]))
        field_any.sort(key=lambda x: (-x[3], -x[2]))

        n_tabs = sum(len(commodity_tablets.get(c, set())) for c in commodities)
        out(f"  Tablets in this field: ~{n_tabs}")
        out(f"  Words exclusively in this field: {len(field_exclusive)}")
        out(f"  Words primarily in this field:   {len(field_primary)}")
        out(f"  Words with any connection:        {len(field_any)}")
        out()

        # Show exclusive words (likely commodity-specific vocabulary)
        if field_exclusive:
            out(f"  EXCLUSIVE vocabulary (appear ONLY with {'/'.join(commodities)}):")
            out(f"  {'Word':<20} {'Tablets':>7} {'Co-occ':>6} {'AvgNum':>7} {'Profile'}")
            for word, info, spec, overlap in field_exclusive[:40]:
                avg = f"{info['avg_number']:.1f}" if info['avg_number'] is not None else "-"
                prof = format_commodity_profile(info["commodity_profile"], info["total_occurrences"])
                out(f"  {word:<20} {info['total_occurrences']:>7} {overlap:>6} {avg:>7} {prof}")
            if len(field_exclusive) > 40:
                out(f"  ... and {len(field_exclusive) - 40} more")
            out()

        # Show primary words not exclusive (shared with other fields)
        shared = [x for x in field_primary if x not in field_exclusive]
        if shared:
            out(f"  PRIMARY vocabulary (strongest link to {'/'.join(commodities)}, but shared):")
            out(f"  {'Word':<20} {'Tablets':>7} {'Specif':>6} {'AvgNum':>7} {'Profile'}")
            for word, info, spec, overlap in shared[:30]:
                avg = f"{info['avg_number']:.1f}" if info['avg_number'] is not None else "-"
                prof = format_commodity_profile(info["commodity_profile"], info["total_occurrences"])
                out(f"  {word:<20} {info['total_occurrences']:>7} {spec:>6.0%} {avg:>7} {prof}")
            if len(shared) > 30:
                out(f"  ... and {len(shared) - 30} more")
            out()

        # Morphological analysis of exclusive words
        if field_exclusive:
            excl_words = [x[0] for x in field_exclusive]
            morph = analyse_morphology(excl_words)
            if morph["suffixes"]:
                out(f"  Morphological patterns (exclusive words):")
                top_suf = morph["suffixes"].most_common(10)
                out(f"    Top suffixes: {', '.join(f'{s}({n})' for s, n in top_suf)}")
                top_pre = morph["prefixes"].most_common(10)
                out(f"    Top prefixes: {', '.join(f'{s}({n})' for s, n in top_pre)}")
                len_dist = sorted(morph["lengths"].items())
                out(f"    Length distribution (syllables): {', '.join(f'{l}syl:{n}' for l, n in len_dist)}")
                out()

    # ── Step 5: Cross-field comparison ──
    out()
    out("=" * 78)
    out("CROSS-FIELD MORPHOLOGICAL COMPARISON")
    out("=" * 78)
    out()
    out("Do words in different semantic fields share morphological features?")
    out()

    field_suffix_data = {}
    for field_name, commodities in super_fields:
        field_words = []
        for word, info in word_classifications.items():
            profile = info["commodity_profile"]
            if all(c in commodities for c in profile) and any(c in commodities for c in profile):
                field_words.append(word)
        if field_words:
            morph = analyse_morphology(field_words)
            field_suffix_data[field_name] = morph["suffixes"]

    # Compare suffix distributions
    out(f"{'Field':<28} {'Top-3 Suffixes':<50} {'Words'}")
    out(f"{'=' * 28} {'=' * 50} {'=' * 6}")
    for field_name, commodities in super_fields:
        if field_name in field_suffix_data:
            suf = field_suffix_data[field_name]
            top3 = ", ".join(f"{s}({n})" for s, n in suf.most_common(3))
            total = sum(suf.values())
            out(f"{field_name:<28} {top3:<50} {total}")
    out()

    # ── Step 6: MULTI-COMMODITY words (administrative terms / place names) ──
    out("=" * 78)
    out("MULTI-COMMODITY WORDS (Administrative Terms / Place Names)")
    out("=" * 78)
    out()
    out("Words appearing with 3+ different commodities -- likely administrative")
    out("vocabulary, place names, or transaction types:")
    out()

    multi_words = [(w, info) for w, info in word_classifications.items()
                   if info["num_commodities"] >= 3]
    multi_words.sort(key=lambda x: (-x[1]["num_commodities"], -x[1]["total_occurrences"]))

    out(f"{'Word':<20} {'Comm#':>5} {'Tablets':>7} {'AvgNum':>7} {'MaxNum':>7} {'Commodity Profile'}")
    out(f"{'=' * 20} {'=' * 5} {'=' * 7} {'=' * 7} {'=' * 7} {'=' * 40}")
    for word, info in multi_words[:50]:
        avg = f"{info['avg_number']:.1f}" if info['avg_number'] is not None else "-"
        mx = f"{info['max_number']:.0f}" if info['max_number'] is not None else "-"
        prof = format_commodity_profile(info["commodity_profile"], info["total_occurrences"])
        out(f"{word:<20} {info['num_commodities']:>5} {info['total_occurrences']:>7} {avg:>7} {mx:>7} {prof}")
    if len(multi_words) > 50:
        out(f"... and {len(multi_words) - 50} more")
    out()

    # Identify likely place names: multi-commodity + appear at specific sites
    out("Potential PLACE NAMES (multi-commodity, site-specific patterns):")
    out()
    place_candidates = []
    for word, info in multi_words:
        # Gather sites where this word appears
        sites = Counter()
        for tname in word_tablets[word]:
            site = tablets[tname]["site"]
            if site:
                sites[site] += 1
        # Place names often appear at a single site or dominate one site
        if sites and info["num_commodities"] >= 3 and info["total_occurrences"] >= 3:
            top_site = sites.most_common(1)[0]
            site_pct = top_site[1] / info["total_occurrences"]
            place_candidates.append((word, info, sites, top_site, site_pct))

    place_candidates.sort(key=lambda x: (-x[1]["num_commodities"], -x[1]["total_occurrences"]))
    out(f"{'Word':<20} {'Comm#':>5} {'Tabs':>5} {'Top Site':<20} {'SitePct':>7} {'Commodities'}")
    out(f"{'=' * 20} {'=' * 5} {'=' * 5} {'=' * 20} {'=' * 7} {'=' * 30}")
    for word, info, sites, top_site, site_pct in place_candidates[:30]:
        comm_list = ", ".join(c for c, _ in info["commodity_profile"].most_common())
        out(f"{word:<20} {info['num_commodities']:>5} {info['total_occurrences']:>5} {top_site[0]:<20} {site_pct:>6.0%} {comm_list}")
    out()

    # ── Step 7: PERSONAL NAME candidates ──
    out("=" * 78)
    out("PERSONAL NAME CANDIDATES")
    out("=" * 78)
    out()
    out("Words with small number associations (avg <= 5) that appear with")
    out("varying commodities -- likely individual allocations (rations/offerings):")
    out()

    pn_candidates = [(w, info) for w, info in word_classifications.items()
                     if info["classification"] == "PERSONAL-NAME"]
    # Also add words that meet softer criteria
    for w, info in word_classifications.items():
        if info["classification"] != "PERSONAL-NAME":
            nums = info["numbers"]
            if nums and info["avg_number"] is not None:
                if info["avg_number"] <= 5 and info["total_occurrences"] >= 2:
                    if (w, info) not in pn_candidates:
                        pn_candidates.append((w, info))

    pn_candidates.sort(key=lambda x: (-x[1]["total_occurrences"], x[0]))

    out(f"{'Word':<20} {'Tabs':>5} {'AvgN':>5} {'MaxN':>5} {'Nums':>7} {'Class':<18} {'Profile'}")
    out(f"{'=' * 20} {'=' * 5} {'=' * 5} {'=' * 5} {'=' * 7} {'=' * 18} {'=' * 30}")
    for word, info in pn_candidates[:60]:
        avg = f"{info['avg_number']:.1f}" if info['avg_number'] is not None else "-"
        mx = f"{info['max_number']:.0f}" if info['max_number'] is not None else "-"
        num_str = ",".join(str(int(n)) if n == int(n) else str(n) for n in info["numbers"][:5])
        if len(info["numbers"]) > 5:
            num_str += "..."
        prof = format_commodity_profile(info["commodity_profile"], info["total_occurrences"])
        out(f"{word:<20} {info['total_occurrences']:>5} {avg:>5} {mx:>5} {num_str:>7} {info['classification']:<18} {prof}")
    if len(pn_candidates) > 60:
        out(f"... and {len(pn_candidates) - 60} more")
    out()

    # ── Step 8: VIR / Personnel analysis ──
    out("=" * 78)
    out("PERSONNEL RECORDS ANALYSIS (VIR tablets)")
    out("=" * 78)
    out()

    vir_words, vir_contexts = analyse_vir_personnel(tablets, cooccur, word_classifications)

    out(f"Tablets with VIR logogram: {len(vir_contexts)}")
    out(f"Total word occurrences on VIR tablets: {len(vir_words)}")
    out(f"Unique words on VIR tablets: {len(set(vir_words))}")
    out()

    # Words that appear on VIR tablets but NOT on non-VIR commodity tablets
    vir_only_words = set()
    non_vir_words = set()
    for tname, tdata in tablets.items():
        if "VIR" in tdata["commodities"]:
            vir_only_words.update(tdata["words"])
        elif tdata["commodities"]:
            non_vir_words.update(tdata["words"])

    personnel_exclusive = vir_only_words - non_vir_words
    out(f"Words EXCLUSIVE to VIR tablets (potential occupation/category terms):")
    out(f"  Count: {len(personnel_exclusive)}")
    if personnel_exclusive:
        # Sort by frequency
        pe_freq = Counter()
        for tname, tdata in tablets.items():
            if "VIR" in tdata["commodities"]:
                for w in tdata["words"]:
                    if w in personnel_exclusive:
                        pe_freq[w] += 1

        out(f"  {'Word':<20} {'Freq':>5}")
        out(f"  {'=' * 20} {'=' * 5}")
        for w, freq in pe_freq.most_common(40):
            out(f"  {w:<20} {freq:>5}")
        if len(pe_freq) > 40:
            out(f"  ... and {len(pe_freq) - 40} more")
    out()

    # Show VIR tablet contexts
    out("VIR tablet contexts (words appearing alongside VIR logogram):")
    out()
    for ctx in sorted(vir_contexts, key=lambda x: x["tablet"])[:20]:
        word_str = ", ".join(ctx["words"][:10])
        if len(ctx["words"]) > 10:
            word_str += "..."
        out(f"  {ctx['tablet']:<12} ({ctx['site']:<16}): {word_str}")
    if len(vir_contexts) > 20:
        out(f"  ... and {len(vir_contexts) - 20} more tablets")
    out()

    # ── Step 9: Detailed commodity profiles for high-frequency words ──
    out("=" * 78)
    out("DETAILED COMMODITY PROFILES: HIGH-FREQUENCY WORDS")
    out("=" * 78)
    out()
    out("Top 80 most frequent words with their full commodity breakdown:")
    out()

    freq_words = sorted(word_classifications.items(),
                        key=lambda x: -x[1]["total_occurrences"])

    out(f"{'#':<4} {'Word':<20} {'Tabs':>5} {'Comm#':>5} {'Class':<18} {'Full Profile'}")
    out(f"{'=' * 4} {'=' * 20} {'=' * 5} {'=' * 5} {'=' * 18} {'=' * 50}")
    for i, (word, info) in enumerate(freq_words[:80], 1):
        prof = format_commodity_profile(info["commodity_profile"], info["total_occurrences"])
        out(f"{i:<4} {word:<20} {info['total_occurrences']:>5} {info['num_commodities']:>5} {info['classification']:<18} {prof}")
    out()

    # ── Step 10: Commodity-specificity ranking ──
    out("=" * 78)
    out("COMMODITY-SPECIFICITY RANKING")
    out("=" * 78)
    out()
    out("Words ranked by how specific they are to a single commodity.")
    out("Specificity = (primary commodity co-occurrences) / (total commodity co-occurrences)")
    out()

    specificity_data = []
    for word, info in word_classifications.items():
        profile = info["commodity_profile"]
        if not profile:
            continue
        total = sum(profile.values())
        primary_count = profile.most_common(1)[0][1]
        specificity = primary_count / total if total else 0
        if info["total_occurrences"] >= 2:  # filter out hapax
            specificity_data.append((word, info, specificity, total))

    specificity_data.sort(key=lambda x: (-x[2], -x[3]))

    out(f"{'Word':<20} {'Primary':<8} {'Specif':>6} {'Tabs':>5} {'Profile'}")
    out(f"{'=' * 20} {'=' * 8} {'=' * 6} {'=' * 5} {'=' * 40}")
    for word, info, spec, total in specificity_data[:60]:
        prof = format_commodity_profile(info["commodity_profile"], info["total_occurrences"])
        out(f"{word:<20} {info['primary_commodity']:<8} {spec:>5.0%} {info['total_occurrences']:>5} {prof}")
    out()

    # ── Step 11: Site-commodity correlation ──
    out("=" * 78)
    out("SITE-COMMODITY CORRELATION")
    out("=" * 78)
    out()
    out("Which commodities are managed at which sites?")
    out()

    site_commodities = defaultdict(Counter)
    for tname, tdata in tablets.items():
        site = tdata["site"]
        if not site:
            continue
        for c in tdata["commodities"]:
            site_commodities[site][c] += 1

    out(f"{'Site':<25} {'Total':>5} {'Commodity Breakdown'}")
    out(f"{'=' * 25} {'=' * 5} {'=' * 50}")
    for site in sorted(site_commodities, key=lambda s: -sum(site_commodities[s].values())):
        total = sum(site_commodities[site].values())
        breakdown = ", ".join(f"{c}:{n}" for c, n in site_commodities[site].most_common())
        out(f"{site:<25} {total:>5} {breakdown}")
    out()

    # ── Summary statistics ──
    out("=" * 78)
    out("SUMMARY")
    out("=" * 78)
    out()
    out(f"Total inscriptions:                {len(tablets)}")
    out(f"Inscriptions with commodities:     {tabs_with_commodity}")
    out(f"Unique syllabographic words:        {len(all_words)}")
    out(f"Words with commodity co-occurrence: {len(word_classifications)}")
    out(f"Semantic coverage:                  {coverage:.1f}%")
    out()
    out(f"Classification breakdown:")
    out(f"  COMMODITY-SPECIFIC: {class_counts.get('COMMODITY-SPECIFIC', 0)}")
    out(f"  MULTI-COMMODITY:    {class_counts.get('MULTI-COMMODITY', 0)}")
    out(f"  PERSONAL-NAME:      {class_counts.get('PERSONAL-NAME', 0)}")
    out(f"  NO-COMMODITY:       {len(words_no_commodity)}")
    out()

    # Commodity-specific breakdown
    out(f"Semantic field sizes (exclusive vocabulary):")
    for field_name, commodities in super_fields:
        count = 0
        for word, info in word_classifications.items():
            profile = info["commodity_profile"]
            if all(c in commodities for c in profile) and any(c in commodities for c in profile):
                count += 1
        out(f"  {field_name:<28}: {count} words")
    out()

    out(f"Multi-commodity words (3+):  {len(multi_words)}")
    out(f"Personal name candidates:    {len(pn_candidates)}")
    out(f"VIR-exclusive words:         {len(personnel_exclusive)}")
    out()
    out("KEY INSIGHT: Words that appear exclusively with one commodity type are")
    out("our best candidates for commodity-specific vocabulary -- terms for grades,")
    out("qualities, or sub-types of that commodity. Multi-commodity words are")
    out("likely administrative terms (transaction types, totalling words) or")
    out("proper names (place names controlling multiple goods, personal names")
    out("receiving allocations of diverse goods).")
    out()

    # Write output
    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"Results written to {OUTPUT}")
    print(f"  {len(tablets)} inscriptions analysed")
    print(f"  {len(all_words)} unique syllabographic words")
    print(f"  {len(word_classifications)} words with commodity co-occurrence")
    print(f"  Semantic coverage: {coverage:.1f}%")


if __name__ == "__main__":
    main()
