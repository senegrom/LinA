"""
Vocabulary Synthesis: Comprehensive Tiered Linear A Lexicon

Loads the full corpus from inscriptions.json and produces a five-tier
vocabulary list of every word/morpheme for which a meaning or grammatical
function can be assigned, from CONFIRMED (Tier 1) through SPECULATIVE (Tier 4)
to FUNCTIONAL/POSITIONAL (Tier 5).

For each entry: attestation count, site distribution, support types,
two example inscription contexts, and meaning/function.

Computes COVERAGE: what percentage of corpus tokens have some meaning
assigned across all tiers.

Output: E:/OneDrive/Coding/LinA/analysis/vocabulary_synthesis_results.txt
"""

import json
import re
from collections import defaultdict, Counter

# ===========================================================================
# Configuration
# ===========================================================================

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUTPUT = "E:/OneDrive/Coding/LinA/analysis/vocabulary_synthesis_results.txt"

# Support type classification
RITUAL_SUPPORTS = {"Stone vessel", "Metal object", "Stone object", "Triton"}
ADMIN_SUPPORTS = {"Tablet", "Lames (short thin tablet)", "Nodule", "Roundel",
                  "Sealing", "Label", "3-sided bar", "4-sided bar"}

# ===========================================================================
# VOCABULARY DATABASE -- five tiers
# ===========================================================================
# Each entry: (search_terms, canonical_form, meaning, tier, category, notes)
#
# search_terms: list of exact transliterated forms to match in the corpus.
#   Matching is done after stripping "?" from tokens.
#   A term starting with "^" means "token starts with this prefix".
#   A term starting with "$" means "token ends with this suffix" (for morphemes).
#   A term starting with "~" means "token contains this substring".
#   A term starting with "=" means "use the translatedWords column instead".
# canonical_form: display name for the entry
# meaning: semantic/functional gloss
# tier: 1-5
# category: classification tag
# notes: commentary / etymological support

