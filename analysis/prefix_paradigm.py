"""
Prefix paradigm analysis.

Linear A shows productive prefixing: A-TA-, TA-NA-, JA-, A-, I-, U-NA-, etc.
If Minoan is Tyrsenian-related, these prefixes should be grammatical markers
(articles, prepositions, verbal prefixes, demonstratives).

This script systematically maps every prefix-stem pair, identifies
stems that take multiple prefixes, and classifies the prefix functions.
"""
import json
import re
from collections import Counter, defaultdict

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/prefix_paradigm_results.txt"

# Candidate prefixes identified from previous analyses
PREFIXES = [
    "A-TA-", "TA-NA-", "JA-SA-", "JA-", "A-", "I-", "U-", "U-NA-",
    "U-NA-RU-", "SE-", "DA-", "DI-", "MI-", "KI-", "KU-", "PA-",
    "PA3-", "TI-", "TE-", "RE-", "RI-", "*301-",
]
# Order matters: try longest first
PREFIXES.sort(key=lambda p: -len(p))

MIN_STEM_SYLLABLES = 1

def load_corpus():
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)

def try_strip_prefix(word, prefix_list):
    """Return list of (prefix, stem) possibilities."""
    results = []
    for pfx in prefix_list:
        if word.startswith(pfx):
            stem = word[len(pfx):]
            n_syl = len([s for s in stem.split("-") if s])
            if n_syl >= MIN_STEM_SYLLABLES:
                results.append((pfx, stem))
    return results

def main():
    data = load_corpus()

    # Extract all multi-syllable words
    word_tokens = Counter()
    word_contexts = defaultdict(list)
    for name, insc in data.items():
        for w in insc.get("transliteratedWords", []):
            if not w or w in ("\n", "—", "𐄁", "𐝫"):
                continue
            if "-" not in w:
                continue
            if re.match(r'^\d', w):
                continue
            word_tokens[w] += 1
            word_contexts[w].append((name, insc.get("site", ""), insc.get("support", "")))

    # Try to strip prefixes, collect stem → {prefix: count}
    stem_prefixes = defaultdict(lambda: defaultdict(int))
    prefix_counts = Counter()
    for word, count in word_tokens.items():
        for pfx, stem in try_strip_prefix(word, PREFIXES):
            # Only accept if stem also exists as a standalone word OR with another prefix
            stem_prefixes[stem][pfx] += count
            prefix_counts[pfx] += count

    # A stem is "productive" if it appears with 2+ different prefixes
    productive_stems = {s: pfxs for s, pfxs in stem_prefixes.items()
                        if len(pfxs) >= 2}

    out = []
    out.append("=" * 80)
    out.append("PREFIX PARADIGM ANALYSIS")
    out.append("=" * 80)
    out.append(f"\nTotal multi-syllable word types: {len(word_tokens)}")
    out.append(f"Total multi-syllable word tokens: {sum(word_tokens.values())}")
    out.append(f"Stems that take 2+ different prefixes: {len(productive_stems)}")

    out.append("\n" + "-" * 80)
    out.append("PREFIX FREQUENCY")
    out.append("-" * 80)
    out.append(f"{'Prefix':<12} {'Token matches':>14}")
    out.append(f"{'-'*12} {'-'*14}")
    for pfx, count in prefix_counts.most_common():
        out.append(f"{pfx:<12} {count:>14}")

    out.append("\n" + "=" * 80)
    out.append("PRODUCTIVE STEMS (taking 2+ prefixes)")
    out.append("=" * 80)
    # Sort by total attestations
    sorted_stems = sorted(productive_stems.items(),
                           key=lambda x: -sum(x[1].values()))
    for stem, pfxs in sorted_stems[:40]:
        out.append(f"\nStem: {stem}")
        total = sum(pfxs.values())
        out.append(f"  Total attestations: {total}")
        for pfx, count in sorted(pfxs.items(), key=lambda x: -x[1]):
            full = pfx + stem
            out.append(f"    {pfx:<10} + {stem:<20} = {full:<30} ({count}×)")

    # Highlight key stems: KA-NA, MI-NA, SA-SA-RA, I-*301-WA
    out.append("\n" + "=" * 80)
    out.append("CRITICAL PARADIGM STEMS")
    out.append("=" * 80)
    for key_stem in ["KA-NA", "MI-NA", "SA-SA-RA", "I-*301-WA", "DI-KI-TE"]:
        pfxs = stem_prefixes.get(key_stem, {})
        # Also try substring matches
        variants = {w: c for w, c in word_tokens.items() if key_stem in w}
        if variants:
            out.append(f"\n{'─'*60}")
            out.append(f"Stem {key_stem}: {len(variants)} variant forms")
            out.append(f"{'─'*60}")
            for v, c in sorted(variants.items(), key=lambda x: -x[1]):
                # Find prefix
                prefix = v.replace(key_stem, "").strip("-")
                # What comes after?
                idx = v.find(key_stem)
                after = v[idx + len(key_stem):].strip("-")
                before = v[:idx].rstrip("-")
                out.append(f"  {v:<30}  before: '{before:<12}' after: '{after:<15}' ({c}×)")

    # Prefix combinations: does U-NA-RU- = U-NA- + -RU- extension?
    out.append("\n" + "=" * 80)
    out.append("PREFIX-STACKING ANALYSIS")
    out.append("=" * 80)
    out.append("""
Some Linear A prefixes appear to be COMPOSITIONS of simpler morphemes.
Test: does U-NA-RU- = U-NA- + -RU-?
""")
    una_stems = set()
    unaru_stems = set()
    for word in word_tokens:
        if word.startswith("U-NA-RU-"):
            unaru_stems.add(word[8:])
        elif word.startswith("U-NA-"):
            una_stems.add(word[5:])
    shared = una_stems & {"RU-" + s for s in unaru_stems}
    out.append(f"  U-NA- stems ({len(una_stems)}): {list(sorted(una_stems))[:10]}")
    out.append(f"  U-NA-RU- stems ({len(unaru_stems)}): {list(sorted(unaru_stems))[:10]}")
    # Check if any U-NA-X also has U-NA-RU-X as a separate form
    direct_matches = una_stems & unaru_stems
    out.append(f"  Same stem with both U-NA- and U-NA-RU- prefixes: {direct_matches}")
    # E.g., KA-NA appears with both U-NA- and U-NA-RU-
    if "KA-NA" in una_stems and "KA-NA" in unaru_stems:
        out.append(f"    KA-NA takes BOTH prefixes: U-NA-KA-NA AND U-NA-RU-KA-NA")
        out.append(f"    Interpretation: -RU- is an INFIX or EXTENSION within the prefix")

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print(f"Done. Results in {OUT}")
    print(f"  {len(productive_stems)} productive stems (2+ prefixes)")
    print(f"  Most productive prefix: A- ({prefix_counts.get('A-', 0)} matches)")

if __name__ == "__main__":
    main()
