"""
Etruscan Full Sweep: Comprehensive Tyrsenian Hypothesis Test for Linear A

PART 1: Etruscan number words tested against the Linear A corpus.
         Checks whether Etruscan numerals appear (especially near numeric signs).
PART 2: 150+ Etruscan vocabulary items (religious, kinship, administrative,
         objects, verbs, deity names) converted to Linear A CV spellings and
         searched against the full corpus of 1,721 inscriptions.

Etruscan-to-Linear-A phonological conventions:
  - CV syllabary: each sign = consonant+vowel or bare vowel
  - Final consonants get "dead vowel" echoing the preceding vowel
    (or default -I for sibilants): -s -> -SI/-SE, -n -> -NI/-NU,
    -l -> -RI/-RE, -r -> -RI/-RE
  - Clusters resolved by vowel insertion (echo vowel)
  - No voiced/voiceless distinction in Linear A: b/p, d/t, g/k merged
  - Etruscan aspirates -> plain stops: th -> T, ph -> P, kh -> K
  - Etruscan /f/ -> P (no f-series in Linear A)
  - Etruscan /c/ = [k] -> K-series
  - Etruscan /ch/ = [kh] -> K-series
  - Etruscan /z/ = [ts] -> Z-series or S-series
  - Etruscan /sh/ (s-with-caron) -> S-series
  - h-drop: initial /h/ is lost (no h-sign in Linear A)

Sources:
  - Rix, H. (1998). Raetisch und Etruskisch
  - Bonfante, G. & L. (2002). The Etruscan Language
  - Wiktionary: Appendix:Etruscan word list (from TLE)
  - Wikipedia: Etruscan numerals, Etruscan language, List of Etruscan
    mythological figures
"""

import json
import re
from collections import defaultdict, Counter

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUTPUT = "E:/OneDrive/Coding/LinA/analysis/etruscan_full_sweep_results.txt"

# ============================================================================
# LINEAR A VALID SYLLABLES (for filtering spurious conversions)
# ============================================================================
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
    "PA3", "RA2",
}

# ============================================================================
# ETRUSCAN NUMBER WORDS (PART 1)
# ============================================================================
# Scholarly consensus forms (Bonfante 2002, Rix 1998, Wikipedia).
# The 4/6 assignment is debated: traditionally huth=4, sa=6;
# some scholars reverse this. We test both.
#
# Notation: theta (th) = aspirated t; phi (ph) = aspirated p;
# chi (ch/kh) = aspirated k; s-caron = sh-like sibilant.

ETRUSCAN_NUMBERS = {
    1:  {"etruscan": "thu/tu",
         "variants": ["thu", "tu", "thun", "tun"],
         "la_forms": ["TU"],
         "notes": "Single-sign; will have many coincidental matches"},
    2:  {"etruscan": "zal",
         "variants": ["zal"],
         "la_forms": ["ZA-RI", "ZA-RE", "ZA-RU"],
         "notes": "z=[ts]; -l -> dead vowel -RI/-RE"},
    3:  {"etruscan": "ci/ki",
         "variants": ["ci", "ki"],
         "la_forms": ["KI"],
         "notes": "Single-sign; c=[k] in Etruscan"},
    4:  {"etruscan": "huth (or sa)",
         "variants": ["huth", "hut"],
         "la_forms": ["U-TU", "U-TA", "A-TU"],
         "notes": "h-drop => U-TU; th->T; also possibly A-TU"},
    5:  {"etruscan": "mach/makh",
         "variants": ["mach", "makh", "max"],
         "la_forms": ["MA-KU", "MA-KA", "MA-KI"],
         "notes": "ch=[kh]->K; dead vowel after velar"},
    6:  {"etruscan": "sa (or huth)",
         "variants": ["sa", "sha"],
         "la_forms": ["SA"],
         "notes": "Single-sign; sha->SA (s-caron = /sh/)"},
    7:  {"etruscan": "semph",
         "variants": ["semph", "semf"],
         "la_forms": ["SE-MI-PU", "SE-MI-PI", "SE-PA"],
         "notes": "ph=[ph]->P; cluster -mph resolved as -MI-P(u/i)"},
    8:  {"etruscan": "cezp",
         "variants": ["cezp", "kezp"],
         "la_forms": ["KE-ZU-PU", "KE-ZI-PI", "KE-ZA-PU"],
         "notes": "c=[k]; cluster -zp resolved with echo vowels"},
    9:  {"etruscan": "nurph",
         "variants": ["nurph", "nurf"],
         "la_forms": ["NU-RU-PU", "NU-RI-PI", "NU-RI-PA"],
         "notes": "ph->P; -rph cluster resolved"},
    10: {"etruscan": "sar/zar",
         "variants": ["sar", "zar", "shar"],
         "la_forms": ["SA-RI", "SA-RE", "ZA-RI", "ZA-RE"],
         "notes": "s-caron or z; -r -> dead vowel"},
    20: {"etruscan": "zathrum",
         "variants": ["zathrum", "zathrum"],
         "la_forms": ["ZA-TU-RU-MU", "ZA-TA-RU-MU"],
         "notes": "th->T; long word, unlikely coincidental match"},
    30: {"etruscan": "cealch/cialch",
         "variants": ["cealch", "cialch"],
         "la_forms": ["KE-A-RI-KI", "KI-A-RI-KI"],
         "notes": "c=[k]; -lch cluster resolved"},
    40: {"etruscan": "sealch",
         "variants": ["sealch", "shealch"],
         "la_forms": ["SE-A-RI-KI"],
         "notes": "Lemnian cognate sialchvis"},
    100: {"etruscan": "chimth (uncertain)",
          "variants": ["chimth"],
          "la_forms": ["KI-MI-TI", "KI-MU-TU"],
          "notes": "Very uncertain; ch=[kh]->K"},
}

# ============================================================================
# ETRUSCAN VOCABULARY DATABASE (PART 2) -- 150+ entries
# ============================================================================
# Format: (etruscan_word, meaning, category, [linear_a_forms])
#
# Categories: religious, divine, kinship, social, noun, verb, pronoun,
#             object, nature, body, time, other

