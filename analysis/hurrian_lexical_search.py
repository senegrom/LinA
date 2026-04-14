"""
Comprehensive Hurrian Lexical Search in the Linear A Corpus

Takes ALL known Hurrian vocabulary and systematically converts each word
to ALL plausible Linear A CV-syllabary spellings, then searches the full
corpus of 1,721 inscriptions for matches.

Hurrian-to-Linear-A phonological mapping:
  - Hurrian /p,t,k/ (single stop series, no voicing) -> try both d/t, p, k
  - Hurrian /f/ -> try both p-series and w-series
  - Hurrian /h/ -> drop (Linear A has no h-sign)
  - Hurrian /l/ -> r-series (Linear A conflates l/r)
  - Hurrian /ts/ -> z-series
  - Geminate consonants -> simplified to single
  - Final consonants -> append "dead vowel" (echoing last vowel)

Case suffixes are appended to common nouns to generate inflected forms.
"""

import json
import re
from collections import defaultdict
from itertools import product

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUTPUT = "E:/OneDrive/Coding/LinA/analysis/hurrian_lexical_results.txt"

# ============================================================================
# LINEAR A SYLLABARY (known CV signs)
# ============================================================================
# These are the CV signs attested in the Linear A script.
VALID_SYLLABLES = {
    "A", "E", "I", "O", "U",
    "DA", "DE", "DI", "DO", "DU",
    "JA", "JE", "JU",
    "KA", "KE", "KI", "KO", "KU",
    "MA", "ME", "MI", "MO", "MU",
    "NA", "NE", "NI", "NO", "NU",
    "PA", "PE", "PI", "PO", "PU",
    "QA", "QE", "QI",
    "RA", "RE", "RI", "RO", "RU",
    "SA", "SE", "SI", "SO", "SU",
    "TA", "TE", "TI", "TO", "TU",
    "WA", "WE", "WI",
    "ZA", "ZE", "ZO", "ZU",
    # Some rarer/variant signs
    "PA3", "RA2", "JO",
}

# Mapping for CV combinations that don't exist as signs in Linear A.
# When a phonological conversion produces e.g. ZI (no sign), we substitute
# with the nearest available alternatives.
# Key = impossible CV, Value = list of alternative single-sign or multi-sign options.
SYLLABLE_SUBSTITUTIONS = {
    # z-series: ZI doesn't exist -> try SI (similar sibilant)
    "ZI": [("ZI",), ("SI",)],
    # w-series: WO and WU don't exist
    "WO": [("WO",), ("U",)],       # /wo/ -> just /u/ (w absorbed before round V)
    "WU": [("WU",), ("U",)],       # /wu/ -> just /u/
    # j-series: JI and JO are debated
    "JI": [("JI",), ("I",)],       # /ji/ -> /i/
    # r2 variant
    "RA2": [("RA2",), ("RA",)],
    # q-series gaps
    "QO": [("QO",), ("KO",)],
    "QU": [("QU",), ("KU",)],
}


# ============================================================================
# HURRIAN VOCABULARY (comprehensive)
# ============================================================================

HURRIAN_NOUNS = [
    # (hurrian_form, meaning, semantic_field)
    ("eni", "god", "divine"),
    ("ewri", "lord", "social"),
    ("sarri", "king", "social"),
    ("allai", "lady/queen", "social"),
    ("attai", "father", "kinship"),
    ("sena", "brother", "kinship"),
    ("asti", "woman", "social"),
    ("asta", "woman (variant)", "social"),
    ("tahe", "man", "social"),
    ("tae", "man (variant)", "social"),
    ("hani", "child", "kinship"),
    ("futki", "son", "kinship"),
    ("purli", "temple/sanctuary", "divine"),
    ("hawurni", "heaven/sky", "divine"),
    ("ese", "earth", "geography"),
    ("pabani", "mountain", "geography"),
    ("siwe", "water", "agriculture"),
    ("siye", "water (variant)", "agriculture"),
    ("tari", "fire", "ritual"),
    ("hari", "road/path", "geography"),
    ("suni", "hand", "body"),
    ("uri", "foot", "body"),
    ("tisa", "heart", "body"),
    ("pahi", "head", "body"),
    ("si", "eye", "body"),
    ("sihi", "eye (full form)", "body"),
    ("nui", "ear", "body"),
    ("fasi", "mouth", "body"),
    ("zurgi", "blood", "body"),
    ("edi", "body", "body"),
    ("awari", "field", "agriculture"),
    ("kazi", "cup/vessel", "vessel"),
    ("tiwe", "word/name", "social"),
    ("simigi", "sun/sun-god", "divine"),
    ("kusuh", "moon/moon-god", "divine"),
    ("sawali", "year", "time"),
    ("isena", "rain", "agriculture"),
    ("tiwena", "thing/object", "social"),
    ("erbi", "dog", "animal"),
    ("tali", "tree", "agriculture"),
    ("nahhidi", "seat/throne", "social"),
    ("salmi", "ash/dust", "material"),
]

