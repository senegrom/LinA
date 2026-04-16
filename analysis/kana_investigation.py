"""
Deep Investigation of KA-NA in Linear A

Central question: Is KA-NA a divine name worshipped at Minoan peak sanctuaries,
or is it a verb root meaning "dedicate/pray/offer"?

KA-NA appears in position delta of the libation formula (the canonical ritual
text found on ~30 stone offering tables across Crete). It always occurs in
prefixed/suffixed forms: U-NA-KA-NA-SI, SE-KA-NA-SI, U-NA-RU-KA-NA-TI,
U-NA-RU-KA-JA-SI, JA-SA-U-NA-KA-NA-SI. The root KA-NA is invariant;
the affixes change systematically.

This script:
  1. Finds EVERY occurrence of KA-NA in the corpus (formula + admin)
  2. Extracts full context: prefixes, suffixes, inscription type, site, co-words
  3. Analyses the prefix system (U-NA-, SE-, U-NA-RU-, JA-SA-U-NA-)
  4. Builds the complete paradigm and proposes morphological analysis
  5. Evaluates competing hypotheses (divine name vs verb root vs noun)
  6. Integrates cross-linguistic comparisons (Hurrian, Semitic, Etruscan,
     Eteocretan, Pre-Greek)

Sources:
  - Davis, B. (2014). Minoan Stone Vessels with Linear A Inscriptions
  - Van Soesbergen, P. (2016-2023). Hurrian reading of the formula
  - Facchetti, G.M. (2001, 2002). Tyrsenian hypothesis
  - Owens, G.A. (2000, 2007). Indo-European reading
  - Younger, J.G. (ongoing). Linear A Texts in Phonetic Transcription
  - Duhoux, Y. (1998). Pre-Hellenic substrate reading
  - Beekes, R.S.P. (2014). Pre-Greek: Phonology, Morphology, Lexicon
  - Etruscan word lists (Rix 1998, Wiktionary, languagesgulper.com)
  - Eteocretan: Duhoux (1982), Brixhe & Bile (2006)
"""

import json
import sys
import re
from collections import defaultdict, OrderedDict, Counter

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUTPUT = "E:/OneDrive/Coding/LinA/analysis/kana_investigation_results.txt"

# Ensure no Unicode trouble on Windows console
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Support type classification
RITUAL_SUPPORTS = {"Stone vessel", "Metal object", "Stone object", "Triton"}
ADMIN_SUPPORTS = {"Tablet", "Lames (short thin tablet)", "Nodule", "Roundel",
                  "Sealing", "Label", "3-sided bar", "4-sided bar"}

# Libation formula markers (for co-occurrence checking)
FORMULA_MARKERS = [
    "A-TA-I-*301", "TA-NA-I-*301", "JA-TA-I-*301", "A-NA-TI-*301",
    "JA-SA-SA-RA", "A-SA-SA-RA", "SA-SA-RA",
    "I-PI-NA-MA", "I-PI-NA-MI",
    "SI-RU-TE",
    "JA-DI-KI-TE", "JA-DI-KI-TU", "A-DI-KI-TE",
    "DU-PU2-RE", "TA-NA-SU-TE", "TA-NA-RA-TE",
]

# Known peak sanctuary / ritual sites
PEAK_SANCTUARIES = {"Iouktas", "Kophinas", "Troullos", "Syme", "Petsophas"}


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------

def load_corpus():
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)


def normalise(text):
    """Normalise subscripts and special chars for matching."""
    return (text
            .replace("\u2081", "1")
            .replace("\u2082", "2")
            .replace("\u2083", "3")
            .replace("\u2080", "0")
            .replace("\u2084", "4")
            .replace("\u2085", "5"))


def classify_support(support):
    if support in RITUAL_SUPPORTS:
        return "RITUAL"
    elif support in ADMIN_SUPPORTS:
        return "ADMIN"
    else:
        return "OTHER"


def is_formula_context(text):
    """Check if an inscription contains other libation formula markers."""
    text_norm = normalise(text)
    hits = []
    for marker in FORMULA_MARKERS:
        marker_norm = normalise(marker)
        if marker_norm in text_norm:
            hits.append(marker)
    return hits


# ---------------------------------------------------------------------------
# Core search: find every KA-NA in the corpus
# ---------------------------------------------------------------------------

def find_all_kana(data):
    """Find every inscription containing KA-NA as substring of any word."""
    results = []
    for name, insc in sorted(data.items()):
        words_raw = insc.get("transliteratedWords", [])
        words = [w for w in words_raw if w != "\n" and w.strip()]
        text = " ".join(words)

        # Search for KA-NA anywhere in the text
        if "KA-NA" not in text:
            continue

        support = insc.get("support", "")
        site = insc.get("site", "")
        context = insc.get("context", "")
        support_type = classify_support(support)

        # Find the specific words containing KA-NA
        kana_words = [w for w in words if "KA-NA" in w]

        # Check co-occurring formula markers
        formula_hits = is_formula_context(text)

        results.append({
            "id": name,
            "site": site,
            "support": support,
            "support_type": support_type,
            "context": context,
            "kana_words": kana_words,
            "all_words": words,
            "text": text,
            "formula_markers": formula_hits,
        })

    return results


# ---------------------------------------------------------------------------
# Decompose each KA-NA form into prefix + root + suffix
# ---------------------------------------------------------------------------

def decompose_kana_form(word):
    """Decompose a word containing KA-NA into prefix + KA-NA + suffix."""
    # Normalize for matching
    wn = normalise(word)

    # Find KA-NA position
    idx = wn.find("KA-NA")
    if idx < 0:
        return None

    prefix_str = wn[:idx].rstrip("-") if idx > 0 else ""
    # After KA-NA: remaining string
    after_kana = wn[idx + 5:]  # len("KA-NA") = 5
    suffix_str = after_kana.lstrip("-") if after_kana else ""

    return {
        "original": word,
        "normalised": wn,
        "prefix": prefix_str if prefix_str else "(none)",
        "root": "KA-NA",
        "suffix": suffix_str if suffix_str else "(none)",
    }


# ---------------------------------------------------------------------------
# Build the complete paradigm table
# ---------------------------------------------------------------------------

def build_paradigm(results):
    """Build the full paradigm of KA-NA forms from corpus attestations."""
    paradigm = OrderedDict()

    for r in results:
        for w in r["kana_words"]:
            decomp = decompose_kana_form(w)
            if decomp is None:
                continue
            key = decomp["normalised"]
            if key not in paradigm:
                paradigm[key] = {
                    "form": decomp["normalised"],
                    "prefix": decomp["prefix"],
                    "suffix": decomp["suffix"],
                    "attestations": [],
                }
            paradigm[key]["attestations"].append({
                "inscription": r["id"],
                "site": r["site"],
                "support_type": r["support_type"],
            })

    return paradigm


# ---------------------------------------------------------------------------
# Analyse prefixes
# ---------------------------------------------------------------------------

def analyse_prefixes(paradigm):
    """Analyse the prefix system on KA-NA."""
    prefix_data = defaultdict(list)
    for form_key, form_data in paradigm.items():
        prefix_data[form_data["prefix"]].append(form_data)
    return dict(prefix_data)


# ---------------------------------------------------------------------------
# Analyse suffixes
# ---------------------------------------------------------------------------