ETRUSCAN_VOCAB = [
    # =========================================================================
    # RELIGIOUS & RITUAL TERMS
    # =========================================================================
    ("ais", "god", "religious",
     ["A-I-SI", "A-I", "A-I-SE"]),
    ("aisar", "gods (plural)", "religious",
     ["A-I-SA-RI", "A-I-SA-RE", "A-I-SA-RA"]),
    ("aisine", "sacrifice/offering (to gods)", "religious",
     ["A-I-SI-NE"]),
    ("aisna", "divine, of the gods", "religious",
     ["A-I-SI-NA", "A-I-SA-NA"]),
    ("fler", "offering/sacrifice", "religious",
     ["PA-RE-RI", "PA-RE"]),
    ("flere", "divinity/god (generic)", "religious",
     ["PA-RE-RE"]),
    ("fleres", "divinity (genitive)", "religious",
     ["PA-RE-RE-SI"]),
    ("flerchva", "ceremony, sacrifice", "religious",
     ["PA-RE-RI-KU-WA"]),
    ("mulu", "dedicated/votive (gerund)", "religious",
     ["MU-RU"]),
    ("mul", "offer/dedicate", "religious",
     ["MU-RI", "MU-RE"]),
    ("muluce", "dedicated (past active)", "religious",
     ["MU-RU-KE"]),
    ("tur", "give (imperative)", "religious",
     ["TU-RU", "TU-RI"]),
    ("turce", "gave/dedicated (past)", "religious",
     ["TU-KE", "TU-RI-KE"]),
    ("turza", "offering (verbal noun)", "religious",
     ["TU-RI-ZA"]),
    ("cepen", "priest", "religious",
     ["KE-PE-NI", "KE-PE-NU", "KE-PE-NO"]),
    ("netshvis", "haruspex/diviner", "religious",
     ["NE-TI-SI-PI", "NE-TA-SI-PI"]),
    ("suth", "tomb/grave", "religious",
     ["SU-TU", "SU-TI", "SU-TA"]),
    ("suthi", "in the tomb (locative)", "religious",
     ["SU-TI"]),
    ("suthina", "sepulchral gift", "religious",
     ["SU-TI-NA"]),
    ("sacni", "holy/consecrated", "religious",
     ["SA-KI-NI", "SA-KA-NI"]),
    ("sacnicla", "sanctuary", "religious",
     ["SA-KI-NI-KA-RA"]),
    ("truth", "libation/sacred action", "religious",
     ["TU-RU-TU"]),
    ("thez", "to make an offering/sacrifice", "religious",
     ["TE-ZU", "TE-ZE"]),
    ("nac", "how/as (in prayers)", "religious",
     ["NA-KA", "NA-KI"]),
    ("vacl", "libation", "religious",
     ["WA-KA-RI", "WA-KI-RI"]),
    ("nuna", "offering", "religious",
     ["NU-NA"]),
    ("zusle", "sacrifice (boar/piglet)", "religious",
     ["ZU-SI-RE"]),
    ("cleva", "offering", "religious",
     ["KE-RE-WA", "KE-RE-PA"]),
    ("cver", "gift/offering", "religious",
     ["KU-PE-RI", "KU-PE-RE"]),
    ("alpan", "gift/offering; gladly", "religious",
     ["A-RI-PA-NI"]),
    ("ilu", "verb of offering or prayer", "religious",
     ["I-RU"]),
    ("fan", "to consecrate", "religious",
     ["PA-NI", "PA-NU"]),
    ("aper", "funerary sacrifice", "religious",
     ["A-PE-RI"]),
    ("sul", "liquid used in sacrifices", "religious",
     ["SU-RI"]),
    ("ratum", "according to law/ritual", "religious",
     ["RA-TU-MU"]),
    ("tmia", "temple/sacred building", "religious",
     ["TA-MI-A", "TU-MI-A"]),

    # =========================================================================
    # DEITY NAMES & EPITHETS
    # =========================================================================
    ("tinia", "Jupiter/supreme sky god", "divine",
     ["TI-NI-JA", "TI-NI-A"]),
    ("tin", "day / deity Tinia (short)", "divine",
     ["TI-NI", "TI-NU"]),
    ("uni", "Juno/goddess (= Hera)", "divine",
     ["U-NI"]),
    ("turan", "Venus/love goddess (= Aphrodite)", "divine",
     ["TU-RA-NI", "TU-RA-NU", "TU-RA-NA"]),
    ("turms", "Hermes/Mercury", "divine",
     ["TU-RI-MU-SI"]),
    ("fufluns", "Dionysus/Bacchus", "divine",
     ["PU-PU-RU-NI", "PU-PU-RU-NU-SI"]),
    ("maris", "Mars/war deity class", "divine",
     ["MA-RI-SI", "MA-RI"]),
    ("nethuns", "Neptune/water god", "divine",
     ["NE-TU-NI-SI", "NE-TU-NU-SI"]),
    ("selvans", "Silvanus/boundary protector", "divine",
     ["SE-RI-WA-NI-SI", "SE-RI-PA-NI-SI"]),
    ("thesan", "dawn goddess (= Eos/Aurora)", "divine",
     ["TE-SA-NI", "TE-SA-NU"]),
    ("menrva", "Minerva/Athena", "divine",
     ["ME-NI-RI-WA", "ME-NI-RI-PA"]),
    ("cel", "earth/earth goddess (= Gaia)", "divine",
     ["KE-RI", "KE-RE"]),
    ("sethlans", "Hephaestus/Vulcan", "divine",
     ["SE-TI-RA-NI-SI"]),
    ("laran", "god of war (indigenous)", "divine",
     ["RA-RA-NI", "RA-RA-NU"]),
    ("usil", "sun (= Helios/Sol)", "divine",
     ["U-SI-RI", "U-SI-RE"]),
    ("tiur", "moon (= Selene/Luna)", "divine",
     ["TI-U-RI"]),
    ("satre", "Saturn", "divine",
     ["SA-TI-RE", "SA-TA-RE"]),
    ("velthume", "state god of Etruscan league", "divine",
     ["PE-RI-TU-ME"]),
    ("cath", "sun-related deity (Cautha)", "divine",
     ["KA-TU", "KA-TI"]),
    ("aita", "Hades/underworld god", "divine",
     ["A-I-TA"]),
    ("vanth", "underworld demon (female)", "divine",
     ["WA-NI-TU", "PA-NI-TU"]),
    ("charun", "Charon/ferryman", "divine",
     ["KA-RU-NI", "KA-RU-NU"]),
    ("apulu", "Apollo", "divine",
     ["A-PU-RU"]),
    ("lasa", "class of guardian deities", "divine",
     ["RA-SA"]),

    # =========================================================================
    # KINSHIP TERMS
    # =========================================================================
    ("ati", "mother", "kinship",
     ["A-TI"]),
    ("ativu", "dear mother (diminutive)", "kinship",
     ["A-TI-PU"]),
    ("apa", "father", "kinship",
     ["A-PA"]),
    ("apana", "paternal/of the father", "kinship",
     ["A-PA-NA"]),
    ("clan", "son", "kinship",
     ["KA-RA-NI", "KA-RA-NU"]),
    ("clenar", "sons (plural)", "kinship",
     ["KE-RE-NA-RI"]),
    ("clanti", "adopted son", "kinship",
     ["KA-RA-NI-TI"]),
    ("sec", "daughter", "kinship",
     ["SE-KI", "SE-KA"]),
    ("puia", "wife", "kinship",
     ["PU-JA", "PU-I-JA"]),
    ("tusurthir", "married couple(s)", "kinship",
     ["TU-SU-RI-TI-RI"]),
    ("nefts", "nephew/grandson", "kinship",
     ["NE-PA-TI-SI", "NE-PA-TA-SI"]),
    ("papa", "grandfather", "kinship",
     ["PA-PA"]),
    ("teta", "grandmother", "kinship",
     ["TE-TA"]),
    ("ruva", "brother", "kinship",
     ["RU-WA", "RU-PA"]),
    ("lautun", "family/gens/clan", "kinship",
     ["RA-U-TU-NI", "RA-U-TU-NU"]),
    ("prumaths", "great-grandson", "kinship",
     ["PU-RU-MA-TI-SI"]),
    ("husiur", "children (plural)", "kinship",
     ["U-SI-U-RI"]),

    # =========================================================================
    # POLITICAL & SOCIAL TITLES
    # =========================================================================
    ("zilath", "magistrate", "social",
     ["ZI-RA-TU", "ZI-RA-TI"]),
    ("zilach", "magistrate (variant)", "social",
     ["ZI-RA-KA", "ZI-RA-KI"]),
    ("zila", "to rule/magistrate (stem)", "social",
     ["ZI-RA"]),
    ("lauchume", "king/lucumo", "social",
     ["RA-U-KU-ME"]),
    ("purth", "dictator/magistrate", "social",
     ["PU-RI-TU", "PU-RI-TI"]),
    ("maru", "priest-magistrate", "social",
     ["MA-RU"]),
    ("camthi", "magistracy title", "social",
     ["KA-MI-TI"]),
    ("macstrev", "magistracy title", "social",
     ["MA-KA-SI-TI-RE-PU"]),
    ("rasna", "Etruscan people/of Etruria", "social",
     ["RA-SI-NA", "RA-SA-NA"]),
    ("spur", "city", "social",
     ["SU-PU-RI", "SU-PU-RE"]),
    ("spura", "city (nominative)", "social",
     ["SU-PU-RA"]),
    ("tular", "boundary/boundary-stone", "social",
     ["TU-RA-RI", "TU-RA-RE"]),
    ("methlum", "district/people/state", "social",
     ["ME-TU-RU-MU"]),
    ("tuthi", "community/state", "social",
     ["TU-TI"]),
    ("tuthina", "of the state/public", "social",
     ["TU-TI-NA"]),
    ("etera", "foreigner/client", "social",
     ["E-TE-RA"]),

    # =========================================================================
    # TIME WORDS
    # =========================================================================
    ("avil", "year", "time",
     ["A-PI-RI", "A-PI-RE"]),
    ("tiu", "moon/month", "time",
     ["TI-U"]),
    ("tiur", "moon/month (full form)", "time",
     ["TI-U-RI"]),
    ("tin_day", "day", "time",
     ["TI-NI", "TI-NU"]),
    ("acale", "June", "time",
     ["A-KA-RE"]),
    ("ampiles", "May", "time",
     ["A-MI-PI-RE-SI"]),
    ("celi", "September", "time",
     ["KE-RI"]),
    ("velcitna", "March", "time",
     ["PE-RI-KI-TI-NA"]),
    ("ermius", "August", "time",
     ["E-RI-MI-U-SI"]),
    ("masan", "December", "time",
     ["MA-SA-NI", "MA-SA-NU"]),
    ("thucte", "month name", "time",
     ["TU-KI-TE"]),

    # =========================================================================
    # COMMON NOUNS (objects, places, nature)
    # =========================================================================
    ("pruchum", "jug/pitcher", "object",
     ["PU-RU-KU-MU"]),
    ("culichna", "drinking cup (little kylix)", "object",
     ["KU-RI-KI-NA"]),
    ("qutun", "vessel/pitcher (from Greek)", "object",
     ["QU-TU-NI", "KU-TU-NI"]),
    ("qutum", "vessel (variant)", "object",
     ["QU-TU-MU", "KU-TU-MU"]),
    ("thina", "vase/crater", "object",
     ["TI-NA"]),
    ("capra", "urn/container", "object",
     ["KA-PU-RA", "KA-PA-RA"]),
    ("cape", "vase/container", "object",
     ["KA-PE"]),
    ("cupe", "cup", "object",
     ["KU-PE"]),
    ("thapna", "vase for offerings", "object",
     ["TA-PA-NA", "TA-PU-NA"]),
    ("aska", "name of vase", "object",
     ["A-SI-KA"]),
    ("patna", "name of vase", "object",
     ["PA-TI-NA", "PA-TA-NA"]),
    ("larnas", "vase", "object",
     ["RA-RI-NA-SI"]),
    ("lechtum", "name of vase (lekythos)", "object",
     ["RE-KI-TU-MU"]),
    ("put", "vase/pot/vessel/well", "object",
     ["PU-TU", "PU-TI"]),
    ("cletram", "basin/basket/cart for offerings", "object",
     ["KE-RE-TA-RA-MU"]),
    ("penthuna", "cippus/stone", "object",
     ["PE-NI-TU-NA"]),
    ("tul", "stone", "object",
     ["TU-RI", "TU-RE"]),
    ("athre", "building/structure", "object",
     ["A-TA-RE", "A-TE-RE"]),
    ("cel_noun", "earth/land", "noun",
     ["KE-RI", "KE-RE"]),
    ("luth", "stone/temple", "noun",
     ["RU-TU", "RU-TI"]),
    ("sren", "ornament/figure/image", "noun",
     ["SI-RE-NI"]),
    ("herma", "statue", "noun",
     ["E-RI-MA"]),
    ("malena", "mirror", "noun",
     ["MA-RE-NA"]),
    ("eleiva", "oil", "noun",
     ["E-RE-I-WA", "E-RE-I-PA"]),
    ("vina", "vineyard", "noun",
     ["PI-NA", "WI-NA"]),
    ("vinum", "wine", "noun",
     ["PI-NU-MU", "WI-NU-MU"]),
    ("math", "honey/honeyed wine", "noun",
     ["MA-TU", "MA-TI"]),
    ("thi", "water", "noun",
     ["TI"]),
    ("falatu", "sky", "noun",
     ["PA-RA-TU"]),
    ("muths", "sarcophagus/container", "noun",
     ["MU-TI-SI"]),
    ("cana", "gift/image/work of art", "noun",
     ["KA-NA"]),
    ("zamthi", "gold", "noun",
     ["ZA-MI-TI"]),
    ("thevru", "bull", "noun",
     ["TE-PU-RU"]),
    ("leu", "lion", "noun",
     ["RE-U"]),
    ("capu", "falcon", "noun",
     ["KA-PU"]),
    ("man", "the dead/spirits", "noun",
     ["MA-NI"]),
    ("cilth", "people/nation; fortress", "noun",
     ["KI-RI-TU", "KI-RI-TI"]),
    ("pes", "land/field", "noun",
     ["PE-SI"]),

    # =========================================================================
    # VERBS (roots and key inflected forms)
    # =========================================================================
    ("ar", "make/carry out", "verb",
     ["A-RI", "A-RE"]),
    ("zic", "write/incise", "verb",
     ["ZI-KI", "ZI-KA"]),
    ("zichu", "writer/scribe", "verb",
     ["ZI-KU"]),
    ("lup", "die", "verb",
     ["RU-PU", "RU-PI"]),
    ("lupu", "died/dead (gerund)", "verb",
     ["RU-PU"]),
    ("lupuce", "died (past active)", "verb",
     ["RU-PU-KE"]),
    ("sval", "alive/to live", "verb",
     ["SU-WA-RI", "SU-PA-RI"]),
    ("svalce", "lived (past)", "verb",
     ["SU-WA-RI-KE"]),
    ("ten", "to act as magistrate", "verb",
     ["TE-NI", "TE-NU"]),
    ("cer", "make/build", "verb",
     ["KE-RI", "KE-RE"]),
    ("car", "make/build (variant)", "verb",
     ["KA-RI", "KA-RE"]),
    ("mur", "stay/reside", "verb",
     ["MU-RI", "MU-RE"]),
    ("mena", "offering/gift (verbal noun)", "verb",
     ["ME-NA"]),
    ("men", "make/offer", "verb",
     ["ME-NI"]),
    ("hec", "put/place/add", "verb",
     ["E-KI", "E-KA"]),
    ("am", "to be", "verb",
     ["A-MU", "A-MI"]),
    ("al", "give/offer", "verb",
     ["A-RI", "A-RE"]),
    ("ac", "make/offer/work", "verb",
     ["A-KI", "A-KA"]),
    ("ces", "to place/be placed/lie", "verb",
     ["KE-SI"]),
    ("tham", "to build/found", "verb",
     ["TA-MU"]),
    ("thamuce", "built/founded (past)", "verb",
     ["TA-MU-KE"]),
    ("lauch", "to rule/be in charge", "verb",
     ["RA-U-KI"]),
    ("lucair", "to rule (infinitive)", "verb",
     ["RU-KA-I-RI"]),
    ("sac", "carrying out sacred act", "verb",
     ["SA-KI", "SA-KA"]),
    ("nun", "bring/involve/offer", "verb",
     ["NU-NI", "NU-NU"]),
    ("zinace", "made (past)", "verb",
     ["ZI-NA-KE"]),
    ("trin", "to plead/supplicate/speak", "verb",
     ["TI-RI-NI"]),
    ("mal", "to look/watch/guard", "verb",
     ["MA-RI"]),
    ("can", "verb root (uncertain)", "verb",
     ["KA-NI"]),
    ("manin", "to offer to the Manes", "verb",
     ["MA-NI-NI"]),
    ("ilu_verb", "to pray/offer", "verb",
     ["I-RU"]),
    ("urt", "to make/cause", "verb",
     ["U-RI-TU"]),

    # =========================================================================
    # PRONOUNS & DEMONSTRATIVES
    # =========================================================================
    ("mi", "I (1sg pronoun)", "pronoun",
     ["MI"]),
    ("mini", "me (1sg accusative)", "pronoun",
     ["MI-NI"]),
    ("un", "you (2sg)", "pronoun",
     ["U-NI"]),
    ("ica", "this (archaic demonstrative)", "pronoun",
     ["I-KA"]),
    ("ita", "that (archaic demonstrative)", "pronoun",
     ["I-TA"]),
    ("ca", "this (late demonstrative)", "pronoun",
     ["KA"]),
    ("ta", "that (late demonstrative)", "pronoun",
     ["TA"]),
    ("an_pron", "he/she/that (relative)", "pronoun",
     ["A-NI"]),
    ("ipa", "which/where (relative)", "pronoun",
     ["I-PA"]),

    # =========================================================================
    # CONJUNCTIONS, PREPOSITIONS, ADVERBS
    # =========================================================================
    ("epi", "in/to/up to/until", "other",
     ["E-PI"]),
    ("etnam", "and/also/again", "other",
     ["E-TA-NA-MU"]),
    ("enac", "then/afterwards", "other",
     ["E-NA-KI"]),
    ("ic", "as (conjunction)", "other",
     ["I-KI"]),
    ("thui", "here/now", "other",
     ["TU-I"]),
    ("hinth", "below", "other",
     ["I-NI-TU"]),
    ("thar", "there", "other",
     ["TA-RI"]),
    ("acil", "work/thing; it is necessary", "other",
     ["A-KI-RI"]),
]