VOCABULARY = [
    # =====================================================================
    # TIER 1 -- CONFIRMED (consensus in scholarship)
    # =====================================================================

    # Administrative terms with numeric confirmation
    (["KU-RO"],
     "KU-RO", '"total" (summation term)', 1, "administrative",
     "Precedes summed totals at tablet bottom. Linear B cognate: "
     "to-so = tosos 'so much'. Confirmed by arithmetic verification on "
     "dozens of tablets."),

    (["PO-TO-KU-RO"],
     "PO-TO-KU-RO", '"grand total" (super-summation)', 1, "administrative",
     "Appears after KU-RO on multi-section tablets. PO-TO- prefix = "
     "'complete/all' (cf. Linear B po-to = pantos). Confirmed by arithmetic."),

    (["KI-RO"],
     "KI-RO", '"deficit / owed / remainder"', 1, "administrative",
     "Appears on debit-side of accounts. The number following KI-RO is "
     "the difference between expected and delivered amounts. Always on tablets."),

    # Place names confirmed by Linear B continuity
    (["PA-I-TO"],
     "PA-I-TO", "Phaistos (place name)", 1, "toponym",
     "= Linear B pa-i-to = Greek Phaistos. Appears in administrative "
     "lists alongside other toponyms. Site: Haghia Triada tablets."),

    (["KU-NI-SU"],
     "KU-NI-SU", "Knossos (place name, approx.)", 1, "toponym",
     "Probable Minoan name for Knossos. Occurs in commodity distribution "
     "tablets at Haghia Triada, consistent with inter-palatial trade."),

    # Divine names
    (["I-DA-MA-TE", "DA-MA-TE"],
     "I-DA-MA-TE / DA-MA-TE", '"Mother Ida" / proto-Demeter (divine name)', 1,
     "theonym",
     "I-DA = Mount Ida, MA-TE = 'mother' (Pre-Greek *mater). Appears on "
     "ritual metal objects (Arkalochori axes) and stone vessels. Greek "
     "Demeter < *Da-mater. The I- may be a preposition 'to/for'."),

    (["~SA-SA-RA"],
     "SA-SA-RA / (JA-)SA-SA-RA(-ME/-MA)", "divine name stem (libation formula)",
     1, "theonym",
     "Core element of the libation formula. Occurs as JA-SA-SA-RA-ME, "
     "A-SA-SA-RA-ME, SA-SA-RA-ME, JA-SA-SA-RA, A-SA-SA-RA, SA-SA-RA. "
     "The stem SA-SA-RA is invariant; JA- is article, -ME/-MA pronominal."),

    # Commodity logograms (all confirmed by pictographic identification + context)
    (["=grain", "GRA"],
     "GRA (+ variants)", "grain (commodity logogram)", 1, "commodity",
     "Includes GRA, GRA+PA, GRA+KU, GRA+QE, GRA+L2, GRA+K+L, etc. "
     "Ideographic grain sign. Measured in standard units."),
    (["=olive oil", "OLE", "^OLE+", "*304", "*308"],
     "OLE (+ variants)", "olive oil (commodity logogram)", 1, "commodity",
     "Includes OLE, OLE+U, OLE+A, OLE+E, OLE+KI, OLE+MI, OLE+DI, "
     "OLE+TA, OLE+NE, *304, *308. Sub-varieties mark quality/type."),
    (["=wine", "VIN", "^VIN+"],
     "VIN (+ variants)", "wine (commodity logogram)", 1, "commodity",
     "Includes VIN, VIN+WA, PU-VIN, VIN+A, VIN+U. Wine trade records."),
    (["=figs"],
     "NI", "figs (commodity logogram)", 1, "commodity",
     "Ideographic sign for figs. Common on HT tablets."),
    (["=cyperus", "CYP", "^CYP+"],
     "CYP (+ variants)", "cyperus (commodity logogram)", 1, "commodity",
     "Includes CYP, CYP+D, CYP+E. Aromatic sedge plant."),
    (["=olives", "OLIV"],
     "OLIV", "olives (commodity logogram)", 1, "commodity",
     "Distinct from OLE (olive oil). Whole olives."),
    (["=cloth", "WA"],
     "WA", "cloth/textile (commodity logogram)", 1, "commodity",
     "Textile commodity sign."),
    (["=flour", "JU"],
     "JU", "flour (commodity logogram)", 1, "commodity",
     "Ground grain product."),
    (["=flax", "=SA (flax)"],
     "SA", "flax (commodity logogram)", 1, "commodity",
     "Fiber crop logogram."),
    (["^VIR"],
     "VIR (+ variants)", "person/man (logogram)", 1, "commodity",
     "Includes VIR, VIR+KA, VIR+[?]. Personnel/labor accounting sign."),
    (["=she-goat", "*22F"],
     "*22F", "she-goat (logogram)", 1, "commodity",
     "Female goat. Common in livestock tablets."),
    (["=ram", "*21M"],
     "*21M", "ram (logogram)", 1, "commodity",
     "Male sheep."),
    (["=bull", "*23M"],
     "*23M", "bull (logogram)", 1, "commodity",
     "Male bovine."),
    (["=goat", "=he-goat"],
     "CAP", "goat (logogram)", 1, "commodity",
     "Caprine logogram."),
    (["=pig", "AU"],
     "AU", "pig (logogram)", 1, "commodity",
     "Swine logogram."),
    (["=textile?", "*164"],
     "*164", "textile (logogram, probable)", 1, "commodity",
     "Likely textile sign based on context."),
    (["^HIDE"],
     "HIDE (+ variants)", "hide/leather (logogram)", 1, "commodity",
     "Includes HIDE, HIDE+L, HIDE+SA+L, HIDE+SA+B, HIDE+B."),
    (["=vinegar", "*131C"],
     "*131C", "vinegar (logogram)", 1, "commodity",
     "Fermented wine product."),
    (["^TELA"],
     "TELA (+ variants)", "textile/cloth (logogram)", 1, "commodity",
     "Includes TELA, TELA+KU, TELA+*312."),

    # =====================================================================
    # TIER 2 -- HIGH CONFIDENCE (strong distributional + comparative evidence)
    # =====================================================================

    # Demonstrative / article
    (["A-TA-I-*301-WA-JA", "A-TA-I-*301-WA-E", "A-TA-I-*301-DE-KA",
      "JA-TA-I-*301-U-JA"],
     "A-TA-I-*301(-WA-JA)", "libation formula opening (Form A): "
     "'this (offering) gives...'", 2, "formula",
     "A-TA = demonstrative 'this/that' (= Etruscan ita). *301 = ritual "
     "vessel/offering sign. WA-JA = verb 'gives'. 14 attestations, "
     "6 sites, always on ritual objects."),

    (["TA-NA-I-*301-U-TI-NU", "TA-NA-I-*301-TI"],
     "TA-NA-I-*301(...)", "libation formula opening (Form B): variant "
     "of A-TA-I-*301", 2, "formula",
     "TA-NA alternates with A-TA in the same formula position. "
     "Morphological variant (different case/person marking?). 2 attestations."),

    # Suffix: -SI (pertinentive = Etruscan -si)
    (["$-SI"],
     "-SI (suffix)", "pertinentive case: 'for X / belonging to X' "
     "(= Etruscan -si)", 2, "morpheme",
     "Attaches to personal/divine name stems. Cf. Etruscan Arnth-si "
     "'for Arnth', Lemnian Hulaie-si. U-NA-KA-NA-SI = 'for U-NA-KA-NA'. "
     "36 tokens across corpus."),

    # Suffix: -TI (locative = Etruscan -thi)
    (["$-TI"],
     "-TI (suffix)", "locative case: 'in/at X' (= Etruscan -thi)", 2,
     "morpheme",
     "Locative ending. Cf. Etruscan Tarchna-l-thi 'at Tarquinia'. "
     "TA-NA-TI may be demonstrative+locative. ~49 tokens."),

    # Suffix: -NA (pertinentive II = Etruscan/Eteocretan -na)
    (["$-NA"],
     "-NA (suffix)", "pertinentive/genitive: 'of/from X' "
     "(= Etruscan -na, Eteocretan -na)", 2, "morpheme",
     "Possession or origin marker. KI-RE-TA-NA = Kretana 'of Crete'? "
     "PA3-NI-NA, DI-RI-NA, etc. 54 tokens. Shared with Eteocretan "
     "and Lemnian."),

    # Suffix: -TE (allative)
    (["$-TE"],
     "-TE (suffix)", "allative case: 'to/toward X'", 2, "morpheme",
     "Directional suffix. SI-RU-TE (7x, formula), MI-NU-TE (4x), "
     "I-DA-MA-TE (2x, 'to Mother Ida'). ~56 tokens total. "
     "May also mark purpose."),

    # Suffix: -ME / -MA (pronominal)
    (["$-ME"],
     "-ME (suffix)", "3sg pronoun/enclitic: 'it/this' or participial",
     2, "morpheme",
     "JA-SA-SA-RA-ME 'this SA-SA-RA' (7x). DA-ME, MA-RU-ME. "
     "Alternates with -MA. ~26 tokens. Possibly = Etruscan mini 'me'."),
    (["$-MA"],
     "-MA (suffix)", "pronoun/suffix variant of -ME", 2, "morpheme",
     "I-PI-NA-MA (6x, formula), JA-SA-SA-RA-MA (1x, variant of -ME). "
     "SA-MA (4x). ~32 tokens."),

    # Suffix: -I (locative variant)
    (["$-I"],
     "-I (suffix)", "locative/adverbial: 'in/at' (= Eteocretan -i)",
     2, "morpheme",
     "Short locative ending. QA-*310-I (4x), DA-I (2x). Possibly "
     "the base form underlying Etruscan -thi. ~19 tokens on multi-syll words."),

    # Prefix: JA- / A- (article)
    (["^JA-"],
     "JA- (prefix)", "article/demonstrative prefix", 2, "morpheme",
     "JA-SA-SA-RA-ME 'the SA-SA-RA' (7x). JA-DI-KI-TE, JA-TA-I-*301. "
     "Alternates with A- in same positions: JA-SA-SA-RA ~ A-SA-SA-RA. "
     "~40 tokens."),

    # Prefix: I- (preposition)
    (["^I-"],
     "I- (prefix)", "preposition: 'to/in/for'", 2, "morpheme",
     "I-DA-MA-TE 'to Mother Ida' (2x). I-PI-NA-MA (6x, formula). "
     "I-DA 'to Ida?' (5x). Consistent prepositional use. ~43 tokens."),

    # Formula: JA-SA-SA-RA-ME
    (["JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME"],
     "JA-SA-SA-RA-ME", "'this dedication (to) SA-SA-RA'", 2, "formula",
     "Position gamma of the libation formula. JA-=article, SA-SA-RA=deity, "
     "-ME=pronominal. Translated as 'this dedication' in corpus. "
     "10 attestations across multiple sites."),

    # Formula: SI-RU-TE
    (["SI-RU-TE"],
     "SI-RU-TE", "formula term: 'divine' / ritual epithet", 2, "formula",
     "Position zeta of the libation formula. 7 attestations. Translated "
     "as 'divine' in corpus. Always on ritual objects."),

    # Formula: I-PI-NA-MA / I-PI-NA-MI(-NA)
    (["I-PI-NA-MA", "I-PI-NA-MI", "I-PI-NA-MI-NA"],
     "I-PI-NA-MA / I-PI-NA-MI", "'a favour' / request formula", 2, "formula",
     "Position epsilon of the libation formula. 6+2 attestations. "
     "Translated as 'a favour' in corpus."),

    # Formula: U-NA-KA-NA-SI
    (["U-NA-KA-NA-SI", "U-NA-RU-KA-NA-SI", "JA-SA-U-NA-KA-NA-SI"],
     "U-NA-KA-NA(-SI)", "formula term: recipient dedication with "
     "pertinentive", 2, "formula",
     "Position delta of the libation formula. The -SI suffix marks the "
     "beneficiary. 4+1+1 attestations."),

    # Form A/B alternation
    (["A-TA", "TA-NA"],
     "A-TA / TA-NA", "demonstrative: 'this/that' (= Etruscan ita/etan)",
     2, "demonstrative",
     "A-TA and TA-NA alternate in the same structural position in the "
     "libation formula (A-TA-I-*301 ~ TA-NA-I-*301). A-TA also occurs "
     "independently. Etruscan ita 'that' / etan 'that (acc.)'."),

    # A-DU (assessment/header)
    (["A-DU"],
     "A-DU", '"assessment" / section header', 2, "administrative",
     "Appears at the top of commodity lists (HT85a, HT86a, HT88, HT92). "
     "10 attestations, 3 sites, always on tablets. Functions as a "
     "document-type marker."),

    # =====================================================================
    # TIER 3 -- MODERATE CONFIDENCE (plausible Tyrsenian/substrate cognates)
    # =====================================================================

    (["SI-KA"],
     "SI-KA", '"inscribed/written" (= Etruscan zic-a "wrote")', 3,
     "verb",
     "6 attestations, ALL on nodules (HTWa1014-1019). Nodules are "
     "sealings pressed against documents -- 'inscribed' is the ideal "
     "context. Etruscan zic/zich 'to write', zica past participle."),

    (["MU-RU"],
     "MU-RU", '"dedicated/offered" (= Etruscan mulu "dedicated")', 3,
     "verb",
     "2 attestations on tablets (HT3, HT46a). Etruscan mulu(ce) = "
     "'dedicated (this offering)'. Minoan p/b > m is regular. "
     "Cf. also MA-RU-ME (3x) with -ME suffix."),

    (["MA-RU"],
     "MA-RU", '"magistrate/priest-official" (= Etruscan maru)', 3,
     "title",
     "1 clear attestation (HT117a). Etruscan maru = priest-magistrate, "
     "a civic-religious title. MA-RU-ME (3x) may be 'the magistrate' "
     "with pronominal suffix."),

    (["A-I"],
     "A-I", '"god" (= Etruscan ais "god")', 3, "theonym",
     "1 attestation as standalone word (HT115b). Etruscan ais/aiser = "
     "'god/gods'. The dead-vowel -S in ais drops in the CV syllabary. "
     "Also appears as prefix in various names?"),

    (["KA-PA"],
     "KA-PA", '"container/summary account" (= Etruscan *capa, '
     'cf. Latin cupa)', 3, "administrative",
     "6 attestations on tablets. Translated as 'summary account?' in "
     "corpus. Occurs at section boundaries in lists. May denote a "
     "type of vessel or accounting unit. Cf. Pre-Greek *kapa 'container'."),

    (["DA-RE"],
     "DA-RE", "personal name or title (high-frequency entry word)", 3,
     "name/title",
     "7 attestations at Haghia Triada. Appears in entry-initial position "
     "on commodity tablets, typical of personal names. One of the most "
     "common names in the HT archive."),

    (["SA-RU"],
     "SA-RU", "personal name or commodity sub-type", 3, "name/commodity",
     "6 attestations. Appears both with VIN (wine) and GRA (grain) on "
     "different tablets, suggesting a personal name rather than commodity "
     "specifier."),

    (["DI-NA-U"],
     "DI-NA-U", "personal name or title (frequent at HT)", 3, "name",
     "6 attestations (5 at HT, 1 at Knossos). Appears in list entries "
     "with commodity quantities, consistent with personal name."),

    (["MA-RU-ME"],
     "MA-RU-ME", '"the magistrate" (MA-RU + pronominal -ME)', 3, "title",
     "3 attestations. If MA-RU = Etruscan maru 'priest-magistrate', "
     "then -ME adds the demonstrative/pronominal."),

    (["KI-RE-TA-NA"],
     "KI-RE-TA-NA", "'Cretan / of Crete' (KI-RE-TA + pertinentive -NA)",
     3, "ethnonym",
     "4 attestations. Stem KI-RE-TA closely matches *Kreta- + -NA "
     "pertinentive suffix. Would mean 'belonging to Crete'."),

    (["DU-PU2-RE", "PU2-RE"],
     "DU-PU2-RE / PU2-RE", "ritual action verb (libation formula)", 3,
     "formula",
     "Occurs in position beta of the libation formula alongside "
     "JA-DI-KI-TE. Possibly a verb meaning 'pour' or 'libate'."),

    (["JA-DI-KI-TE", "A-DI-KI-TE"],
     "JA-DI-KI-TE / A-DI-KI-TE", "ritual action verb (libation formula)",
     3, "formula",
     "Formula position beta. JA-/A- article prefix + DI-KI-TE verb stem. "
     "Possibly 'make/perform (the ritual)'. -TE allative suffix."),

    # =====================================================================
    # TIER 4 -- SPECULATIVE (possible but unverified)
    # =====================================================================

    (["A-TA-NA"],
     "A-TA-NA", "Athena? (divine name)", 4, "theonym",
     "1 attestation (ZA9, stone vessel at Zakros). A-TA-NA closely "
     "matches the pre-Greek form of Athena (Linear B a-ta-na-po-ti-ni-ja "
     "= 'Lady of Athens'). But only 1 attestation."),

    (["KU-RU-KU"],
     "KU-RU-KU", "crocus/saffron (= Pre-Greek krokos)", 4, "plant",
     "1 attestation (HT87). Pre-Greek *krokos > Greek krokos 'crocus'. "
     "Expected Linear A form KU-RO-KO/KU-RU-KU. Crocus was a major "
     "Minoan crop (saffron). Context: commodity tablet."),

    (["SA-SA-ME"],
     "SA-SA-ME", "sesame? (= Pre-Greek *sesamon)", 4, "plant",
     "1 attestation (HT23a). Pre-Greek *sesamon > Greek sesamon. "
     "Expected Linear A: SA-SA-ME/SA-SA-MO. A grain-world product. "
     "But could also be SA-SA + -ME suffix."),

    (["PA-TA-NE"],
     "PA-TA-NE", "plate/flat vessel? (cf. Greek patane)", 4, "vessel",
     "3 attestations (HT94b, HT122a, HTWa1019). Greek patane 'plate/dish' "
     "is a Pre-Greek substrate word. Context: administrative/nodule."),

    # Note: DA-MA-TE alone is already captured in Tier 1 (I-DA-MA-TE / DA-MA-TE)
    # so no separate Tier 4 entry needed for it.

    (["DE-ME-TE"],
     "DE-ME-TE", "Demeter? (variant spelling)", 4, "theonym",
     "If attested, would be an alternative spelling of DA-MA-TE closer "
     "to the Greek form Demeter."),

    (["MI-NU-TE"],
     "MI-NU-TE", "Minotaur? / MI-NU + allative -TE", 4, "theonym",
     "4 attestations. MI-NU possibly = Minos. -TE allative 'to Minos'. "
     "Or a standalone word meaning 'dedicated to Minos'."),

    (["KU-PA"],
     "KU-PA", "vessel type / container (cf. Latin cupa 'barrel')", 4,
     "vessel",
     "4 attestations. Related to Pre-Greek *kupa/*kapa 'container'. "
     "May be an alternate form of KA-PA."),

    (["DA-KA"],
     "DA-KA", "unknown -- personal name or administrative term", 4, "unknown",
     "5 attestations. Entry-position word, possibly a personal name."),

    (["SA-MA"],
     "SA-MA", "unknown -- possibly 'same/together' or personal name", 4,
     "unknown",
     "4 attestations. Appears in varied contexts."),

    (["TA-NA-TI"],
     "TA-NA-TI", "demonstrative + locative: 'in that (place)'", 4,
     "grammar",
     "4 attestations. TA-NA (demonstrative) + -TI (locative). "
     "Would mean 'there / in that (place)'. Structural parallel to "
     "Etruscan eca-thi 'in this'."),

    # =====================================================================
    # TIER 5 -- FUNCTIONAL / POSITIONAL
    # =====================================================================

    (["SA-RA2"],
     "SA-RA2", "section marker / list header", 5, "functional",
     "~20 attestations (written with RA2 sign). Appears at section "
     "boundaries on tablets, marking transitions between commodity groups. "
     "Function rather than lexical meaning."),

    (["DA-I"],
     "DA-I", "header/total marker (variant of KU-RO?)", 5, "functional",
     "2 attestations. Appears in total-like positions. May be a "
     "scribe-specific variant or different accounting term."),

    (["*301"],
     "*301", "ritual vessel/offering sign (undeciphered logogram)", 5,
     "logogram",
     "238 attestations. The most common undeciphered sign. Appears in "
     "the libation formula (A-TA-I-*301-WA-JA) and in isolation. "
     "Likely represents a ritual object or offering concept."),

    (["QE-RA2-U", "QE-RA₂-U"],
     "QE-RA2-U", "header/list opener word", 5, "functional",
     "3 attestations. Appears in initial position on HT tablets (HT1, etc.). "
     "Function word introducing a list or account."),

    (["I-DA"],
     "I-DA", "'Mount Ida' or 'to Ida' (toponym/preposition+toponym)", 5,
     "toponym",
     "5 attestations. I- (preposition 'to') + DA = shortened form of "
     "Ida, or the complete name I-DA = Mount Ida. Context: ritual "
     "and administrative."),
]