HURRIAN_ADJECTIVES = [
    ("talmi", "big/great", "adjective"),
    ("keri", "long", "adjective"),
    ("wahri", "good", "adjective"),
    ("suhe", "new", "adjective"),
    ("timeri", "black", "adjective"),
    ("sawosi", "great/mighty", "adjective"),
    ("hayani", "small/little", "adjective"),
]

HURRIAN_VERBS = [
    # (root, meaning, field) -- verb roots, try with common suffixes
    ("al", "drink", "verb"),
    ("ar", "give", "verb"),
    ("un", "come", "verb"),
    ("itt", "go", "verb"),
    ("han", "give birth/beget", "verb"),
    ("has", "hear/listen", "verb"),
    ("fur", "see/look", "verb"),
    ("am", "burn", "verb"),
    ("pal", "know", "verb"),
    ("sur", "slaughter", "verb"),
    ("nahh", "sit/be seated", "verb"),
    ("ti", "cry/weep", "verb"),
    ("tiw", "speak/say", "verb"),
    ("summ", "assemble/gather", "verb"),
]

HURRIAN_NUMBERS = [
    ("sukko", "one (1)", "number"),
    ("suki", "one (1, variant)", "number"),
    ("sini", "two (2)", "number"),
    ("kig", "three (3)", "number"),
    ("kike", "three (3, variant)", "number"),
    ("tumni", "four (4)", "number"),
    ("nariya", "five (5)", "number"),
    ("sese", "six (6)", "number"),
    ("sinti", "seven (7)", "number"),
    ("kiri", "eight (8)", "number"),
    ("kira", "eight (8, variant)", "number"),
    ("tamri", "nine (9)", "number"),
    ("emani", "ten (10)", "number"),
]

HURRIAN_DEITIES = [
    ("tessub", "storm-god Tessub", "divine"),
    ("tessup", "storm-god Tessup (variant)", "divine"),
    ("hebat", "goddess Hebat", "divine"),
    ("hepat", "goddess Hepat (variant)", "divine"),
    ("sarruma", "god Sarruma (son of Tessub)", "divine"),
    ("kumarbi", "god Kumarbi (father of Tessub)", "divine"),
    ("sauska", "goddess Sauska (love/war)", "divine"),
    ("simigi", "sun-god Simigi", "divine"),
    ("kusuh", "moon-god Kusuh", "divine"),
    ("allani", "goddess Allani (underworld)", "divine"),
    ("ishara", "goddess Ishara", "divine"),
]

# Case suffixes for nominal forms
CASE_SUFFIXES = [
    ("", "absolutive"),      # zero suffix
    ("s", "ergative"),       # -s
    ("fe", "genitive"),      # -fe
    ("we", "genitive (var)"),# -we
    ("fa", "dative"),        # -fa
    ("wa", "dative (var)"),  # -wa
    ("a", "essive"),         # -a
    ("ta", "allative"),      # -ta
    ("ne", "article"),       # -ne (definite article)
]

# Verb suffixes for roots
VERB_SUFFIXES = [
    ("a", "intransitive marker"),
    ("i", "transitive marker"),
    ("o", "optative"),
    ("umma", "gerund/infinitive"),
    ("itte", "iterative"),
    ("osse", "nominalizer"),
    ("ari", "causative"),
]


# ============================================================================
# HURRIAN -> LINEAR A PHONOLOGICAL CONVERSION
# ============================================================================

def hurrian_to_linear_a(hurrian_word):
    """
    Convert a Hurrian word to ALL plausible Linear A CV syllabary spellings.
    Returns a list of possible LA forms (e.g., ["TA-RI", "DA-RI"]).

    Conversion rules:
    1. Hurrian /f/ -> try both /p/ and /w/
    2. Hurrian /h/ -> drop it (Linear A has no h-sign)
    3. Hurrian /l/ -> /r/ (Linear A conflates l/r)
    4. Hurrian /ts/ -> /z/
    5. Hurrian voiceless stops /t/ -> try both /t/ and /d/
    6. Geminates simplified: /ss/ -> /s/, /tt/ -> /t/, etc.
    7. Final consonants get "dead vowel" appended (echo preceding vowel)
    """
    word = hurrian_word.lower().strip()

    # Step 1: Simplify geminates
    word = re.sub(r'(.)\1+', r'\1', word)

    # Step 2: Parse into a phoneme sequence, tracking alternation points
    # We build a list of "slots", each slot is a list of alternative phoneme strings
    phonemes = parse_phonemes(word)

    # Step 3: Convert phoneme sequence to CV syllable sequences
    all_spellings = generate_cv_spellings(phonemes)

    # Step 4: Format as Linear A, applying substitutions for non-existent signs
    results = set()
    for spelling in all_spellings:
        # Check if any syllable needs substitution
        expanded = expand_substitutions(spelling)
        for variant in expanded:
            la_form = "-".join(s.upper() for s in variant)
            if la_form and all(s.upper() in VALID_SYLLABLES for s in variant):
                results.add(la_form)

    return sorted(results)


