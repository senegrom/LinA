"""
Morphological stripping analysis of Linear A corpus.

Strips known suffixes and prefixes from syllabographic words to identify
stems, inflectional paradigms, and test the case system hypothesis.

Based on confirmed affixes from the libation formula and Eteocretan comparison.
"""

import json
import re
from collections import defaultdict, Counter
from pathlib import Path

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

DATA_PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUTPUT_PATH = "E:/OneDrive/Coding/LinA/analysis/morphology_strip_results.txt"

# Confirmed suffixes (single syllable endings to strip), ordered longest first
# so that multi-character suffixes match before single-character ones.
SUFFIXES = [
    "ME",   # pronominal ("she/it")
    "MA",   # pronominal variant
    "NA",   # pertinentive ("of/from")
    "TE",   # allative ("to/toward")
    "SI",   # genitive?
    "TI",   # case ending (alternates with -SI)
    "RE",   # case ending
    "JA",   # default case form
    "E",    # case ending (alternates with -JA)
]

# Confirmed prefixes (multi-syllable or single-syllable, ordered longest first)
PREFIXES = [
    "A-TA-",   # demonstrative/article ("this/the")
    "TA-NA-",  # demonstrative/article variant
    "JA-",     # article / prefix on divine name
    "A-",      # article / prefix
    "I-",      # preposition "in/to"
]

# Known logograms / commodity signs / function words that are NOT personal names
# or meaningful syllabographic vocabulary (to exclude from morphological analysis).
# These come from the translatedWords mapping in the corpus.
KNOWN_LOGOGRAMS_SYLLAB = {
    "KI-RO",        # "owed"
    "KU-RO",        # "total"
    "KA-PA",        # "summary account"
    "DA-I",         # "total"?
    "A-DU",         # "assessment"?
    "E-*82",        # function word
}

# Tablet type classification
RITUAL_SUPPORTS = {"Stone vessel", "Metal object", "Stone object", "Triton"}
ADMIN_SUPPORTS = {"Tablet", "Lames (short thin tablet)", "Nodule", "Roundel",
                  "Sealing", "Label", "3-sided bar", "4-sided bar"}
OTHER_SUPPORTS = {"Clay vessel", "clay vessel", "Graffito", "Inked inscription",
                  "Architecture", "Loom weight", "ivory object"}


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------

def load_corpus():
    """Load the Linear A corpus from JSON."""
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------------------
# Word extraction
# ---------------------------------------------------------------------------

def is_syllabographic_word(word):
    """
    Check if a word is a multi-syllable syllabographic sequence.
    Must have hyphens, no ligature signs (+), no brackets,
    and each part must be a valid syllabic sign.
    """
    if "-" not in word:
        return False
    if "+" in word or "[" in word or "]" in word:
        return False

    parts = word.split("-")
    if len(parts) < 2:
        return False

    for p in parts:
        # Valid syllabic signs: uppercase letters, possibly with subscript digits
        # Also allow undeciphered signs starting with *
        if not re.match(r"^[A-Z][A-Z0-9]*[₂₃₄₅]?$", p) and not p.startswith("*"):
            return False
    return True


def is_number(word):
    """Check if a word is a numeric value."""
    return bool(re.match(r"^[\d\u00b9\u00b2\u00b3\u2070-\u2079\u2044/]+$", word))


def is_separator(word):
    """Check if a word is a separator/punctuation character."""
    if len(word) == 1 and ord(word[0]) > 127:
        return True
    return word in ("\n", "", "\u2014")  # newline, empty, em-dash


def classify_support(support):
    """Classify inscription support type into ritual/admin/other."""
    if support in RITUAL_SUPPORTS:
        return "ritual"
    elif support in ADMIN_SUPPORTS:
        return "admin"
    else:
        return "other"