# Additional entry-position words (TIER 5: personal names by position)
# These are words that appear in the first position of list entries,
# followed by commodity logograms and numbers.
ENTRY_POSITION_NAMES = [
    "DA-RE", "SA-RU", "DI-NA-U", "MA-DI", "JE-DI", "DA-KA",
    "PA-JA-RE", "SA-RO", "DA-RI-DA", "QE-RA2-U", "A-KA-RU",
    "DA-QE-RA", "TE-TU", "PA-DE", "RE-ZA", "KU-PA3-NU",
    "DI-DI-ZA-KE", "ZU-SU", "A-RA-NA-RE", "KA-RU",
]


# ===========================================================================
# Corpus loading and parsing
# ===========================================================================

def load_corpus():
    """Load the Linear A corpus from JSON."""
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)


def normalize(word):
    """Normalize subscript digits and remove uncertainty markers."""
    s = word.strip()
    # Replace Unicode subscript digits with ASCII
    s = s.replace("\u2080", "0").replace("\u2081", "1").replace("\u2082", "2")
    s = s.replace("\u2083", "3").replace("\u2084", "4").replace("\u2085", "5")
    return s


def strip_uncertain(word):
    """Remove ? markers from a word for matching."""
    return word.replace("?", "")


def is_syllabographic(word):
    """Check if a word is a multi-syllable syllabographic sequence."""
    if "-" not in word:
        return False
    if "+" in word or "[" in word or "]" in word:
        return False
    parts = word.split("-")
    if len(parts) < 2:
        return False
    for p in parts:
        norm = normalize(p)
        if not re.match(r"^[A-Z][A-Z0-9]*[0-9]?$", norm) and not p.startswith("*"):
            return False
    return True


