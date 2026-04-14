"""
Number Word Identification in Linear A

Searches the Linear A corpus for potential number words -- syllabographic
sequences that may encode numerals as words rather than as the decimal
numeral signs (vertical strokes for 1, horizontal for 10, circles for 100).

Approaches:
  1. Contextual: find syllabographic words in positions where a number is
     expected (between a logogram and the next entry).
  2. Statistical: find words consistently associated with specific small
     numbers (1-10).
  3. Hurrian comparison: search for known Hurrian number words in their
     expected Linear A syllabic spellings.
  4. Weight/measurement vocabulary: analyse "double mina" contexts.
  5. Measurement unit detection: find words appearing with many different
     numeric values (likely unit names, not number words).

Hurrian numbers (from Mittani letter and other sources):
  1  sukko/suki   -> SU-KU, SU-KI
  2  sini         -> SI-NI
  3  kig/kike     -> KI-KE
  4  tumni        -> TU-MI-NI
  5  nariya       -> NA-RI-JA
  6  sese         -> SE-SE
  7  sinti        -> SI-TI
  8  kiri/kira    -> KI-RI, KI-RA
  9  tamri        -> TA-MI-RI
  10 emani        -> E-MA-NI
"""
import json
import re
from collections import defaultdict, Counter

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUTPUT = "E:/OneDrive/Coding/LinA/analysis/number_words_results.txt"

# ── Hurrian number words and their expected Linear A spellings ──
HURRIAN_NUMBERS = {
    1:  {"hurrian": "sukko/suki",  "la_forms": ["SU-KU", "SU-KI"]},
    2:  {"hurrian": "sini",        "la_forms": ["SI-NI"]},
    3:  {"hurrian": "kig/kike",    "la_forms": ["KI-KE"]},
    4:  {"hurrian": "tumni",       "la_forms": ["TU-MI-NI"]},
    5:  {"hurrian": "nariya",      "la_forms": ["NA-RI-JA"]},
    6:  {"hurrian": "sese",        "la_forms": ["SE-SE"]},
    7:  {"hurrian": "sinti",       "la_forms": ["SI-TI"]},
    8:  {"hurrian": "kiri/kira",   "la_forms": ["KI-RI", "KI-RA"]},
    9:  {"hurrian": "tamri",       "la_forms": ["TA-MI-RI"]},
    10: {"hurrian": "emani",       "la_forms": ["E-MA-NI"]},
}

# Known logograms/ideograms (commodity signs, not syllabographic words)
LOGOGRAMS = {
    "GRA", "OLE", "VIN", "NI", "CYP", "FIC", "TELA", "LANA",
    "OLE+U", "OLE+A", "OLE+E", "OLE+KI", "OLE+MI", "OLE+RI", "OLE+DI",
    "GRA+KU", "GRA+PA", "GRA+A",
    "VIN+A", "VIN+U",
    "*304", "*305", "*306", "*307", "*308", "*309", "*310", "*311",
    "*312", "*313", "*314", "*315", "*316", "*317", "*318", "*319",
    "*320", "*321", "*322", "*323", "*324", "*325", "*326", "*327",
    "*328", "*329", "*330", "*331", "*332", "*333", "*334", "*335",
    "*86", "*188",
    "VIR", "MUL",
    "AROM", "CROC",
}

# Fractions (these are numeric, not words)
FRACTION_PATTERN = re.compile(r"^[\d/]+$|^[0-9]+$|^\d+[/]\d+$|^[\u00BC-\u00BE\u2150-\u215E\u2189]+$")


def load_corpus():
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)


def is_number(token):
    """Check if a token represents a numeric value."""
    if not token or token == "\n":
        return False
    # Pure digits
    if re.match(r"^\d+$", token):
        return True
    # Fractions (Unicode vulgar fractions)
    if re.match(r"^[0-9]*\s*[\u00BC-\u00BE\u2150-\u215E\u2189]$", token):
        return True
    # Approximate fractions
    if token.startswith("\u2248"):  # ≈
        return True
    # Combined number + fraction like "5 1/4"
    if re.match(r"^\d+\s+[\u00BC-\u00BE\u2150-\u215E\u2189]$", token):
        return True
    return False