def expand_substitutions(syllables):
    """
    Given a tuple of syllables, expand any non-existent signs using
    SYLLABLE_SUBSTITUTIONS. Returns a list of valid syllable tuples.
    """
    options_per_slot = []
    for syl in syllables:
        syl_upper = syl.upper()
        if syl_upper in VALID_SYLLABLES:
            options_per_slot.append([(syl,)])
        elif syl_upper in SYLLABLE_SUBSTITUTIONS:
            options_per_slot.append(SYLLABLE_SUBSTITUTIONS[syl_upper])
        else:
            # Not a valid sign and no substitution -- this syllable can't work
            # Try dropping it, or using just the vowel
            vowel = syl[-1] if len(syl) > 1 else syl
            if vowel.upper() in VALID_SYLLABLES:
                options_per_slot.append([(vowel,)])
            else:
                return []  # can't fix this

    if not options_per_slot:
        return []

    # Generate all combinations
    result = []
    for combo in product(*options_per_slot):
        # Flatten: each element is a tuple of sub-syllables
        flat = []
        for part in combo:
            flat.extend(part)
        result.append(tuple(flat))

    # Limit combinatorial explosion
    return result[:30]


def parse_phonemes(word):
    """
    Parse a Hurrian word into a list of phoneme groups.
    Each group is a list of alternative phoneme representations.

    Returns list of tuples: (type, alternatives)
    where type is 'V' (vowel) or 'C' (consonant)
    """
    phonemes = []
    i = 0
    while i < len(word):
        ch = word[i]

        # Digraphs first
        if i + 1 < len(word):
            digraph = word[i:i+2]
            if digraph == "ts":
                phonemes.append(("C", ["z"]))
                i += 2
                continue
            if digraph == "sh":
                phonemes.append(("C", ["s"]))
                i += 2
                continue

        if ch in "aeiou":
            phonemes.append(("V", [ch]))
            i += 1
        elif ch == "f":
            phonemes.append(("C", ["p", "w"]))
            i += 1
        elif ch == "h":
            # h is dropped, but we also try keeping a position
            # (some words might show it as a vowel break)
            phonemes.append(("C", ["SKIP"]))
            i += 1
        elif ch == "l":
            phonemes.append(("C", ["r"]))
            i += 1
        elif ch == "t":
            phonemes.append(("C", ["t", "d"]))
            i += 1
        elif ch == "p":
            phonemes.append(("C", ["p"]))
            i += 1
        elif ch == "k":
            phonemes.append(("C", ["k"]))
            i += 1
        elif ch == "g":
            phonemes.append(("C", ["k"]))
            i += 1
        elif ch == "b":
            phonemes.append(("C", ["p"]))
            i += 1
        elif ch == "d":
            phonemes.append(("C", ["d", "t"]))
            i += 1
        elif ch in "mnrswjz":
            phonemes.append(("C", [ch]))
            i += 1
        elif ch == "q":
            phonemes.append(("C", ["k", "q"]))
            i += 1
        else:
            # Unknown character, skip
            i += 1

    return phonemes


def generate_cv_spellings(phonemes):
    """
    Given a parsed phoneme sequence, generate all valid CV syllable sequences.
    Linear A is a CV syllabary: each sign = one vowel (V) or consonant+vowel (CV).

    Strategy: walk through the phonemes and build syllables.
    """
    if not phonemes:
        return []

    results = []
    _build_syllables(phonemes, 0, [], None, results)
    return results