def is_number(word):
    """Check if a word is a numeric value."""
    w = word.strip()
    if not w:
        return False
    if re.match(r"^[\d]+$", w):
        return True
    # Unicode fractions
    if re.match(r"^[\d\u00BC-\u00BE\u2150-\u215E\u2189\s]+$", w):
        return True
    if w.startswith("\u2248"):  # approximately
        return True
    return False


def is_separator(word):
    """Check if a word is a separator or newline."""
    if word in ("\n", "", "\u2014", "\u2015", "\u2500"):
        return True
    if len(word.strip()) == 1 and ord(word.strip()[0]) > 0x10000:
        # Linear A separator sign U+10101
        return True
    return False


def is_logogram(token):
    """Check if a token is a commodity logogram."""
    t = token.strip()
    prefixes = ["GRA", "OLE", "VIN", "CYP", "OLIV", "VIR", "CAP",
                "AU", "HIDE", "TELA", "WA", "NI", "JU", "SA", "*22F",
                "*21M", "*23M", "*164", "*131C", "*304", "*308"]
    for p in prefixes:
        if t == p or t.startswith(p + "+") or t.startswith(p + "-"):
            return True
    return False


def classify_support(support):
    """Classify inscription support type."""
    if support in RITUAL_SUPPORTS:
        return "ritual"
    elif support in ADMIN_SUPPORTS:
        return "admin"
    else:
        return "other"