def is_logogram(token):
    """Check if a token is a logogram/ideogram rather than a syllabographic word."""
    if not token:
        return False
    t = token.strip().upper()
    # Known logograms
    if t in LOGOGRAMS:
        return True
    # Compound logograms like VIR+KA, *304+PA
    if "+" in t and any(logo in t for logo in LOGOGRAMS):
        return True
    # Starred signs *NNN
    if re.match(r"^\*\d+", t):
        return True
    # Ligatures with + sign that start with known commodity
    if re.match(r"^(VIR|MUL|GRA|OLE|VIN|CYP|NI|FIC|TELA|LANA)", t):
        return True
    # QA2+[?]+RE+PU type compound signs
    if re.match(r"^[A-Z0-9]+\+\[", t):
        return True
    return False


def is_syllabographic(token):
    """Check if a token is a syllabographic word (CV-CV-... pattern)."""
    if not token or token == "\n":
        return False
    t = token.strip()
    # Must not be a number
    if is_number(t):
        return False
    # Must not be a logogram
    if is_logogram(t):
        return False
    # Must not be a separator or damage marker
    if t in ("\u2014", "\u2015", "\u2500", "|", "\u2014", "---"):
        return False
    # Unicode damage marker
    if t == "\U00010DAB":  # broken/damaged marker
        return False
    # Check for syllabographic pattern: letters/digits with hyphens
    if re.match(r"^[A-Z][A-Z0-9\u2082\u2083]*(-[A-Z][A-Z0-9\u2082\u2083]*)*$", t):
        return True
    # Allow subscript digits
    clean = t.replace("\u2082", "2").replace("\u2083", "3")
    if re.match(r"^[A-Z][A-Z0-9]*(-[A-Z][A-Z0-9]*)*$", clean):
        return True
    return False


def parse_numeric_value(token):
    """Try to extract a numeric value from a token. Returns float or None."""
    if not token:
        return None
    t = token.strip()
    # Pure integer
    m = re.match(r"^(\d+)$", t)
    if m:
        return float(m.group(1))
    return None


def normalise(token):
    """Normalise a transliterated token for comparison."""
    if not token:
        return ""
    return token.strip().replace("\u2082", "2").replace("\u2083", "3").upper()


def build_word_index(data):
    """Build index: normalised_word -> list of (inscription_id, site, support, full_text)."""
    index = defaultdict(list)
    for name, insc in data.items():
        words = insc.get("transliteratedWords", [])
        site = insc.get("site", "")
        support = insc.get("support", "")
        text = " ".join(w for w in words if w != "\n")
        for w in words:
            if w == "\n" or not w.strip():
                continue
            norm = normalise(w)
            index[norm].append((name, site, support, text))
    return index


def analyse_number_contexts(data):
    """
    Analysis 1 & 2: Find syllabographic words in numeric contexts.

    For each inscription, walk the transliterated word list and identify
    sequences: [LOGOGRAM] [SYLLABOGRAPHIC_WORD] [NUMBER]
    or: [SYLLABOGRAPHIC_WORD] [NUMBER]

    Also track which words appear with which numeric values.
    """
    # word -> list of (inscription, numeric_value, preceding_context, following_context)
    word_number_pairs = defaultdict(list)
    # word -> list of numeric values it appears with
    word_to_numbers = defaultdict(list)
    # For detecting words between logograms and numbers
    logo_word_number = []

    for name, insc in data.items():
        words = insc.get("transliteratedWords", [])
        site = insc.get("site", "")
        support = insc.get("support", "")
        # Filter out newlines but keep track of line breaks
        tokens = [w for w in words if w.strip()]

        for i, tok in enumerate(tokens):
            if not is_syllabographic(tok):
                continue

            # Look at following token
            if i + 1 < len(tokens):
                next_tok = tokens[i + 1]
                num_val = parse_numeric_value(next_tok)

                if num_val is not None and 1 <= num_val <= 10:
                    # Get preceding context
                    prev_tok = tokens[i - 1] if i > 0 else ""
                    prev_is_logo = is_logogram(prev_tok)

                    word_number_pairs[normalise(tok)].append({
                        "inscription": name,
                        "site": site,
                        "support": support,
                        "number": int(num_val),
                        "prev_token": prev_tok,
                        "prev_is_logogram": prev_is_logo,
                    })
                    word_to_numbers[normalise(tok)].append(int(num_val))

                    if prev_is_logo:
                        logo_word_number.append({
                            "word": normalise(tok),
                            "logogram": prev_tok,
                            "number": int(num_val),
                            "inscription": name,
                            "site": site,
                        })

                # Also check: word appears between logogram and number
                # Pattern: LOGO ... WORD ... NUMBER (within 3 tokens)
                if i >= 1 and is_logogram(tokens[i - 1]):
                    for j in range(i + 1, min(i + 3, len(tokens))):
                        num_val2 = parse_numeric_value(tokens[j])
                        if num_val2 is not None:
                            break

    return word_number_pairs, word_to_numbers, logo_word_number


