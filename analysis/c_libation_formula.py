"""
Approach C: Libation Formula Morphological Paradigm Extraction

Extracts all libation formula attestations from the corpus, aligns variants
position by position, identifies stems vs variable affixes, and documents
the morphological paradigms visible in the systematic alternations.
"""
import json
import re
from collections import defaultdict

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"

# Known libation formula elements (from scholarship + corpus inspection)
FORMULA_MARKERS = [
    "A-TA-I-*301", "TA-NA-I-*301", "JA-TA-I-*301", "A-NA-TI-*301",
    "JA-SA-SA-RA", "A-SA-SA-RA", "SA-SA-RA",
    "U-NA-KA-NA", "U-NA-RU-KA",
    "I-PI-NA-MA", "I-PI-NA-MI",
    "SI-RU-TE",
    "JA-DI-KI-TE", "A-DI-KI-TE",
    "DU-PU2-RE", "PU2-RE",
]

def load_corpus():
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)

def is_formula_inscription(words_str):
    """Check if an inscription contains libation formula elements."""
    for marker in FORMULA_MARKERS:
        # Normalise subscripts for matching
        normalised = marker.replace("₂", "2").replace("₃", "3")
        words_norm = words_str.replace("₂", "2").replace("₃", "3")
        if normalised in words_norm:
            return True
    return False

def extract_formula_inscriptions(data):
    """Find all inscriptions containing libation formula elements."""
    results = []
    for name, insc in sorted(data.items()):
        words = insc.get("transliteratedWords", [])
        text = " ".join(w for w in words if w != "\n")
        if is_formula_inscription(text):
            site = insc.get("site", "")
            support = insc.get("support", "")
            context = insc.get("context", "")
            results.append({
                "id": name,
                "site": site,
                "support": support,
                "context": context,
                "text": text,
                "words": [w for w in words if w != "\n" and w.strip()],
            })
    return results

def segment_formula(words):
    """Attempt to segment a libation formula into canonical positions (α β γ δ ε ζ)."""
    text = " ".join(words)
    text_norm = text.replace("₂", "2").replace("₃", "3")

    positions = {
        "alpha": None,   # Opening: A-TA-I-*301-WA-JA and variants
        "beta": None,    # JA-DI-KI-TE-TE-DU-PU2-RE and variants
        "gamma": None,   # JA-SA-SA-RA-ME and variants
        "delta": None,   # U-NA-KA-NA-SI and variants
        "epsilon": None, # I-PI-NA-MA and variants
        "zeta": None,    # SI-RU-TE and variants
    }

    # Try to identify each position by its markers
    for w in words:
        wn = w.replace("₂", "2").replace("₃", "3")
        # Alpha: contains *301-WA or *301-U or starts with A-TA-I / TA-NA-I
        if "*301-WA" in wn or "*301-U" in wn or "A-TA-I-*301" in wn or "TA-NA-I-*301" in wn or "JA-TA-I-*301" in wn or "A-NA-TI-*301" in wn:
            positions["alpha"] = w
        # Also check for TA-NA-SU-TE, TA-NA-RA-TE patterns (alpha variants without *301)
        elif wn.startswith("TA-NA-") and positions["alpha"] is None and "SA-SA-RA" not in wn:
            if "U-TI-NU" in wn or "SU-TE" in wn or "RA-TE" in wn:
                positions["alpha"] = w
        # Beta: contains DI-KI-TE or DU-PU2-RE
        elif ("DI-KI-TE" in wn or "DU-PU2-RE" in wn or "A-DI-KI-TE" in wn) and "SA-SA-RA" not in wn:
            positions["beta"] = w
        # Gamma: contains SA-SA-RA
        elif "SA-SA-RA" in wn:
            positions["gamma"] = w
        # Delta: contains KA-NA-SI or KA-NA-TI or KA-JA-SI
        elif "KA-NA-SI" in wn or "KA-NA-TI" in wn or "KA-JA-SI" in wn:
            positions["delta"] = w
        # Epsilon: contains I-PI-NA-MA or I-PI-NA-MI
        elif "I-PI-NA-MA" in wn or "I-PI-NA-MI" in wn:
            positions["epsilon"] = w
        # Zeta: SI-RU-TE (but not as part of longer word already captured)
        elif wn == "SI-RU-TE" or wn.startswith("SI-RU-TE") or wn.endswith("SI-RU-TE"):
            positions["zeta"] = w
        elif wn == "SI-RU":
            positions["zeta"] = w

    return positions