def get_inscription_context(insc, max_len=120):
    """Build a readable context string from an inscription."""
    tw = insc.get("transliteratedWords", [])
    ttw = insc.get("translatedWords", [])
    parts = []
    for i, w in enumerate(tw):
        if w == "\n":
            parts.append("|")
        elif w.strip():
            safe = strip_uncertain(w.strip())
            tr = ""
            if i < len(ttw) and ttw[i] != tw[i]:
                tr = ttw[i].strip()
            if tr:
                parts.append(f"{safe}({tr})")
            else:
                parts.append(safe)
    text = " ".join(parts)
    if len(text) > max_len:
        text = text[:max_len] + "..."
    return text


# ===========================================================================
# Matching engine
# ===========================================================================

def match_token(token, translated_token, search_terms):
    """Check if a token matches any of the search terms.

    Returns True if matched, False otherwise.
    token: from transliteratedWords
    translated_token: from translatedWords (same index)
    search_terms: list of match patterns
    """
    t_clean = strip_uncertain(normalize(token.strip()))
    tr_clean = translated_token.strip().lower() if translated_token else ""

    for term in search_terms:
        if term.startswith("="):
            # Match against translatedWords
            target = term[1:].lower()
            if target in tr_clean:
                return True
        elif term.startswith("^"):
            # Prefix match
            target = term[1:]
            if t_clean.startswith(target):
                return True
        elif term.startswith("$"):
            # Suffix match (for morphemes)
            target = term[1:]
            # Must be a multi-syllable word ending with this suffix
            if (t_clean.endswith(target) and "-" in t_clean
                    and "+" not in t_clean and len(t_clean) > len(target) + 1):
                return True
        elif term.startswith("~"):
            # Substring match
            target = term[1:]
            if target in t_clean:
                return True
        else:
            # Exact match (after stripping ?)
            if t_clean == term:
                return True
    return False


