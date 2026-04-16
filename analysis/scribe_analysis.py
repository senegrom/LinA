"""
Scribe Analysis: Dialectal Variation, Administrative Specialization, and
Inter-site Vocabulary Differences in the Linear A Corpus

Analyzes scribe attributions to detect:
  - Vocabulary unique to individual scribes
  - Commodity specialization per scribe
  - Transaction header usage patterns
  - Spelling variants across scribes (phonological ambiguity)
  - Scribe x Vocabulary matrix
  - Administrative division of labor (specialized scribes)
  - Cross-referencing with network communities
  - HT vs KH site-level vocabulary differences
"""
import json
import re
from collections import Counter, defaultdict
from itertools import combinations

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUTPUT = "E:/OneDrive/Coding/LinA/analysis/scribe_analysis_results.txt"

# ---------------------------------------------------------------------------
# Logograms & commodity categories
# ---------------------------------------------------------------------------
LOGOGRAMS = {
    "GRA", "OLE", "VIN", "NI", "CYP", "OLIV", "VIR", "OVIS", "CAP", "BOS",
    "SUS", "TELA", "GAL", "AROM", "HIDE", "VAS", "FIC",
}

COMMODITY_MAP = {
    "GRA":  "grain",
    "OLE":  "olive oil",
    "VIN":  "wine",
    "CYP":  "cypress/aromatics",
    "OLIV": "olives",
    "NI":   "figs/NI",
    "FIC":  "figs",
    "VIR":  "man/labor",
    "OVIS": "sheep",
    "CAP":  "goat",
    "BOS":  "cattle",
    "SUS":  "pig",
    "TELA": "textile",
    "GAL":  "?liquid",
    "AROM": "aromatic",
    "HIDE": "hide/leather",
    "VAS":  "vessel",
}

# Known transaction headers / administrative terms
ADMIN_TERMS = {
    "KU-RO":       "total",
    "PO-TO-KU-RO": "grand total",
    "KI-RO":       "owed/deficit",
    "A-DU":        "assessment?",
    "TE-KE":       "?administrative",
    "A-PA-RA-NE":  "transaction term?",
    "KA-PA":       "transaction term?",
}

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def load_corpus():
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)


def is_number(token):
    t = token.strip()
    if not t:
        return False
    if re.match(r'^\d+$', t):
        return True
    if re.match(r'^[\d\s\u00b9\u00b2\u00b3\u2074-\u2079\u2070\u2044'
                r'\u2081-\u2089\u2080\u00bd\u2153\u2154\u00bc\u00be]+$', t):
        return True
    return False


def is_logogram(token):
    parts = re.split(r'[+\-]', token)
    for p in parts:
        p = p.strip()
        if p in LOGOGRAMS:
            return True
        if p.startswith("*") and not re.match(r'^\*\d+$', p):
            return True
    return False


def is_logogram_or_compound(token):
    """Broader logogram check: OLE+KI, GRA+PA, etc."""
    base = token.split("+")[0].split("-")[0].strip()
    if base in LOGOGRAMS:
        return True
    return is_logogram(token)


def is_syllabographic(word):
    w = word.strip()
    if not w:
        return False
    if w in ("\u10101", "\u1076b", "\u2014", "None", "/", "?", ""):
        return False
    if is_number(w):
        return False
    if re.match(r'^\*\d+', w):
        return False
    parts = re.split(r'[+\-]', w)
    if any(p.strip() in LOGOGRAMS for p in parts):
        return False
    if not re.search(r'[A-Z]', w):
        return False
    return True


def extract_commodity(token):
    """Return the commodity category for a logogram token, or None."""
    base = token.split("+")[0].split("-")[0].strip()
    if base in COMMODITY_MAP:
        return base
    for logo in LOGOGRAMS:
        if token.startswith(logo):
            return logo
    return None


def normalize_word(w):
    """Normalize subscript digits for comparison."""
    w = w.replace("\u2082", "2").replace("\u2083", "3")
    w = w.replace("PA2", "PA\u2082").replace("PA3", "PA\u2083")
    return w.upper().strip().rstrip("?")


def get_syllables(word):
    """Split a transliterated word into syllables."""
    return [s.strip() for s in word.split("-") if s.strip()]


def parse_lines(insc):
    """Parse an inscription into lines of tokens."""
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
    return lines


# ---------------------------------------------------------------------------
# Main analysis
# ---------------------------------------------------------------------------