# ============================================================================
# CORPUS LOADING AND INDEXING
# ============================================================================

LOGOGRAMS = {
    "GRA", "OLE", "VIN", "NI", "CYP", "FIC", "TELA", "LANA",
    "VIR", "MUL", "AROM", "CROC",
}

def load_corpus():
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)


def normalize(word):
    """Normalize a Linear A word for comparison."""
    s = word.strip()
    s = s.replace("\u2081", "2").replace("\u2082", "2").replace("\u2083", "3")
    s = s.replace("\u2080", "0").replace("\u2084", "4").replace("\u2085", "5")
    return s.upper()


def is_number(token):
    if not token or token == "\n":
        return False
    t = token.strip()
    if re.match(r"^\d+$", t):
        return True
    if re.match(r"^[0-9]*\s*[\u00BC-\u00BE\u2150-\u215E\u2189]$", t):
        return True
    if t.startswith("\u2248"):
        return True
    if re.match(r"^\d+\s+[\u00BC-\u00BE\u2150-\u215E\u2189]$", t):
        return True
    return False


def is_logogram(token):
    if not token:
        return False
    t = token.strip().upper()
    if t in LOGOGRAMS:
        return True
    if "+" in t and any(logo in t for logo in LOGOGRAMS):
        return True
    if re.match(r"^\*\d+", t):
        return True
    if re.match(r"^(VIR|MUL|GRA|OLE|VIN|CYP|NI|FIC|TELA|LANA)", t):
        return True
    return False