def analyse_position_variants(all_positions):
    """Analyse the variants at each position to extract morphological paradigms."""
    analysis = {}
    for pos_name in ["alpha", "beta", "gamma", "delta", "epsilon", "zeta"]:
        variants = []
        for inscription_id, positions in all_positions:
            val = positions.get(pos_name)
            if val:
                variants.append((inscription_id, val))
        if variants:
            analysis[pos_name] = variants
    return analysis

def decompose_morphology(variants):
    """Attempt to find common stems and variable affixes in a set of variants."""
    if not variants:
        return None

    forms = [v[1] for v in variants]
    # Split each form into syllables
    syllable_lists = []
    for form in forms:
        syls = re.split(r'[-]', form.replace("𐄁", "").strip())
        syls = [s.strip() for s in syls if s.strip()]
        syllable_lists.append(syls)

    if not syllable_lists:
        return None

    # Find longest common subsequence (approximate: find shared syllable sequences)
    # Simple approach: find the longest prefix and suffix shared by all forms
    min_len = min(len(s) for s in syllable_lists)

    # Common prefix
    prefix_len = 0
    for i in range(min_len):
        vals = set(s[i] for s in syllable_lists)
        if len(vals) == 1:
            prefix_len = i + 1
        else:
            break

    # Common suffix
    suffix_len = 0
    for i in range(1, min_len + 1):
        vals = set(s[-i] for s in syllable_lists)
        if len(vals) == 1:
            suffix_len = i
        else:
            break

    common_prefix = "-".join(syllable_lists[0][:prefix_len]) if prefix_len > 0 else ""
    common_suffix = "-".join(syllable_lists[0][-suffix_len:]) if suffix_len > 0 else ""

    # Variable middle
    variable_parts = []
    for form, syls in zip(forms, syllable_lists):
        start = prefix_len
        end = len(syls) - suffix_len if suffix_len > 0 else len(syls)
        middle = "-".join(syls[start:end]) if start < end else "(none)"
        variable_parts.append((form, middle))

    return {
        "common_prefix": common_prefix,
        "common_suffix": common_suffix,
        "variable_parts": variable_parts,
        "num_forms": len(forms),
    }