def main():
    data = load_corpus()
    out = []

    out.append("=" * 80)
    out.append("SCRIBE ANALYSIS: DIALECTAL VARIATION & ADMINISTRATIVE SPECIALIZATION")
    out.append("=" * 80)

    # ------------------------------------------------------------------
    # 1. Scribe census
    # ------------------------------------------------------------------
    scribe_tablets = defaultdict(list)
    for name, insc in data.items():
        s = insc.get("scribe", "").strip()
        if s:
            scribe_tablets[s].append((name, insc))

    out.append(f"\nTotal inscriptions with scribe attribution: "
               f"{sum(len(v) for v in scribe_tablets.values())}")
    out.append(f"Total unique scribes: {len(scribe_tablets)}")

    # Classify scribe types
    tablet_scribes = {}
    wa_scribes = {}
    wc_scribes = {}
    for s, tabs in scribe_tablets.items():
        if " Wa " in s:
            wa_scribes[s] = tabs
        elif " Wc " in s:
            wc_scribes[s] = tabs
        else:
            tablet_scribes[s] = tabs

    out.append(f"\nTablet scribes:  {len(tablet_scribes):3d}  "
               f"({sum(len(v) for v in tablet_scribes.values())} inscriptions)")
    out.append(f"Wa scribes:      {len(wa_scribes):3d}  "
               f"({sum(len(v) for v in wa_scribes.values())} inscriptions -- mostly nodules)")
    out.append(f"Wc scribes:      {len(wc_scribes):3d}  "
               f"({sum(len(v) for v in wc_scribes.values())} inscriptions -- roundels)")

    out.append(f"\n{'=' * 80}")
    out.append("1. TABLETS PER SCRIBE")
    out.append("=" * 80)
    for s, tabs in sorted(scribe_tablets.items(), key=lambda x: -len(x[1])):
        supports = Counter(d.get("support", "") for _, d in tabs)
        supp_str = ", ".join(f"{v}x {k}" for k, v in supports.most_common())
        out.append(f"  {s:30s}  {len(tabs):4d}  ({supp_str})")

    # ------------------------------------------------------------------
    # Build per-scribe vocabulary, commodity, header data
    # ------------------------------------------------------------------
    # For every scribe: vocabulary set, commodity counter, header words, all words
    scribe_vocab = {}        # scribe -> set of syllabographic words
    scribe_commodities = {}  # scribe -> Counter of commodity logograms
    scribe_headers = {}      # scribe -> Counter of first-line words
    scribe_all_words = {}    # scribe -> Counter of all syllabographic words
    scribe_admin = {}        # scribe -> set of admin terms used

    global_word_count = Counter()  # word -> total freq across all inscriptions
    word_to_scribes = defaultdict(set)  # word -> set of scribes using it

    for s, tabs in scribe_tablets.items():
        vocab = set()
        commodities = Counter()
        headers = Counter()
        all_words = Counter()
        admin_terms_used = set()

        for tname, insc in tabs:
            lines = parse_lines(insc)
            words_in_tablet = insc.get("transliteratedWords", [])

            # Commodities: scan all tokens
            for w in words_in_tablet:
                comm = extract_commodity(w)
                if comm:
                    commodities[comm] += 1

            # Syllabographic words
            for w in words_in_tablet:
                if w == "\n":
                    continue
                if is_syllabographic(w) and "-" in w:
                    norm = normalize_word(w)
                    if norm and len(norm) > 1:
                        vocab.add(norm)
                        all_words[norm] += 1
                        global_word_count[norm] += 1
                        word_to_scribes[norm].add(s)

            # Administrative terms
            for w in words_in_tablet:
                wn = normalize_word(w)
                if wn in ADMIN_TERMS:
                    admin_terms_used.add(wn)

            # Headers: first line of each tablet
            if lines:
                first_line = lines[0]
                for w in first_line:
                    if is_syllabographic(w) and "-" in w:
                        headers[normalize_word(w)] += 1

        scribe_vocab[s] = vocab
        scribe_commodities[s] = commodities
        scribe_headers[s] = headers
        scribe_all_words[s] = all_words
        scribe_admin[s] = admin_terms_used

    # ------------------------------------------------------------------
    # 2. Per-scribe analysis (scribes with 3+ tablets)
    # ------------------------------------------------------------------
    out.append(f"\n{'=' * 80}")
    out.append("2. DETAILED SCRIBE PROFILES (scribes with 3+ inscriptions)")
    out.append("=" * 80)

    qualifying_scribes = {s: tabs for s, tabs in scribe_tablets.items()
                          if len(tabs) >= 3}
    out.append(f"\nScribes with 3+ inscriptions: {len(qualifying_scribes)}")

    for s in sorted(qualifying_scribes.keys(),
                    key=lambda x: -len(scribe_tablets[x])):
        tabs = scribe_tablets[s]
        vocab = scribe_vocab[s]
        comms = scribe_commodities[s]
        hdrs = scribe_headers[s]
        all_w = scribe_all_words[s]
        admin = scribe_admin[s]

        # Unique vocabulary: words used ONLY by this scribe
        unique_words = {w for w in vocab if len(word_to_scribes[w]) == 1}
        # Rare vocabulary: used by at most 2 scribes
        rare_words = {w for w in vocab if len(word_to_scribes[w]) <= 2}

        out.append(f"\n{'~' * 70}")
        out.append(f"  {s}  --  {len(tabs)} inscriptions")
        out.append(f"{'~' * 70}")

        # Sites
        sites = Counter(d.get("site", "?") for _, d in tabs)
        out.append(f"  Sites: {', '.join(f'{k} ({v})' for k, v in sites.most_common())}")

        # Support types
        supports = Counter(d.get("support", "?") for _, d in tabs)
        out.append(f"  Supports: {', '.join(f'{k} ({v})' for k, v in supports.most_common())}")

        # Tablet names
        tnames = sorted(n for n, _ in tabs)
        out.append(f"  Tablets: {', '.join(tnames)}")

        # a. Unique vocabulary
        out.append(f"\n  (a) Vocabulary: {len(vocab)} distinct words, "
                   f"{len(unique_words)} unique to this scribe")
        if unique_words:
            for w in sorted(unique_words)[:20]:
                out.append(f"       UNIQUE: {w} (x{all_w[w]})")
            if len(unique_words) > 20:
                out.append(f"       ... and {len(unique_words)-20} more")

        # b. Commodities
        out.append(f"\n  (b) Commodities recorded:")
        if comms:
            for c, cnt in comms.most_common():
                label = COMMODITY_MAP.get(c, c)
                out.append(f"       {c:8s} ({label:20s})  x{cnt}")
        else:
            out.append(f"       (none detected)")

        # c. Transaction headers
        out.append(f"\n  (c) Header words (first line of tablets):")
        if hdrs:
            for h, cnt in hdrs.most_common(10):
                out.append(f"       {h:25s} x{cnt}")
        else:
            out.append(f"       (none)")

        # Admin terms
        out.append(f"\n  (c') Administrative terms used: "
                   f"{', '.join(sorted(admin)) if admin else '(none)'}")

        # d. Top vocabulary
        out.append(f"\n  (d) Top 15 words by frequency:")
        for w, cnt in all_w.most_common(15):
            n_scribes = len(word_to_scribes[w])
            marker = " ** UNIQUE" if n_scribes == 1 else (
                     " * RARE" if n_scribes <= 2 else "")
            out.append(f"       {w:25s} x{cnt:2d}  "
                       f"(used by {n_scribes} scribe{'s' if n_scribes!=1 else ''}){marker}")

    # ------------------------------------------------------------------
    # 3. Spelling variants across HT scribes
    # ------------------------------------------------------------------
    out.append(f"\n{'=' * 80}")
    out.append("3. SPELLING VARIANTS ACROSS HT SCRIBES")
    out.append("   Do different scribes spell the same word differently?")
    out.append("=" * 80)

    # Strategy: find words that share the same consonant skeleton but
    # differ in vowels or subscript variants. Group them.
    def consonant_skeleton(word):
        """Extract consonant skeleton: keep only C from each CV syllable."""
        syllables = word.replace("2", "").replace("3", "").split("-")
        skeleton = []
        for syl in syllables:
            syl = syl.strip()
            if not syl:
                continue
            # Get just consonant onset
            if len(syl) >= 2:
                skeleton.append(syl[0])  # First char = consonant
            elif syl in "AEIOU":
                skeleton.append("_")  # Pure vowel
            else:
                skeleton.append(syl)
        return "-".join(skeleton)

    def similar_enough(w1, w2):
        """Check if two words are plausible spelling variants."""
        s1 = get_syllables(w1)
        s2 = get_syllables(w2)
        if len(s1) != len(s2):
            return False
        diffs = 0
        for a, b in zip(s1, s2):
            if a != b:
                diffs += 1
                # Check if only vowel differs (same consonant)
                a_base = a.rstrip("0123456789")
                b_base = b.rstrip("0123456789")
                if len(a_base) >= 2 and len(b_base) >= 2 and a_base[0] == b_base[0]:
                    pass  # Same consonant, different vowel -- variant
                elif a_base == b_base:
                    pass  # Only subscript differs (RA vs RA2)
                else:
                    return False  # Too different
        return 1 <= diffs <= 2

    # Collect HT tablet scribe vocabulary (not Wa/Wc)
    ht_scribes = {s for s in scribe_tablets if s.startswith("HT Scribe ")}
    ht_scribe_vocab = {}
    for s in ht_scribes:
        if s in scribe_vocab:
            ht_scribe_vocab[s] = scribe_vocab[s]

    # Build groups of potential variants
    all_ht_words = set()
    for v in ht_scribe_vocab.values():
        all_ht_words |= v

    variant_groups = []
    processed = set()
    word_list = sorted(all_ht_words)
    # Group by consonant skeleton
    skeleton_groups = defaultdict(set)
    for w in word_list:
        sk = consonant_skeleton(w)
        skeleton_groups[sk].add(w)

    for sk, words in skeleton_groups.items():
        if len(words) < 2:
            continue
        # Check all pairs
        for w1, w2 in combinations(sorted(words), 2):
            if similar_enough(w1, w2):
                # Find which scribes use each
                s1 = {s for s in ht_scribes if w1 in scribe_vocab.get(s, set())}
                s2 = {s for s in ht_scribes if w2 in scribe_vocab.get(s, set())}
                if s1 and s2 and s1 != s2:
                    variant_groups.append((w1, w2, s1, s2))

    out.append(f"\nPotential spelling variant pairs (same consonant skeleton, "
               f"different vowels/subscripts):")
    out.append(f"Found {len(variant_groups)} pairs where different scribes "
               f"use different forms\n")

    # Sort by how many scribes are involved
    variant_groups.sort(key=lambda x: -(len(x[2]) + len(x[3])))
    for w1, w2, s1, s2 in variant_groups[:40]:
        s1_str = ", ".join(sorted(s1))
        s2_str = ", ".join(sorted(s2))
        out.append(f"  {w1:20s} vs {w2:20s}")
        out.append(f"    {w1}: [{s1_str}]")
        out.append(f"    {w2}: [{s2_str}]")

    # Highlight the most significant variants
    out.append(f"\n{'~' * 60}")
    out.append("KEY VARIANT: KI-RE-TA-NA vs KI-RI-TA (and related forms)")
    out.append(f"{'~' * 60}")
    kireta_forms = defaultdict(set)
    for s in ht_scribes:
        for w in scribe_vocab.get(s, set()):
            if w.startswith("KI-R") and ("TA" in w):
                kireta_forms[w].add(s)
    for form, scribes_using in sorted(kireta_forms.items()):
        out.append(f"  {form:25s}  scribes: {', '.join(sorted(scribes_using))}")

    # ------------------------------------------------------------------
    # 4. Scribe x Vocabulary matrix
    # ------------------------------------------------------------------
    out.append(f"\n{'=' * 80}")
    out.append("4. SCRIBE x VOCABULARY MATRIX (scribes with 3+ tablets)")
    out.append("   Shows which key vocabulary items each scribe uses")
    out.append("=" * 80)

    # Find the most frequent words across qualifying scribes
    qual_scribe_names = sorted(qualifying_scribes.keys(),
                               key=lambda x: -len(scribe_tablets[x]))

    # Get top words used by at least 2 qualifying scribes
    qual_word_freq = Counter()
    for s in qual_scribe_names:
        for w in scribe_vocab.get(s, set()):
            if sum(1 for s2 in qual_scribe_names
                   if w in scribe_vocab.get(s2, set())) >= 2:
                qual_word_freq[w] += scribe_all_words.get(s, {}).get(w, 0)

    top_words = [w for w, _ in qual_word_freq.most_common(40)]

    # Build matrix
    out.append(f"\nMatrix: rows = top {len(top_words)} shared words, "
               f"columns = {len(qual_scribe_names)} qualifying scribes")
    out.append(f"Values = frequency of word in that scribe's tablets\n")

    # Header row -- abbreviated scribe names
    def abbrev(s):
        """Abbreviate scribe name."""
        s = s.replace("HT Wa Scribe ", "HW")
        s = s.replace("HT Wc Scribe ", "HC")
        s = s.replace("HT Scribe ", "H")
        s = s.replace("KH Scribe ", "K")
        s = s.replace("KH Wa Scribe ", "KW")
        s = s.replace("KH Wc Scribe ", "KC")
        s = s.replace("ZA Scribe ", "Z")
        s = s.replace("H Wc Scribe ", "hC")
        s = s.replace("ARKH Scribe ", "Ar")
        return s

    header = f"{'WORD':25s} " + " ".join(f"{abbrev(s):>5s}" for s in qual_scribe_names)
    out.append(header)
    out.append("-" * len(header))

    for w in top_words:
        row = f"{w:25s} "
        for s in qual_scribe_names:
            freq = scribe_all_words.get(s, {}).get(w, 0)
            row += f"{freq:5d} " if freq > 0 else "    . "
        out.append(row)

    # ------------------------------------------------------------------
    # 5. Specialized scribes: commodity focus
    # ------------------------------------------------------------------
    out.append(f"\n{'=' * 80}")
    out.append("5. SCRIBE SPECIALIZATION: COMMODITY DOMAINS")
    out.append("   Is there administrative division of labor?")
    out.append("=" * 80)

    for s in sorted(qualifying_scribes.keys(),
                    key=lambda x: -len(scribe_tablets[x])):
        comms = scribe_commodities.get(s, Counter())
        if not comms:
            continue
        total_comm = sum(comms.values())
        dominant = comms.most_common(1)[0] if comms else None
        if dominant and total_comm > 0:
            pct = dominant[1] / total_comm * 100
            specialist = " ** SPECIALIST" if pct > 60 and total_comm >= 5 else ""
            comm_str = ", ".join(
                f"{COMMODITY_MAP.get(c,c)} ({cnt}, {cnt/total_comm*100:.0f}%)"
                for c, cnt in comms.most_common(5))
            out.append(f"\n  {s:30s} [{len(scribe_tablets[s])} tablets]")
            out.append(f"    Commodities: {comm_str}{specialist}")

    # Specialization summary
    out.append(f"\n{'~' * 60}")
    out.append("SPECIALIZATION SUMMARY")
    out.append(f"{'~' * 60}")

    specialists = []
    for s, comms in scribe_commodities.items():
        if not comms or sum(comms.values()) < 3:
            continue
        total = sum(comms.values())
        top_c, top_n = comms.most_common(1)[0]
        if top_n / total > 0.60:
            specialists.append((s, top_c, top_n, total))

    out.append(f"\nScribes with >60% focus on a single commodity ({len(specialists)}):")
    for s, c, n, total in sorted(specialists, key=lambda x: -x[2] / x[3]):
        label = COMMODITY_MAP.get(c, c)
        out.append(f"  {s:30s}  {label:20s}  {n}/{total} = {n/total*100:.0f}%")

    # Group specialists by commodity
    out.append(f"\nBy commodity domain:")
    comm_specialists = defaultdict(list)
    for s, c, n, total in specialists:
        comm_specialists[c].append(s)
    for c, scribes in sorted(comm_specialists.items(),
                              key=lambda x: -len(x[1])):
        label = COMMODITY_MAP.get(c, c)
        out.append(f"  {c:8s} ({label:20s}): "
                   f"{', '.join(sorted(scribes))}")

    # ------------------------------------------------------------------
    # 6. Cross-reference: scribes in same commodity domain share names?
    # ------------------------------------------------------------------
    out.append(f"\n{'=' * 80}")
    out.append("6. CROSS-REFERENCE: DO SCRIBES IN THE SAME COMMODITY DOMAIN")
    out.append("   RECORD THE SAME PERSONAL NAMES?")
    out.append("=" * 80)

    # For each commodity domain, find scribes, then check vocab overlap
    for c, scribes_list in sorted(comm_specialists.items(),
                                   key=lambda x: -len(x[1])):
        if len(scribes_list) < 2:
            continue
        label = COMMODITY_MAP.get(c, c)
        out.append(f"\n{'~' * 60}")
        out.append(f"Commodity domain: {c} ({label})")
        out.append(f"Scribes: {', '.join(sorted(scribes_list))}")
        out.append(f"{'~' * 60}")

        # Shared vocabulary among these scribes
        domain_vocabs = {s: scribe_vocab.get(s, set()) for s in scribes_list}
        all_domain_words = set()
        for v in domain_vocabs.values():
            all_domain_words |= v

        # Find words shared by 2+ scribes in this domain
        shared_in_domain = {}
        for w in all_domain_words:
            users = [s for s in scribes_list if w in domain_vocabs.get(s, set())]
            if len(users) >= 2:
                shared_in_domain[w] = users

        out.append(f"\nWords shared by 2+ scribes in this domain: "
                   f"{len(shared_in_domain)}")
        for w, users in sorted(shared_in_domain.items(),
                               key=lambda x: -len(x[1]))[:20]:
            out.append(f"  {w:25s}  shared by: "
                       f"{', '.join(sorted(users))}")

        # Pairwise overlap
        if len(scribes_list) >= 2:
            out.append(f"\nPairwise vocabulary overlap:")
            for s1, s2 in combinations(sorted(scribes_list), 2):
                v1 = domain_vocabs.get(s1, set())
                v2 = domain_vocabs.get(s2, set())
                overlap = v1 & v2
                jaccard = (len(overlap) / len(v1 | v2) * 100
                           if (v1 | v2) else 0)
                out.append(f"  {s1:28s} & {s2:28s}: "
                           f"{len(overlap)} shared / "
                           f"{len(v1)}+{len(v2)} = Jaccard {jaccard:.1f}%")
                if overlap:
                    out.append(f"    Shared: {', '.join(sorted(overlap)[:15])}")

    # ------------------------------------------------------------------
    # 7. HT vs KH site comparison
    # ------------------------------------------------------------------
    out.append(f"\n{'=' * 80}")
    out.append("7. HAGIA TRIADA (HT) vs KHANIA (KH) VOCABULARY COMPARISON")
    out.append("=" * 80)

    # Collect all vocabulary by site prefix
    site_vocab = defaultdict(lambda: defaultdict(int))  # site -> word -> freq
    site_commodities = defaultdict(Counter)
    site_headers = defaultdict(Counter)
    site_admin = defaultdict(set)
    site_tablet_count = Counter()

    for name, insc in data.items():
        site = insc.get("site", "").strip()
        if not site:
            # Infer from tablet name
            if name.startswith("HT"):
                site = "Haghia Triada"
            elif name.startswith("KH"):
                site = "Khania"
            elif name.startswith("ZA"):
                site = "Zakros"
            else:
                continue

        site_key = None
        if "Triada" in site or name.startswith("HT"):
            site_key = "HT"
        elif "Khania" in site or "Chania" in site or name.startswith("KH"):
            site_key = "KH"
        elif "Zakro" in site or name.startswith("ZA"):
            site_key = "ZA"
        else:
            continue

        site_tablet_count[site_key] += 1
        words = insc.get("transliteratedWords", [])
        lines = parse_lines(insc)

        for w in words:
            if w == "\n":
                continue
            comm = extract_commodity(w)
            if comm:
                site_commodities[site_key][comm] += 1
            if is_syllabographic(w) and "-" in w:
                nw = normalize_word(w)
                if nw and len(nw) > 1:
                    site_vocab[site_key][nw] += 1
            nw2 = normalize_word(w)
            if nw2 in ADMIN_TERMS:
                site_admin[site_key].add(nw2)

        # Headers
        if lines:
            for w in lines[0]:
                if is_syllabographic(w) and "-" in w:
                    site_headers[site_key][normalize_word(w)] += 1

    out.append(f"\nInscription counts: "
               f"HT={site_tablet_count.get('HT',0)}, "
               f"KH={site_tablet_count.get('KH',0)}, "
               f"ZA={site_tablet_count.get('ZA',0)}")

    # Vocabulary comparison HT vs KH
    ht_vocab = set(site_vocab.get("HT", {}).keys())
    kh_vocab = set(site_vocab.get("KH", {}).keys())

    ht_only = ht_vocab - kh_vocab
    kh_only = kh_vocab - ht_vocab
    shared = ht_vocab & kh_vocab

    out.append(f"\nVocabulary: HT has {len(ht_vocab)} words, "
               f"KH has {len(kh_vocab)} words")
    out.append(f"Shared: {len(shared)}, "
               f"HT-only: {len(ht_only)}, "
               f"KH-only: {len(kh_only)}")

    out.append(f"\n{'~' * 60}")
    out.append("Words SHARED between HT and KH (top 30 by combined frequency):")
    out.append(f"{'~' * 60}")
    shared_ranked = sorted(shared,
                           key=lambda w: -(site_vocab["HT"].get(w, 0)
                                           + site_vocab["KH"].get(w, 0)))
    out.append(f"{'WORD':25s} {'HT freq':>8s} {'KH freq':>8s}")
    out.append(f"{'-'*25} {'-'*8} {'-'*8}")
    for w in shared_ranked[:30]:
        out.append(f"{w:25s} {site_vocab['HT'].get(w,0):8d} "
                   f"{site_vocab['KH'].get(w,0):8d}")

    out.append(f"\n{'~' * 60}")
    out.append("Words UNIQUE to KH (Khania) -- top 30 by frequency:")
    out.append(f"{'~' * 60}")
    kh_only_ranked = sorted(kh_only,
                            key=lambda w: -site_vocab["KH"].get(w, 0))
    for w in kh_only_ranked[:30]:
        out.append(f"  {w:25s}  x{site_vocab['KH'].get(w,0)}")

    out.append(f"\n{'~' * 60}")
    out.append("Words UNIQUE to HT (Hagia Triada) -- top 30 by frequency:")
    out.append(f"{'~' * 60}")
    ht_only_ranked = sorted(ht_only,
                            key=lambda w: -site_vocab["HT"].get(w, 0))
    for w in ht_only_ranked[:30]:
        out.append(f"  {w:25s}  x{site_vocab['HT'].get(w,0)}")

    # Commodity mix comparison
    out.append(f"\n{'~' * 60}")
    out.append("Commodity mix by site:")
    out.append(f"{'~' * 60}")
    all_comms = sorted(set(list(site_commodities.get("HT", {}).keys())
                           + list(site_commodities.get("KH", {}).keys())))
    ht_total_c = sum(site_commodities.get("HT", {}).values()) or 1
    kh_total_c = sum(site_commodities.get("KH", {}).values()) or 1
    za_total_c = sum(site_commodities.get("ZA", {}).values()) or 1
    out.append(f"{'Commodity':12s} {'HT count':>9s} {'HT %':>6s}  "
               f"{'KH count':>9s} {'KH %':>6s}  "
               f"{'ZA count':>9s} {'ZA %':>6s}")
    out.append(f"{'-'*12} {'-'*9} {'-'*6}  {'-'*9} {'-'*6}  {'-'*9} {'-'*6}")
    for c in all_comms:
        ht_n = site_commodities.get("HT", {}).get(c, 0)
        kh_n = site_commodities.get("KH", {}).get(c, 0)
        za_n = site_commodities.get("ZA", {}).get(c, 0)
        label = COMMODITY_MAP.get(c, c)
        out.append(f"{c:8s} ({label[:10]:10s}) "
                   f"{ht_n:5d} {ht_n/ht_total_c*100:5.1f}%  "
                   f"{kh_n:5d} {kh_n/kh_total_c*100:5.1f}%  "
                   f"{za_n:5d} {za_n/za_total_c*100:5.1f}%")

    # Header comparison
    out.append(f"\n{'~' * 60}")
    out.append("Transaction headers by site (top first-line words):")
    out.append(f"{'~' * 60}")
    out.append(f"\nHT top headers:")
    for w, c in site_headers.get("HT", Counter()).most_common(15):
        also_kh = site_headers.get("KH", Counter()).get(w, 0)
        flag = "  (also KH)" if also_kh > 0 else "  ** HT ONLY"
        out.append(f"  {w:25s}  x{c}{flag}")
    out.append(f"\nKH top headers:")
    for w, c in site_headers.get("KH", Counter()).most_common(15):
        also_ht = site_headers.get("HT", Counter()).get(w, 0)
        flag = "  (also HT)" if also_ht > 0 else "  ** KH ONLY"
        out.append(f"  {w:25s}  x{c}{flag}")

    # Administrative terms by site
    out.append(f"\n{'~' * 60}")
    out.append("Administrative terms by site:")
    out.append(f"{'~' * 60}")
    for site_key in ["HT", "KH", "ZA"]:
        terms = site_admin.get(site_key, set())
        out.append(f"  {site_key}: {', '.join(sorted(terms)) if terms else '(none)'}")

    # ------------------------------------------------------------------
    # 8. HT Scribe comparison: same words, different handling?
    # ------------------------------------------------------------------
    out.append(f"\n{'=' * 80}")
    out.append("8. HT TABLET SCRIBES: INTRA-SITE SCRIBE COMPARISON")
    out.append("   Do HT scribes handle the same vocabulary differently?")
    out.append("=" * 80)

    ht_tablet_scribes = {s: tabs for s, tabs in scribe_tablets.items()
                         if s.startswith("HT Scribe ") and len(tabs) >= 3}

    out.append(f"\nHT tablet scribes with 3+ tablets: {len(ht_tablet_scribes)}")

    # Pairwise vocabulary overlap
    out.append(f"\nPairwise vocabulary overlap (Jaccard similarity):")
    ht_pairs = []
    for s1, s2 in combinations(sorted(ht_tablet_scribes.keys()), 2):
        v1 = scribe_vocab.get(s1, set())
        v2 = scribe_vocab.get(s2, set())
        if not v1 or not v2:
            continue
        overlap = v1 & v2
        union = v1 | v2
        jaccard = len(overlap) / len(union) * 100 if union else 0
        ht_pairs.append((s1, s2, overlap, jaccard, v1, v2))

    ht_pairs.sort(key=lambda x: -x[3])
    out.append(f"\n{'Scribe A':20s} {'Scribe B':20s} {'Shared':>7s} "
               f"{'|A|':>5s} {'|B|':>5s} {'Jaccard':>8s}")
    out.append(f"{'-'*20} {'-'*20} {'-'*7} {'-'*5} {'-'*5} {'-'*8}")
    for s1, s2, overlap, jaccard, v1, v2 in ht_pairs:
        out.append(f"{s1:20s} {s2:20s} {len(overlap):7d} "
                   f"{len(v1):5d} {len(v2):5d} {jaccard:7.1f}%")
        if overlap and jaccard > 5:
            out.append(f"  Shared words: {', '.join(sorted(overlap)[:12])}")

    # Commodity focus comparison among HT scribes
    out.append(f"\n{'~' * 60}")
    out.append("HT Scribe commodity profiles:")
    out.append(f"{'~' * 60}")
    for s in sorted(ht_tablet_scribes.keys()):
        comms = scribe_commodities.get(s, Counter())
        total = sum(comms.values()) or 1
        comm_str = ", ".join(
            f"{COMMODITY_MAP.get(c,c)[:12]:12s} {cnt:2d} ({cnt/total*100:.0f}%)"
            for c, cnt in comms.most_common(4))
        out.append(f"  {s:20s} [{len(scribe_tablets[s])} tabs] {comm_str}")

    # Header style comparison
    out.append(f"\n{'~' * 60}")
    out.append("HT Scribe header styles (transaction opening words):")
    out.append(f"{'~' * 60}")
    for s in sorted(ht_tablet_scribes.keys()):
        hdrs = scribe_headers.get(s, Counter())
        if hdrs:
            hdr_str = ", ".join(f"{w} (x{c})" for w, c in hdrs.most_common(5))
            out.append(f"  {s:20s} {hdr_str}")
        else:
            out.append(f"  {s:20s} (no headers detected)")

    # ------------------------------------------------------------------
    # 9. KH Scribe comparison
    # ------------------------------------------------------------------
    out.append(f"\n{'=' * 80}")
    out.append("9. KH (KHANIA) SCRIBE ANALYSIS")
    out.append("=" * 80)

    kh_all_scribes = {s: tabs for s, tabs in scribe_tablets.items()
                      if s.startswith("KH ")}

    out.append(f"\nKH scribes total: {len(kh_all_scribes)}")
    for s in sorted(kh_all_scribes.keys()):
        tabs = kh_all_scribes[s]
        vocab = scribe_vocab.get(s, set())
        comms = scribe_commodities.get(s, Counter())
        hdrs = scribe_headers.get(s, Counter())
        comm_str = ", ".join(f"{COMMODITY_MAP.get(c,c)[:10]} ({cnt})"
                             for c, cnt in comms.most_common(3))
        out.append(f"\n  {s:25s}  {len(tabs)} inscriptions, "
                   f"{len(vocab)} vocab words")
        out.append(f"    Tablets: {', '.join(sorted(n for n,_ in tabs))}")
        out.append(f"    Commodities: {comm_str if comm_str else '(none)'}")
        if hdrs:
            out.append(f"    Headers: "
                       f"{', '.join(f'{w} (x{c})' for w,c in hdrs.most_common(5))}")
        if vocab:
            out.append(f"    Vocab (top 10): "
                       f"{', '.join(sorted(vocab, key=lambda w: -scribe_all_words.get(s,{}).get(w,0))[:10])}")

    # ------------------------------------------------------------------
    # 10. Summary of findings
    # ------------------------------------------------------------------
    out.append(f"\n{'=' * 80}")
    out.append("10. SUMMARY OF FINDINGS")
    out.append("=" * 80)

    out.append("""
SCRIBE TYPES:
  The corpus distinguishes three scribe categories by document type:
  - Tablet scribes (HT Scribe N, KH Scribe N, ZA Scribe N): write on
    clay tablets -- the longest and most detailed administrative records.
  - Wa scribes (HT Wa Scribe N): write on nodules (sealings) -- short
    annotations typically with 1-3 words and a commodity logogram.
  - Wc scribes (HT Wc Scribe N, KH Wc Scribe N): write on roundels --
    also short, typically a word + commodity + number.

SPECIALIZATION:""")

    if specialists:
        grain_specs = [s for s, c, _, _ in specialists if c == "GRA"]
        oil_specs = [s for s, c, _, _ in specialists if c == "OLE"]
        wine_specs = [s for s, c, _, _ in specialists if c == "VIN"]
        out.append(f"  Grain specialists: {', '.join(grain_specs) if grain_specs else 'none'}")
        out.append(f"  Oil specialists:   {', '.join(oil_specs) if oil_specs else 'none'}")
        out.append(f"  Wine specialists:  {', '.join(wine_specs) if wine_specs else 'none'}")

    out.append(f"""
DIALECTAL VARIATION:
  Spelling variants detected between HT scribes: {len(variant_groups)}
  These suggest:
  - Vowel quality ambiguity (e.g., E vs I alternation in certain scribes)
  - Subscript variants (RA vs RA2, TA vs TA2) may indicate phonemic
    distinctions that some scribes mark and others do not
  - Possible chronological or training-based differences

INTER-SITE DIFFERENCES (HT vs KH):
  Shared vocabulary: {len(shared)} words appear at both sites
  HT-only vocabulary: {len(ht_only)} words
  KH-only vocabulary: {len(kh_only)} words
  The shared core suggests the same administrative language.
  Site-specific words likely include local place names and personal names
  specific to each community's economic network.
""")

    # Write output
    result_text = "\n".join(out)
    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write(result_text)

    # Print safe summary to console
    print(f"Done. {len(scribe_tablets)} scribes analyzed.")
    print(f"Results written to {OUTPUT}")
    print(f"Qualifying scribes (3+ tablets): {len(qualifying_scribes)}")
    print(f"Spelling variants found: {len(variant_groups)}")
    print(f"Commodity specialists: {len(specialists)}")


if __name__ == "__main__":
    main()