# ===========================================================================
# Main analysis
# ===========================================================================

def analyze_vocabulary(data):
    """Run the full vocabulary synthesis analysis."""

    results = {}  # canonical_form -> {count, sites, supports, examples, ...}

    for entry in VOCABULARY:
        search_terms, canonical, meaning, tier, category, notes = entry

        attestations = []  # (inscription_id, site, support, context_str)
        matched_tokens = []  # the actual tokens that matched

        for name, insc in sorted(data.items()):
            tw = insc.get("transliteratedWords", [])
            ttw = insc.get("translatedWords", [])
            site = insc.get("site", "unknown")
            support = insc.get("support", "unknown")

            found_in_this = False
            for i, token in enumerate(tw):
                if token == "\n" or not token.strip():
                    continue
                tr = ttw[i] if i < len(ttw) else ""
                if match_token(token, tr, search_terms):
                    if not found_in_this:
                        ctx = get_inscription_context(insc, max_len=140)
                        attestations.append((name, site, support, ctx))
                        found_in_this = True
                    matched_tokens.append(strip_uncertain(
                        normalize(token.strip())))

        sites = set(s for _, s, _, _ in attestations)
        supports = set(s for _, _, s, _ in attestations)
        support_classes = set(classify_support(s) for s in supports)

        results[canonical] = {
            "count": len(attestations),
            "token_count": len(matched_tokens),
            "sites": sites,
            "site_count": len(sites),
            "supports": supports,
            "support_classes": support_classes,
            "examples": attestations[:2],  # first 2
            "matched_tokens": Counter(matched_tokens),
            "meaning": meaning,
            "tier": tier,
            "category": category,
            "notes": notes,
        }

    return results


def compute_coverage(data, results):
    """Compute what percentage of corpus tokens have meaning assigned.

    Returns (total_tokens, covered_tokens, coverage_pct, breakdown).
    """
    # Build a set of all search terms for fast lookup
    all_entries = []
    for entry in VOCABULARY:
        search_terms, canonical, meaning, tier, category, notes = entry
        all_entries.append((search_terms, tier, canonical))

    total_tokens = 0
    covered_tokens = 0
    tier_covered = Counter()
    category_covered = Counter()
    number_tokens = 0
    separator_tokens = 0
    newline_tokens = 0
    uncovered_tokens = Counter()
    covered_by_name_position = 0

    for name, insc in data.items():
        tw = insc.get("transliteratedWords", [])
        ttw = insc.get("translatedWords", [])

        # Detect entry-position personal names
        # A word at line-start followed by a number or commodity logogram
        line_start = True

        for i, token in enumerate(tw):
            if token == "\n":
                newline_tokens += 1
                line_start = True
                continue
            if not token.strip():
                continue

            total_tokens += 1
            t_clean = strip_uncertain(normalize(token.strip()))

            # Check if number
            if is_number(token.strip()):
                number_tokens += 1
                covered_tokens += 1
                tier_covered["numbers"] += 1
                line_start = False
                continue

            # Check if separator sign (the dot/word-divider)
            if is_separator(token):
                separator_tokens += 1
                covered_tokens += 1
                tier_covered["separators"] += 1
                line_start = False
                continue

            # Check against all vocabulary entries
            tr = ttw[i] if i < len(ttw) else ""
            matched = False
            for search_terms, tier, canonical in all_entries:
                if match_token(token, tr, search_terms):
                    covered_tokens += 1
                    tier_covered[f"tier_{tier}"] += 1
                    category_covered[canonical] += 1
                    matched = True
                    break

            if not matched:
                # Check if it is in entry-position (personal name heuristic)
                if line_start and is_syllabographic(t_clean):
                    # Check if followed by number or logogram
                    for j in range(i + 1, min(i + 3, len(tw))):
                        if tw[j] == "\n":
                            break
                        nxt = tw[j].strip()
                        if is_number(nxt) or is_logogram(nxt):
                            covered_by_name_position += 1
                            covered_tokens += 1
                            tier_covered["tier_5_names"] += 1
                            matched = True
                            break

            if not matched:
                uncovered_tokens[t_clean] += 1

            line_start = False

    coverage_pct = (covered_tokens / total_tokens * 100) if total_tokens else 0

    return {
        "total_tokens": total_tokens,
        "covered_tokens": covered_tokens,
        "coverage_pct": coverage_pct,
        "number_tokens": number_tokens,
        "separator_tokens": separator_tokens,
        "tier_covered": tier_covered,
        "covered_by_name_position": covered_by_name_position,
        "uncovered_tokens": uncovered_tokens,
    }