def extract_words_with_context(corpus):
    """
    Extract all multi-syllable syllabographic words with their contexts.

    Returns list of dicts with:
      - word: the transliterated word
      - inscription: inscription name
      - support: support type
      - site: find site
      - support_class: ritual/admin/other
      - position: index in inscription word list
      - is_heading: True if first word on inscription
      - followed_by_number: True if a number follows
      - adjacent_commodity: the commodity logogram if nearby, else None
    """
    results = []

    for insc_name, insc_data in corpus.items():
        support = insc_data.get("support", "")
        site = insc_data.get("site", "")
        support_class = classify_support(support)

        translit = insc_data.get("transliteratedWords", [])
        translated = insc_data.get("translatedWords", [])

        # Find positions of commodity logograms (where translit != translated)
        commodity_positions = {}
        for i, (tw, trw) in enumerate(zip(translit, translated)):
            if tw != trw and not is_number(tw) and tw not in ("\n", ""):
                commodity_positions[i] = trw

        # Track the real word index (excluding separators, newlines, numbers)
        real_idx = 0
        first_real_word_found = False

        for i, word in enumerate(translit):
            if is_separator(word) or is_number(word):
                continue

            # Skip logogram ligatures (contain +)
            if "+" in word:
                real_idx += 1
                first_real_word_found = True
                continue

            if not is_syllabographic_word(word):
                real_idx += 1
                first_real_word_found = True
                continue

            # Check if word is a known logogram used syllabographically
            if word in KNOWN_LOGOGRAMS_SYLLAB:
                real_idx += 1
                first_real_word_found = True
                continue

            # Determine if followed by a number
            followed_by_num = False
            for j in range(i + 1, min(i + 3, len(translit))):
                nw = translit[j]
                if nw == "\n":
                    continue
                if is_number(nw):
                    followed_by_num = True
                break

            # Find nearest commodity logogram
            adjacent_commodity = None
            for offset in [1, 2, -1, -2]:
                ci = i + offset
                if ci in commodity_positions:
                    adjacent_commodity = commodity_positions[ci]
                    break

            is_heading = not first_real_word_found

            results.append({
                "word": word,
                "inscription": insc_name,
                "support": support,
                "site": site,
                "support_class": support_class,
                "position": real_idx,
                "is_heading": is_heading,
                "followed_by_number": followed_by_num,
                "adjacent_commodity": adjacent_commodity,
            })

            real_idx += 1
            first_real_word_found = True

    return results


# ---------------------------------------------------------------------------
# Morphological stripping
# ---------------------------------------------------------------------------

def strip_suffix(word):
    """
    Attempt to strip a known suffix from the word.

    Returns (stem, suffix) or (word, None) if no suffix matched.
    Only strips if the stem has at least 2 syllables remaining.
    """
    parts = word.split("-")
    if len(parts) < 2:
        return word, None

    last_part = parts[-1]
    for sfx in SUFFIXES:
        if last_part == sfx and len(parts) >= 3:
            # Strip the suffix -- stem must still have 2+ syllables
            stem = "-".join(parts[:-1])
            return stem, sfx

    return word, None


def strip_prefix(word):
    """
    Attempt to strip a known prefix from the word.

    Returns (stem, prefix) or (word, None) if no prefix matched.
    Only strips if the stem has at least 2 syllables remaining.
    """
    for pfx in PREFIXES:
        if word.startswith(pfx):
            remainder = word[len(pfx):]
            # Check remainder has at least 2 syllables
            if "-" in remainder:
                return remainder, pfx.rstrip("-")

    return word, None


def full_strip(word):
    """
    Strip both prefix and suffix from a word to find the stem.

    Returns (stem, prefix_stripped, suffix_stripped).
    """
    stem, prefix = strip_prefix(word)
    stem, suffix = strip_suffix(stem)
    return stem, prefix, suffix


# ---------------------------------------------------------------------------
# Analysis functions
# ---------------------------------------------------------------------------

def build_stem_groups(word_records):
    """
    Group word records by stem after morphological stripping.

    Returns dict: stem -> list of (word, prefix, suffix, record)
    """
    groups = defaultdict(list)

    for rec in word_records:
        word = rec["word"]
        stem, prefix, suffix = full_strip(word)
        groups[stem].append((word, prefix, suffix, rec))

    return groups


def find_productive_stems(stem_groups, min_suffixes=3):
    """
    Find stems that appear with min_suffixes or more different suffixes.
    These have the richest morphological paradigms.
    """
    productive = {}

    for stem, entries in stem_groups.items():
        suffixes_seen = set()
        for word, prefix, suffix, rec in entries:
            # Record suffix (None = bare stem)
            suffixes_seen.add(suffix)

        if len(suffixes_seen) >= min_suffixes:
            productive[stem] = {
                "entries": entries,
                "suffixes": suffixes_seen,
                "suffix_count": len(suffixes_seen),
            }

    return productive