def is_syllabographic(token):
    if not token or token == "\n":
        return False
    t = token.strip()
    if is_number(t) or is_logogram(t):
        return False
    if t in ("\u2014", "\u2015", "\u2500", "|", "---"):
        return False
    clean = t.replace("\u2082", "2").replace("\u2083", "3")
    if re.match(r"^[A-Z][A-Z0-9]*(-[A-Z][A-Z0-9]*)*$", clean):
        return True
    return False


def parse_numeric_value(token):
    if not token:
        return None
    t = token.strip()
    m = re.match(r"^(\d+)$", t)
    if m:
        return int(m.group(1))
    return None


def build_word_index(data):
    """Build index: normalized_word -> [(inscription_id, site, support, full_text)]."""
    index = defaultdict(list)
    for name, insc in data.items():
        words = insc.get("transliteratedWords", [])
        site = insc.get("site", "")
        support = insc.get("support", "")
        text = " ".join(w for w in words if w != "\n")
        for w in words:
            if w == "\n" or not w.strip():
                continue
            norm = normalize(w)
            index[norm].append((name, site, support, text))
    return index


def search_corpus(word_index, all_texts, pattern):
    """Search for exact word and substring matches."""
    results = []
    pnorm = normalize(pattern)

    # Exact word match
    if pnorm in word_index:
        for name, site, support, text in word_index[pnorm]:
            results.append(("exact", name, site, support, text))

    # Substring match in full inscription texts
    for name, text in all_texts:
        tnorm = normalize(text)
        if pnorm in tnorm and not any(r[1] == name for r in results):
            results.append(("substring", name, "", "", text))

    return results


