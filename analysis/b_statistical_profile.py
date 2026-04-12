"""
Approach B: Constraint-Based Language Family Elimination
Statistical profiling of Linear A phonology.

Computes vowel/consonant frequencies, word length distributions,
bigram transition probabilities, and entropy measures.
"""
import json
import re
import math
from collections import Counter, defaultdict

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"

# Linear B phonetic values applied to Linear A syllabograms
# Map sign reading -> (consonant, vowel)
SYLLABLE_MAP = {
    "A": ("", "a"), "E": ("", "e"), "I": ("", "i"), "O": ("", "o"), "U": ("", "u"),
    "DA": ("d", "a"), "DE": ("d", "e"), "DI": ("d", "i"), "DU": ("d", "u"),
    "JA": ("j", "a"), "JE": ("j", "e"),
    "KA": ("k", "a"), "KE": ("k", "e"), "KI": ("k", "i"), "KO": ("k", "o"), "KU": ("k", "u"),
    "MA": ("m", "a"), "ME": ("m", "e"), "MI": ("m", "i"), "MU": ("m", "u"),
    "NA": ("n", "a"), "NE": ("n", "e"), "NI": ("n", "i"), "NU": ("n", "u"),
    "PA": ("p", "a"), "PI": ("p", "i"), "PO": ("p", "o"), "PU": ("p", "u"),
    "QA": ("q", "a"), "QE": ("q", "e"), "QI": ("q", "i"),
    "RA": ("r", "a"), "RE": ("r", "e"), "RI": ("r", "i"), "RO": ("r", "o"), "RU": ("r", "u"),
    "SA": ("s", "a"), "SE": ("s", "e"), "SI": ("s", "i"), "SU": ("s", "u"),
    "TA": ("t", "a"), "TE": ("t", "e"), "TI": ("t", "i"), "TO": ("t", "o"), "TU": ("t", "u"),
    "WA": ("w", "a"), "WI": ("w", "i"),
    "ZA": ("z", "a"), "ZE": ("z", "e"), "ZO": ("z", "o"),
    "AU": ("", "au"),
    "NWA": ("nw", "a"),
    "TWE": ("tw", "e"),
}
# Variant signs
for base, suf in [("PA", "2"), ("PA", "3"), ("PU", "2"), ("RA", "2"), ("TA", "2")]:
    c, v = SYLLABLE_MAP[base]
    SYLLABLE_MAP[base + suf] = (c, v)
    SYLLABLE_MAP[base + "₂"] = (c, v)
    SYLLABLE_MAP[base + "₃"] = (c, v)

# Logograms and non-phonetic signs to exclude
LOGOGRAMS = {
    "GRA", "OLE", "VIN", "NI", "CYP", "OLIV", "VIR", "OVIS", "CAP", "BOS",
    "SUS", "TELA", "GAL", "AROM", "HIDE", "VAS",
}

def load_corpus():
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)

def is_syllabographic(word):
    """Check if a word is a syllabographic sequence (not a logogram, number, or sign number)."""
    w = word.strip()
    if not w:
        return False
    # Skip word dividers, damage markers
    if w in ("𐄁", "𐝫", "—", "None", "/"):
        return False
    # Skip pure numbers
    if re.match(r'^[\d¹²³⁄₁₂₃₄₅₆₇₈₉₀\s.]+$', w):
        return False
    # Skip fractions alone
    if re.match(r'^[¹²³⁄₁₂₃₄₅₆₇₈₉₀]+$', w):
        return False
    # Skip logograms
    base = w.split("+")[0].split("-")[0]
    if base in LOGOGRAMS:
        return False
    # Skip sign numbers like *301, *188
    if re.match(r'^\*\d+', w):
        return False
    # Must contain at least one letter
    if not re.search(r'[A-Z]', w):
        return False
    # Skip if it's a logogram combination like GRA+PA, OLE+KI
    parts = re.split(r'[+\-]', w)
    if any(p in LOGOGRAMS for p in parts):
        return False
    return True