def suffix_frequency(word_records):
    """
    Count how often each suffix appears across the corpus.
    Also break down by support class (ritual vs admin).
    """
    total = Counter()
    by_class = defaultdict(Counter)

    for rec in word_records:
        word = rec["word"]
        _, _, suffix = full_strip(word)
        label = suffix if suffix else "(bare stem)"
        total[label] += 1
        by_class[rec["support_class"]][label] += 1

    return total, by_class


def case_system_test(stem_groups):
    """
    Test the case system hypothesis.

    If -SI/-TI/-E/-JA/-NA/-TE are all case endings, then many stems
    should appear with multiple different endings in different contexts.
    Count how many stems appear with 2+ different endings.
    """
    case_endings = {"SI", "TI", "E", "JA", "NA", "TE", "ME", "MA", "RE"}

    stems_with_multiple = {}
    stems_with_any_ending = 0
    stems_total = 0

    for stem, entries in stem_groups.items():
        stems_total += 1
        endings_seen = set()
        for word, prefix, suffix, rec in entries:
            if suffix in case_endings:
                endings_seen.add(suffix)
            elif suffix is None:
                endings_seen.add("(bare)")

        if endings_seen - {"(bare)"}:
            stems_with_any_ending += 1

        case_only = endings_seen - {"(bare)"}
        if len(case_only) >= 2:
            stems_with_multiple[stem] = {
                "endings": case_only,
                "entries": entries,
            }

    return stems_with_multiple, stems_with_any_ending, stems_total


def suffix_cooccurrence_by_tablet_type(word_records):
    """
    Analyze which suffixes dominate on which tablet types.
    Returns breakdown by support type.
    """
    by_support = defaultdict(Counter)

    for rec in word_records:
        word = rec["word"]
        _, _, suffix = full_strip(word)
        label = suffix if suffix else "(bare stem)"
        by_support[rec["support"]][label] += 1

    return by_support


# ---------------------------------------------------------------------------
# Report generation
# ---------------------------------------------------------------------------

def safe_str(s):
    """Convert string to ASCII-safe representation for output."""
    try:
        s.encode("ascii")
        return s
    except (UnicodeEncodeError, UnicodeDecodeError):
        return s.encode("ascii", errors="replace").decode("ascii")