def _build_syllables(phonemes, idx, current_syllables, last_vowel, results,
                     max_results=50):
    """Recursive builder for CV syllable sequences."""
    if len(results) >= max_results:
        return

    if idx >= len(phonemes):
        if current_syllables:
            results.append(tuple(current_syllables))
        return

    ptype, alternatives = phonemes[idx]

    if ptype == "V":
        vowel = alternatives[0]
        last_v = vowel

        # A vowel can start a new V-syllable, or be part of a diphthong
        # In Linear A: pure vowels A, E, I, O, U are valid syllable signs
        new_syls = current_syllables + [vowel]
        _build_syllables(phonemes, idx + 1, new_syls, last_v, results,
                         max_results)

    elif ptype == "C":
        for cons in alternatives:
            if cons == "SKIP":
                # h is dropped -- just continue
                _build_syllables(phonemes, idx + 1, current_syllables,
                                 last_vowel, results, max_results)
                continue

            # A consonant needs a following vowel to form a CV syllable
            # Look ahead for the next vowel
            next_vowel_idx = None
            for j in range(idx + 1, len(phonemes)):
                if phonemes[j][0] == "V":
                    next_vowel_idx = j
                    break

            if next_vowel_idx is not None:
                # Normal case: C + V -> CV syllable
                vowel = phonemes[next_vowel_idx][1][0]
                syl = cons + vowel
                new_syls = current_syllables + [syl]
                _build_syllables(phonemes, next_vowel_idx + 1, new_syls,
                                 vowel, results, max_results)

                # If there are consonants between this C and the next V,
                # we need "dead vowel" insertion: C1(dead_v)-C2(V)
                if next_vowel_idx > idx + 1:
                    # Use the NEXT vowel as the dead vowel (progressive harmony)
                    dead_v = vowel
                    # Or use the LAST vowel (regressive)
                    if last_vowel:
                        dead_v_options = [vowel, last_vowel]
                    else:
                        dead_v_options = [vowel]
                    for dv in set(dead_v_options):
                        syl_dead = cons + dv
                        new_syls2 = current_syllables + [syl_dead]
                        _build_syllables(phonemes, idx + 1, new_syls2,
                                         dv, results, max_results)
            else:
                # No following vowel -- this is a final consonant
                # Append "dead vowel" (echo last vowel, or default to 'i')
                if last_vowel:
                    dead_vowels = [last_vowel]
                    # Also try 'i' and 'e' as common dead vowels
                    if last_vowel != "i":
                        dead_vowels.append("i")
                else:
                    dead_vowels = ["i", "a"]

                for dv in dead_vowels:
                    syl = cons + dv
                    new_syls = current_syllables + [syl]
                    _build_syllables(phonemes, idx + 1, new_syls, dv,
                                     results, max_results)


def generate_all_forms(hurrian_word, meaning, semantic_field, is_noun=False,
                       is_verb=False):
    """
    Generate all Linear A forms for a Hurrian word, optionally with case
    suffixes (for nouns) or verb suffixes (for verb roots).

    Returns list of (la_form, description, semantic_field).
    """
    forms = []

    # Base form
    base_la = hurrian_to_linear_a(hurrian_word)
    for la in base_la:
        forms.append((la, f"{hurrian_word} '{meaning}'", semantic_field))

    if is_noun:
        for suffix, case_name in CASE_SUFFIXES:
            if not suffix:
                continue  # already covered by base form
            inflected = hurrian_word + suffix
            inflected_la = hurrian_to_linear_a(inflected)
            for la in inflected_la:
                forms.append((la,
                              f"{hurrian_word}+{suffix} '{meaning}' ({case_name})",
                              semantic_field))

    if is_verb:
        for suffix, desc in VERB_SUFFIXES:
            inflected = hurrian_word + suffix
            inflected_la = hurrian_to_linear_a(inflected)
            for la in inflected_la:
                forms.append((la,
                              f"{hurrian_word}-{suffix} '{meaning}' ({desc})",
                              semantic_field))

    return forms


# ============================================================================
# CORPUS LOADING AND SEARCH
# ============================================================================

def load_corpus():
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)


def normalize(text):
    """Normalize text for matching: subscript digits, uppercase."""
    return (text.replace("\u2082", "2")    # subscript 2
                .replace("\u2083", "3")    # subscript 3
                .replace("\u2081", "1")    # subscript 1
                .upper())


def build_word_index(data):
    """
    Build index: normalized_word -> list of (insc_id, site, support, full_text).
    """
    index = defaultdict(list)
    for name, insc in data.items():
        words = insc.get("transliteratedWords", [])
        site = insc.get("site", "")
        support = insc.get("support", "")
        text = " ".join(w for w in words if w != "\n")
        for w in words:
            if w == "\n" or not w.strip():
                continue
            norm = normalize(w.strip())
            index[norm].append((name, site, support, text))
    return index


def build_text_index(data):
    """Build list of (insc_id, site, support, full_text) for substring search."""
    texts = []
    for name, insc in data.items():
        words = insc.get("transliteratedWords", [])
        site = insc.get("site", "")
        support = insc.get("support", "")
        text = " ".join(w for w in words if w != "\n")
        texts.append((name, site, support, text))
    return texts


def search_corpus(word_index, text_index, pattern):
    """
    Search for a Linear A pattern in the corpus.
    Returns list of (match_type, insc_id, site, support, full_text).
    """
    results = []
    seen_ids = set()
    pattern_norm = normalize(pattern)

    # Exact word match
    if pattern_norm in word_index:
        for name, site, support, text in word_index[pattern_norm]:
            if name not in seen_ids:
                results.append(("exact", name, site, support, text))
                seen_ids.add(name)

    # Substring match (pattern appears as part of a longer word)
    for name, site, support, text in text_index:
        if name in seen_ids:
            continue
        text_norm = normalize(text)
        # Check if pattern appears as a substring of any word
        # Split into words and check each
        for word in text_norm.split():
            if pattern_norm in word and pattern_norm != word:
                results.append(("substring", name, site, support, text))
                seen_ids.add(name)
                break

    return results