def build_numeric_context_index(data):
    """
    For each syllabographic word, record when it appears adjacent to a number.
    Returns: word -> [(inscription, number_value, position_info)]
    """
    word_num_pairs = defaultdict(list)

    for name, insc in data.items():
        words = insc.get("transliteratedWords", [])
        site = insc.get("site", "")
        support = insc.get("support", "")
        tokens = [w for w in words if w.strip() and w != "\n"]

        for i, tok in enumerate(tokens):
            if not is_syllabographic(tok):
                continue
            norm = normalize(tok)

            # Check token immediately after
            if i + 1 < len(tokens):
                num_val = parse_numeric_value(tokens[i + 1])
                if num_val is not None:
                    prev_tok = tokens[i - 1] if i > 0 else ""
                    word_num_pairs[norm].append({
                        "inscription": name,
                        "site": site,
                        "support": support,
                        "number": num_val,
                        "prev_token": prev_tok,
                        "position": "before_number",
                    })

            # Check token immediately before
            if i > 0:
                num_val = parse_numeric_value(tokens[i - 1])
                if num_val is not None:
                    word_num_pairs[norm].append({
                        "inscription": name,
                        "site": site,
                        "support": support,
                        "number": num_val,
                        "prev_token": tokens[i - 2] if i >= 2 else "",
                        "position": "after_number",
                    })

    return word_num_pairs


def count_suffix(word_index, suffix):
    suffix_norm = normalize(suffix)
    count = 0
    examples = []
    for word in word_index:
        if word.endswith(suffix_norm):
            count += 1
            if len(examples) < 15:
                examples.append(word)
    return count, examples


# ============================================================================
# MAIN ANALYSIS
# ============================================================================