def format_results(results, coverage, data):
    """Format the full analysis into a text report."""
    lines = []
    w = lines.append

    w("=" * 78)
    w("VOCABULARY SYNTHESIS: COMPREHENSIVE TIERED LINEAR A LEXICON")
    w("=" * 78)
    w("")
    w(f"Corpus: {len(data)} inscriptions")
    w(f"Total tokens (excluding newlines): {coverage['total_tokens']}")
    w("")

    # ---- Coverage summary ----
    w("-" * 78)
    w("COVERAGE SUMMARY")
    w("-" * 78)
    w(f"  Total tokens analyzed:       {coverage['total_tokens']:6d}")
    w(f"  Tokens with meaning assigned:{coverage['covered_tokens']:6d}  "
      f"({coverage['coverage_pct']:.1f}%)")
    w(f"    Numbers:                   {coverage['number_tokens']:6d}")
    w(f"    Separators:                {coverage['separator_tokens']:6d}")
    tc = coverage["tier_covered"]
    for tier in [1, 2, 3, 4, 5]:
        key = f"tier_{tier}"
        if tc.get(key, 0) > 0:
            w(f"    Tier {tier} vocabulary:       {tc[key]:6d}")
    if tc.get("tier_5_names", 0) > 0:
        w(f"    Tier 5 (entry-pos names):  {tc['tier_5_names']:6d}")
    uncov = coverage["total_tokens"] - coverage["covered_tokens"]
    w(f"  Uncovered tokens:            {uncov:6d}  "
      f"({uncov / coverage['total_tokens'] * 100:.1f}%)")
    w("")

    # ---- Top uncovered tokens ----
    w("  TOP 30 UNCOVERED TOKENS:")
    for token, cnt in coverage["uncovered_tokens"].most_common(30):
        safe = token.encode("ascii", "replace").decode("ascii")
        w(f"    {cnt:4d}x  {safe}")
    w("")

    # ---- Tier-by-tier vocabulary ----
    tier_names = {
        1: "TIER 1 -- CONFIRMED (scholarly consensus)",
        2: "TIER 2 -- HIGH CONFIDENCE (strong distributional + "
           "comparative evidence)",
        3: "TIER 3 -- MODERATE CONFIDENCE (plausible cognates / "
           "distributional patterns)",
        4: "TIER 4 -- SPECULATIVE (possible but unverified)",
        5: "TIER 5 -- FUNCTIONAL / POSITIONAL",
    }

    for tier in [1, 2, 3, 4, 5]:
        w("")
        w("=" * 78)
        w(tier_names[tier])
        w("=" * 78)

        tier_entries = [(k, v) for k, v in results.items() if v["tier"] == tier]
        # Sort by count descending
        tier_entries.sort(key=lambda x: -x[1]["token_count"])

        for canonical, info in tier_entries:
            w("")
            w(f"  {canonical}")
            w(f"  {'~' * len(canonical)}")
            w(f"    Meaning:      {info['meaning']}")
            w(f"    Category:     {info['category']}")
            w(f"    Attestations: {info['count']} inscriptions, "
              f"{info['token_count']} tokens")
            w(f"    Sites:        {info['site_count']}  "
              f"{sorted(info['sites']) if info['site_count'] <= 6 else str(info['site_count']) + ' sites'}")
            w(f"    Supports:     {sorted(info['supports'])}")
            w(f"    Context:      {sorted(info['support_classes'])}")

            # Token variants
            if len(info["matched_tokens"]) > 1:
                w(f"    Variants:")
                for tok, cnt in info["matched_tokens"].most_common(10):
                    safe_tok = tok.encode("ascii", "replace").decode("ascii")
                    w(f"      {cnt:3d}x  {safe_tok}")

            # Example contexts
            if info["examples"]:
                w(f"    Examples:")
                for iid, site, support, ctx in info["examples"][:2]:
                    safe_ctx = ctx.encode("ascii", "replace").decode("ascii")
                    w(f"      [{iid}] ({site}, {support})")
                    w(f"        {safe_ctx}")

            # Notes
            w(f"    Notes: {info['notes']}")

    # ---- Suffix frequency summary ----
    w("")
    w("=" * 78)
    w("MORPHEME FREQUENCY SUMMARY")
    w("=" * 78)
    w("")
    suffix_entries = [(k, v) for k, v in results.items()
                      if "suffix" in k.lower() or "prefix" in k.lower()]
    suffix_entries.sort(key=lambda x: -x[1]["token_count"])
    w(f"  {'Morpheme':<20s} {'Tokens':>7s}  {'Inscriptions':>13s}  Meaning")
    w(f"  {'-'*20} {'-'*7}  {'-'*13}  {'-'*30}")
    for canonical, info in suffix_entries:
        short_meaning = info["meaning"][:40]
        w(f"  {canonical:<20s} {info['token_count']:>7d}  "
          f"{info['count']:>13d}  {short_meaning}")

    # ---- Entry-position personal names ----
    w("")
    w("=" * 78)
    w("ENTRY-POSITION PERSONAL NAMES (Tier 5)")
    w("=" * 78)
    w("")
    w("Words that appear in the first position of list entries, followed by")
    w("commodity logograms and/or numbers. These are most likely personal")
    w("names (recipients, contributors, or officials in the palace economy).")
    w("")

    # Known function words / vocabulary items to exclude from the personal
    # names list (these have assigned meanings in other tiers).
    KNOWN_VOCAB = {
        "KU-RO", "PO-TO-KU-RO", "KI-RO", "KA-PA", "A-DU", "DA-I",
        "SI-RU-TE", "I-PI-NA-MA", "I-PI-NA-MI", "SI-KA", "MU-RU",
        "MA-RU", "A-I",
    }
    # Also exclude SA-RA2 (written with subscript, normalised)
    sa_ra2_norms = {"SA-RA2"}

    # Collect all entry-position words
    entry_names = Counter()
    entry_name_sites = defaultdict(set)
    entry_name_supports = defaultdict(set)

    for name, insc in data.items():
        tw = insc.get("transliteratedWords", [])
        site = insc.get("site", "")
        support = insc.get("support", "")
        line_start = True

        for i, token in enumerate(tw):
            if token == "\n":
                line_start = True
                continue
            if not token.strip():
                continue

            t_clean = strip_uncertain(normalize(token.strip()))

            if line_start and is_syllabographic(t_clean):
                # Skip known vocabulary / function words
                if t_clean in KNOWN_VOCAB or t_clean in sa_ra2_norms:
                    line_start = False
                    continue
                # Also skip if it starts with SA-RA (RA2 variant)
                if t_clean.startswith("SA-RA") and len(t_clean) <= 6:
                    line_start = False
                    continue
                # Check if followed by number or logogram within 2 tokens
                for j in range(i + 1, min(i + 3, len(tw))):
                    if tw[j] == "\n":
                        break
                    nxt = tw[j].strip()
                    if is_number(nxt) or is_logogram(nxt):
                        entry_names[t_clean] += 1
                        entry_name_sites[t_clean].add(site)
                        entry_name_supports[t_clean].add(support)
                        break

            line_start = False

    w(f"  Total entry-position name tokens: "
      f"{sum(entry_names.values())}")
    w(f"  Unique names: {len(entry_names)}")
    w("")
    w(f"  {'Name':<25s} {'Count':>5s}  {'Sites':>5s}  Supports")
    w(f"  {'-'*25} {'-'*5}  {'-'*5}  {'-'*30}")
    for word, cnt in entry_names.most_common(40):
        safe = word.encode("ascii", "replace").decode("ascii")
        n_sites = len(entry_name_sites[word])
        supps = sorted(entry_name_supports[word])
        supps_str = ", ".join(supps)[:40]
        w(f"  {safe:<25s} {cnt:>5d}  {n_sites:>5d}  {supps_str}")

    # ---- Libation formula synopsis ----
    w("")
    w("=" * 78)
    w("LIBATION FORMULA SYNOPSIS")
    w("=" * 78)
    w("")
    w("  The libation formula is the most securely analyzed Minoan text.")
    w("  It appears on ritual stone vessels across Crete.")
    w("")
    w("  Structure (6 positions):")
    w("    alpha:   A-TA-I-*301-WA-JA     'this [offering] gives'")
    w("    beta:    JA-DI-KI-TE-TE-       '[the ritual] performed'")
    w("             DU-PU2-RE")
    w("    gamma:   JA-SA-SA-RA-ME        'this [dedication to] SA-SA-RA'")
    w("    delta:   U-NA-KA-NA-SI         'for U-NA-KA-NA'")
    w("    epsilon: I-PI-NA-MA            'a favour [is requested]'")
    w("    zeta:    SI-RU-TE              '[from] the divine'")
    w("")
    w("  Form A (14 inscriptions): A-TA-I-*301-WA-JA ...")
    w("  Form B (2 inscriptions):  TA-NA-I-*301-... ...")
    w("  Sites: Iouktas, Palaikastro, Symi, Knossos, Troullos, Zakros,")
    w("         Platanos, Psykhro, Poros Herakleiou, Apodoulou")
    w("")

    # ---- Tyrsenian morphological comparison ----
    w("=" * 78)
    w("TYRSENIAN MORPHOLOGICAL PARALLELS")
    w("=" * 78)
    w("")
    w("  Linear A suffix   Etruscan cognate   Function")
    w("  ---------------   ----------------   --------")
    w("  -SI               -si                pertinentive ('for X')")
    w("  -TI               -thi               locative ('in/at X')")
    w("  -NA               -na                pertinentive II ('of X')")
    w("  -TE               -the ?             allative ('toward X')")
    w("  -ME / -MA         mini / -m          pronominal ('it/this')")
    w("  A-TA              ita                demonstrative ('that')")
    w("  JA- / A-          (article)          definite article")
    w("  I-                (preposition)      'to/in/for'")
    w("")
    w("  Lexical parallels:")
    w("  SI-KA             zic-a              'inscribed/wrote'")
    w("  MU-RU             mulu               'dedicated'")
    w("  MA-RU             maru               'magistrate'")
    w("  A-I               ais                'god'")
    w("  KA-PA             *capa              'container'")
    w("")

    return "\n".join(lines)