# ============================================================================
# SEMANTIC CONTEXT ASSESSMENT
# ============================================================================

# Logograms and context markers in the corpus
DIVINE_CONTEXTS = {"LIBATION", "STONE", "ALTAR", "OFFERING"}
AGRI_LOGOGRAMS = {"OLE", "GRA", "VIN", "FIC", "CYP", "NI", "AROM"}
VESSEL_MARKERS = {"VAS", "KA-"}
ANIMAL_LOGOGRAMS = {"OVIS", "CAP", "BOS", "SUS", "TAURUS"}
MATERIAL_LOGOGRAMS = {"AES", "AUR", "ARG"}

# Sites associated with ritual/religious contexts
RITUAL_SITES = {"Psychro", "Arkhanes", "Ioukhtas", "Kato Syme", "Kophinas"}

# Libation-formula inscriptions (religious context)
LIBATION_PREFIXES = {"IO", "PK", "KO", "TL", "SY", "AP", "PS", "KN"}


def assess_semantic_plausibility(semantic_field, match_type, name, site,
                                 support, text):
    """
    Assess whether the semantic context of a match is plausible.
    Returns (is_plausible, reason).
    """
    text_upper = text.upper() if text else ""
    support_upper = support.upper() if support else ""
    site_str = site if site else ""
    name_upper = name.upper() if name else ""

    reasons = []

    # Divine/religious terms
    if semantic_field == "divine":
        if any(k in support_upper for k in ["STONE", "LIBATION", "TABLE"]):
            reasons.append("found on ritual object (stone/libation table)")
        if any(name_upper.startswith(p) for p in LIBATION_PREFIXES):
            reasons.append(f"from site with libation formulae ({name})")
        if site_str in RITUAL_SITES:
            reasons.append(f"from ritual site ({site_str})")
        if "JA-SA-SA-RA" in text_upper or "A-SA-SA-RA" in text_upper:
            reasons.append("co-occurs with divine name Asasara")
        if "I-DA-MA-TE" in text_upper or "DA-MA-TE" in text_upper:
            reasons.append("co-occurs with divine name Idamate")

    # Social/political terms
    if semantic_field == "social":
        if "TABLET" in support_upper:
            reasons.append("on administrative tablet (social context)")
        if any(k in text_upper for k in ["KI-RO", "KU-RO"]):
            reasons.append("near transaction term (KI-RO/KU-RO)")

    # Agriculture/nature
    if semantic_field == "agriculture":
        if any(k in text_upper for k in AGRI_LOGOGRAMS):
            reasons.append("co-occurs with agricultural logogram")
        if "TABLET" in support_upper:
            reasons.append("on administrative tablet")

    # Vessels
    if semantic_field == "vessel":
        if "TABLET" in support_upper:
            reasons.append("on inventory tablet")
        if any(k in text_upper for k in VESSEL_MARKERS):
            reasons.append("co-occurs with vessel markers")

    # Body parts (could appear anywhere, but ritual/medical)
    if semantic_field == "body":
        if any(k in support_upper for k in ["STONE", "LIBATION"]):
            reasons.append("on ritual object (body part in prayer)")

    # Kinship
    if semantic_field == "kinship":
        if "TABLET" in support_upper:
            reasons.append("on administrative tablet (personnel list?)")

    # Geography
    if semantic_field == "geography":
        reasons.append("geographic term (always contextually plausible)")

    # Animal
    if semantic_field == "animal":
        if any(k in text_upper for k in ANIMAL_LOGOGRAMS):
            reasons.append("co-occurs with animal logogram")
        if "TABLET" in support_upper:
            reasons.append("on administrative tablet")

    # Material
    if semantic_field == "material":
        if "TABLET" in support_upper:
            reasons.append("on inventory tablet")

    # Numbers
    if semantic_field == "number":
        # Numbers are plausible on any tablet, especially near numerals
        if "TABLET" in support_upper:
            reasons.append("on tablet with numerical data")

    # Ritual
    if semantic_field == "ritual":
        if any(k in support_upper for k in ["STONE", "LIBATION"]):
            reasons.append("on ritual object")
        if "TABLET" in support_upper:
            reasons.append("on administrative tablet")

    # Time
    if semantic_field == "time":
        if "TABLET" in support_upper:
            reasons.append("on administrative tablet (temporal reference?)")

    # Verb
    if semantic_field == "verb":
        # Verb forms can appear anywhere
        if any(k in support_upper for k in ["STONE", "LIBATION"]):
            reasons.append("on ritual object (verbs expected in prayers)")
        if "TABLET" in support_upper:
            reasons.append("on administrative document")

    # Adjective
    if semantic_field == "adjective":
        if "TABLET" in support_upper:
            reasons.append("on tablet (modifier in list entry)")

    # Exact matches are always stronger
    if match_type == "exact":
        reasons.append("EXACT word match (not substring)")

    return (len(reasons) > 0, "; ".join(reasons) if reasons else "no clear context")