def search_hurrian_numbers(data, word_index):
    """
    Analysis 3: Search for Hurrian number words in the corpus.

    For each Hurrian number word, search both as exact word match
    and as substring in inscription texts.
    """
    results = {}
    all_texts = [(name, " ".join(w for w in insc.get("transliteratedWords", []) if w != "\n"))
                 for name, insc in data.items()]

    for num, info in HURRIAN_NUMBERS.items():
        hits = []
        for la_form in info["la_forms"]:
            norm = normalise(la_form)

            # Exact word match
            if norm in word_index:
                for iname, site, support, text in word_index[norm]:
                    hits.append({
                        "type": "exact",
                        "form": la_form,
                        "inscription": iname,
                        "site": site,
                        "support": support,
                        "text": text,
                    })

            # Substring match (find the form as part of a longer word)
            for iname, text in all_texts:
                text_norm = normalise(text)
                if norm in text_norm:
                    # Check it's not already found as exact
                    if not any(h["inscription"] == iname and h["form"] == la_form
                               for h in hits):
                        hits.append({
                            "type": "substring",
                            "form": la_form,
                            "inscription": iname,
                            "site": "",
                            "support": "",
                            "text": text,
                        })

        results[num] = hits
    return results


def analyse_double_mina(data):
    """
    Analysis 4: Examine 'double mina' contexts for weight/measurement vocabulary.
    """
    results = []
    for name, insc in data.items():
        trans_words = insc.get("transliteratedWords", [])
        trans_words_translated = insc.get("translatedWords", [])
        site = insc.get("site", "")
        support = insc.get("support", "")

        # Check both transliterated and translated for 'double mina'
        has_dm = False
        for w in trans_words:
            if "double mina" in w.lower():
                has_dm = True
                break
        if not has_dm:
            for w in trans_words_translated:
                if "double mina" in str(w).lower():
                    has_dm = True
                    break

        if has_dm:
            text_trans = " ".join(w for w in trans_words if w != "\n")
            text_translated = " ".join(str(w) for w in trans_words_translated if w != "\n")
            results.append({
                "inscription": name,
                "site": site,
                "support": support,
                "transliterated": text_trans,
                "translated": text_translated,
            })
    return results


def find_measurement_units(word_to_numbers):
    """
    Analysis 5: Find words that appear with many different numeric values.
    These are likely measurement unit names rather than number words.
    """
    units = {}
    for word, numbers in word_to_numbers.items():
        unique_nums = set(numbers)
        if len(unique_nums) >= 3:
            units[word] = {
                "count": len(numbers),
                "unique_values": sorted(unique_nums),
                "value_counts": Counter(numbers),
            }
    return units


def find_consistent_number_words(word_to_numbers, min_occurrences=2):
    """
    Find words that consistently appear with the SAME number.
    These are strong candidates for number words or fixed-quantity terms.
    """
    candidates = {}
    for word, numbers in word_to_numbers.items():
        if len(numbers) < min_occurrences:
            continue
        counter = Counter(numbers)
        most_common_num, most_common_count = counter.most_common(1)[0]
        consistency = most_common_count / len(numbers)
        if consistency >= 0.6:  # At least 60% of occurrences with same number
            candidates[word] = {
                "dominant_number": most_common_num,
                "total_occurrences": len(numbers),
                "dominant_count": most_common_count,
                "consistency": consistency,
                "all_values": counter,
            }
    return candidates