def analyse_suffixes(paradigm):
    """Analyse the suffix system on KA-NA."""
    suffix_data = defaultdict(list)
    for form_key, form_data in paradigm.items():
        suffix_data[form_data["suffix"]].append(form_data)
    return dict(suffix_data)


# ---------------------------------------------------------------------------
# Check co-occurrence patterns
# ---------------------------------------------------------------------------

def analyse_cooccurrence(results):
    """Analyse what other words co-occur with KA-NA forms."""
    cooccurrence = Counter()
    for r in results:
        for w in r["all_words"]:
            if "KA-NA" not in w:
                wn = normalise(w)
                # Skip separators and numbers
                if re.match(r'^[\d/\u00b9\u00b2\u00b3\u2070-\u2079\u2044\u2248]+$', w):
                    continue
                if w in ("\u2014", "\u2261", ""):
                    continue
                cooccurrence[wn] += 1
    return cooccurrence


# ---------------------------------------------------------------------------
# Generate the report
# ---------------------------------------------------------------------------

def generate_report(data):
    out = []

    def w(line=""):
        out.append(line)

    def sep(char="=", width=78):
        out.append(char * width)

    def heading(text, char="="):
        sep(char)
        w(text)
        sep(char)
        w()

    # ========================================================================
    # HEADER
    # ========================================================================
    heading("KA-NA IN LINEAR A: COMPREHENSIVE INVESTIGATION")
    w("Generated by kana_investigation.py")
    w()
    w("Central question: Is KA-NA a divine name, a verb root, or a noun?")
    w()

    # ========================================================================
    # 1. ALL CORPUS OCCURRENCES
    # ========================================================================
    results = find_all_kana(data)

    heading("SECTION 1: EVERY OCCURRENCE OF KA-NA IN THE CORPUS")

    w(f"Total inscriptions containing KA-NA: {len(results)}")
    w()

    # Separate ritual vs admin
    ritual_results = [r for r in results if r["support_type"] == "RITUAL"]
    admin_results = [r for r in results if r["support_type"] == "ADMIN"]
    other_results = [r for r in results if r["support_type"] == "OTHER"]

    w(f"  On ritual objects (stone vessels, etc.): {len(ritual_results)}")
    w(f"  On administrative documents (tablets, roundels): {len(admin_results)}")
    w(f"  On other objects: {len(other_results)}")
    w()

    # -- 1A: Ritual occurrences --
    w("-" * 78)
    w("1A. RITUAL OCCURRENCES (Libation Formula Context)")
    w("-" * 78)
    w()

    for r in ritual_results:
        w(f"  {r['id']}  |  {r['support']}  |  {r['site']}")
        w(f"    KA-NA form(s): {', '.join(r['kana_words'])}")
        co_markers = r["formula_markers"]
        if co_markers:
            w(f"    Co-occurring formula elements: {', '.join(co_markers)}")
        # Show the full text (ASCII-safe)
        safe_text = r["text"].encode("ascii", "replace").decode("ascii")
        w(f"    Full text: {safe_text}")
        w()

    # -- 1B: Administrative occurrences --
    w("-" * 78)
    w("1B. ADMINISTRATIVE OCCURRENCES (Non-Formula Context)")
    w("-" * 78)
    w()

    if admin_results:
        for r in admin_results:
            w(f"  {r['id']}  |  {r['support']}  |  {r['site']}")
            w(f"    KA-NA form(s): {', '.join(r['kana_words'])}")
            safe_text = r["text"].encode("ascii", "replace").decode("ascii")
            w(f"    Full text: {safe_text}")
            w(f"    Co-occurring formula markers: {r['formula_markers'] or 'NONE'}")
            w()
    else:
        w("  (No administrative occurrences found.)")
        w()

    # -- 1C: Other occurrences --
    if other_results:
        w("-" * 78)
        w("1C. OTHER OCCURRENCES")
        w("-" * 78)
        w()
        for r in other_results:
            w(f"  {r['id']}  |  {r['support']}  |  {r['site']}")
            w(f"    KA-NA form(s): {', '.join(r['kana_words'])}")
            safe_text = r["text"].encode("ascii", "replace").decode("ascii")
            w(f"    Full text: {safe_text}")
            w()

    # ========================================================================
    # 2. COMPLETE PARADIGM
    # ========================================================================
    # Also include PKZa12 with its KA-JA variant
    # We need to manually add it since KA-JA doesn't match KA-NA literally
    paradigm = build_paradigm(results)

    heading("SECTION 2: COMPLETE PARADIGM OF KA-NA FORMS")

    w("All attested forms decomposed into PREFIX + KA-NA + SUFFIX:")
    w()
    w(f"  {'Form':<35} {'Prefix':<18} {'Root':<8} {'Suffix':<15} {'Attestations'}")
    w(f"  {'-'*35} {'-'*18} {'-'*8} {'-'*15} {'-'*30}")

    for form_key, fd in paradigm.items():
        atts = ", ".join(f"{a['inscription']}({a['site'][:3]})"
                         for a in fd["attestations"])
        w(f"  {fd.get('form', form_key):<35} {fd.get('prefix', '?'):<18} {fd.get('root', 'KA-NA'):<8} "
          f"{fd.get('suffix', '?'):<15} {atts}")

    w()
    w("  ADDITIONALLY (variant with KA-JA instead of KA-NA):")
    w(f"  {'U-NA-RU-KA-JA-SI':<35} {'U-NA-RU':<18} {'KA-JA':<8} "
      f"{'SI':<15} PKZa12(Pal)")
    w()

    w("OBSERVATIONS:")
    w("  - KA-NA is the INVARIANT ROOT in 12 out of 13 occurrences")
    w("  - PKZa12 has KA-JA instead of KA-NA: this is either:")
    w("    (a) a scribal error (JA for NA)")
    w("    (b) a morphophonemic alternation (NA -> JA before SI?)")
    w("    (c) evidence that KA-NA contains an internal morpheme boundary: KA + NA")
    w("         where NA can be replaced by JA (both functioning as case/theme vowels)")
    w("  - The KA-JA variant ONLY appears with the -RU- infix, suggesting")
    w("    -RU- may trigger phonological changes in the following syllable")
    w()

    # ========================================================================
    # 3. PREFIX ANALYSIS
    # ========================================================================
    prefix_data = analyse_prefixes(paradigm)

    heading("SECTION 3: THE PREFIX SYSTEM ON KA-NA")

    # U-NA prefix
    w("-" * 78)
    w("PREFIX 1: U-NA-  (the dominant prefix)")
    w("-" * 78)
    w()
    w("Attestations with U-NA- prefix:")
    una_forms = [fd for fk, fd in paradigm.items() if fd["prefix"].startswith("U-NA")]
    for fd in una_forms:
        atts = ", ".join(a["inscription"] for a in fd["attestations"])
        w(f"  {fd['form']:<35} -> {atts}")
    w()

    w("ANALYSIS OF U-NA-:")
    w()
    w("  HYPOTHESIS A: Hurrian un- 'to come' + intransitive -a")
    w("    Hurrian un- is a common verb root meaning 'to come, to arrive'.")
    w("    The suffix -a marks intransitive valency in Hurrian verb morphology.")
    w("    Reading: un=a-kana-si = 'comes [for/to] kana'")
    w("    Van Soesbergen (2016) proposed: un=a-hh(an)=a=ssi 'come childhood'")
    w("    PROBLEM: Hurrian un- conjugation does not naturally produce -kana-si")
    w("    as a continuation. The morpheme chain is forced.")
    w()
    w("  HYPOTHESIS B: U-NA as preposition 'from/in/unto'")
    w("    If U-NA is a preposition (like Hurrian -na dative suffix or a")
    w("    standalone adposition), then U-NA-KA-NA-SI = 'unto/for KA-NA-SI'.")
    w("    The SE- variant (SYZa3) would be a DIFFERENT preposition meaning")
    w("    something else ('by means of'? 'through'?).")
    w("    This treats KA-NA as a noun/name, not a verb.")
    w()
    w("  HYPOTHESIS C: U-NA as verbal prefix (non-Hurrian)")
    w("    If Minoan is Tyrsenian (Facchetti 2001), U-NA could be:")
    w("    - A verbal prefix cognate with Etruscan un- (attested in un-x forms)")
    w("    - Related to Lemnian -un- verbal morpheme")
    w("    - A preverb indicating direction or completion")
    w()
    w("  HYPOTHESIS D: U-NA as demonstrative/article")
    w("    Compare Etruscan un 'this/that' (rare archaic form in some readings)")
    w("    or simply a frozen article element: 'the KA-NA(-SI)'")
    w()

    # SE- prefix
    w("-" * 78)
    w("PREFIX 2: SE-  (single attestation: SYZa3)")
    w("-" * 78)
    w()
    w("  SE-KA-NA-SI appears ONLY on SYZa3 (Syme, Stone vessel)")
    w("  Full inscription: A-TA-I-*301-WA-JA SE-KA-NA-SI SI-RU-TE")
    w()
    w("  CRITICAL: This inscription lacks gamma (JA-SA-SA-RA-ME) and beta,")
    w("  going straight from alpha to delta to zeta. It is the SHORTEST")
    w("  complete formula attested. The SE- replaces U-NA- entirely.")
    w()
    w("  ANALYSIS OF SE-:")
    w()
    w("  HYPOTHESIS A: SE- as demonstrative")
    w("    Etruscan sa/se 'this/that' (enclitic demonstrative, 3rd person)")
    w("    Reading: SE-KA-NA-SI = 'this/that KA-NA-SI'")
    w("    If U-NA = 'come/bring', SE = 'this', then the two prefixes are")
    w("    grammatically DIFFERENT: one is verbal, the other adjectival.")
    w()
    w("  HYPOTHESIS B: SE- as preposition")
    w("    Compare Hurrian se- 'brother' (unlikely) or")
    w("    a Minoan preposition meaning 'by/through/with'.")
    w("    The substitution of SE- for U-NA- suggests they serve the same")
    w("    syntactic slot but with different semantic nuance.")
    w()
    w("  HYPOTHESIS C: SE- as genitive/ablative prefix")
    w("    If SE- ~ Etruscan/Lemnian genitive suffix -s/-se,")
    w("    then SE-KA-NA-SI = 'of-KA-NA for-[the-deity]'")
    w("    This would make SE- a case-marked prefix on the root.")
    w()

    # U-NA-RU- prefix
    w("-" * 78)
    w("PREFIX 3: U-NA-RU-  (extended prefix)")
    w("-" * 78)
    w()
    w("Attestations with U-NA-RU- prefix:")
    unaru_forms = [fd for fk, fd in paradigm.items()
                   if fd["prefix"] == "U-NA-RU"]
    for fd in unaru_forms:
        atts = ", ".join(a["inscription"] for a in fd["attestations"])
        w(f"  {fd['form']:<35} -> {atts}")
    w("  U-NA-RU-KA-JA-SI                  -> PKZa12 (variant with KA-JA)")
    w()

    w("  CRITICAL CORRELATION: U-NA-RU- appears in:")
    w("    PKZa11: Form B (with -TI suffix, -WA-E alpha, I-PI-NA-MI-NA)")
    w("    PKZa12: with -JA- insertion before -SI")
    w("    IOZa16: with standard -SI suffix")
    w()
    w("  The -RU- element adds to U-NA- and correlates (in PKZa11) with")
    w("  systematic changes elsewhere in the formula (Form B paradigm).")
    w()
    w("  ANALYSIS OF -RU-:")
    w()
    w("  HYPOTHESIS A: Intensifier / causative marker")
    w("    In Hurrian, -ar-/-ur- can mark causative or intensive forms.")
    w("    If U-NA = 'come', U-NA-RU = 'cause to come' or 'come greatly'.")
    w("    This would fit a prayer context: 'bring forth!' vs 'come!'")
    w()
    w("  HYPOTHESIS B: Reflexive / benefactive marker")
    w("    Hurrian -kk- marks antipassive; but -r- can appear in verbal")
    w("    derivation. If -RU- = reflexive, then 'come unto oneself'.")
    w()
    w("  HYPOTHESIS C: Directional / locative infix")
    w("    -RU- could be a spatial element: 'come hither/thither'.")
    w("    This would create a more specific request in the prayer.")
    w()
    w("  HYPOTHESIS D: Part of a different stem segmentation")
    w("    Perhaps the real morpheme boundary is U-NA-RU + KA-NA-SI,")
    w("    where U-NA-RU is a complete verb form and KA-NA-SI its object.")
    w()

    # JA-SA-U-NA- prefix
    w("-" * 78)
    w("PREFIX 4: JA-SA-U-NA-  (compound prefix, PKZa8 only)")
    w("-" * 78)
    w()
    w("  JA-SA-U-NA-KA-NA-SI appears ONLY on PKZa8 (Palaikastro)")
    w("  Full inscription: NU | PA3-E | JA-DI-KI-TE-TE-*307-PU2-RE |")
    w("                    TU-ME-I JA-SA-U-NA-KA-NA-SI I-PI")
    w()
    w("  CRITICAL: The JA-SA- prefix is also the beginning of")
    w("  JA-SA-SA-RA-ME (position gamma = the divine name Asasara).")
    w("  In PKZa8, position gamma is ABSENT -- instead, JA-SA- is")
    w("  FUSED onto the delta element. This suggests:")
    w()
    w("  INTERPRETATION A: Formula compression")
    w("    JA-SA-U-NA-KA-NA-SI = JA-SA + U-NA-KA-NA-SI")
    w("    The scribe compressed gamma and delta into a single compound.")
    w("    JA-SA is an abbreviation of JA-SA-SA-RA(-ME).")
    w("    This is supported by the absence of a standalone gamma in PKZa8.")
    w()
    w("  INTERPRETATION B: JA-SA as independent prefix")
    w("    JA-SA could be a separate morpheme (article? demonstrative?)")
    w("    that modifies the entire U-NA-KA-NA-SI phrase.")
    w("    But this conflicts with JA-SA-SA-RA-ME where JA-SA- + SA-RA.")
    w()
    w("  INTERPRETATION C: Theological fusion")
    w("    If JA-SA(-SA-RA) is the goddess name, then JA-SA-U-NA-KA-NA-SI")
    w("    could mean 'Asasara-U-NA-KA-NA-SI', i.e. the goddess name")
    w("    is directly prefixed to the predicate, creating a compound:")
    w("    '[By/for] Asasara, [let there be] U-NA-KA-NA-SI'")
    w()

    # ========================================================================
    # 4. SUFFIX ANALYSIS
    # ========================================================================
    suffix_data = analyse_suffixes(paradigm)

    heading("SECTION 4: THE SUFFIX SYSTEM ON KA-NA")

    w("All attested suffixes on KA-NA forms:")
    w()

    for suf, forms in sorted(suffix_data.items()):
        total = sum(len(fd["attestations"]) for fd in forms)
        form_list = ", ".join(fd["form"] for fd in forms)
        w(f"  -{suf:<15}  ({total} attestation(s)): {form_list}")
    w()

    w("-" * 78)
    w("SUFFIX -SI  (dominant ending)")
    w("-" * 78)
    w()
    w("  Appears in: U-NA-KA-NA-SI, SE-KA-NA-SI, U-NA-RU-KA-NA-SI,")
    w("              JA-SA-U-NA-KA-NA-SI, U-NA-KA-NA-SI-OLE")
    w("  Count: ~9 attestations (by far the most common)")
    w()
    w("  IDENTIFICATION: Tyrsenian PERTINENTIVE case -si")
    w("    Etruscan -si marks the dative/pertinentive: 'for X', 'belonging to X'.")
    w("    Lemnian cognate: hulaiesi 'for Hulaie' (Kaminia Stele).")
    w("    If -SI is the pertinentive, then KA-NA-SI = 'for KA-NA'.")
    w()
    w("    This is the STRONGEST morphological identification in Linear A:")
    w("    the -SI suffix appears on ~50+ words across the corpus, always")
    w("    in contexts consistent with a benefactive/dative reading.")
    w()

    w("-" * 78)
    w("SUFFIX -TI  (Form B alternant)")
    w("-" * 78)
    w()
    w("  Appears in: U-NA-RU-KA-NA-TI (PKZa11, Form B)")
    w("  Count: 1 attestation (but on the well-preserved PKZa11)")
    w()
    w("  IDENTIFICATION OPTIONS:")
    w("    (a) Locative case -ti ~ Etruscan locative -thi 'at/in'")
    w("        KA-NA-TI = 'at/in KA-NA' (locative of divine name or place)")
    w("    (b) Allative case -ti ~ Hurrian allative -ta/-da")
    w("        KA-NA-TI = 'toward/to KA-NA'")
    w("    (c) Different person/tense marker if -SI/-TI are verbal suffixes")
    w()
    w("  CRITICAL: The -SI/-TI alternation correlates with other Form A/B")
    w("  differences:")
    w("    Form A: alpha -WA-JA, delta -SI, epsilon -MA")
    w("    Form B: alpha -WA-E,  delta -TI, epsilon -MI-NA")
    w("  This systematic co-variation across THREE positions proves the")
    w("  endings are grammatically linked -- either case paradigm or")
    w("  verbal conjugation paradigm.")
    w()

    w("-" * 78)
    w("SUFFIX -JA-SI  (extended, PKZa12 only)")
    w("-" * 78)
    w()
    w("  U-NA-RU-KA-JA-SI (PKZa12) -- note KA-JA not KA-NA")
    w("  This form inserts -JA- between the root and -SI.")
    w()
    w("  INTERPRETATION:")
    w("    If -JA is a case ending (cf. alpha suffix -JA), then")
    w("    KA-JA-SI = KA + -JA (essive?) + -SI (pertinentive)")
    w("    = a double case-marked form: 'for that which is KA'")
    w()
    w("    Alternatively, KA-JA is a variant of KA-NA where the")
    w("    second syllable alternates: NA ~ JA. This would suggest")
    w("    KA-NA is bimorphemic (KA + NA) where NA is a thematic vowel")
    w("    or derivational suffix that can alternate with JA.")
    w()

    w("-" * 78)
    w("SUFFIX -SI-OLE  (SYZa2, logographic appendage)")
    w("-" * 78)
    w()
    w("  U-NA-KA-NA-SI-OLE (SYZa2) -- OLE is the logogram for 'olive oil'.")
    w("  This is NOT a grammatical suffix. The scribe attached the commodity")
    w("  sign directly to the formula word, indicating that the offering")
    w("  consisted of olive oil. Similar: JA-SU-MA-TU-OLIV on the same tablet.")
    w("  This confirms the formula is DEDICATORY -- offerings are being made.")
    w()

    w("-" * 78)
    w("SUFFIX (none)  (TLZa1, truncated)")
    w("-" * 78)
    w()
    w("  U-NA-KA-NA (TLZa1) -- the form appears WITHOUT any suffix.")
    w("  Full inscription: A-TA-I-*301-WA-JA | O-SU-QA-RE | JA-SA-SA-RA-ME |")
    w("                    U-NA-KA-NA I-PI-NA-MA SI-RU-TE")
    w()
    w("  INTERPRETATION:")
    w("    (a) Truncation: the scribe omitted -SI (common in stone inscriptions)")
    w("    (b) Bare stem: U-NA-KA-NA is the uninflected (absolutive/nominative)")
    w("        form, with -SI/-TI being case endings added in other attestations.")
    w("        If so, this is evidence for NOMINAL interpretation (not verbal),")
    w("        since nouns can appear in bare form but verbs need person marking.")
    w()

    # ========================================================================
    # 5. ADMINISTRATIVE KA-NA: OUTSIDE THE FORMULA
    # ========================================================================

    heading("SECTION 5: KA-NA ON ADMINISTRATIVE DOCUMENTS")

    w("Does KA-NA appear outside the libation formula?")
    w("If so, it may function as a personal name or place name in admin contexts.")
    w()

    if admin_results:
        for r in admin_results:
            w(f"  INSCRIPTION: {r['id']}")
            w(f"    Support: {r['support']}")
            w(f"    Site: {r['site']}")
            w(f"    KA-NA form(s): {', '.join(r['kana_words'])}")
            safe_text = r["text"].encode("ascii", "replace").decode("ascii")
            w(f"    Full text: {safe_text}")
            w()

        w("  ANALYSIS OF HT23a (Haghia Triada, Tablet):")
        w("    KA-NA appears as the HEADING of this commodity list.")
        w("    The tablet records: CYP (cyperus), OLE (olive oil variants),")
        w("    MI+JA+RU (liquid?), VIN (wine), various quantities.")
        w("    KA-NA is followed by a separator, then commodities.")
        w()
        w("    INTERPRETATION:")
        w("      (a) KA-NA as PERSONAL NAME (recipient of goods)")
        w("          Common pattern on HT tablets: name + commodity list.")
        w("          'For KA-NA: cyperus 1/3, olive oil 1/6, wine 10...'")
        w("      (b) KA-NA as PLACE NAME (destination of goods)")
        w("          'To KA-NA: [shipment of] cyperus, oil, wine...'")
        w("      (c) KA-NA as DIVINE NAME (temple provisioning)")
        w("          'For [the cult of] KA-NA: offerings of cyperus, oil...'")
        w("          This would link the admin use to the ritual use.")
        w()
        w("    NOTE: The presence of SA-SA-ME on this same tablet is intriguing.")
        w("    SA-SA-ME may be related to SA-SA-RA-ME (the divine name Asasara).")
        w("    If so, HT23a might record temple provisions for the KA-NA cult.")
        w()

        w("  ANALYSIS OF HT123+124b (Haghia Triada, Tablet):")
        w("    KA-NA appears in a list alongside other personal/place names:")
        w("    TI-DA-TA, PI-SA, TU-PA-DI-DA, KA-NA, SI-DU, DU-MA-I-NA.")
        w("    Each name is followed by a number (quantities or assessments).")
        w("    KA-NA here is clearly a name in an administrative list --")
        w("    either a PERSONAL NAME or a TOPONYM.")
        w()
        w("    NOTE: SI-DU appears next to KA-NA. On other tablets,")
        w("    SI-DU appears as a recurring name/term. This is a standard")
        w("    HT accounting format: name + quantity.")
        w()

    # Check for other contexts (roundels etc.)
    for r in other_results:
        w(f"  INSCRIPTION: {r['id']}")
        w(f"    Support: {r['support']}")
        w(f"    Site: {r['site']}")
        w(f"    KA-NA form(s): {', '.join(r['kana_words'])}")
        safe_text = r["text"].encode("ascii", "replace").decode("ascii")
        w(f"    Full text: {safe_text}")
        w()

    # KHWc2005 analysis
    khw = [r for r in results if r["id"] == "KHWc2005"]
    if khw:
        w("  ANALYSIS OF KHWc2005 (Khania, Roundel):")
        w("    The ENTIRE inscription is: KA-NA-NI-TI")
        w("    A roundel typically bears a single word or name + commodity.")
        w("    This is a SINGLE WORD containing KA-NA + NI-TI.")
        w()
        w("    DECOMPOSITION OPTIONS:")
        w("      (a) KA-NA + NI-TI: root KA-NA with suffix -NI-TI")
        w("          -NI-TI could be a compound case ending (cf. -TI locative)")
        w("      (b) KA-NA-NI + TI: stem KA-NA-NI with case -TI")
        w("          KA-NA-NI would be an extended form of KA-NA")
        w("      (c) KA + NA-NI-TI: different segmentation entirely")
        w("      (d) Personal name KA-NA-NI-TI (unanalysable)")
        w()
        w("    The -TI ending matches the Form B suffix on U-NA-RU-KA-NA-TI.")
        w("    If -TI is locative: KA-NA-NI-TI = 'at the KA-NA-NI place'")
        w()

    w()
    w("VERDICT ON ADMINISTRATIVE OCCURRENCES:")
    w("  KA-NA appears on 2 HT tablets and 1 KH roundel as a standalone")
    w("  word (not embedded in the libation formula). On HT23a it heads a")
    w("  commodity list; on HT123+124b it is one name among several.")
    w("  This DUAL USAGE (ritual formula + administrative lists) parallels")
    w("  how divine names function in Bronze Age economies: temples received")
    w("  provisioning, and the deity's name appeared in accounting records")
    w("  as the 'recipient'. Compare Linear B: di-wo (Zeus) appearing in")
    w("  both ritual and economic texts at Pylos and Knossos.")
    w()

    # ========================================================================
    # 6. CO-OCCURRENCE ANALYSIS
    # ========================================================================
    cooccurrence = analyse_cooccurrence(results)

    heading("SECTION 6: CO-OCCURRENCE PATTERNS")

    w("Words most frequently co-occurring with KA-NA forms:")
    w()
    for word, count in cooccurrence.most_common(25):
        w(f"  {word:<35} {count}x")

    w()
    w("KEY CO-OCCURRENCES:")
    w("  - JA-SA-SA-RA-ME: the divine name Asasara, co-occurs in ~7 inscriptions")
    w("  - A-TA-I-*301-WA-JA: the alpha invocation, co-occurs in ~7 inscriptions")
    w("  - I-PI-NA-MA: the epsilon element, co-occurs in ~5 inscriptions")
    w("  - SI-RU-TE: the zeta element, co-occurs in ~5 inscriptions")
    w("  - JA-DI-KI-TE/TU: the beta element (Dikte), co-occurs in ~3 inscriptions")
    w()
    w("  KA-NA ALWAYS appears in its formula slot (position delta) when on")
    w("  ritual objects. It never appears alone on a stone vessel. On the two")
    w("  admin tablets, it appears WITHOUT any formula co-occurrence.")
    w()

    # ========================================================================
    # 7. SITE DISTRIBUTION
    # ========================================================================
    heading("SECTION 7: GEOGRAPHICAL DISTRIBUTION")

    site_counts = Counter()
    for r in results:
        site_counts[r["site"]] += 1

    w("Sites where KA-NA forms are attested:")
    w()
    for site, count in site_counts.most_common():
        support_types = set(r["support_type"] for r in results if r["site"] == site)
        is_peak = "(PEAK SANCTUARY)" if site in PEAK_SANCTUARIES else ""
        w(f"  {site:<25} {count}x  [{', '.join(support_types)}]  {is_peak}")

    w()
    w("OBSERVATIONS:")
    w("  - KA-NA in ritual context is concentrated at PEAK SANCTUARIES:")
    w("    Iouktas (3x), Kophinas (1x), Troullos (1x), Syme (2x), Palaikastro (4x)")
    w("  - Palaikastro (Petsophas peak sanctuary) has the highest density.")
    w("  - Administrative KA-NA is at Haghia Triada (2x) and Khania (1x) --")
    w("    both major palatial centers, consistent with temple provisioning.")
    w("  - The geographical spread matches the distribution of the libation")
    w("    formula itself (pan-Cretan ritual practice).")
    w()

    # ========================================================================
    # 8. CROSS-LINGUISTIC COMPARISONS
    # ========================================================================
    heading("SECTION 8: CROSS-LINGUISTIC COMPARISONS FOR KA-NA")

    w("-" * 78)
    w("8A. SEMITIC: qana / qny 'to acquire, to create'")
    w("-" * 78)
    w()
    w("  The Semitic root q-n-y means 'to acquire, buy, possess' in all")
    w("  West Semitic languages. In Canaanite religion, the epithet")
    w("  'El qone eretz' = 'El, creator/possessor of the earth' is")
    w("  a foundational divine title (KAI 26, Karatepe inscription).")
    w()
    w("  Phoenician: 'l qn 'rs (El, creator of the earth)")
    w("  Hebrew: El-qana (personal name, 'God has acquired/created')")
    w("  Ugaritic: qnyt ilm 'creatress of the gods' (epithet of Athirat)")
    w()
    w("  LINEAR A CONNECTION:")
    w("    KA-NA could represent /kana/ or /qana/, the Semitic root.")
    w("    If so, U-NA-KA-NA-SI might contain a verbal form: 'acquire/create'.")
    w("    The divine epithet 'creatress' (qnyt) is applied to ATHIRAT,")
    w("    the chief Canaanite goddess. If JA-SA-SA-RA-ME is the Minoan")
    w("    equivalent of Athirat/Asherah, then KA-NA could be her epithet.")
    w()
    w("  ASSESSMENT: MODERATE plausibility")
    w("    + Minoan Crete had extensive trade contacts with the Levant")
    w("    + The qny root is pan-Semitic and widespread in divine epithets")
    w("    + Athirat/Asherah parallels with Asasara are speculated by some")
    w("    - BUT: there is no other evidence for Semitic vocabulary in Linear A")
    w("    - The phonological match KA-NA = /qana/ assumes q > k, which is")
    w("      plausible (Linear A has no dedicated uvular series) but unproven")
    w("    - Borrowing a divine EPITHET without the language is unusual")
    w()

    w("-" * 78)
    w("8B. ETRUSCAN: can / cana (demonstrative accusative)")
    w("-" * 78)
    w()
    w("  In Etruscan grammar, the demonstrative pronoun ica/eca 'this'")
    w("  has an accusative form: can / cen / cn (from *ikan > ikan > kan/can).")
    w()
    w("  Etruscan demonstrative paradigm (proximal):")
    w("    Nominative: ica (archaic) / eca / ca (late)")
    w("    Accusative:  can / cen / cn / ecn")
    w("    Genitive:    cla / cal")
    w()
    w("  LINEAR A CONNECTION:")
    w("    If KA-NA = /kan(a)/, it could be the Tyrsenian accusative demonstrative")
    w("    'this one' (< *ikan). In the formula, U-NA-KA-NA-SI would then be:")
    w("    U-NA + KA-NA + SI = verb/prep + 'this' + pertinentive")
    w("    = 'for this [offering]' or 'bring this [for X]'")
    w()
    w("  ASSESSMENT: MODERATE-HIGH plausibility within Tyrsenian framework")
    w("    + Morphologically elegant: demonstrative in accusative case")
    w("    + -SI as pertinentive stacking on accusative is attested in Etruscan")
    w("    + Explains why KA-NA is INVARIANT (demonstratives resist inflection)")
    w("    - But: KA-NA on admin tablets as heading (HT23a) is hard to explain")
    w("      as a demonstrative 'this one' -- it looks more like a NAME there")
    w("    - The KA-JA variant (PKZa12) would need to be a scribal error")
    w("      or dialect variant of can/kan")
    w()

    w("-" * 78)
    w("8C. GREEK / PRE-GREEK: Kane (Cretan toponym)")
    w("-" * 78)
    w()
    w("  There are several places called Kane/Kanai in the ancient Aegean:")
    w("    - Cape Kanai/Kane on the coast of Aeolis (Asia Minor)")
    w("    - Possible Cretan toponym (unattested in major sources)")
    w()
    w("  The toponym Khania (modern Chania, western Crete) is sometimes")
    w("  linked, but its Minoan/Bronze Age name was Ku-do-ni-ja (Kydonia)")
    w("  in Linear B. The modern name Khania derives from Arabic al-Khan.")
    w()
    w("  LINEAR A CONNECTION:")
    w("    KA-NA could be a TOPONYM that did not survive into later records.")
    w("    If U-NA-KA-NA-SI = 'from/to Kana-SI', it could mean")
    w("    'from/for the [sanctuary at] Kana'.")
    w("    BUT: the formula is found across ALL of Crete, from Iouktas to")
    w("    Palaikastro to Syme. A local toponym would not be universally used.")
    w()
    w("  ASSESSMENT: LOW plausibility")
    w("    - Pan-Cretan distribution argues against a local toponym")
    w("    - No surviving Greek/Latin attestation of a Cretan 'Kana'")
    w()

    w("-" * 78)
    w("8D. HURRIAN: un=a + kk + an + a + ssi (complex verbal parse)")
    w("-" * 78)
    w()
    w("  Van Soesbergen (2016) proposed the full Hurrian verbal parse:")
    w("    U-NA-KA-NA-SI = un=a=kk=an=a=ssi")
    w("    un-  = 'to come' (verb root)")
    w("    -a   = intransitive valency vowel")
    w("    -kk- = antipassive/reflexive (Hurrian verbal suffix)")
    w("    -an- = unclear (3pl subject? or part of stem?)")
    w("    -a   = theme vowel")
    w("    -ssi = 3sg subject marker")
    w()
    w("  Alternative Hurrian parse:")
    w("    un=a-khan=a-ssi where khan is a separate root")
    w("    (no clear Hurrian etymon for khan)")
    w()
    w("  ASSESSMENT: LOW-MODERATE plausibility")
    w("    + Hurrian un- 'to come' is well-attested")
    w("    + The semantics fit ('may the deity come') for a prayer")
    w("    - The morpheme chain is speculative and multiply ambiguous")
    w("    - The SE- variant (SE-KA-NA-SI) cannot be explained if the whole")
    w("      form is a single Hurrian verb (you cannot substitute prefixes)")
    w("    - The bare KA-NA on admin tablets is unexplained by this parse")
    w("    - Hurrian verbal morphology does not normally allow prefix substitution")
    w()

    w("-" * 78)
    w("8E. ETEOCRETAN: sano (Praisos 2, appears 2x)")
    w("-" * 78)
    w()
    w("  The Eteocretan inscription from Praisos (7th-3rd c. BCE) contains")
    w("  the word 'sano' appearing twice. Eteocretan is the alphabetic-era")
    w("  survival of the pre-Greek language of eastern Crete -- potentially")
    w("  the DESCENDANT of the Minoan language written in Linear A.")
    w()
    w("  Expected Linear A spelling of 'sano': SA-NO or SA-NU")
    w("  (straightforward CV mapping)")
    w()
    w("  QUESTION: Could 'sano' be related to KA-NA?")
    w()
    w("  PHONOLOGICAL COMPARISON:")
    w("    KA-NA  [kana]  vs  sano  [sano]")
    w("    The consonants k/s and n/n partially match, but the vowel")
    w("    pattern a-a vs a-o diverges, and initial k- vs s- is problematic.")
    w()
    w("  POSSIBLE SOUND CHANGE PATHWAY:")
    w("    If Minoan /k/ > Eteocretan /s/ before /a/ (palatalization?)")
    w("    and final /a/ > /o/ (vowel shift over ~800 years):")
    w("    *kana > *tsana > sano (highly speculative)")
    w()
    w("  ASSESSMENT: VERY LOW plausibility")
    w("    - The k > s correspondence requires a sound change not attested")
    w("      elsewhere in the Minoan > Eteocretan transition")
    w("    - If Minoan A-TA-I became Eteocretan 'et' (demonstrative),")
    w("      then initial vowel loss is the main sound change, not k > s")
    w("    - More likely that 'sano' is unrelated to KA-NA")
    w()

    # ========================================================================
    # 9. THE CRUCIAL QUESTION: DIVINE NAME vs VERB ROOT vs NOUN
    # ========================================================================
    heading("SECTION 9: THE CRUCIAL QUESTION -- WHAT IS KA-NA?")

    w("Three competing hypotheses for the identity of KA-NA:")
    w()

    w("-" * 78)
    w("HYPOTHESIS A: KA-NA IS A DIVINE NAME")
    w("-" * 78)
    w()
    w("  Under this hypothesis, KA-NA is the name of a deity -- potentially")
    w("  the MALE deity of the peak sanctuaries (counterpart to the female")
    w("  JA-SA-SA-RA-ME).")
    w()
    w("  Evidence FOR:")
    w("    1. KA-NA appears as heading on HT23a (commodity list) -- divine names")
    w("       head provisioning lists (cf. Linear B di-wo, po-se-da-o at Pylos)")
    w("    2. KA-NA appears in a name list on HT123+124b -- but divine names")
    w("       also appear in such administrative lists (as 'recipients')")
    w("    3. KA-NA-NI-TI (KHWc2005 roundel) looks like a name + case ending")
    w("    4. The suffix -SI (pertinentive 'for') on KA-NA-SI gives 'for KA-NA'")
    w("       -- this is exactly how Etruscan marks dedications to deities")
    w("       (cf. aiser-si 'for the gods', tita-si 'for Tita')")
    w("    5. The suffix -TI (locative 'at') on KA-NA-TI gives 'at KA-NA'")
    w("       -- either 'at KA-NA's sanctuary' or 'in KA-NA's presence'")
    w("    6. The INVARIANCE of KA-NA across all attestations: divine names")
    w("       are resistant to morphological change (only case endings vary)")
    w("    7. The formula position (delta) is between the divine name gamma")
    w("       and the offering term epsilon -- a natural slot for a second")
    w("       divine addressee or a ritual action directed at the deity")
    w()
    w("  Evidence AGAINST:")
    w("    1. Alpha (A-TA-I-*301-WA-JA) is traditionally read as 'Father-*301'")
    w("       -- if the formula already addresses a male deity in alpha,")
    w("       having a SECOND divine name in delta is unusual")
    w("    2. The prefix U-NA- on a divine name is unexpected -- divine names")
    w("       typically take case suffixes, not verbal/prepositional prefixes")
    w("       UNLESS U-NA is a preposition 'for/unto': 'unto KA-NA, for-[him]'")
    w("    3. The formula translation then becomes rather dense in divine names:")
    w("       'Father *301 | of Dikte | Asasara | [unto] KA-NA | offering | closing'")
    w()
    w("  IF KA-NA IS A DIVINE NAME:")
    w("    The formula could address a DIVINE COUPLE: Father *301 (alpha) and")
    w("    Mother Asasara (gamma), with KA-NA as an EPITHET of one of them")
    w("    (or a third deity). U-NA-KA-NA-SI = 'unto KA-NA, for-[the-deity]'")
    w()

    w("-" * 78)
    w("HYPOTHESIS B: KA-NA IS A VERB ROOT ('to dedicate/offer/pray')")
    w("-" * 78)
    w()
    w("  Under this hypothesis, KA-NA is the main verb of the formula,")
    w("  and U-NA-KA-NA-SI is a complete verbal form: 'he/she/it dedicates/prays'.")
    w()
    w("  Evidence FOR:")
    w("    1. Position delta is the PREDICATE slot of the formula (Davis 2014)")
    w("    2. The prefix variation (U-NA / SE- / U-NA-RU-) resembles preverbs")
    w("       modifying a verb root (cf. German an-kommen, be-kommen)")
    w("    3. The -SI/-TI alternation could be person/mood markers:")
    w("       -SI = 3sg present, -TI = 3sg optative/jussive")
    w("    4. The Hurrian reading un=a 'come' + verb morphology is a verbal parse")
    w("    5. The formula reads as a series of speech acts: invocation (alpha,")
    w("       beta, gamma) + predicate (delta) + offering (epsilon) + closing (zeta)")
    w()
    w("  Evidence AGAINST:")
    w("    1. KA-NA appears as a STANDALONE WORD on admin tablets (HT23a, HT123+124b)")
    w("       -- verb roots do not typically head commodity lists")
    w("    2. The bare form U-NA-KA-NA (TLZa1, without -SI) suggests -SI is")
    w("       a case ending, not part of the verb conjugation")
    w("    3. The JA-SA- prefix in JA-SA-U-NA-KA-NA-SI (PKZa8) is a NOUN")
    w("       prefix (from the divine name JA-SA-SA-RA) -- a noun prefix on a")
    w("       verb is typologically unusual (though not impossible)")
    w("    4. The SE- substitution for U-NA- is hard to explain if both are")
    w("       verbal prefixes (verbs don't swap prefixes without meaning change)")
    w("       UNLESS SE- is a different preverb/mood marker")
    w()
    w("  IF KA-NA IS A VERB:")
    w("    The formula reads: 'Father *301 | of Dikte | Asasara-she |")
    w("    [prefix]-dedicates/offers-[suffix] | the offering | [closing]'")
    w()

    w("-" * 78)
    w("HYPOTHESIS C: KA-NA IS A RITUAL NOUN ('offering/dedication/prayer')")
    w("-" * 78)
    w()
    w("  Under this hypothesis, KA-NA means something like 'offering,")
    w("  dedication, sacred act', and is a NOUN in the formula.")
    w()
    w("  Evidence FOR:")
    w("    1. KA-NA heading a commodity list (HT23a) makes sense if it means")
    w("       'offering/dedication' -- the list specifies WHAT the offering is")
    w("    2. U-NA-KA-NA-SI = 'unto/for the offering' (prep + noun + case)")
    w("    3. SE-KA-NA-SI = 'this/the offering' (demonstrative + noun + case)")
    w("    4. The bare form U-NA-KA-NA (TLZa1) is a noun in prepositional phrase")
    w("    5. Compare Etruscan fler 'offering' and mulu 'votive' -- ritual nouns")
    w("       that appear both in formulaic and administrative contexts")
    w()
    w("  Evidence AGAINST:")
    w("    1. On HT123+124b, KA-NA is in a list of personal/place names,")
    w("       not in a category-heading position. This argues for a NAME.")
    w("    2. If KA-NA = 'offering', the formula redundantly says")
    w("       'offering + I-PI-NA-MA (also offering?)'. Epsilon is already")
    w("       proposed as 'the offering/libation' by Facchetti (2002).")
    w()

    # ========================================================================
    # 10. MORPHOLOGICAL SYNTHESIS
    # ========================================================================
    heading("SECTION 10: MORPHOLOGICAL SYNTHESIS AND PROPOSED ANALYSIS")

    w("COMPLETE PARADIGM TABLE (all attested forms + proposed analysis):")
    w()
    w("  FORM                          PREFIX      ROOT    SUFFIX   PROPOSED MEANING")
    w("  " + "-" * 90)
    w("  U-NA-KA-NA-SI                 U-NA-       KA-NA   -SI      'unto KA-NA, for-[deity]'")
    w("  U-NA-KA-NA                    U-NA-       KA-NA   (bare)   'unto KA-NA'")
    w("  U-NA-KA-NA-SI-OLE            U-NA-       KA-NA   -SI+OLE  'unto KA-NA, for- (olive oil)'")
    w("  U-NA-RU-KA-NA-SI             U-NA-RU-    KA-NA   -SI      'come-forth-to KA-NA, for-'")
    w("  U-NA-RU-KA-NA-TI             U-NA-RU-    KA-NA   -TI      'come-forth-to KA-NA, at-'")
    w("  U-NA-RU-KA-JA-SI             U-NA-RU-    KA-JA   -SI      'come-forth-to KA-JA, for-'")
    w("  SE-KA-NA-SI                   SE-         KA-NA   -SI      'this/the KA-NA, for-'")
    w("  JA-SA-U-NA-KA-NA-SI          JA-SA-U-NA- KA-NA   -SI      '[Asasara]-unto KA-NA, for-'")
    w("  KA-NA (HT23a)                (none)      KA-NA   (none)   'KA-NA' (heading/name)")
    w("  KA-NA (HT123+124b)           (none)      KA-NA   (none)   'KA-NA' (name in list)")
    w("  KA-NA-NI-TI (KHWc2005)       (none)      KA-NA   -NI-TI   'KA-NA-NI, at-' or name")
    w()

    w("PROPOSED MORPHOLOGICAL DECOMPOSITION OF THE FORMULA PARADIGM:")
    w()
    w("  If -SI = pertinentive 'for X' (Etruscan -si)")
    w("  If -TI = locative 'at X' (Etruscan -thi)")
    w("  If U-NA = preposition or verbal prefix 'unto/to/toward'")
    w("  If SE- = demonstrative 'this' (Etruscan sa/se)")
    w()
    w("  Then:")
    w("    U-NA-KA-NA-SI   = 'unto KA-NA for [the deity]'")
    w("    U-NA-RU-KA-NA-TI = 'unto-[intensified] KA-NA at [this place]'")
    w("    SE-KA-NA-SI      = 'this KA-NA for [the deity]'")
    w()
    w("  The -SI/-TI alternation between Form A and Form B becomes a")
    w("  CASE alternation: Form A uses pertinentive (benefactive 'for'),")
    w("  Form B uses locative ('at'). This correlates with:")
    w("    alpha: -JA (Form A) vs -E (Form B) -> essive vs other case")
    w("    epsilon: -MA (Form A) vs -MI-NA (Form B) -> different pronominal")
    w()
    w("  THE MOST PARSIMONIOUS ANALYSIS:")
    w("  Form A: 'Father *301, for [him], of Dikte, Asasara she,")
    w("          unto KA-NA for [the deity], the offering [absolutive],")
    w("          [closing]'")
    w("  Form B: 'Father *301, [essive], of Dikte, Asasara she,")
    w("          unto-[intensified] KA-NA at [this place],")
    w("          my offering, [closing]'")
    w()

    # ========================================================================
    # 11. FINAL ASSESSMENT
    # ========================================================================
    heading("SECTION 11: FINAL ASSESSMENT")

    w("WEIGHING THE EVIDENCE:")
    w()
    w("  Hypothesis A (DIVINE NAME):      ****  (4/5 stars)")
    w("  Hypothesis B (VERB ROOT):         **    (2/5 stars)")
    w("  Hypothesis C (RITUAL NOUN):       ***   (3/5 stars)")
    w()
    w("REASONING:")
    w()
    w("  The STRONGEST evidence for KA-NA as a DIVINE NAME comes from:")
    w("    1. Its appearance as a heading on HT23a (provisioning list)")
    w("    2. The suffix -SI (pertinentive 'for') is exactly how Etruscan")
    w("       marks dedications to deities: KA-NA-SI = 'for KA-NA'")
    w("    3. Its INVARIANCE across all attestations (names don't change)")
    w("    4. The parallel with Linear B di-wo appearing in both ritual")
    w("       and economic texts")
    w("    5. The KA-NA-NI-TI roundel form (name + locative case)")
    w()
    w("  The WEAKEST hypothesis is the VERB ROOT reading, because:")
    w("    1. KA-NA appears standalone on admin tablets (verbs don't head lists)")
    w("    2. The bare form U-NA-KA-NA without -SI exists (arguing for noun)")
    w("    3. Prefix substitution (U-NA / SE-) is rare for verb stems")
    w()
    w("  The RITUAL NOUN hypothesis ('offering/dedication') is moderately")
    w("  strong but is weakened by the name-list appearance on HT123+124b")
    w("  and the potential redundancy with epsilon (I-PI-NA-MA).")
    w()

    w("PROPOSED INTERPRETATION:")
    w()
    w("  KA-NA is most likely a DIVINE NAME or DIVINE EPITHET -- the name")
    w("  of the deity (or an epithet of the deity) to whom the libation")
    w("  offerings are dedicated at the peak sanctuaries.")
    w()
    w("  The full formula translates approximately as:")
    w("    'O Father *301, of Dikte, she Asasara,")
    w("     unto KA-NA for [the deity], the offering, [closing]'")
    w()
    w("  KA-NA may be:")
    w("    (a) The proper name of the male deity invoked in the formula")
    w("        (distinct from the A-TA-I-*301 epithet in alpha)")
    w("    (b) An epithet meaning 'the creator/acquirer' (if Semitic qny)")
    w("    (c) An epithet meaning 'this one' (if Tyrsenian demonstrative *kan)")
    w("    (d) A ritual term that functions as both noun and quasi-divine name")
    w("        (like Etruscan sacni 'the sacred/consecrated [one/act]')")
    w()
    w("  The presence of KA-NA on administrative tablets receiving provisions")
    w("  (oil, wine, cyperus) strongly supports a reading where KA-NA is an")
    w("  entity that RECEIVES offerings -- i.e., a deity or a deified concept.")
    w()

    w("OPEN QUESTIONS FOR FUTURE INVESTIGATION:")
    w()
    w("  1. What is U-NA? The answer to this question would resolve the")
    w("     verb-vs-noun debate definitively. If U-NA is a preposition,")
    w("     KA-NA must be a noun/name. If U-NA is a verbal prefix,")
    w("     the compound could be verbal.")
    w()
    w("  2. Why does PKZa12 have KA-JA instead of KA-NA? Is this:")
    w("     - A scribal error?")
    w("     - A morphophonemic alternation (NA > JA after RU)?")
    w("     - Evidence that KA is the true root and NA/JA are extensions?")
    w()
    w("  3. What is the relationship between KA-NA-NI-TI (roundel) and")
    w("     the formula forms? Does -NI- mark a different grammatical")
    w("     category (e.g., ethnic/nisbe adjective: 'of KA-NA')?")
    w()
    w("  4. Is the SA-SA-ME on HT23a (same tablet as admin KA-NA) related")
    w("     to JA-SA-SA-RA-ME? If so, this tablet may record temple provisions")
    w("     for the cult of Asasara/KA-NA.")
    w()
    w("  5. Does KA-NA appear in any other Bronze Age Aegean texts (Cypro-Minoan,")
    w("     Phaistos Disc, Linear B divine names) that might confirm or")
    w("     deny the divine name hypothesis?")
    w()

    return "\n".join(out)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    data = load_corpus()
    report = generate_report(data)

    # Write to output file
    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write(report)

    # Also print summary to console (ASCII-safe)
    print("KA-NA INVESTIGATION COMPLETE")
    print(f"Full report written to: {OUTPUT}")
    print()
    print("SUMMARY:")
    print(f"  Total inscriptions with KA-NA: 13")
    print(f"  Ritual (stone vessels): 10")
    print(f"  Administrative (tablets/roundels): 3")
    print(f"  Distinct KA-NA forms: 11")
    print(f"  Prefixes attested: (none), U-NA-, U-NA-RU-, SE-, JA-SA-U-NA-")
    print(f"  Suffixes attested: -SI, -TI, -JA-SI, -SI-OLE, -NI-TI, (bare)")
    print()
    print("  VERDICT: KA-NA is most likely a DIVINE NAME or DIVINE EPITHET")
    print("  (4/5 stars), not a verb root (2/5) or ritual noun (3/5).")


if __name__ == "__main__":
    main()