def main():
    data = load_corpus()
    word_index = build_word_index(data)
    all_texts = [
        (name, " ".join(w for w in insc.get("transliteratedWords", []) if w != "\n"))
        for name, insc in data.items()
    ]
    all_words = sorted(set(word_index.keys()))
    total_words = len(all_words)
    numeric_ctx = build_numeric_context_index(data)

    out = []

    # ======================================================================
    out.append("=" * 80)
    out.append("ETRUSCAN FULL SWEEP: COMPREHENSIVE TYRSENIAN HYPOTHESIS TEST")
    out.append("=" * 80)
    out.append("")
    out.append("Corpus: {} inscriptions, {} unique word forms".format(
        len(data), total_words))
    out.append("Etruscan number entries tested: {}".format(len(ETRUSCAN_NUMBERS)))
    out.append("Etruscan vocabulary entries tested: {}".format(len(ETRUSCAN_VOCAB)))
    out.append("Total Etruscan items: {}".format(
        len(ETRUSCAN_NUMBERS) + len(ETRUSCAN_VOCAB)))
    out.append("")

    # ======================================================================
    # PART 1: ETRUSCAN NUMBER WORDS
    # ======================================================================
    out.append("")
    out.append("#" * 80)
    out.append("#  PART 1: ETRUSCAN NUMBER WORDS vs LINEAR A CORPUS")
    out.append("#" * 80)
    out.append("""
RATIONALE: If Minoan is Tyrsenian, Etruscan number words should appear in
the corpus -- especially on ritual/votive objects where numbers might be
spelled out rather than written with numeral signs. On administrative tablets,
numbers are written with strokes/dots (decimal system), so spelled-out number
words would be rare there. The key test is whether multi-syllable number
forms (zal, mach, semph, cezp, nurph, zathrum) appear at all, and whether
any appear in counting or numeric contexts.

ETRUSCAN NUMBER SYSTEM:
  Decimal with subtractive formation for teens:
    17 = ci-em zathrum  "three from twenty"
    18 = eslem zathrum  "two from twenty"
    19 = thunem zathrum "one from twenty"

  Tens formed with suffix -alch:
    20 = zathrum, 30 = cealch, 40 = sealch, 50 = muvalch
    60 = huthzalch(?), 70 = semph-alch, 80 = cezp-alch

  The 4/6 debate: huth and sa are either 4 and 6 (traditional) or
  6 and 4 (newer proposal). Both assignments are tested.
""")

    number_match_count = 0
    number_total = 0

    for num in sorted(ETRUSCAN_NUMBERS.keys()):
        info = ETRUSCAN_NUMBERS[num]
        number_total += 1
        out.append("-" * 70)
        out.append("  {} = {} ({})".format(num, info["etruscan"], info["notes"]))
        out.append("  Variants: {}".format(", ".join(info["variants"])))
        out.append("  Linear A forms tested: {}".format(
            ", ".join(info["la_forms"])))

        found_any = False
        for la_form in info["la_forms"]:
            results = search_corpus(word_index, all_texts, la_form)
            if results:
                found_any = True
                n_exact = sum(1 for r in results if r[0] == "exact")
                n_sub = sum(1 for r in results if r[0] == "substring")
                out.append("")
                out.append("    {} -> {} exact, {} substring matches".format(
                    la_form, n_exact, n_sub))

                # Check if any of the exact matches appear near numbers
                pnorm = normalize(la_form)
                if pnorm in numeric_ctx:
                    num_contexts = numeric_ctx[pnorm]
                    out.append("    ** NUMERIC CONTEXT: {} appears adjacent to "
                               "numeral signs {} time(s):".format(
                                   la_form, len(num_contexts)))
                    for nc in num_contexts[:8]:
                        out.append("       {} [{}]: adjacent to numeral {}, "
                                   "prev='{}'".format(
                                       nc["inscription"], nc["site"],
                                       nc["number"], nc["prev_token"]))

                # Show first 5 matches
                for rtype, name, site, support, text in results[:5]:
                    site_str = " ({})".format(site) if site else ""
                    supp_str = " [{}]".format(support) if support else ""
                    t = text[:90] + "..." if len(text) > 90 else text
                    out.append("    [{}] {}{}{}:".format(
                        rtype, name, site_str, supp_str))
                    out.append("      {}".format(t))
                if len(results) > 5:
                    out.append("    ... and {} more matches".format(
                        len(results) - 5))

        if not found_any:
            out.append("    NO MATCHES for any tested form")
        else:
            number_match_count += 1
        out.append("")

    # Number words summary
    out.append("=" * 70)
    out.append("PART 1 SUMMARY: ETRUSCAN NUMBER WORDS")
    out.append("=" * 70)
    out.append("")
    out.append("  Numbers with corpus matches: {} / {}".format(
        number_match_count, number_total))

    # Diagnostic assessment: are multi-syllable numbers found?
    multi_syl_nums = []
    single_syl_nums = []
    for num in sorted(ETRUSCAN_NUMBERS.keys()):
        info = ETRUSCAN_NUMBERS[num]
        has_multi = any(len(f.split("-")) >= 2 for f in info["la_forms"])
        found = False
        for la_form in info["la_forms"]:
            if search_corpus(word_index, all_texts, la_form):
                found = True
                break
        if has_multi and found:
            multi_syl_nums.append(num)
        elif not has_multi and found:
            single_syl_nums.append(num)

    out.append("  Multi-syllable numbers found (diagnostic): {}".format(
        multi_syl_nums if multi_syl_nums else "NONE"))
    out.append("  Single-syllable matches (likely coincidental): {}".format(
        single_syl_nums if single_syl_nums else "NONE"))
    out.append("""
  ASSESSMENT:
  Single-syllable matches (TU, KI, SA) are expected by chance alone --
  these are among the most common CV signs in the syllabary.

  The DECISIVE test is whether MULTI-SYLLABLE number words appear:
    - ZA-RI/ZA-RE  (2: zal)
    - MA-KU/MA-KA  (5: mach)
    - SE-MI-PU     (7: semph)
    - KE-ZU-PU     (8: cezp)
    - NU-RU-PU     (9: nurph)
    - SA-RI/SA-RE  (10: sar)
    - ZA-TU-RU-MU  (20: zathrum)

  If NONE of these multi-syllable forms appear, the Etruscan number
  system is ABSENT from Linear A, which is a significant negative result
  for the Tyrsenian hypothesis (same logic that refuted Hurrian).
""")

    # ======================================================================
    # PART 2: EXPANDED ETRUSCAN VOCABULARY SEARCH
    # ======================================================================
    out.append("")
    out.append("#" * 80)
    out.append("#  PART 2: EXPANDED ETRUSCAN VOCABULARY SEARCH (150+ WORDS)")
    out.append("#" * 80)
    out.append("""
METHOD: Each Etruscan word is converted to expected Linear A CV spelling(s)
using the same conventions as Linear B phonological adaptation:
  - Final consonants get 'dead vowel' (-s -> -SI, -n -> -NI, -l -> -RI)
  - Clusters resolved by vowel insertion (echo vowel)
  - No voiced/voiceless distinction (b=p, d=t, g=k)
  - Etruscan /f/ -> Linear A /p/ (no f-series in syllabary)
  - Etruscan aspirates -> plain stops (th->t, ph->p, kh->k)
  - Etruscan /c/ = [k] -> K-series
  - h-drop (no h-sign in Linear A)

Both EXACT word matches and SUBSTRING matches (form appears as part of
a longer word or in an inscription text) are reported.

Categories searched:
  - Religious/ritual terms (offering, sacrifice, consecration)
  - Deity names (Tinia, Uni, Turan, Fufluns, Maris, etc.)
  - Kinship terms (mother, father, son, daughter, wife, etc.)
  - Political/social titles (magistrate, king, city, etc.)
  - Time words (year, month, day, month names)
  - Objects/vessels (jug, cup, vase, container, etc.)
  - Common nouns (earth, sky, stone, gold, etc.)
  - Verbs (make, write, die, give, live, build, etc.)
  - Pronouns and demonstratives
  - Function words (conjunctions, prepositions, adverbs)
""")

    matches_by_cat = defaultdict(list)
    all_matches = []
    no_match_list = []

    for etr_word, meaning, category, la_forms in ETRUSCAN_VOCAB:
        found = False
        for la_form in la_forms:
            results = search_corpus(word_index, all_texts, la_form)
            if results:
                found = True
                entry = {
                    "etruscan": etr_word,
                    "meaning": meaning,
                    "category": category,
                    "la_form": la_form,
                    "results": results,
                }
                matches_by_cat[category].append(entry)
                all_matches.append(entry)
        if not found:
            no_match_list.append((etr_word, meaning, category, la_forms))

    # Report matches by category
    cat_order = [
        "religious", "divine", "kinship", "social", "time",
        "object", "noun", "verb", "pronoun", "other",
    ]

    for cat in cat_order:
        cat_matches = matches_by_cat.get(cat, [])
        # Count total entries in this category
        cat_total = sum(1 for _, _, c, _ in ETRUSCAN_VOCAB if c == cat)
        out.append("")
        out.append("~" * 70)
        out.append("  {} ({} matches / {} tested)".format(
            cat.upper(), len(cat_matches), cat_total))
        out.append("~" * 70)

        if not cat_matches:
            out.append("  (no matches)")
            continue

        for m in cat_matches:
            n_exact = sum(1 for r in m["results"] if r[0] == "exact")
            n_sub = sum(1 for r in m["results"] if r[0] == "substring")
            out.append("")
            out.append("  {:25s} '{}'".format(m["etruscan"], m["meaning"]))
            out.append("  -> Linear A: {}".format(m["la_form"]))
            out.append("     Hits: {} exact, {} substring".format(n_exact, n_sub))

            # Check numeric context
            pnorm = normalize(m["la_form"])
            if pnorm in numeric_ctx:
                ncs = numeric_ctx[pnorm]
                nums_seen = [nc["number"] for nc in ncs]
                out.append("     ** NUMERIC CONTEXT: appears adjacent to "
                           "numeral signs {} time(s), values: {}".format(
                               len(ncs), sorted(set(nums_seen))))

            for rtype, name, site, support, text in m["results"][:5]:
                site_str = " ({})".format(site) if site else ""
                supp_str = " [{}]".format(support) if support else ""
                t = text[:100] + "..." if len(text) > 100 else text
                out.append("     [{}] {}{}{}:".format(
                    rtype, name, site_str, supp_str))
                out.append("       {}".format(t))
            if len(m["results"]) > 5:
                out.append("     ... and {} more matches".format(
                    len(m["results"]) - 5))

    # ======================================================================
    # VOCABULARY SUMMARY
    # ======================================================================
    out.append("")
    out.append("=" * 70)
    out.append("PART 2 SUMMARY: VOCABULARY SEARCH")
    out.append("=" * 70)
    out.append("")
    out.append("  Total Etruscan entries tested:  {}".format(len(ETRUSCAN_VOCAB)))
    out.append("  Entries with ANY match:         {}".format(len(all_matches)))
    out.append("  Entries with NO match:          {}".format(len(no_match_list)))
    out.append("")

    # Per-category breakdown
    cat_summary = defaultdict(lambda: [0, 0])
    for _, _, cat, _ in ETRUSCAN_VOCAB:
        cat_summary[cat][1] += 1
    for m in all_matches:
        cat_summary[m["category"]][0] += 1

    out.append("  {:20s} {:>8s} {:>8s} {:>8s}".format(
        "Category", "Matches", "Total", "Rate"))
    out.append("  {:20s} {:>8s} {:>8s} {:>8s}".format(
        "-" * 20, "-" * 8, "-" * 8, "-" * 8))
    for cat in cat_order:
        hit, total = cat_summary.get(cat, [0, 0])
        rate = "{:.0f}%".format(100 * hit / total) if total > 0 else "N/A"
        out.append("  {:20s} {:>8d} {:>8d} {:>8s}".format(
            cat, hit, total, rate))
    total_hit = sum(v[0] for v in cat_summary.values())
    total_all = sum(v[1] for v in cat_summary.values())
    out.append("  {:20s} {:>8d} {:>8d} {:>8s}".format(
        "TOTAL", total_hit, total_all,
        "{:.0f}%".format(100 * total_hit / total_all) if total_all else "N/A"))

    # ======================================================================
    # UNMATCHED ENTRIES (complete list)
    # ======================================================================
    out.append("")
    out.append("-" * 70)
    out.append("  ENTRIES WITH NO CORPUS MATCH:")
    out.append("-" * 70)
    for etr_word, meaning, category, la_forms in no_match_list:
        out.append("    {:25s} '{:30s}' [{}] tested: {}".format(
            etr_word, meaning, category, ", ".join(la_forms)))

    # ======================================================================
    # QUALITY FILTER: EXACT MATCHES ONLY (remove substring noise)
    # ======================================================================
    out.append("")
    out.append("=" * 70)
    out.append("QUALITY FILTER: EXACT WORD MATCHES ONLY")
    out.append("=" * 70)
    out.append("")
    out.append("Substring matches include many coincidental hits where the")
    out.append("target sequence appears as part of a longer, unrelated word.")
    out.append("EXACT matches (the Etruscan form = a complete Linear A word)")
    out.append("are far more significant.")
    out.append("")

    exact_matches = []
    for m in all_matches:
        n_exact = sum(1 for r in m["results"] if r[0] == "exact")
        if n_exact > 0:
            exact_matches.append(m)

    out.append("  Entries with EXACT matches: {} / {} total entries".format(
        len(exact_matches), len(ETRUSCAN_VOCAB)))
    out.append("")

    for m in exact_matches:
        n_exact = sum(1 for r in m["results"] if r[0] == "exact")
        exact_inscriptions = list(set(
            r[1] for r in m["results"] if r[0] == "exact"))
        out.append("  {:25s} '{:25s}' [{}]".format(
            m["etruscan"], m["meaning"], m["category"]))
        out.append("    Linear A form: {:15s} ({} exact occurrences in: {})".format(
            m["la_form"], n_exact, ", ".join(exact_inscriptions[:8])))

        # Show context for exact matches
        for rtype, name, site, support, text in m["results"]:
            if rtype == "exact":
                t = text[:100] + "..." if len(text) > 100 else text
                site_str = " ({})".format(site) if site else ""
                out.append("      {}{}: {}".format(name, site_str, t))
                if len([r for r in m["results"] if r[0] == "exact"]) > 3:
                    break
        out.append("")

    # ======================================================================
    # SIGNIFICANCE ANALYSIS: MULTI-SYLLABLE EXACT MATCHES
    # ======================================================================
    out.append("")
    out.append("=" * 70)
    out.append("SIGNIFICANCE ANALYSIS: MULTI-SYLLABLE EXACT MATCHES")
    out.append("=" * 70)
    out.append("")
    out.append("Single-syllable matches (KA, TA, MI, SA, etc.) are expected by")
    out.append("chance. The corpus has ~{} unique word forms over ~75 possible".format(
        total_words))
    out.append("CV signs, so any given single sign will appear as a standalone")
    out.append("word multiple times.")
    out.append("")
    out.append("Multi-syllable exact matches are far less likely to be")
    out.append("coincidental. Expected coincidental 2-sign matches:")
    out.append("  ~{:.1f} per 2-sign combination (from {} forms / 75^2)".format(
        total_words / (75 * 75), total_words))
    out.append("  ~{:.3f} per 3-sign combination (from {} forms / 75^3)".format(
        total_words / (75 ** 3), total_words))
    out.append("")

    multi_exact = []
    for m in exact_matches:
        n_signs = len(m["la_form"].split("-"))
        if n_signs >= 2:
            n_exact = sum(1 for r in m["results"] if r[0] == "exact")
            multi_exact.append((n_signs, n_exact, m))

    multi_exact.sort(key=lambda x: (-x[0], -x[1]))

    out.append("  MULTI-SYLLABLE EXACT MATCHES ({} found):".format(
        len(multi_exact)))
    out.append("")

    if multi_exact:
        out.append("  {:4s} {:6s} {:25s} {:25s} {:15s} {}".format(
            "Len", "Exact", "Etruscan", "Meaning", "LinA Form", "Inscriptions"))
        out.append("  {:4s} {:6s} {:25s} {:25s} {:15s} {}".format(
            "---", "-----", "-" * 25, "-" * 25, "-" * 15, "-" * 20))
        for n_signs, n_exact, m in multi_exact:
            exact_insc = list(set(
                r[1] for r in m["results"] if r[0] == "exact"))
            out.append("  {:4d} {:6d} {:25s} {:25s} {:15s} {}".format(
                n_signs, n_exact, m["etruscan"], m["meaning"],
                m["la_form"], ", ".join(exact_insc[:5])))
    else:
        out.append("  NONE -- no multi-syllable exact matches found.")

    # ======================================================================
    # COMBINED ASSESSMENT: NUMBERS + VOCABULARY
    # ======================================================================
    out.append("")
    out.append("")
    out.append("=" * 80)
    out.append("COMBINED ASSESSMENT: ETRUSCAN NUMBERS + VOCABULARY")
    out.append("=" * 80)

    # Separate exact multi-syllable matches from total (vocabulary)
    vocab_exact_multi = len(multi_exact)
    # Count number matches (multi-syllable only)
    num_multi_found = len(multi_syl_nums)

    out.append("""
NUMBERS:
  Multi-syllable Etruscan number forms found: {n_multi}
  Single-syllable coincidental matches: {n_single}
  The Etruscan number system is {verdict_num} in the Linear A corpus.

VOCABULARY:
  Total entries tested: {v_total}
  Entries with any match: {v_any}
  Entries with EXACT match: {v_exact}
  Multi-syllable exact matches: {v_multi}

EXPECTED BY CHANCE:
  With ~{tw} unique word forms and ~75 possible CV signs:
    - Any 1-sign word has ~{p1:.0f} expected matches
    - Any 2-sign word has ~{p2:.1f} expected matches
    - Any 3-sign word has ~{p3:.3f} expected matches

  We tested ~{n_forms} distinct Linear A forms across all entries.
  Expected coincidental 2-sign exact matches: ~{exp2:.0f}
  Expected coincidental 3+-sign exact matches: ~{exp3:.1f}

DIAGNOSTIC VERDICT:
  The Tyrsenian hypothesis predicts that Etruscan vocabulary --
  especially number words, religious terms, and kinship terms --
  should appear in Linear A. The critical metric is whether
  MULTI-SYLLABLE matches exceed chance expectation.
""".format(
        n_multi=num_multi_found,
        n_single=len(single_syl_nums),
        verdict_num="PRESENT (partially)" if num_multi_found > 0 else "ABSENT",
        v_total=len(ETRUSCAN_VOCAB),
        v_any=len(all_matches),
        v_exact=len(exact_matches),
        v_multi=vocab_exact_multi,
        tw=total_words,
        p1=total_words / 75,
        p2=total_words / (75 * 75),
        p3=total_words / (75 ** 3),
        n_forms=sum(len(la) for _, _, _, la in ETRUSCAN_VOCAB) +
                sum(len(v["la_forms"]) for v in ETRUSCAN_NUMBERS.values()),
        exp2=(sum(1 for _, _, _, la in ETRUSCAN_VOCAB
                  for f in la if len(f.split("-")) == 2) *
              total_words / (75 * 75)),
        exp3=(sum(1 for _, _, _, la in ETRUSCAN_VOCAB
                  for f in la if len(f.split("-")) >= 3) *
              total_words / (75 ** 3)),
    ))

    # ======================================================================
    # HIGH-VALUE MATCHES DETAIL (if any)
    # ======================================================================
    out.append("=" * 70)
    out.append("HIGH-VALUE MATCHES: SEMANTIC CONTEXT ANALYSIS")
    out.append("=" * 70)
    out.append("")
    out.append("Below are the most significant matches -- multi-syllable exact")
    out.append("matches with their full inscription context, site, and support")
    out.append("type. These deserve individual scrutiny.")
    out.append("")

    if multi_exact:
        for n_signs, n_exact, m in multi_exact:
            out.append("-" * 60)
            out.append("  {} '{}' -> {} ({} signs)".format(
                m["etruscan"], m["meaning"], m["la_form"], n_signs))
            out.append("  Category: {}".format(m["category"]))
            out.append("  {} exact occurrence(s):".format(n_exact))
            for rtype, name, site, support, text in m["results"]:
                if rtype == "exact":
                    out.append("")
                    out.append("    Inscription: {}".format(name))
                    out.append("    Site: {}".format(site if site else "unknown"))
                    out.append("    Support: {}".format(
                        support if support else "unknown"))
                    out.append("    Full text: {}".format(text[:150]))

                    # Check if adjacent to any number
                    pnorm = normalize(m["la_form"])
                    if pnorm in numeric_ctx:
                        for nc in numeric_ctx[pnorm]:
                            if nc["inscription"] == name:
                                out.append("    ** ADJACENT TO NUMERAL: {}".format(
                                    nc["number"]))
            out.append("")
    else:
        out.append("  No multi-syllable exact matches to analyze.")

    # ======================================================================
    # WRITE OUTPUT
    # ======================================================================
    text_out = "\n".join(out)

    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write(text_out)

    # Print summary to console (ASCII safe)
    print("Etruscan Full Sweep complete.")
    print("  Corpus: {} inscriptions, {} unique words".format(
        len(data), total_words))
    print("  Number entries tested: {}".format(len(ETRUSCAN_NUMBERS)))
    print("  Vocabulary entries tested: {}".format(len(ETRUSCAN_VOCAB)))
    print("  Total matches (any): {}".format(
        number_match_count + len(all_matches)))
    print("  Exact-only matches: {}".format(len(exact_matches)))
    print("  Multi-syllable exact: {}".format(len(multi_exact)))
    print("Results written to: {}".format(OUTPUT))


if __name__ == "__main__":
    main()