# ============================================================================
# MAIN
# ============================================================================

def main():
    data = load_corpus()
    word_index = build_word_index(data)
    text_index = build_text_index(data)

    out = []
    out.append("=" * 90)
    out.append("COMPREHENSIVE HURRIAN LEXICAL SEARCH IN THE LINEAR A CORPUS")
    out.append("=" * 90)
    out.append("")
    out.append(f"Corpus: {len(data)} inscriptions")
    out.append(f"Unique word forms in corpus: {len(word_index)}")
    out.append("")
    out.append("Methodology:")
    out.append("  1. Each Hurrian word is converted to ALL plausible Linear A spellings")
    out.append("  2. Phonological rules: h-drop, l>r, f>p/w, t/d alternation,")
    out.append("     geminate simplification, dead-vowel for final C")
    out.append("  3. Nouns are also tested with Hurrian case suffixes")
    out.append("  4. Verb roots are tested with common inflectional suffixes")
    out.append("  5. Both exact word matches and substring matches are reported")
    out.append("  6. Semantic context is assessed for each match")
    out.append("")

    # Generate all search forms
    all_search_forms = []

    # Nouns with case suffixes
    for hurr, meaning, field in HURRIAN_NOUNS:
        forms = generate_all_forms(hurr, meaning, field, is_noun=True)
        all_search_forms.extend(forms)

    # Adjectives (no case suffixes, they copy head noun via Suffixaufnahme)
    for hurr, meaning, field in HURRIAN_ADJECTIVES:
        forms = generate_all_forms(hurr, meaning, field, is_noun=True)
        all_search_forms.extend(forms)

    # Verb roots with suffixes
    for hurr, meaning, field in HURRIAN_VERBS:
        forms = generate_all_forms(hurr, meaning, field, is_verb=True)
        all_search_forms.extend(forms)

    # Numbers (base forms only)
    for hurr, meaning, field in HURRIAN_NUMBERS:
        forms = generate_all_forms(hurr, meaning, field)
        all_search_forms.extend(forms)

    # Deities (base forms only, plus with -ne article)
    for hurr, meaning, field in HURRIAN_DEITIES:
        forms = generate_all_forms(hurr, meaning, field, is_noun=True)
        all_search_forms.extend(forms)

    out.append(f"Total Hurrian forms generated: {len(all_search_forms)}")
    out.append(f"  (from {len(HURRIAN_NOUNS)} nouns, {len(HURRIAN_ADJECTIVES)} adjectives,")
    out.append(f"   {len(HURRIAN_VERBS)} verb roots, {len(HURRIAN_NUMBERS)} numbers,")
    out.append(f"   {len(HURRIAN_DEITIES)} deity names)")
    out.append("")

    # Deduplicate by LA form, keeping all descriptions
    form_map = defaultdict(list)
    for la_form, desc, field in all_search_forms:
        form_map[la_form].append((desc, field))

    out.append(f"Unique Linear A search forms: {len(form_map)}")
    out.append("")

    # Search
    strong_matches = []
    possible_matches = []
    all_no_match_forms = []
    total_search = 0

    for la_form, desc_list in sorted(form_map.items()):
        total_search += 1
        results = search_corpus(word_index, text_index, la_form)

        if results:
            # Check semantic plausibility for any of the descriptions
            best_field = desc_list[0][1]
            is_any_plausible = False
            best_reason = ""

            for rtype, rname, rsite, rsupport, rtext in results:
                for desc, field in desc_list:
                    plausible, reason = assess_semantic_plausibility(
                        field, rtype, rname, rsite, rsupport, rtext)
                    if plausible:
                        is_any_plausible = True
                        best_reason = reason
                        best_field = field
                        break
                if is_any_plausible:
                    break

            entry = {
                "la_form": la_form,
                "descriptions": desc_list,
                "field": best_field,
                "results": results,
                "reason": best_reason,
            }

            if is_any_plausible:
                strong_matches.append(entry)
            else:
                possible_matches.append(entry)
        else:
            all_no_match_forms.append((la_form, desc_list))

    # ================================================================
    # REPORT
    # ================================================================

    out.append("=" * 90)
    out.append(f"STRONG MATCHES (form found + semantic context plausible): "
               f"{len(strong_matches)}")
    out.append("=" * 90)

    for m in sorted(strong_matches, key=lambda x: -len(x["results"])):
        out.append("")
        out.append("-" * 70)
        out.append(f"  Linear A form:  {m['la_form']}")
        out.append(f"  Hurrian source: {'; '.join(d for d, f in m['descriptions'][:5])}")
        if len(m["descriptions"]) > 5:
            out.append(f"                  (+ {len(m['descriptions'])-5} more interpretations)")
        out.append(f"  Semantic field: {m['field']}")
        out.append(f"  Context reason: {m['reason']}")
        out.append(f"  Corpus hits:    {len(m['results'])}")
        for rtype, rname, rsite, rsupport, rtext in m["results"][:8]:
            site_info = f"{rsite}, {rsupport}" if rsite else rname
            out.append(f"    [{rtype:9s}] {rname} ({site_info})")
            # Show context: truncate long texts
            if rtext:
                ctx = rtext if len(rtext) <= 120 else rtext[:120] + "..."
                out.append(f"      Context: {ctx}")
        if len(m["results"]) > 8:
            out.append(f"    ... and {len(m['results'])-8} more attestations")

    out.append("")
    out.append("=" * 90)
    out.append(f"POSSIBLE MATCHES (form found, context unclear): "
               f"{len(possible_matches)}")
    out.append("=" * 90)

    for m in sorted(possible_matches, key=lambda x: -len(x["results"])):
        descs = "; ".join(d for d, f in m["descriptions"][:3])
        out.append(f"\n  {m['la_form']:20s}  <- {descs}")
        out.append(f"  {'':20s}     ({len(m['results'])} hits)")
        for rtype, rname, rsite, rsupport, rtext in m["results"][:3]:
            ctx = rtext[:90] + "..." if rtext and len(rtext) > 90 else (rtext or "")
            out.append(f"    [{rtype:9s}] {rname}: {ctx}")

    # ================================================================
    # STATISTICAL ANALYSIS
    # ================================================================
    out.append("")
    out.append("=" * 90)
    out.append("STATISTICAL ANALYSIS")
    out.append("=" * 90)

    n_unique = len(word_index)
    n_syllables = 75  # approximate number of Linear A CV signs

    out.append(f"""
Corpus size:              {len(data)} inscriptions, {n_unique} unique word forms
Search terms tested:      {len(form_map)} unique Linear A forms
Strong matches:           {len(strong_matches)}
Possible matches:         {len(possible_matches)}
No matches:               {len(all_no_match_forms)}

CHANCE MATCH ESTIMATION:
  Linear A has ~{n_syllables} CV signs. For a word of length L syllables, the
  probability of any given search term matching a random word is:
    P(L=1) = 1/{n_syllables}                  = {1/n_syllables:.4f}
    P(L=2) = 1/{n_syllables}^2                = {1/n_syllables**2:.6f}
    P(L=3) = 1/{n_syllables}^3                = {1/n_syllables**3:.8f}
    P(L=4) = 1/{n_syllables}^4                = {1/n_syllables**4:.10f}

  With {n_unique} unique words in the corpus:
    Expected random matches for L=2:  {n_unique * 1/n_syllables**2:.1f} per search term
    Expected random matches for L=3:  {n_unique * 1/n_syllables**3:.4f} per search term
    Expected random matches for L=4:  {n_unique * 1/n_syllables**4:.6f} per search term

  With {len(form_map)} search terms:
    Expected TOTAL random 2-syl matches: ~{len(form_map) * n_unique / n_syllables**2:.0f}
    Expected TOTAL random 3-syl matches: ~{len(form_map) * n_unique / n_syllables**3:.1f}
    Expected TOTAL random 4-syl matches: ~{len(form_map) * n_unique / n_syllables**4:.2f}
""")

    # Breakdown by syllable length
    strong_by_len = defaultdict(int)
    for m in strong_matches:
        syl_count = len(m["la_form"].split("-"))
        strong_by_len[syl_count] += 1

    possible_by_len = defaultdict(int)
    for m in possible_matches:
        syl_count = len(m["la_form"].split("-"))
        possible_by_len[syl_count] += 1

    out.append("MATCHES BY SYLLABLE LENGTH:")
    out.append(f"  {'Length':8s} {'Strong':8s} {'Possible':10s} {'Expected (chance)':20s}")
    for slen in sorted(set(list(strong_by_len.keys()) + list(possible_by_len.keys()))):
        expected = len(form_map) * n_unique / (n_syllables ** slen)
        out.append(f"  {slen:8d} {strong_by_len.get(slen,0):8d} "
                   f"{possible_by_len.get(slen,0):10d} "
                   f"{expected:20.1f}")

    # Breakdown by semantic field
    field_counts = defaultdict(lambda: {"strong": 0, "possible": 0})
    for m in strong_matches:
        field_counts[m["field"]]["strong"] += 1
    for m in possible_matches:
        field_counts[m["field"]]["possible"] += 1

    out.append("")
    out.append("MATCHES BY SEMANTIC FIELD:")
    out.append(f"  {'Field':20s} {'Strong':8s} {'Possible':10s}")
    for field in sorted(field_counts.keys()):
        c = field_counts[field]
        out.append(f"  {field:20s} {c['strong']:8d} {c['possible']:10d}")

    # ================================================================
    # KEY FINDINGS
    # ================================================================
    out.append("")
    out.append("=" * 90)
    out.append("KEY FINDINGS AND ASSESSMENT")
    out.append("=" * 90)

    # Identify the strongest matches (3+ syllables, exact match, plausible context)
    top_matches = []
    for m in strong_matches:
        syl_count = len(m["la_form"].split("-"))
        exact_count = sum(1 for r in m["results"] if r[0] == "exact")
        if syl_count >= 3 and exact_count > 0:
            top_matches.append(m)

    out.append(f"""
TOP-TIER MATCHES (3+ syllables, exact match, plausible context): {len(top_matches)}
These are the most significant results, as 3+ syllable matches are very
unlikely to occur by chance (expected < 1 random match at this length).
""")

    for m in sorted(top_matches, key=lambda x: -len(x["la_form"].split("-"))):
        syl_count = len(m["la_form"].split("-"))
        exact_count = sum(1 for r in m["results"] if r[0] == "exact")
        out.append(f"  {m['la_form']:20s} ({syl_count} syl, {exact_count} exact)")
        for d, f in m["descriptions"][:3]:
            out.append(f"    = {d}")
        for rtype, rname, rsite, rsupport, rtext in m["results"][:3]:
            if rtype == "exact":
                out.append(f"    @ {rname} ({rsite or '?'}, {rsupport or '?'})")
        out.append("")

    # Identify deity name matches
    deity_matches = [m for m in strong_matches + possible_matches
                     if m["field"] == "divine"]
    out.append(f"DEITY NAME MATCHES: {len(deity_matches)}")
    for m in deity_matches:
        out.append(f"  {m['la_form']:20s} <- {'; '.join(d for d, f in m['descriptions'][:3])}")
        out.append(f"    {'':20s}    ({len(m['results'])} hits)")

    # Overall assessment
    out.append(f"""

OVERALL ASSESSMENT:

The Hurrian lexical search tested {len(form_map)} unique Linear A spellings
derived from {len(HURRIAN_NOUNS)} nouns, {len(HURRIAN_ADJECTIVES)} adjectives,
{len(HURRIAN_VERBS)} verb roots, {len(HURRIAN_NUMBERS)} numbers, and
{len(HURRIAN_DEITIES)} deity names.

Found {len(strong_matches)} contextually plausible matches and
{len(possible_matches)} possible matches (context unclear).

CAVEATS:
  1. Short (1-2 syllable) matches have HIGH false-positive rates in a
     CV syllabary with only ~75 signs. Only 3+ syllable matches are
     statistically meaningful.
  2. The phonological conversion generates MULTIPLE alternative spellings
     per Hurrian word (especially with t/d alternation), which inflates
     the chance-match rate.
  3. Substring matches are weaker evidence than exact word matches.
  4. Semantic context assessment is approximate, based on logograms and
     document types rather than full sentence parsing.
  5. Hurrian itself is only partially known; our vocabulary list is
     incomplete and some readings are debated.

CONCLUSION:
  The matches should be evaluated against the chance baseline. Matches
  of 3+ syllables with plausible semantic context are the strongest
  candidates for genuine Hurrian cognates in Linear A.
""")

    # ================================================================
    # APPENDIX: ALL GENERATED FORMS
    # ================================================================
    out.append("=" * 90)
    out.append("APPENDIX: SAMPLE OF GENERATED LINEAR A FORMS PER HURRIAN WORD")
    out.append("=" * 90)
    out.append("")

    # Show a selection of the conversions for verification
    all_words = (HURRIAN_NOUNS + HURRIAN_ADJECTIVES +
                 [(r, m, f) for r, m, f in HURRIAN_VERBS] +
                 HURRIAN_NUMBERS + HURRIAN_DEITIES)
    for hurr, meaning, field in all_words:
        la_forms = hurrian_to_linear_a(hurr)
        if la_forms:
            forms_str = ", ".join(la_forms[:8])
            if len(la_forms) > 8:
                forms_str += f" (+{len(la_forms)-8} more)"
            out.append(f"  {hurr:15s} '{meaning:30s}'  -> {forms_str}")

    # Write output
    result = "\n".join(out)
    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write(result)


if __name__ == "__main__":
    main()