def write_report(corpus, word_records, output_path):
    """Generate the full analysis report."""
    lines = []

    def w(text=""):
        lines.append(text)

    # Header
    w("=" * 78)
    w("LINEAR A MORPHOLOGICAL STRIPPING ANALYSIS")
    w("=" * 78)
    w()
    w(f"Corpus: {len(corpus)} inscriptions")
    w(f"Extracted syllabographic words: {len(word_records)} tokens")
    unique_words = set(r["word"] for r in word_records)
    w(f"Unique word types: {len(unique_words)}")
    w()

    # --- Section 1: Affix inventory ---
    w("-" * 78)
    w("1. AFFIX INVENTORY USED FOR STRIPPING")
    w("-" * 78)
    w()
    w("SUFFIXES (stripped from end, single syllable):")
    for sfx in SUFFIXES:
        w(f"  -{sfx}")
    w()
    w("PREFIXES (stripped from beginning):")
    for pfx in PREFIXES:
        w(f"  {pfx}")
    w()

    # --- Section 2: Stem groups ---
    stem_groups = build_stem_groups(word_records)
    w("-" * 78)
    w("2. STEM GROUPING RESULTS")
    w("-" * 78)
    w()
    w(f"Total unique stems identified: {len(stem_groups)}")

    # Count stems by number of attested forms
    form_counts = Counter()
    for stem, entries in stem_groups.items():
        unique_forms = set(e[0] for e in entries)
        form_counts[len(unique_forms)] += 1

    w()
    w("Distribution of stems by number of distinct inflected forms:")
    for n in sorted(form_counts.keys()):
        w(f"  {n} form(s):  {form_counts[n]} stems")
    w()

    # --- Section 3: Most productive stems ---
    w("-" * 78)
    w("3. PRODUCTIVE STEMS (3+ different suffixes)")
    w("-" * 78)
    w()

    productive = find_productive_stems(stem_groups, min_suffixes=3)
    w(f"Found {len(productive)} stems with 3+ different suffix forms:")
    w()

    for stem in sorted(productive, key=lambda s: -productive[s]["suffix_count"]):
        info = productive[stem]
        sfx_list = sorted(str(s) for s in info["suffixes"])
        w(f"  STEM: {safe_str(stem)}")
        w(f"  Suffixes ({info['suffix_count']}): {', '.join(sfx_list)}")

        # Collect all attested forms with contexts
        forms = defaultdict(list)
        for word, prefix, suffix, rec in info["entries"]:
            forms[word].append(rec)

        w(f"  Attested forms ({len(forms)}):")
        for form in sorted(forms):
            recs = forms[form]
            tablets = sorted(set(r["inscription"] for r in recs))
            supports = sorted(set(r["support_class"] for r in recs))
            commodities = sorted(set(
                r["adjacent_commodity"] for r in recs
                if r["adjacent_commodity"]
            ))

            tablets_str = ", ".join(tablets[:8])
            if len(tablets) > 8:
                tablets_str += f" ... (+{len(tablets) - 8} more)"

            detail_parts = [f"tablets: {tablets_str}"]
            if commodities:
                detail_parts.append(f"commodities: {', '.join(commodities[:5])}")
            detail_parts.append(f"context: {'/'.join(supports)}")

            w(f"    {safe_str(form):30s}  [{'; '.join(detail_parts)}]")

        w()

    # --- Section 4: All stems with 2+ forms (broader view) ---
    w("-" * 78)
    w("4. STEMS WITH 2+ DISTINCT INFLECTED FORMS (broader paradigms)")
    w("-" * 78)
    w()

    multi_form_stems = {}
    for stem, entries in stem_groups.items():
        unique_forms = set(e[0] for e in entries)
        if len(unique_forms) >= 2:
            suffixes_seen = set(e[2] for e in entries)
            multi_form_stems[stem] = {
                "forms": unique_forms,
                "suffixes": suffixes_seen,
                "count": len(unique_forms),
                "entries": entries,
            }

    w(f"Found {len(multi_form_stems)} stems with 2+ distinct inflected forms:")
    w()

    for stem in sorted(multi_form_stems,
                       key=lambda s: -multi_form_stems[s]["count"]):
        info = multi_form_stems[stem]
        forms_sorted = sorted(info["forms"])
        sfx_sorted = sorted(str(s) for s in info["suffixes"])
        w(f"  {safe_str(stem):30s}  forms: {', '.join(safe_str(f) for f in forms_sorted)}")
        w(f"  {'':30s}  suffixes: {', '.join(sfx_sorted)}")

    w()

    # --- Section 5: Suffix frequency ---
    w("-" * 78)
    w("5. SUFFIX FREQUENCY ACROSS THE CORPUS")
    w("-" * 78)
    w()

    total_sfx, by_class_sfx = suffix_frequency(word_records)
    w("Overall suffix frequency (token count):")
    w()
    w(f"  {'Suffix':<15s} {'Count':>8s} {'%':>8s}")
    w(f"  {'-'*15} {'-'*8} {'-'*8}")
    total_tokens = sum(total_sfx.values())
    for sfx, count in total_sfx.most_common():
        pct = 100.0 * count / total_tokens if total_tokens else 0
        w(f"  {sfx:<15s} {count:>8d} {pct:>7.1f}%")
    w(f"  {'':15s} {'-'*8}")
    w(f"  {'TOTAL':<15s} {total_tokens:>8d}")
    w()

    # Breakdown by support class
    w("Suffix frequency by inscription class:")
    w()
    classes = ["ritual", "admin", "other"]
    for cls in classes:
        if cls not in by_class_sfx:
            continue
        cls_total = sum(by_class_sfx[cls].values())
        w(f"  {cls.upper()} ({cls_total} tokens):")
        for sfx, count in by_class_sfx[cls].most_common(15):
            pct = 100.0 * count / cls_total if cls_total else 0
            w(f"    {sfx:<15s} {count:>6d}  ({pct:5.1f}%)")
        w()

    # --- Section 6: Suffix by tablet type ---
    w("-" * 78)
    w("6. SUFFIX DISTRIBUTION BY SUPPORT TYPE")
    w("-" * 78)
    w()

    by_support = suffix_cooccurrence_by_tablet_type(word_records)
    for support in sorted(by_support, key=lambda s: -sum(by_support[s].values())):
        sup_total = sum(by_support[support].values())
        if sup_total < 5:
            continue
        w(f"  {support} ({sup_total} words):")
        for sfx, count in by_support[support].most_common(10):
            pct = 100.0 * count / sup_total
            w(f"    {sfx:<15s} {count:>5d}  ({pct:5.1f}%)")
        w()

    # --- Section 7: Case system acid test ---
    w("-" * 78)
    w("7. CASE SYSTEM HYPOTHESIS TEST")
    w("-" * 78)
    w()
    w("If -SI/-TI/-E/-JA/-NA/-TE/-ME/-MA/-RE are all case endings,")
    w("we expect the SAME stems to appear with DIFFERENT endings")
    w("in different grammatical contexts.")
    w()

    multi_ending, with_any, total_stems = case_system_test(stem_groups)
    w(f"Total unique stems: {total_stems}")
    w(f"Stems with at least one case ending: {with_any}")
    w(f"Stems with 2+ DIFFERENT case endings: {len(multi_ending)}")
    w()

    if total_stems > 0:
        pct_any = 100.0 * with_any / total_stems
        pct_multi = 100.0 * len(multi_ending) / total_stems
        w(f"  {pct_any:.1f}% of stems show at least one case ending")
        w(f"  {pct_multi:.1f}% of stems show multiple case endings")
        w()

    if with_any > 0:
        pct_multi_of_inflected = 100.0 * len(multi_ending) / with_any
        w(f"  Of stems with any case ending, {pct_multi_of_inflected:.1f}% show "
          f"2+ different endings")
        w()

    w("VERDICT:")
    if len(multi_ending) >= 20:
        w("  STRONG SUPPORT for a productive case system.")
        w(f"  {len(multi_ending)} stems show alternation between case endings,")
        w("  consistent with an agglutinative morphology.")
    elif len(multi_ending) >= 10:
        w("  MODERATE SUPPORT for a case system.")
        w(f"  {len(multi_ending)} stems show alternation, but the sample is limited.")
    elif len(multi_ending) >= 3:
        w("  WEAK SUPPORT. Only a few stems show ending alternation.")
    else:
        w("  INSUFFICIENT EVIDENCE for a productive case system.")
    w()

    w("Stems with multiple case endings (paradigm examples):")
    w()

    for stem in sorted(multi_ending,
                       key=lambda s: -len(multi_ending[s]["endings"])):
        info = multi_ending[stem]
        endings = sorted(info["endings"])
        w(f"  STEM: {safe_str(stem)}")
        w(f"  Case endings ({len(endings)}): {', '.join(endings)}")

        # Show each form with its context
        forms_by_ending = defaultdict(list)
        for word, prefix, suffix, rec in info["entries"]:
            forms_by_ending[suffix or "(bare)"].append((word, rec))

        for ending in sorted(forms_by_ending):
            examples = forms_by_ending[ending]
            form_word = examples[0][0]
            tablets = sorted(set(r["inscription"] for _, r in examples))
            supports = sorted(set(r["support_class"] for _, r in examples))
            tablets_str = ", ".join(tablets[:5])
            if len(tablets) > 5:
                tablets_str += f" (+{len(tablets) - 5})"
            w(f"    -{ending:5s}: {safe_str(form_word):30s}  "
              f"[{'/'.join(supports)}; {tablets_str}]")

        w()

    # --- Section 8: Prefix analysis ---
    w("-" * 78)
    w("8. PREFIX STRIPPING ANALYSIS")
    w("-" * 78)
    w()

    prefix_counts = Counter()
    prefix_stems = defaultdict(set)
    for rec in word_records:
        word = rec["word"]
        stem, prefix, suffix = full_strip(word)
        if prefix:
            prefix_counts[prefix] += 1
            prefix_stems[prefix].add(stem)

    w("Prefix frequency:")
    w()
    for pfx, count in prefix_counts.most_common():
        stem_count = len(prefix_stems[pfx])
        w(f"  {pfx + '-':<10s}  {count:>5d} tokens, {stem_count:>4d} unique stems")
    w()

    # Show which stems appear with AND without a prefix
    w("Stems appearing both with and without prefixes:")
    w()
    bare_stems = set()
    prefixed_stem_map = defaultdict(set)  # stem -> set of prefixes
    for rec in word_records:
        word = rec["word"]
        stem, prefix, suffix = full_strip(word)
        if prefix:
            prefixed_stem_map[stem].add(prefix)
        else:
            bare_stems.add(stem)

    overlapping = set(prefixed_stem_map.keys()) & bare_stems
    w(f"  {len(overlapping)} stems appear both bare and prefixed:")
    for stem in sorted(overlapping):
        prefixes = sorted(prefixed_stem_map[stem])
        # Find all forms
        all_forms = set()
        for rec in word_records:
            s, p, sfx = full_strip(rec["word"])
            if s == stem:
                all_forms.add(rec["word"])
        w(f"    {safe_str(stem):30s}  prefixes: {', '.join(p + '-' for p in prefixes)}")
        w(f"    {'':30s}  forms: {', '.join(safe_str(f) for f in sorted(all_forms))}")
    w()

    # --- Section 9: Full word-stem index ---
    w("-" * 78)
    w("9. COMPLETE WORD-STEM INDEX (all stripped forms)")
    w("-" * 78)
    w()
    w(f"{'Word':<35s} {'Prefix':<10s} {'Stem':<30s} {'Suffix':<8s} {'Count':>5s}")
    w(f"{'-'*35} {'-'*10} {'-'*30} {'-'*8} {'-'*5}")

    # Aggregate by word
    word_info = {}
    word_token_count = Counter()
    for rec in word_records:
        word = rec["word"]
        word_token_count[word] += 1
        if word not in word_info:
            stem, prefix, suffix = full_strip(word)
            word_info[word] = (prefix or "-", stem, suffix or "-")

    for word in sorted(word_info, key=lambda x: (-word_token_count[x], x)):
        prefix, stem, suffix = word_info[word]
        count = word_token_count[word]
        w(f"  {safe_str(word):<35s} {prefix:<10s} {safe_str(stem):<30s} "
          f"{suffix:<8s} {count:>5d}")

    w()

    # --- Section 10: Summary statistics ---
    w("-" * 78)
    w("10. SUMMARY STATISTICS")
    w("-" * 78)
    w()

    words_with_suffix = sum(1 for r in word_records
                            if full_strip(r["word"])[2] is not None)
    words_with_prefix = sum(1 for r in word_records
                            if full_strip(r["word"])[1] is not None)
    words_with_both = sum(1 for r in word_records
                          if full_strip(r["word"])[1] is not None
                          and full_strip(r["word"])[2] is not None)
    words_bare = sum(1 for r in word_records
                     if full_strip(r["word"])[1] is None
                     and full_strip(r["word"])[2] is None)

    w(f"Total word tokens analyzed:           {len(word_records)}")
    w(f"Tokens with a stripped suffix:         {words_with_suffix} "
      f"({100*words_with_suffix/len(word_records):.1f}%)")
    w(f"Tokens with a stripped prefix:         {words_with_prefix} "
      f"({100*words_with_prefix/len(word_records):.1f}%)")
    w(f"Tokens with both prefix and suffix:    {words_with_both} "
      f"({100*words_with_both/len(word_records):.1f}%)")
    w(f"Tokens with no affix stripped (bare):  {words_bare} "
      f"({100*words_bare/len(word_records):.1f}%)")
    w()

    unique_types = set(r["word"] for r in word_records)
    types_with_sfx = set(r["word"] for r in word_records
                         if full_strip(r["word"])[2] is not None)
    types_with_pfx = set(r["word"] for r in word_records
                         if full_strip(r["word"])[1] is not None)

    w(f"Unique word types:                     {len(unique_types)}")
    w(f"Types with a stripped suffix:           {len(types_with_sfx)} "
      f"({100*len(types_with_sfx)/len(unique_types):.1f}%)")
    w(f"Types with a stripped prefix:           {len(types_with_pfx)} "
      f"({100*len(types_with_pfx)/len(unique_types):.1f}%)")
    w()

    w(f"Productive stems (3+ suffix forms):    {len(productive)}")
    w(f"Stems with 2+ case endings:            {len(multi_ending)}")
    w(f"Stems with 2+ distinct forms:          {len(multi_form_stems)}")
    w()

    # --- End ---
    w("=" * 78)
    w("END OF REPORT")
    w("=" * 78)

    # Write output
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    return len(lines)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    corpus = load_corpus()

    word_records = extract_words_with_context(corpus)

    line_count = write_report(corpus, word_records, OUTPUT_PATH)

    # Minimal console output (ASCII only)
    print("Morphological stripping analysis complete.")
    print("Inscriptions: %d" % len(corpus))
    print("Word tokens extracted: %d" % len(word_records))
    print("Unique word types: %d" % len(set(r["word"] for r in word_records)))
    print("Output: %s (%d lines)" % (OUTPUT_PATH, line_count))


if __name__ == "__main__":
    main()