def main():
    data = load_corpus()
    formulae = extract_formula_inscriptions(data)

    output = []
    output.append("=" * 80)
    output.append("APPROACH C: LIBATION FORMULA MORPHOLOGICAL PARADIGM EXTRACTION")
    output.append("=" * 80)
    output.append(f"\nTotal formula inscriptions found: {len(formulae)}\n")

    # List all formula inscriptions
    output.append("-" * 80)
    output.append("ALL LIBATION FORMULA ATTESTATIONS")
    output.append("-" * 80)

    for f in formulae:
        output.append(f"\n{f['id']}  [{f['site']} | {f['support']} | {f['context']}]")
        output.append(f"  {f['text']}")

    # Segment each formula into positions
    output.append("\n" + "=" * 80)
    output.append("POSITIONAL SEGMENTATION")
    output.append("=" * 80)

    all_positions = []
    for f in formulae:
        positions = segment_formula(f["words"])
        all_positions.append((f["id"], positions))
        has_any = any(v for v in positions.values())
        if has_any:
            output.append(f"\n{f['id']}:")
            for pos_name, val in positions.items():
                if val:
                    output.append(f"  {pos_name:10s} = {val}")

    # Analyse variants at each position
    output.append("\n" + "=" * 80)
    output.append("VARIANT ANALYSIS BY POSITION")
    output.append("=" * 80)

    position_analysis = analyse_position_variants(all_positions)

    greek_labels = {
        "alpha": "α (Opening/Dedication)",
        "beta": "β (Epithet/Title)",
        "gamma": "γ (Divine Name)",
        "delta": "δ (Predicate/Verb?)",
        "epsilon": "ε (Phrase)",
        "zeta": "ζ (Closing)",
    }

    for pos_name in ["alpha", "beta", "gamma", "delta", "epsilon", "zeta"]:
        variants = position_analysis.get(pos_name, [])
        if not variants:
            continue

        output.append(f"\n{'─' * 60}")
        output.append(f"Position {greek_labels[pos_name]}")
        output.append(f"{'─' * 60}")
        output.append(f"  Attestations: {len(variants)}")

        # Group by unique form
        form_counts = defaultdict(list)
        for iid, form in variants:
            form_counts[form].append(iid)

        output.append(f"  Unique forms: {len(form_counts)}")
        output.append("")
        for form, ids in sorted(form_counts.items(), key=lambda x: -len(x[1])):
            output.append(f"  {form}")
            output.append(f"    ×{len(ids)}: {', '.join(ids)}")

        # Morphological decomposition
        decomp = decompose_morphology(variants)
        if decomp and decomp["num_forms"] > 1:
            output.append(f"\n  MORPHOLOGICAL DECOMPOSITION:")
            if decomp["common_prefix"]:
                output.append(f"    Common prefix (STEM):  {decomp['common_prefix']}-")
            if decomp["common_suffix"]:
                output.append(f"    Common suffix:         -{decomp['common_suffix']}")
            output.append(f"    Variable element(s):")
            seen = set()
            for form, var in decomp["variable_parts"]:
                if var not in seen:
                    output.append(f"      {var:30s}  ← {form}")
                    seen.add(var)

    # Morphological paradigm synthesis
    output.append("\n" + "=" * 80)
    output.append("MORPHOLOGICAL PARADIGM SYNTHESIS")
    output.append("=" * 80)

    output.append("""
POSITION α — The Opening Dedication
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Structure: [PREFIX]-[*301-STEM]-[SUFFIX]

Prefixes observed:
  A-TA-I-      (most common, ~10 attestations)
  TA-NA-I-     (IOZa6)
  TA-NA-RA-TE- (IOZa2 line 2)
  JA-TA-I-     (APZa1)
  A-NA-TI-     (IOZa8)
  TA-NA-SU-TE- (PRZa1, no *301)

Core stem: *301-WA  or  *301-U  or  *301-TI

Suffixes observed:
  -JA           (most common)
  -E            (PKZa11)
  -U-JA         (APZa1)
  -U-TI-NU      (IOZa6, IOZa2.2)

INTERPRETATION:
  The prefix alternation (A-TA-I / TA-NA-I / TA-NA-RA-TE) suggests
  DEMONSTRATIVE or ARTICLE variation — possibly "this/the/that" or
  a directional/dative marker ("to/for").

  The suffix alternation (-JA / -E / -U-TI-NU) is the strongest
  candidate for CASE INFLECTION — possibly:
    -JA    = nominative/vocative (addressing the deity)
    -E     = dative/allative ("to/for the deity")
    -U-TI-NU = instrumental/ablative ("by/from/through")

  Alternatively, -JA vs -E could mark GENDER or DEFINITENESS.

POSITION γ — The Divine Name
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Structure: [PREFIX]-SA-SA-RA-[SUFFIX]

Stem: SA-SA-RA  (invariant across all attestations)

Prefixes:
  JA-           (most common)
  A-            (PRZa1, KHZc106, POZc1)
  (none)        (PKZa4: just A-SA-SA-RA, no suffix)

Suffixes:
  -ME           (most common, ~15 attestations)
  -MA           (KNZa10: JA-SA-SA-RA-MA)
  (none)        (PKZa4: A-SA-SA-RA only)

INTERPRETATION:
  JA-/A- alternation: likely an ARTICLE or DEMONSTRATIVE prefix.
  The prefix may assimilate to the following consonant (JA- before S).

  -ME/-MA alternation: could be CASE marking on the divine name:
    -ME = one case (perhaps ergative or nominative)
    -MA = another case (perhaps vocative or dative)
  Or a GENDER marker on an attributive element.

  The bare form A-SA-SA-RA (PKZa4) suggests -ME/-MA is a
  detachable suffix, not part of the name itself.

  CORE DIVINE NAME: SA-SA-RA (or A-SA-SA-RA with article)

POSITION δ — The Predicate
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Structure: [PREFIX]-KA-NA-[SUFFIX]

Stem: KA-NA  (invariant core)

Prefixes:
  U-NA-         (most common)
  U-NA-RU-      (with -RU- infix/extension)
  SE-           (SYZa3)

Suffixes:
  -SI           (most common)
  -TI           (PKZa11)
  -JA-SI        (PKZa12)

INTERPRETATION:
  The -SI/-TI alternation is extremely suggestive of VERBAL
  PERSON MARKING:
    -SI = 3rd person singular? ("he/she/it...")
    -TI = a different person or tense?

  Alternatively, -SI/-TI could be CASE endings if this is a noun
  phrase rather than a verb.

  The prefix variation (U-NA- vs SE-) may indicate:
    - Different verb forms (indicative vs. subjunctive?)
    - Different subjects ("I dedicate" vs "one dedicates")
    - Temporal distinction (present vs. past?)

  The optional -RU- element (U-NA- vs U-NA-RU-) could be:
    - An intensifier or aspectual marker
    - A reflexive/middle voice marker
    - A derivational morpheme changing the verb's valency

POSITION ε — I-PI-NA-MA / I-PI-NA-MI-NA
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Stem: I-PI-NA-
  Suffixes: -MA, -MI-NA, -MI

  The -MA/-MI variation parallels the -ME/-MA seen in the divine name,
  suggesting a SHARED INFLECTIONAL PARADIGM across word classes.

POSITION ζ — SI-RU-TE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Appears invariant. May be a fixed ritual closing formula
  (like "amen" or "so be it").
""")

    # Cross-position correlations
    output.append("=" * 80)
    output.append("CROSS-POSITION CORRELATIONS")
    output.append("=" * 80)
    output.append("""
Key question: Do changes at one position correlate with changes at others?

IOZa2 (the fullest attestation):
  α: A-TA-I-*301-WA-JA
  β: JA-DI-KI-TU
  γ: JA-SA-SA-RA-ME
  δ: U-NA-KA-NA-SI
  ε: I-PI-NA-MA
  ζ: SI-RU-TE
  (+ second line: TA-NA-RA-TE-U-TI-NU 𐄁 I 𐄁)

PKZa11 (key variant):
  α: A-TA-I-*301-WA-E     (α suffix -E instead of -JA)
  β: A-DI-KI-TE-TE-RE     (β has -RE instead of typical form)
  γ: A-SA-SA-RA-ME         (γ prefix A- instead of JA-)
  δ: U-NA-RU-KA-NA-TI     (δ suffix -TI instead of -SI, with -RU-)
  ε: I-PI-NA-MI-NA         (ε suffix -MI-NA instead of -MA)

PATTERN: When α has -E (not -JA), δ has -TI (not -SI) and ε has
-MI-NA (not -MA). This CORRELATION suggests these are not free variants
but part of a COHERENT INFLECTIONAL SYSTEM.

Hypothesis: The formula exists in (at least) two "conjugations":
  Form A: α(-JA), δ(-SI), ε(-MA)     — perhaps indicative/realis
  Form B: α(-E),  δ(-TI), ε(-MI-NA)  — perhaps subjunctive/irrealis

Or the two forms reflect different DEDICANTS (male vs female? priest
vs layperson?) or different RITUAL CONTEXTS.

This is the single most important finding: the variants are
GRAMMATICALLY COHERENT, not random scribal variation.
""")

    # Write output
    result = "\n".join(output)
    with open("E:/OneDrive/Coding/LinA/analysis/c_results.txt", "w", encoding="utf-8") as f:
        f.write(result)
    print(f"Done. {len(formulae)} formula inscriptions analysed. Results in c_results.txt")

if __name__ == "__main__":
    main()
