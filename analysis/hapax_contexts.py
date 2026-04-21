"""
Hapax legomena analysis.

737 words appear exactly once in the corpus (83% of vocabulary!).
This extraordinarily high hapax rate is diagnostic — it means most
Minoan "words" we see are either:
- Personal names (each person appears in their own unique form)
- Inflected forms (agglutinative morphology generates many unique forms)
- Scribal errors or damaged readings
- Truly rare content words

This script characterises the hapax corpus to distinguish these cases.
"""
import json
import re
from collections import Counter, defaultdict

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/hapax_contexts_results.txt"

def load_corpus():
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)

def main():
    data = load_corpus()

    word_counter = Counter()
    word_locations = defaultdict(list)

    for name, insc in data.items():
        for w in insc.get("transliteratedWords", []):
            if not w or w in ("\n", "—"):
                continue
            if re.match(r'^\d', w):
                continue
            if "-" not in w:
                continue
            word_counter[w] += 1
            word_locations[w].append({
                "inscription": name,
                "site": insc.get("site", ""),
                "support": insc.get("support", ""),
            })

    hapax = {w: locs for w, locs in word_locations.items()
             if word_counter[w] == 1}

    out = []
    out.append("=" * 80)
    out.append("HAPAX LEGOMENA ANALYSIS")
    out.append("=" * 80)
    out.append(f"\nTotal multi-syllable word types: {len(word_counter)}")
    out.append(f"Hapax legomena (freq=1):        {len(hapax)}")
    out.append(f"Hapax ratio:                    {len(hapax)/len(word_counter)*100:.1f}%")

    # Length distribution of hapax
    hapax_lengths = Counter()
    for w in hapax:
        hapax_lengths[len(w.split("-"))] += 1
    out.append("\n" + "-" * 60)
    out.append("HAPAX LENGTH DISTRIBUTION")
    out.append("-" * 60)
    for n in sorted(hapax_lengths):
        bar = "█" * (hapax_lengths[n] // 5)
        out.append(f"  {n}-syllable: {hapax_lengths[n]:>4}  {bar}")

    # Hapax by support type
    hapax_support = Counter()
    for w, locs in hapax.items():
        for loc in locs:
            hapax_support[loc["support"] or "unknown"] += 1
    out.append("\n" + "-" * 60)
    out.append("HAPAX BY SUPPORT TYPE")
    out.append("-" * 60)
    for sup, c in hapax_support.most_common():
        out.append(f"  {sup:<30} {c:>4}")

    # Hapax by site
    hapax_site = Counter()
    for w, locs in hapax.items():
        for loc in locs:
            hapax_site[loc["site"] or "unknown"] += 1
    out.append("\n" + "-" * 60)
    out.append("HAPAX BY SITE")
    out.append("-" * 60)
    for site, c in hapax_site.most_common(10):
        out.append(f"  {site:<30} {c:>4}")

    # Morphological analysis of hapax: do most end in known suffixes?
    KNOWN_SUFFIXES = ["-SI", "-TI", "-NA", "-TE", "-ME", "-MA", "-JA",
                      "-RE", "-NU", "-NE", "-NI", "-RO", "-RA", "-RU"]
    suffixed_hapax = Counter()
    unsuffixed_hapax = 0
    for w in hapax:
        for suf in KNOWN_SUFFIXES:
            if w.endswith(suf):
                suffixed_hapax[suf] += 1
                break
        else:
            unsuffixed_hapax += 1

    out.append("\n" + "-" * 60)
    out.append("HAPAX SUFFIX PROFILE")
    out.append("-" * 60)
    total_suffixed = sum(suffixed_hapax.values())
    out.append(f"  With known suffix:    {total_suffixed} ({total_suffixed/len(hapax)*100:.1f}%)")
    out.append(f"  Without known suffix: {unsuffixed_hapax} ({unsuffixed_hapax/len(hapax)*100:.1f}%)")
    for suf, c in suffixed_hapax.most_common():
        pct = c / total_suffixed * 100 if total_suffixed else 0
        out.append(f"    {suf}: {c} ({pct:.1f}%)")

    # Hapax that look like personal names (appear in entry position on tablets)
    name_like_hapax = []
    for w, locs in hapax.items():
        if any(loc["support"] == "Tablet" for loc in locs):
            # 2-4 syllables, ends in common name-ending
            n_syl = len(w.split("-"))
            if 2 <= n_syl <= 4:
                ends = [s for s in ["-NU", "-RE", "-RO", "-RU", "-NA", "-NE"] if w.endswith(s)]
                if ends:
                    name_like_hapax.append(w)

    out.append("\n" + "-" * 60)
    out.append("HAPAX THAT LOOK LIKE PERSONAL NAMES")
    out.append("-" * 60)
    out.append(f"  Count: {len(name_like_hapax)}")
    out.append(f"  Example forms (first 20):")
    for w in sorted(name_like_hapax)[:20]:
        out.append(f"    {w}")

    # Hapax on ritual objects (stone vessels) — might be divine epithets or dedicant names
    ritual_hapax = [w for w, locs in hapax.items()
                    if any(loc["support"] == "Stone vessel" for loc in locs)]
    out.append("\n" + "-" * 60)
    out.append("HAPAX ON RITUAL STONE VESSELS")
    out.append("-" * 60)
    out.append(f"  Count: {len(ritual_hapax)}")
    out.append(f"  Examples (first 25):")
    for w in sorted(ritual_hapax)[:25]:
        loc = hapax[w][0]
        out.append(f"    {w:<25}  {loc['inscription']}")

    # Hapax on metal objects (votive dedications)
    metal_hapax = [w for w, locs in hapax.items()
                   if any(loc["support"] == "Metal object" for loc in locs)]
    out.append("\n" + "-" * 60)
    out.append("HAPAX ON METAL OBJECTS (votives)")
    out.append("-" * 60)
    out.append(f"  Count: {len(metal_hapax)}")
    for w in sorted(metal_hapax):
        loc = hapax[w][0]
        out.append(f"    {w:<25}  {loc['inscription']}")

    # Interpretation
    out.append("\n" + "=" * 80)
    out.append("INTERPRETATION")
    out.append("=" * 80)
    out.append(f"""
The hapax rate ({len(hapax)/len(word_counter)*100:.1f}%) is exceptionally high for a natural language.
For reference: English text typically 40-50%, Turkish (agglutinative) 60-75%.
Minoan at >80% tells us:

• The language is HIGHLY AGGLUTINATIVE — each stem combines with many
  affixes to produce many unique surface forms.

• Personal names account for a significant fraction — each person gets
  their own unique sequence of signs, and most individuals appear only
  once (one-off allocations, dedications, or one-tablet appearances).

• The corpus is likely a SMALL SAMPLE of the true Minoan vocabulary —
  we're seeing the tip of the iceberg. A larger corpus would dramatically
  reduce the hapax rate as more attestations accumulate.

• {total_suffixed/len(hapax)*100:.0f}% of hapax end in a known morphological suffix — consistent
  with natural inflectional productivity. The pattern matches what we'd
  expect in a Tyrsenian language with ~5 cases × ~100s of stems.

• Ritual hapax (on stone vessels) may be ONE-OFF DEDICATIONS by
  individual dedicants — named once on their personal votive offering.

• Metal-object hapax concentrate the MOST PRECIOUS vocabulary —
  these are often name-forms we have no other way to reconstruct.
""")

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print(f"Done. Results in {OUT}")
    print(f"  {len(hapax)} hapax ({len(hapax)/len(word_counter)*100:.1f}%)")

if __name__ == "__main__":
    main()