# ===========================================================================
# Main
# ===========================================================================

def main():
    print("Loading corpus...")
    data = load_corpus()
    print(f"  {len(data)} inscriptions loaded.")

    print("Analyzing vocabulary...")
    results = analyze_vocabulary(data)

    print("Computing coverage...")
    coverage = compute_coverage(data, results)

    print("Formatting results...")
    report = format_results(results, coverage, data)

    print(f"Writing results to {OUTPUT}...")
    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write(report)

    print(f"\nDone. Coverage: {coverage['coverage_pct']:.1f}% of "
          f"{coverage['total_tokens']} tokens.")
    print(f"  Tier 1: {coverage['tier_covered'].get('tier_1', 0)} tokens")
    print(f"  Tier 2: {coverage['tier_covered'].get('tier_2', 0)} tokens")
    print(f"  Tier 3: {coverage['tier_covered'].get('tier_3', 0)} tokens")
    print(f"  Tier 4: {coverage['tier_covered'].get('tier_4', 0)} tokens")
    print(f"  Tier 5: {coverage['tier_covered'].get('tier_5', 0)} tokens")
    print(f"  Tier 5 (names): "
          f"{coverage['tier_covered'].get('tier_5_names', 0)} tokens")
    print(f"  Numbers: {coverage['number_tokens']} tokens")
    print(f"  Separators: {coverage['separator_tokens']} tokens")


if __name__ == "__main__":
    main()