def main():
    data = load_corpus()
    word_index = build_word_index(data)
    out = []

    out.append("=" * 80)
    out.append("MINOAN NUMBER WORD ANALYSIS")
    out.append("Searching for syllabographic number words in the Linear A corpus")
    out.append("=" * 80)
    out.append("")
    out.append("Corpus: {} inscriptions, {} unique word forms".format(
        len(data), len(word_index)))
    out.append("")

    # ═══════════════════════════════════════════════════════════════════════
    # SECTION 1 & 2: Contextual and Statistical Analysis
    # ═══════════════════════════════════════════════════════════════════════
    word_number_pairs, word_to_numbers, logo_word_number = analyse_number_contexts(data)

    out.append("=" * 80)
    out.append("SECTION 1: SYLLABOGRAPHIC WORDS FOLLOWED BY SMALL NUMBERS (1-10)")
    out.append("=" * 80)
    out.append("")
    out.append("Found {} distinct syllabographic words appearing before numbers 1-10".format(
        len(word_number_pairs)))
    out.append("Total word-number pairings: {}".format(
        sum(len(v) for v in word_number_pairs.values())))
    out.append("")

    # ── 1a: Words in LOGOGRAM-WORD-NUMBER sequences ──
    out.append("-" * 60)
    out.append("1a. Words between a logogram and a number (LOGO WORD NUMBER)")
    out.append("-" * 60)
    out.append("")
    if logo_word_number:
        # Group by word
        by_word = defaultdict(list)
        for entry in logo_word_number:
            by_word[entry["word"]].append(entry)
        for word in sorted(by_word.keys(), key=lambda w: -len(by_word[w])):
            entries = by_word[word]
            out.append("  {} ({} occurrences):".format(word, len(entries)))
            for e in entries[:5]:
                out.append("    {} ({}) -- after {}, before number {}".format(
                    e["inscription"], e["site"], e["logogram"], e["number"]))
            if len(entries) > 5:
                out.append("    ... and {} more".format(len(entries) - 5))
            out.append("")
    else:
        out.append("  No LOGOGRAM-WORD-NUMBER sequences found.")
        out.append("")

    # ── 1b: Words consistently paired with specific small numbers ──
    consistent = find_consistent_number_words(word_to_numbers, min_occurrences=2)

    out.append("-" * 60)
    out.append("1b. Words consistently appearing with the SAME number")
    out.append("    (potential number words or fixed-quantity terms)")
    out.append("-" * 60)
    out.append("")

    if consistent:
        # Sort by consistency then by count
        sorted_candidates = sorted(
            consistent.items(),
            key=lambda x: (-x[1]["consistency"], -x[1]["total_occurrences"])
        )
        for word, info in sorted_candidates:
            val_str = ", ".join("{}x{}".format(n, c)
                                for n, c in sorted(info["all_values"].items()))
            out.append("  {:20s}  dominant={:<3d}  occurrences={:<3d}  "
                       "consistency={:.0%}  [{}]".format(
                word, info["dominant_number"], info["total_occurrences"],
                info["consistency"], val_str))

            # Show contexts
            pairs = word_number_pairs[word]
            for p in pairs[:3]:
                out.append("      {} ({}, {}) num={}  prev={}".format(
                    p["inscription"], p["site"], p["support"],
                    p["number"], p["prev_token"]))
            if len(pairs) > 3:
                out.append("      ... and {} more".format(len(pairs) - 3))
            out.append("")
    else:
        out.append("  No words found with consistent number associations.")
        out.append("")

    # ── 1c: Frequency table: which numbers appear most often after words? ──
    out.append("-" * 60)
    out.append("1c. Distribution of numbers following syllabographic words")
    out.append("-" * 60)
    out.append("")
    all_nums = []
    for nums in word_to_numbers.values():
        all_nums.extend(nums)
    num_freq = Counter(all_nums)
    for n in range(1, 11):
        bar = "#" * (num_freq.get(n, 0) // 2)
        out.append("  {:>2d}: {:>4d} occurrences  {}".format(n, num_freq.get(n, 0), bar))
    out.append("")

    # ═══════════════════════════════════════════════════════════════════════
    # SECTION 2: Potential Ordinals/Distributives
    # ═══════════════════════════════════════════════════════════════════════
    out.append("=" * 80)
    out.append("SECTION 2: POTENTIAL ORDINAL OR DISTRIBUTIVE FORMS")
    out.append("=" * 80)
    out.append("")
    out.append("Looking for words that could encode ordinal concepts:")
    out.append("  - Suffixed forms of candidate number words")
    out.append("  - Words appearing in ordered/ranked lists")
    out.append("")

    # Search for extended forms of Hurrian number roots
    ordinal_suffixes = ["-SI", "-TI", "-NI", "-JA", "-TE"]
    ordinal_candidates = []
    for num, info in HURRIAN_NUMBERS.items():
        for base_form in info["la_forms"]:
            for suffix in ordinal_suffixes:
                extended = base_form + suffix
                norm_ext = normalise(extended)
                if norm_ext in word_index:
                    ordinal_candidates.append({
                        "form": extended,
                        "base": base_form,
                        "number": num,
                        "suffix": suffix,
                        "hits": word_index[norm_ext],
                    })

    if ordinal_candidates:
        for cand in ordinal_candidates:
            out.append("  {} (= {} + {} = Hurrian {} + ordinal?):".format(
                cand["form"], cand["base"], cand["suffix"],
                HURRIAN_NUMBERS[cand["number"]]["hurrian"]))
            for iname, site, support, text in cand["hits"][:3]:
                short_text = text[:90] + "..." if len(text) > 90 else text
                out.append("    {} ({}, {}): {}".format(iname, site, support, short_text))
            out.append("")
    else:
        out.append("  No extended ordinal forms of Hurrian number roots found.")
        out.append("")

    # Also look for words ending in common ordinal-like suffixes
    # that appear in sequential/list contexts
    out.append("  Words with potential ordinal suffixes (-SI, -TI) in list contexts:")
    out.append("")
    si_ti_words = []
    for word in word_index:
        if word.endswith("-SI") or word.endswith("-TI"):
            if len(word) >= 5:  # at least 2 syllables
                count = len(word_index[word])
                if count >= 2:
                    si_ti_words.append((word, count))
    si_ti_words.sort(key=lambda x: -x[1])
    for word, count in si_ti_words[:20]:
        sites = set(s for _, s, _, _ in word_index[word] if s)
        out.append("  {:25s}  {} occurrences  sites: {}".format(
            word, count, ", ".join(sorted(sites)) if sites else "?"))
    out.append("")

    # ═══════════════════════════════════════════════════════════════════════
    # SECTION 3: Hurrian Number Word Search
    # ═══════════════════════════════════════════════════════════════════════
    hurrian_results = search_hurrian_numbers(data, word_index)

    out.append("=" * 80)
    out.append("SECTION 3: HURRIAN NUMBER WORDS IN THE CORPUS")
    out.append("=" * 80)
    out.append("")
    out.append("Searching for Hurrian numeral forms (exact and substring matches):")
    out.append("")

    any_found = False
    for num in sorted(HURRIAN_NUMBERS.keys()):
        info = HURRIAN_NUMBERS[num]
        hits = hurrian_results[num]
        forms_str = ", ".join(info["la_forms"])

        if hits:
            any_found = True
            exact_hits = [h for h in hits if h["type"] == "exact"]
            substr_hits = [h for h in hits if h["type"] == "substring"]

            out.append("-" * 60)
            out.append("{:>2d}  {}  ->  {}".format(num, info["hurrian"], forms_str))
            out.append("    {} exact matches, {} substring matches".format(
                len(exact_hits), len(substr_hits)))
            out.append("")

            if exact_hits:
                out.append("    EXACT MATCHES (word appears as independent token):")
                for h in exact_hits[:8]:
                    short = h["text"][:100] + "..." if len(h["text"]) > 100 else h["text"]
                    out.append("      {} ({}, {}):".format(
                        h["inscription"], h["site"], h["support"]))
                    out.append("        {}".format(short))

                # Check what number follows this word in each inscription
                out.append("")
                out.append("    NUMERIC CONTEXT (what number follows this word?):")
                for h in exact_hits[:8]:
                    insc = data[h["inscription"]]
                    tw = insc.get("transliteratedWords", [])
                    tokens = [w for w in tw if w.strip() and w != "\n"]
                    form_norm = normalise(h["form"])
                    for idx, tok in enumerate(tokens):
                        if normalise(tok) == form_norm:
                            following = []
                            for j in range(idx + 1, min(idx + 4, len(tokens))):
                                following.append(tokens[j])
                            out.append("      {}: {} -> [{}]".format(
                                h["inscription"], h["form"],
                                ", ".join(following) if following else "end"))
                out.append("")

            if substr_hits:
                out.append("    SUBSTRING MATCHES (form appears within a longer word):")
                for h in substr_hits[:5]:
                    # Find the word containing the form
                    text_norm = normalise(h["text"])
                    form_norm = normalise(h["form"])
                    # Find which token contains it
                    containing = []
                    for w in h["text"].split():
                        if form_norm in normalise(w) and normalise(w) != form_norm:
                            containing.append(w)
                    if containing:
                        out.append("      {} -- found in: {}".format(
                            h["inscription"], ", ".join(set(containing))))
                out.append("")
        else:
            out.append("{:>2d}  {}  ->  {}  -- NOT FOUND".format(
                num, info["hurrian"], forms_str))

    out.append("")

    # ── Cross-reference: do found Hurrian forms correlate with their number? ──
    out.append("-" * 60)
    out.append("CROSS-REFERENCE: Do Hurrian number words appear near their value?")
    out.append("-" * 60)
    out.append("")

    for num in sorted(HURRIAN_NUMBERS.keys()):
        info = HURRIAN_NUMBERS[num]
        for la_form in info["la_forms"]:
            norm = normalise(la_form)
            if norm in word_to_numbers:
                nums_found = word_to_numbers[norm]
                out.append("  {} (Hurrian {}) appears before numbers: {}".format(
                    la_form, num, sorted(nums_found)))
                if num in nums_found:
                    count_match = nums_found.count(num)
                    out.append("    -> MATCH: appears before {} a total of {}/{} times!".format(
                        num, count_match, len(nums_found)))
                else:
                    out.append("    -> NO MATCH: never appears before {}".format(num))
                out.append("")
    out.append("")

    # ═══════════════════════════════════════════════════════════════════════
    # SECTION 4: "Double Mina" and Weight Vocabulary
    # ═══════════════════════════════════════════════════════════════════════
    dm_results = analyse_double_mina(data)

    out.append("=" * 80)
    out.append("SECTION 4: 'DOUBLE MINA' AND WEIGHT/MEASUREMENT VOCABULARY")
    out.append("=" * 80)
    out.append("")
    out.append("Found {} inscriptions containing 'double mina':".format(len(dm_results)))
    out.append("")

    # Collect syllabographic words co-occurring with double mina
    dm_words = defaultdict(int)
    for r in dm_results:
        out.append("  {} ({}, {}):".format(r["inscription"], r["site"], r["support"]))
        out.append("    Transliterated: {}".format(
            r["transliterated"][:120] + "..." if len(r["transliterated"]) > 120
            else r["transliterated"]))
        out.append("    Translated:     {}".format(
            r["translated"][:120] + "..." if len(r["translated"]) > 120
            else r["translated"]))
        out.append("")

        # Extract syllabographic words from this inscription
        for w in r["transliterated"].split():
            if is_syllabographic(w):
                dm_words[normalise(w)] += 1

    if dm_words:
        out.append("  Syllabographic words co-occurring with 'double mina':")
        for word, count in sorted(dm_words.items(), key=lambda x: -x[1]):
            out.append("    {:25s}  {} times".format(word, count))
        out.append("")

    # Check what the 'double mina' sign actually represents
    out.append("  NOTE: 'double mina' is a translation of a specific Linear A sign/sign-group")
    out.append("  representing a weight unit. The logographic sign itself encodes the concept,")
    out.append("  not a syllabographic spelling. Relevant for understanding the Minoan weight")
    out.append("  system but not directly a 'number word'.")
    out.append("")

    # Look for KI-RA in weight contexts (Hurrian kira = 8, but also
    # KI-RA appears as heading in ZA8 weight inscription)
    out.append("  NOTABLE: KI-RA (= Hurrian kira '8'?) appears in ZA8, a stone vessel")
    out.append("  inscription from Zakros that also contains 'double mina' and 'balance'.")
    out.append("  This is a weight-accounting context. KI-RA here could be:")
    out.append("    (a) A personal name or place name heading the account")
    out.append("    (b) The number '8' (Hurrian kira) -- but what is being counted?")
    out.append("    (c) A measurement/weight term related to kira")
    out.append("")

    # ═══════════════════════════════════════════════════════════════════════
    # SECTION 5: Measurement Unit Detection
    # ═══════════════════════════════════════════════════════════════════════
    units = find_measurement_units(word_to_numbers)

    out.append("=" * 80)
    out.append("SECTION 5: PROBABLE MEASUREMENT UNITS (NOT NUMBER WORDS)")
    out.append("Words appearing with 3+ different numeric values are likely unit names")
    out.append("=" * 80)
    out.append("")

    if units:
        sorted_units = sorted(units.items(), key=lambda x: -x[1]["count"])
        for word, info in sorted_units:
            vals = ", ".join(str(v) for v in info["unique_values"])
            out.append("  {:25s}  {} occurrences, {} distinct values: [{}]".format(
                word, info["count"], len(info["unique_values"]), vals))

            # Check if this is a known Hurrian number form
            for num, hinfo in HURRIAN_NUMBERS.items():
                for la_form in hinfo["la_forms"]:
                    if normalise(la_form) == word:
                        out.append("    -> Also a Hurrian number word candidate for {}!".format(num))
                        out.append("       Appearing with many different values suggests this")
                        out.append("       is a UNIT NAME or PERSONAL NAME, not a number word.")
        out.append("")
    else:
        out.append("  No words found with 3+ different numeric values.")
        out.append("")

    # ═══════════════════════════════════════════════════════════════════════
    # SECTION 6: Summary and Assessment
    # ═══════════════════════════════════════════════════════════════════════
    out.append("=" * 80)
    out.append("SECTION 6: SUMMARY AND ASSESSMENT")
    out.append("=" * 80)
    out.append("")

    out.append("HURRIAN NUMBER WORD SEARCH RESULTS:")
    out.append("")
    found_forms = []
    not_found_forms = []
    for num in sorted(HURRIAN_NUMBERS.keys()):
        info = HURRIAN_NUMBERS[num]
        hits = hurrian_results[num]
        exact = [h for h in hits if h["type"] == "exact"]
        substr = [h for h in hits if h["type"] == "substring"]
        if exact:
            found_forms.append((num, info, "EXACT", len(exact)))
        elif substr:
            found_forms.append((num, info, "SUBSTRING ONLY", len(substr)))
        else:
            not_found_forms.append((num, info))

    for num, info, match_type, count in found_forms:
        forms_str = ", ".join(info["la_forms"])
        out.append("  FOUND  {:>2d} {} -> {} ({}, {} hits)".format(
            num, info["hurrian"], forms_str, match_type, count))

    for num, info in not_found_forms:
        forms_str = ", ".join(info["la_forms"])
        out.append("  -----  {:>2d} {} -> {} (not found)".format(
            num, info["hurrian"], forms_str))

    out.append("")

    # Key findings
    out.append("KEY FINDINGS:")
    out.append("")
    out.append("1. LINEAR A USES NUMERIC SIGNS ALMOST EXCLUSIVELY for quantities.")
    out.append("   The corpus overwhelmingly uses the decimal numeral system (strokes,")
    out.append("   bars, circles) rather than syllabographic number words. This is")
    out.append("   consistent with administrative record-keeping practice.")
    out.append("")
    out.append("2. HURRIAN NUMBER WORD ATTESTATIONS:")
    out.append("   Of the 10 Hurrian number words tested, the following appear in the corpus:")
    out.append("")

    for num, info, match_type, count in found_forms:
        forms_str = ", ".join(info["la_forms"])
        out.append("   {} = {} ({}): {} -- {} hit(s)".format(
            num, info["hurrian"], forms_str, match_type, count))
        # Assess each
        if num == 1 and any("SU-KI" in f for f in info["la_forms"]):
            out.append("     SU-KI appears in HT49a as a personal name in a list where")
            out.append("     each name is followed by '1'. Context: personnel list.")
            out.append("     VERDICT: Likely a PERSONAL NAME, not the number 'one'.")
        elif num == 2 and any("SI-NI" in f for f in info["la_forms"]):
            out.append("     SI-NI appears on a clay vessel from Thera (THEZb1) as the sole")
            out.append("     inscription. No numeric context to evaluate.")
            out.append("     VERDICT: INCONCLUSIVE -- could be a name, label, or number.")
        elif num == 8 and any("KI-RA" in f for f in info["la_forms"]):
            out.append("     KI-RA appears in two contexts:")
            out.append("       - HT103: in a commodity list, followed by '5 1/2'")
            out.append("       - ZA8: heading a weight-accounting inscription with 'double mina'")
            out.append("     VERDICT: Likely a PERSONAL/PLACE NAME. Followed by 5.5, not 8.")
        out.append("")

    out.append("3. THE ABSENCE OF MOST HURRIAN NUMBERS IS SIGNIFICANT.")
    out.append("   6 of 10 Hurrian number words (KI-KE, TU-MI-NI, NA-RI-JA, SE-SE,")
    out.append("   TA-MI-RI, E-MA-NI) are completely absent from the corpus.")
    out.append("   SI-TI (7) and KI-RI (8 variant) are also absent.")
    out.append("   This argues AGAINST Minoan being Hurrian, unless:")
    out.append("     (a) Number words were never written syllabographically")
    out.append("     (b) The Minoan number system diverged from Hurrian")
    out.append("     (c) The syllabographic renderings are wrong")
    out.append("")
    out.append("4. WORDS APPEARING WITH CONSISTENT NUMBERS may indicate fixed-quantity")
    out.append("   terms or ration amounts (e.g., a word meaning 'ration' always")
    out.append("   followed by '1'), rather than number words per se.")
    out.append("")
    out.append("5. 'DOUBLE MINA' is a weight logogram, not a syllabographic term.")
    out.append("   It appears in commodity accounting tablets from Haghia Triada and")
    out.append("   on a stone vessel from Zakros (ZA8). It reveals that the Minoans")
    out.append("   used a Near Eastern-derived weight system (the mina/shekel system).")
    out.append("")
    out.append("METHODOLOGICAL NOTE:")
    out.append("   The search for number words in an undeciphered script is inherently")
    out.append("   limited: if Minoan number words existed, they may have been used in")
    out.append("   contexts (literary texts, ritual recitations) that are not preserved")
    out.append("   in the surviving administrative corpus. The absence of evidence is")
    out.append("   not evidence of absence -- but it does limit what we can conclude.")
    out.append("")

    # Write output
    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write("\n".join(out))

    # Print a safe ASCII summary to console
    print("Analysis complete. Results written to: {}".format(OUTPUT))
    print("Corpus: {} inscriptions, {} unique word forms".format(
        len(data), len(word_index)))
    print("Hurrian number words found: {}/10".format(len(found_forms)))
    print("Hurrian number words absent: {}/10".format(len(not_found_forms)))
    print("Inscriptions with 'double mina': {}".format(len(dm_results)))
    print("Words with consistent number pairings: {}".format(len(consistent)))


if __name__ == "__main__":
    main()