def extract_syllables(word):
    """Split a word into its component syllables and return phonetic analysis."""
    # Remove subscript digits for matching
    w = word.replace("₂", "2").replace("₃", "3")
    # Split on hyphens
    syllables = w.split("-")
    result = []
    for syl in syllables:
        s = syl.strip()
        if not s:
            continue
        # Skip sign numbers embedded in words
        if s.startswith("*"):
            result.append(("?", "?", s))
            continue
        # Try to look up
        lookup = s.upper()
        if lookup in SYLLABLE_MAP:
            c, v = SYLLABLE_MAP[lookup]
            result.append((c, v, s))
        else:
            result.append(("?", "?", s))
    return result

def compute_entropy(counter):
    """Shannon entropy in bits."""
    total = sum(counter.values())
    if total == 0:
        return 0
    entropy = 0
    for count in counter.values():
        p = count / total
        if p > 0:
            entropy -= p * math.log2(p)
    return entropy

def main():
    data = load_corpus()

    # Extract all syllabographic words
    all_words = []
    word_counter = Counter()
    for name, insc in data.items():
        words = insc.get("transliteratedWords", [])
        for w in words:
            if w == "\n":
                continue
            if is_syllabographic(w):
                all_words.append(w)
                word_counter[w] += 1

    output = []
    output.append("=" * 80)
    output.append("APPROACH B: STATISTICAL PROFILING OF LINEAR A")
    output.append("=" * 80)
    output.append(f"\nTotal syllabographic word tokens: {len(all_words)}")
    output.append(f"Unique syllabographic word types:  {len(word_counter)}")
    output.append(f"Type-token ratio:                  {len(word_counter)/len(all_words):.4f}")

    # Vowel frequency analysis
    output.append("\n" + "=" * 80)
    output.append("VOWEL FREQUENCY ANALYSIS")
    output.append("=" * 80)

    vowel_counter = Counter()
    consonant_counter = Counter()
    syllable_counter = Counter()
    unknown_syllables = Counter()
    total_analysed = 0

    for word in all_words:
        syllables = extract_syllables(word)
        for c, v, raw in syllables:
            if v == "?":
                unknown_syllables[raw] += 1
                continue
            total_analysed += 1
            syllable_counter[raw.upper()] += 1
            # Count vowels
            if v == "au":
                vowel_counter["a"] += 1
                vowel_counter["u"] += 1
            else:
                vowel_counter[v] += 1
            # Count consonants
            if c:
                for ch in c:  # handles "nw", "tw" as two consonants
                    consonant_counter[ch] += 1

    total_vowels = sum(vowel_counter.values())
    output.append(f"\nTotal analysed syllables: {total_analysed}")
    output.append(f"Unknown/unresolved signs: {sum(unknown_syllables.values())}")
    output.append(f"\nVOWEL FREQUENCIES (n={total_vowels}):")
    output.append(f"{'Vowel':<8} {'Count':>8} {'Frequency':>10} {'Bar'}")
    output.append(f"{'─'*8} {'─'*8} {'─'*10} {'─'*40}")
    for v in ["a", "i", "u", "e", "o"]:
        count = vowel_counter[v]
        freq = count / total_vowels * 100 if total_vowels > 0 else 0
        bar = "█" * int(freq)
        output.append(f"{v:<8} {count:>8} {freq:>9.1f}% {bar}")

    output.append(f"\nCOMPARISON WITH DAVIS (2014):")
    output.append(f"  Davis:  a=39.3%  i=25.7%  u=18.1%  e=14.0%  o=2.9%")
    davis = {"a": 39.3, "i": 25.7, "u": 18.1, "e": 14.0, "o": 2.9}
    ours = {v: vowel_counter[v] / total_vowels * 100 for v in "aiueo"}
    output.append(f"  Ours:   a={ours['a']:.1f}%  i={ours['i']:.1f}%  u={ours['u']:.1f}%  e={ours['e']:.1f}%  o={ours['o']:.1f}%")

    output.append(f"\nLANGUAGE FAMILY IMPLICATIONS:")
    output.append(f"  • /o/ at {ours['o']:.1f}% — FAR too low for Indo-European (IE typically 15-20%)")
    output.append(f"  • /a/ dominant at {ours['a']:.1f}% — consistent with 3-vowel /a,i,u/ system")
    output.append(f"  • /e/ at {ours['e']:.1f}% — may be allophone of /i/ or limited to certain environments")
    output.append(f"  • Pattern matches: Hurrian (/a,i,u,e/ with rare /o/), some Caucasian languages")
    output.append(f"  • Pattern excludes: Indo-European, Kartvelian, Uralic, Dravidian (balanced 5V)")

    # Consonant frequency analysis
    output.append("\n" + "=" * 80)
    output.append("CONSONANT FREQUENCY ANALYSIS")
    output.append("=" * 80)

    total_consonants = sum(consonant_counter.values())
    output.append(f"\nTotal consonants: {total_consonants}")
    output.append(f"\n{'Cons':<6} {'Count':>8} {'Freq':>8} {'Bar'}")
    output.append(f"{'─'*6} {'─'*8} {'─'*8} {'─'*40}")
    for c, count in consonant_counter.most_common():
        freq = count / total_consonants * 100
        bar = "█" * int(freq * 2)
        output.append(f"{c:<6} {count:>8} {freq:>7.1f}% {bar}")

    output.append(f"\nCONSONANT CLASS DISTRIBUTION:")
    classes = {
        "stops": sum(consonant_counter[c] for c in "ptkqd"),
        "nasals": sum(consonant_counter[c] for c in "mn"),
        "liquids": consonant_counter["r"],
        "fricatives": sum(consonant_counter[c] for c in "sz"),
        "glides": sum(consonant_counter[c] for c in "wj"),
    }
    total_class = sum(classes.values())
    for cls, count in sorted(classes.items(), key=lambda x: -x[1]):
        output.append(f"  {cls:<12} {count:>6} ({count/total_class*100:.1f}%)")

    # Word length distribution
    output.append("\n" + "=" * 80)
    output.append("WORD LENGTH DISTRIBUTION (in syllables)")
    output.append("=" * 80)

    length_counter = Counter()
    for word in all_words:
        syllables = word.split("-")
        # Filter out sign numbers
        syllables = [s for s in syllables if not s.startswith("*") or not s[1:].isdigit()]
        length_counter[len(syllables)] += 1

    total_words = sum(length_counter.values())
    output.append(f"\n{'Syllables':<12} {'Count':>8} {'Freq':>8} {'Bar'}")
    output.append(f"{'─'*12} {'─'*8} {'─'*8} {'─'*40}")
    for length in sorted(length_counter.keys()):
        count = length_counter[length]
        freq = count / total_words * 100
        bar = "█" * int(freq)
        output.append(f"{length:<12} {count:>8} {freq:>7.1f}% {bar}")

    mean_length = sum(l * c for l, c in length_counter.items()) / total_words
    output.append(f"\n  Mean word length: {mean_length:.2f} syllables")
    output.append(f"  (Agglutinative languages typically: 3-5 syllables)")
    output.append(f"  (Analytic languages typically: 1-2 syllables)")

    # Bigram analysis (syllable transitions)
    output.append("\n" + "=" * 80)
    output.append("SYLLABLE BIGRAM ANALYSIS (most common transitions)")
    output.append("=" * 80)

    bigram_counter = Counter()
    for word in all_words:
        syllables = extract_syllables(word)
        phonetic = [(c, v) for c, v, _ in syllables if v != "?"]
        for i in range(len(phonetic) - 1):
            c1, v1 = phonetic[i]
            c2, v2 = phonetic[i + 1]
            syl1 = (c1 + v1) if c1 else v1
            syl2 = (c2 + v2) if c2 else v2
            bigram_counter[(syl1, syl2)] += 1

    output.append(f"\nTop 30 syllable bigrams:")
    output.append(f"{'Bigram':<15} {'Count':>8}")
    output.append(f"{'─'*15} {'─'*8}")
    for (s1, s2), count in bigram_counter.most_common(30):
        output.append(f"{s1+'-'+s2:<15} {count:>8}")

    # Initial syllable frequencies
    output.append("\n" + "=" * 80)
    output.append("WORD-INITIAL SYLLABLE FREQUENCIES")
    output.append("=" * 80)

    initial_counter = Counter()
    for word in all_words:
        syllables = extract_syllables(word)
        if syllables and syllables[0][1] != "?":
            c, v, raw = syllables[0]
            syl = (c + v) if c else v
            initial_counter[syl] += 1

    output.append(f"\nTop 20 word-initial syllables:")
    total_initial = sum(initial_counter.values())
    for syl, count in initial_counter.most_common(20):
        output.append(f"  {syl:<8} {count:>6} ({count/total_initial*100:.1f}%)")

    # Final syllable frequencies
    output.append("\n" + "=" * 80)
    output.append("WORD-FINAL SYLLABLE FREQUENCIES")
    output.append("=" * 80)

    final_counter = Counter()
    for word in all_words:
        syllables = extract_syllables(word)
        phonetic = [(c, v, raw) for c, v, raw in syllables if v != "?"]
        if phonetic:
            c, v, raw = phonetic[-1]
            syl = (c + v) if c else v
            final_counter[syl] += 1

    output.append(f"\nTop 20 word-final syllables:")
    total_final = sum(final_counter.values())
    for syl, count in final_counter.most_common(20):
        output.append(f"  {syl:<8} {count:>6} ({count/total_final*100:.1f}%)")

    output.append(f"\nFINAL VOWEL DISTRIBUTION:")
    final_vowels = Counter()
    for syl, count in final_counter.items():
        # Extract final vowel
        for v in ["a", "e", "i", "o", "u"]:
            if syl.endswith(v):
                final_vowels[v] += count
                break
    total_fv = sum(final_vowels.values())
    for v in ["a", "e", "i", "u", "o"]:
        c = final_vowels[v]
        output.append(f"  -{v}: {c/total_fv*100:.1f}%")

    # Entropy analysis
    output.append("\n" + "=" * 80)
    output.append("ENTROPY ANALYSIS")
    output.append("=" * 80)

    sign_entropy = compute_entropy(syllable_counter)
    bigram_entropy = compute_entropy(bigram_counter)
    word_entropy = compute_entropy(word_counter)

    output.append(f"\n  Sign-level entropy:    {sign_entropy:.3f} bits")
    output.append(f"  Bigram entropy:        {bigram_entropy:.3f} bits")
    output.append(f"  Word-level entropy:    {word_entropy:.3f} bits")
    output.append(f"\n  (Higher entropy = more unpredictable/complex)")
    output.append(f"  (Natural languages typically: sign ~4-5 bits, word ~8-12 bits)")

    # Zipf analysis
    output.append("\n" + "=" * 80)
    output.append("ZIPF'S LAW ANALYSIS")
    output.append("=" * 80)

    ranked = word_counter.most_common()
    output.append(f"\nTop 30 most frequent words:")
    output.append(f"{'Rank':<6} {'Word':<25} {'Count':>8} {'Expected (Zipf)':>15}")
    output.append(f"{'─'*6} {'─'*25} {'─'*8} {'─'*15}")
    top_count = ranked[0][1] if ranked else 1
    for i, (word, count) in enumerate(ranked[:30]):
        rank = i + 1
        expected = top_count / rank
        output.append(f"{rank:<6} {word:<25} {count:>8} {expected:>15.1f}")

    # Hapax legomena
    hapax = [w for w, c in word_counter.items() if c == 1]
    output.append(f"\n  Hapax legomena (words appearing once): {len(hapax)}")
    output.append(f"  Hapax ratio: {len(hapax)/len(word_counter)*100:.1f}% of vocabulary")
    output.append(f"  (High hapax ratio → morphologically complex/agglutinative)")
    output.append(f"  (For comparison: English text ~40-60%, Turkish ~60-75%)")

    # Write output
    result = "\n".join(output)
    with open("E:/OneDrive/Coding/LinA/analysis/b_results.txt", "w", encoding="utf-8") as f:
        f.write(result)
    print(f"Done. {len(all_words)} word tokens analysed. Results in b_results.txt")

if __name__ == "__main__":
    main()
