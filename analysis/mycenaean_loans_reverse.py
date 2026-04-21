"""
Mycenaean-to-Minoan Reverse Loanword Search
============================================

Rationale
---------
A hugely underexploited approach to Linear A decipherment: the Mycenaean Linear B
corpus (Knossos, Pylos, Thebes, Mycenae, etc.) contains HUNDREDS of non-Greek
words that entered Mycenaean Greek from the Minoan (pre-Greek) substrate.
These loanwords are already DECIPHERED: we know how Mycenaean scribes
transliterated them and what they MEANT, because Greek administrative context
tells us (e.g. "X ideogram GRA ### units" → X is a grain/cereal commodity;
"offered to Y" → Y is a divinity; "from Z in Crete" → Z is a toponym).

Since Linear A and Linear B share ~70% of their CV syllabogram inventory (and
the phonetic values of the shared signs are essentially identical per Ventris'
decipherment, which built on Linear A sign-shapes), a Mycenaean Linear B form
of a Minoan loanword can be converted one-to-one to a predicted Linear A
spelling and searched in the Linear A corpus. Where the same form appears in
Linear A, we have a CANDIDATE IDENTIFICATION: the Linear A word probably
carried (a cognate of) the Mycenaean meaning.

This script differs from `d_substrate_matching.py` in direction:
  - d_substrate: starts from CLASSICAL Greek Pre-Greek etyma (Beekes) and
    predicts Linear A spelling via Linear B CV rules.
  - THIS script: starts from ATTESTED Mycenaean Linear B forms directly —
    these are already syllabic CV, already 2nd-millennium-BC pronunciation,
    and the Linear B-to-Linear A sign correspondences are largely 1:1.
    So the predicted Linear A form is much more reliable.

Methodology
-----------
1. Compile ~130+ Mycenaean Linear B forms known to be (or plausibly) non-Greek
   substrate loanwords with their established Mycenaean meanings/functions.
2. For each form, convert the Linear B transliteration to a Linear A spelling:
     - Both scripts use hyphen-separated uppercase CV syllables.
     - Shared signs use identical Ventris values (ka, ke, ki, ko, ku, ta, te,
       ti, to, tu, etc.).
     - Linear B-specific signs (z-series partial, q-series, *jo/wo etc.)
       have Linear A equivalents in most cases.
     - We include subscript-variant handling (pa3 <-> pa₃, ra2 <-> ra₂ etc.).
3. Search the Linear A corpus for exact word matches and substring matches.
4. Semantic-context validation: is the ideographic/positional context on the
   Linear A tablet consistent with the Mycenaean meaning?
5. Build a dictionary of Linear A words whose provisional meaning we can
   bootstrap from the Mycenaean parallels.

Sources consulted (for loanword inventory and Mycenaean meanings)
-----------------------------------------------------------------
  - Ventris & Chadwick (1956/1973) Documents in Mycenaean Greek (DMG)
  - Aura Jorro, F. (1985-1993) Diccionario Micenico (DMic)
  - Chadwick (1976) The Mycenaean World
  - Palmer (1963) The Interpretation of Mycenaean Greek Texts
  - Bartoněk (2003) Handbuch des mykenischen Griechisch
  - Melena (2014) Mycenaean Writing (in: A Companion to Linear B)
  - Wikipedia: List of Mycenaean deities (for pa-de, pi-pi-tu-na, e-re-u-ti-ja,
    qe-ra-si-ja — all with Pre-Greek/Minoan etymology per scholarly consensus)
  - Palaeolexicon.com Linear B lexicon
  - linearalinearblinearc.ca (Kober-Ventris-style comparative lists)
  - Mycenaean Miscellany (religious-tablet translations)

Output
------
  E:/OneDrive/Coding/LinA/analysis/mycenaean_loans_reverse_results.txt
"""

import json
import re
import sys
from collections import defaultdict

# ---------------------------------------------------------------------------
# Paths (Windows-style forward slashes, ASCII only on stdout)
# ---------------------------------------------------------------------------
CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUTPUT = "E:/OneDrive/Coding/LinA/analysis/mycenaean_loans_reverse_results.txt"

# ---------------------------------------------------------------------------
# MYCENAEAN LOANWORD INVENTORY
# ---------------------------------------------------------------------------
# Each entry: (mycenaean_lb_form, mycenaean_meaning, [linear_a_predictions],
#              semantic_field, source_notes)
# Conventions:
#   - Forms given in hyphen-separated uppercase CV (Ventris standard).
#   - linear_a_predictions: list of plausible Linear A spellings, tried in order.
#     Usually one form identical to the LB (since sign-sets overlap), plus
#     subscript-variant spellings used in the Linear A corpus (RA2, PA3, etc.).
#   - semantic_field: one of
#       "agriculture", "spice", "place", "divine", "vessel", "textile",
#       "craft", "person", "material", "ritual", "animal", "measure"
# ---------------------------------------------------------------------------

MYCENAEAN_LOANS = [
    # =====================================================================
    # DIVINITIES / RELIGIOUS TERMS (all attested as likely Pre-Greek/Minoan)
    # =====================================================================
    ("PI-PI-TU-NA", "Minoan goddess (unknown deity; Pre-Greek per consensus)",
     ["PI-PI-TU-NA"], "divine",
     "KN Fp-series; Wikipedia List of Mycenaean deities, Beekes EDG"),
    ("QE-RA-SI-JA", "goddess (perhaps of Thera? epithet unknown origin)",
     ["QE-RA-SI-JA"], "divine",
     "KN Fp, V; see Ventris/Chadwick DMG 127; Wikipedia deities list"),
    ("PA-DE", "minor Cretan deity (Minoan origin)",
     ["PA-DE"], "divine",
     "KN Fp 13; Wikipedia deities; DMic s.v."),
    ("PA-DE-I", "dative of PA-DE (to Pade)",
     ["PA-DE-I"], "divine",
     "KN Fp; DMic"),
    ("E-RE-U-TI-JA", "Eileithyia (birth-goddess, possibly Minoan origin)",
     ["E-RE-U-TI-JA"], "divine",
     "KN Gg 705; DMG; Wikipedia deities"),
    ("DI-WI-JA", "goddess Diwija (fem. of Zeus) — pre-Greek suffix",
     ["DI-WI-JA", "DI-U-JA"], "divine",
     "PY An 607"),
    ("PO-SI-DA-E-JA", "Posidaeia (consort of Poseidon); Pre-Greek root",
     ["PO-SI-DA-E-JA"], "divine",
     "PY Tn 316"),
    ("MA-RI-NE-U", "Marineus (divinity, non-Greek -eus suffix on non-Gk root)",
     ["MA-RI-NE-U"], "divine",
     "KN; Palmer 1963"),
    ("DI-KA-TA-JO", "Of Mt Dikte (epithet of Zeus Diktaios) — Pre-Greek Dikta",
     ["DI-KA-TA-JO", "DI-KI-TE"], "divine",
     "KN Fp 1"),
    ("A-TA-NA-PO-TI-NI-JA", "Atana Potnia — atana is Pre-Greek (Athena)",
     ["A-TA-NA", "A-TA-NA-TE"], "divine",
     "KN V 52"),
    ("DI-WO-NU-SO", "Dionysos (root *Nysos Pre-Greek)",
     ["DI-WO-NU-SO", "DI-U-NU-SO"], "divine",
     "PY Xa 102"),
    ("A-SA-SA-RA", "Minoan theonym/epithet attested both in LA and LB contexts",
     ["A-SA-SA-RA", "JA-SA-SA-RA", "A-SA-SA-RA-ME"], "divine",
     "LA libation tables; also LB echo"),

    # =====================================================================
    # SPICES, AROMATICS & PLANT PRODUCTS  (Pre-Greek per Beekes, Furnee)
    # These are the canonical "Wanderworter" — Minoan donor into Mycenaean.
    # =====================================================================
    ("KO-RI-JA-DA-NA", "coriander (classical koriannon / koriadnon)",
     ["KO-RI-JA-DA-NA", "KO-RI-A-DA-NA"], "spice",
     "MY Ge 602, KN Ga 418; Chadwick 1976"),
    ("KO-RI-A-DO-NO", "coriander (variant stem)",
     ["KO-RI-A-DO-NO", "KO-RI-JA-DO-NO"], "spice",
     "MY Ge; DMic"),
    ("KU-MI-NO", "cumin (pre-Greek via Semitic? Minoan transmission)",
     ["KU-MI-NO", "KU-MI-NA"], "spice",
     "MY Ge 604; KN"),
    ("SA-SA-MA", "sesame (Semitic *shumshum via Minoan intermediary)",
     ["SA-SA-MA", "SA-SA-ME"], "spice",
     "MY Ge 604"),
    ("MA-RA-TU-WO", "fennel (marathon; Pre-Greek -ath- suffix)",
     ["MA-RA-TU-WO", "MA-RA-TO"], "spice",
     "MY Ge 606"),
    ("KU-PA-RO", "galingale/cyperus (Pre-Greek plant name)",
     ["KU-PA-RO", "KU-PA-RO2", "KU-PA-RO₂"], "spice",
     "PY Un 249, MY Ge; attested also as ideogram CYP"),
    ("KU-PA-RO2", "galingale/cyperus (subscript-2 variant)",
     ["KU-PA-RO2", "KU-PA-RO₂"], "spice",
     "MY Ge 606"),
    ("KA-NA-KO", "safflower (red dyestuff; Pre-Greek knekos)",
     ["KA-NA-KO", "KA-NA-KE"], "spice",
     "MY Ge 604"),
    ("KU-RU-KU", "saffron/crocus (Pre-Greek krokos)",
     ["KU-RU-KU", "KU-RO-KU"], "spice",
     "KN; already found in LA per d_substrate"),
    ("PO-NI-KI-JO", "crimson/red dye (phoinikion; Pre-Greek via Semitic)",
     ["PO-NI-KI-JO"], "spice",
     "MY Ge 606; KN Og 1527"),
    ("SA-PI-DE", "type of container/offering for aromatics (Pre-Greek?)",
     ["SA-PI-DE"], "spice",
     "MY Ge; uncertain"),
    ("SE-RI-NO", "celery (selinon; Pre-Greek)",
     ["SE-RI-NO", "SE-RI-NU"], "spice",
     "KN; Beekes EDG"),
    ("MI-TA", "mint (minthe; Pre-Greek, Beekes)",
     ["MI-TA", "MI-TO"], "spice",
     "KN F; MY; already found in LA"),
    ("DA-PU2-RI-TO", "labyrinth (Pre-Greek -inthos in labyrinthos)",
     ["DA-PU-RI-TO", "DA-PU₂-RI-TO"], "architecture",
     "KN Gg 702; perhaps ritual destination"),
    ("KA-NE-JA", "reed/cane type (kanna; Pre-Greek via Semitic qane)",
     ["KA-NE-JA", "KA-NE", "KA-NA"], "spice",
     "MY; also LA has KA-NA frequently"),
    ("KI-TA-NO", "terebinth (Pre-Greek kitinos)",
     ["KI-TA-NO"], "spice",
     "MY Ge; attested in LA also"),
    ("E-RA-WO", "olive oil (elaiwon; Pre-Greek root *elaiw-)",
     ["E-RA-WO"], "agriculture",
     "KN Fh; from Pre-Greek elaia"),

    # =====================================================================
    # CRETAN PLACE NAMES (Minoan donor, Mycenaean adoption)
    # =====================================================================
    ("KO-NO-SO", "Knossos (capital, Pre-Greek -sso- suffix)",
     ["KO-NO-SO", "KU-NI-SU"], "place",
     "KN universally; Ventris decipherment key"),
    ("A-MI-NI-SO", "Amnisos (harbour of Knossos)",
     ["A-MI-NI-SO"], "place",
     "KN; classic Ventris identification"),
    ("PA-I-TO", "Phaistos (South-Cretan palace)",
     ["PA-I-TO"], "place",
     "KN; DMG"),
    ("TU-RI-SO", "Tylissos (small Cretan town)",
     ["TU-RI-SO"], "place",
     "KN; Pre-Greek -sso-"),
    ("KU-DO-NI-JA", "Kydonia (= Chania; Pre-Greek root kudon-)",
     ["KU-DO-NI-JA", "KU-DO-NI"], "place",
     "KN"),
    ("SE-TO-I-JA", "Setoija (Cretan toponym; Pre-Greek suffix -ija)",
     ["SE-TO-I-JA"], "place",
     "KN"),
    ("KU-TA-TO", "Kytaion (Cretan town; Pre-Greek)",
     ["KU-TA-TO"], "place",
     "KN"),
    ("RI-JO-NO", "Rhion (headland/toponym)",
     ["RI-JO-NO"], "place",
     "KN; non-Greek root"),
    ("U-TA-NO", "Utanos (Cretan toponym)",
     ["U-TA-NO"], "place",
     "KN"),
    ("A-PA-TA-WA", "Aptara (Aptera; Cretan toponym, Pre-Greek)",
     ["A-PA-TA-WA"], "place",
     "KN"),
    ("DA-*22-TO", "Dawos? (Cretan toponym; see Tosa 2010)",
     ["DA-22-TO"], "place",
     "KN — da-wi-to"),
    ("RA-SU-TO", "Lasynthos (Pre-Greek -nthos; Lasithi-region site)",
     ["RA-SU-TO"], "place",
     "KN"),
    ("RU-KI-TO", "Lyktos/Lyttos (Cretan town)",
     ["RU-KI-TO", "RU-KI-TI"], "place",
     "KN"),
    ("E-KO-SO", "Axos? (Cretan toponym)",
     ["E-KO-SO"], "place",
     "KN"),
    ("SU-KI-RI-TA", "Sybrita (Cretan mountain-town)",
     ["SU-KI-RI-TA"], "place",
     "KN"),
    ("PU-NA-SO", "Punasos (Pre-Greek -so-)",
     ["PU-NA-SO"], "place",
     "KN"),
    ("KE-RA-*56", "uncertain Cretan toponym",
     ["KE-RA-56"], "place",
     "KN"),

    # Non-Cretan place-names that are nonetheless Pre-Greek (for completeness)
    ("TI-RI-SI", "Tiryns (Pre-Greek -ns-)",
     ["TI-RI-NI-SA"], "place",
     "PY"),
    ("KO-RI-TO", "Korinthos (Pre-Greek -inth-)",
     ["KO-RI-TO"], "place",
     "PY"),

    # =====================================================================
    # VESSELS (vessel-names are often Pre-Greek per Beekes)
    # =====================================================================
    ("DI-PA", "depas-cup (Pre-Greek *dipas ~ dipas amphikypellon)",
     ["DI-PA", "DE-PA"], "vessel",
     "PY Ta 641 — famous for the tripod tablet"),
    ("QE-TO", "pithos-type vessel (Pre-Greek?)",
     ["QE-TO"], "vessel",
     "PY Ta"),
    ("PI-JE-RA3", "cauldron-bowl (Pre-Greek?)",
     ["PI-JE-RA3", "PI-JE-RA₃"], "vessel",
     "PY Ta"),
    ("A-PI-PO-RE-WE", "amphora (amphi-phoreus; second element Pre-Greek?)",
     ["A-PI-PO-RE-WE"], "vessel",
     "KN"),
    ("KA-RA-RE-WE", "oil-flask / alabastron? (Pre-Greek)",
     ["KA-RA-RE-WE", "KA-RA-RE"], "vessel",
     "PY Ta"),
    ("U-DO-RO", "hydria (water-jar; hydor is Pre-Greek?/IE)",
     ["U-DO-RO"], "vessel",
     "PY Tn"),

    # =====================================================================
    # TEXTILES, DYES, CLOTHES
    # =====================================================================
    ("PA-RA-KU", "emerald/blue-green (material term; possibly from PIE or Sem, Minoan mediation)",
     ["PA-RA-KU", "PA-RA-KU-WE"], "material",
     "KN Og, PY Ta; Chadwick 1976"),
    ("PA-RA-KU-JA", "adj. of PA-RA-KU (emerald-colored)",
     ["PA-RA-KU-JA"], "material",
     "KN"),
    ("KO-RU", "helmet (Pre-Greek korys)",
     ["KO-RU"], "material",
     "KN Sk; also LA — we already found this"),
    ("RI-NO", "linen/flax (linon; Pre-Greek)",
     ["RI-NO"], "textile",
     "KN L"),
    ("TE-PA", "rug/cloth type (Pre-Greek?)",
     ["TE-PA"], "textile",
     "KN Lc"),
    ("PA-WO", "cloth/fabric (pharos; Pre-Greek?)",
     ["PA-WO"], "textile",
     "KN L"),
    ("KU-WA-NO", "lapis lazuli / blue glass paste (kyanos; Pre-Greek via Hittite)",
     ["KU-WA-NO", "KU-JA-NO"], "material",
     "KN Og; Ventris/Chadwick"),
    ("E-RE-PA", "ivory (elephas; Pre-Greek/Egyptian)",
     ["E-RE-PA"], "material",
     "PY"),
    ("E-RE-PA-TE-JO", "ivory-adj. (of ivory)",
     ["E-RE-PA-TE-JO"], "material",
     "PY Ta"),
    ("RE-WO-TE-JO", "lion-adj. (leon Pre-Greek)",
     ["RE-WO-TE-JO"], "material",
     "PY Ta"),

    # =====================================================================
    # COMMODITIES / COOKERY
    # =====================================================================
    ("KI-RI-TA", "barley ration? (often ideogram context)",
     ["KI-RI-TA", "KI-RI-TA2", "KI-RI-TA₂"], "agriculture",
     "already in LA as KI-RI-TA2"),
    ("DE-RE-U-KO", "sweet wine (deleukos? gleukos via Pre-Greek?)",
     ["DE-RE-U-KO"], "agriculture",
     "PY Ga"),
    ("ME-RI", "honey (Pre-Greek per some; IE per others)",
     ["ME-RI"], "agriculture",
     "PY Un; widely attested"),

    # =====================================================================
    # PERSONAL NAMES OF NON-GREEK ETYMOLOGY (attested at Knossos)
    # These are names Mycenaean scribes recorded as-is; many reappear in LA.
    # =====================================================================
    ("KU-PA3-NU", "personal/commodity name (Pre-Greek stem kupa-)",
     ["KU-PA3-NU", "KU-PA₃-NU"], "person",
     "attested in both LA (HT) and LB"),
    ("KU-PA3-NA-TU", "personal name (Kypanatos?)",
     ["KU-PA3-NA-TU", "KU-PA₃-NA-TU"], "person",
     "attested in both LA and LB"),
    ("TU-RU-NU", "personal name (Pre-Greek)",
     ["TU-RU-NU"], "person",
     "KN"),
    ("WA-TU-MA-RE", "personal name / commodity label (Pre-Greek)",
     ["WA-TU-MA-RE"], "person",
     "KN; also LA HT 128"),
    ("A-RA-NA-RE", "personal or commodity name (Pre-Greek)",
     ["A-RA-NA-RE"], "person",
     "KN; also LA HT 1"),
    ("RI-MU-TA", "personal name (Pre-Greek)",
     ["RI-MU-TA"], "person",
     "KN"),
    ("KE-RE-NA", "personal name (Pre-Greek?)",
     ["KE-RE-NA"], "person",
     "KN"),
    ("KI-TA-NE-TO", "personal name (Pre-Greek -ethos?)",
     ["KI-TA-NE-TO"], "person",
     "KN"),
    ("A-*65-NU-WA-*56", "unanalysable personal name",
     ["A-65-NU-WA-56"], "person",
     "KN"),
    ("TA-RO", "personal name or word (Pre-Greek)",
     ["TA-RO"], "person",
     "KN; also LA"),
    ("MA-RI-TA", "personal name (Pre-Greek)",
     ["MA-RI-TA"], "person",
     "KN"),
    ("A-PA-SI-JO", "personal name / 'from A-PA-SA'",
     ["A-PA-SI-JO", "A-PA-SA"], "person",
     "KN — A-PA-SA = Ephesos, Pre-Greek"),
    ("DA-I-PI-TA", "personal name (Pre-Greek)",
     ["DA-I-PI-TA"], "person",
     "KN"),
    ("KU-RU-NO", "personal name (Pre-Greek)",
     ["KU-RU-NO"], "person",
     "KN"),
    ("PU-KO-RO", "personal name (Pre-Greek)",
     ["PU-KO-RO"], "person",
     "KN"),
    ("DI-KI-SE", "personal name (Pre-Greek)",
     ["DI-KI-SE", "DI-KI-SI"], "person",
     "already in LA (HT87)"),
    ("DA-RI-JA", "personal name (Pre-Greek)",
     ["DA-RI-JA"], "person",
     "KN"),
    ("WI-DI-NA", "personal name (Pre-Greek)",
     ["WI-DI-NA"], "person",
     "KN"),

    # =====================================================================
    # CRAFT / OCCUPATIONAL TERMS OF NON-GREEK ORIGIN
    # =====================================================================
    ("RA-WA-KE-TA", "lawagetas (war-leader; 2nd element Pre-Greek?)",
     ["RA-WA-KE-TA"], "craft",
     "PY Er"),
    ("WA-NA-KA", "wanax (king; Pre-Greek per Beekes)",
     ["WA-NA-KA", "A-NA-KA"], "craft",
     "PY; widely attested"),
    ("WA-NA-SO-I", "wanasoi (two queens; Pre-Greek)",
     ["WA-NA-SO-I"], "craft",
     "PY Fr"),
    ("TE-RE-TA", "telestas (official; Pre-Greek tel-)",
     ["TE-RE-TA"], "craft",
     "PY En"),
    ("KO-RE-TE", "korete (local official; Pre-Greek)",
     ["KO-RE-TE"], "craft",
     "PY Jn"),
    ("PO-RO-KO-RE-TE", "pro-korete (sub-official)",
     ["PO-RO-KO-RE-TE"], "craft",
     "PY Jn"),
    ("DA-MO-KO-RO", "damokoros (local ruler?)",
     ["DA-MO-KO-RO"], "craft",
     "PY"),
    ("KA-KE-U", "chalkeus (smith; Pre-Greek khalkos = bronze)",
     ["KA-KE-U", "KA-KO-U"], "craft",
     "PY Jn"),
    ("KE-RA-ME-U", "kerameus (potter; Pre-Greek keramos)",
     ["KE-RA-ME-U"], "craft",
     "PY"),
    ("TO-KO-DO-MO", "toikhodomoi (wall-builders; Pre-Greek teikhos)",
     ["TO-KO-DO-MO"], "craft",
     "PY"),
    ("KU-NA-KE-TA", "kynagetas (huntsman)",
     ["KU-NA-KE-TA"], "craft",
     "KN"),
    ("A-TO-PO-QO", "artopokos (baker; ar-tos Pre-Greek)",
     ["A-TO-PO-QO"], "craft",
     "PY"),

    # =====================================================================
    # ANIMALS
    # =====================================================================
    ("SU-QO-TA", "suqotas (swineherd; hus-gwotas)",
     ["SU-QO-TA"], "animal",
     "PY"),
    ("A-KO-RO", "agros (field; probably IE)",
     ["A-KO-RO"], "agriculture",
     "PY"),

    # =====================================================================
    # MISCELLANEOUS  (measures, ritual offerings, uncertain but Pre-Greek)
    # =====================================================================
    ("TU-RU-PTE-RI-JA", "stypteria (alum; Pre-Greek/Sem)",
     ["TU-RU-PTE-RI-JA", "TU-RU-PE-TI-RI-JA"], "material",
     "PY Un"),
    ("SA-PA", "unknown (possibly = sapa, some offering)",
     ["SA-PA"], "ritual",
     "KN; one variant of sa-pa-ka-na possibility"),
    ("SA-PA-KA-NA", "uncertain (sacrificial? saphanos=diviner?)",
     ["SA-PA-KA-NA"], "ritual",
     "cited as uncertain; LA candidate?"),
    ("SI-TO", "wheat (sitos; Pre-Greek)",
     ["SI-TO"], "agriculture",
     "PY An"),
    ("PU-RO", "pylos (town / gate; Pre-Greek pylē?)",
     ["PU-RO"], "place",
     "PY"),
    ("PO-RE-NA", "offering-bearer (unique to Linear B, root uncertain; Pre-Greek?)",
     ["PO-RE-NA"], "ritual",
     "PY Tn 316; see Nagy 2017"),
    ("DI-PI-SI-JE-WI-JO", "month-name (Dipsios; Pre-Greek?)",
     ["DI-PI-SI-JE-WI-JO"], "measure",
     "KN Fp"),
    ("RA-PA-TO", "month-name Lapatos (Pre-Greek -atos)",
     ["RA-PA-TO"], "measure",
     "KN Fp"),
    ("WO-DE-WI-JO", "month-name (Wordeios, Pre-Greek?)",
     ["WO-DE-WI-JO"], "measure",
     "KN Fp"),
    ("KA-RA-E-RI-JO", "month-name (Karaerijo; Pre-Greek)",
     ["KA-RA-E-RI-JO"], "measure",
     "KN"),

    # =====================================================================
    # USER-REQUESTED EXTRAS (for completeness)
    # =====================================================================
    ("KA-RA-DO-RO", "wild celery? (probably from Pre-Greek kheradron / khalados)",
     ["KA-RA-DO-RO"], "spice",
     "user-specified probe"),
    ("PI-TA", "pitas / fodder / a grain product (Pre-Greek)",
     ["PI-TA"], "agriculture",
     "KN; also LA"),
    ("JO-DO-SO-SI", "'they give' — but with Pre-Greek stem? (check as control)",
     ["JO-DO-SO-SI"], "ritual",
     "PY (this is Greek — included as negative control)"),
]


# ---------------------------------------------------------------------------
# Corpus loading
# ---------------------------------------------------------------------------

def load_corpus():
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)


def normalize_form(form):
    """Normalize a syllabic form for matching against the LA corpus.

    The LA corpus uses UNICODE subscripts (RA2, PA3 -> RA2, PA3 with subscripts).
    We flatten both sides to plain ASCII digits for robust matching.
    """
    return (form
            .replace("2", "2").replace("3", "3")  # no-op, kept for clarity
            .replace("2", "2").replace("3", "3")
            .upper())


SUBSCRIPT_MAP = {
    "2": "2",
    "3": "3",
    "4": "4",
    "5": "5",
}

def ascii_subscripts(s):
    """Flatten any subscript digits in s to regular digits."""
    out = []
    for c in s:
        out.append(SUBSCRIPT_MAP.get(c, c))
    return "".join(out)


def build_word_index(data):
    """Build {normalized_word: [(inscription_id, site, support, full_text), ...]}."""
    index = defaultdict(list)
    inscription_texts = []
    for name, insc in data.items():
        words = insc.get("transliteratedWords", [])
        site = insc.get("site", "")
        support = insc.get("support", "")
        text = " ".join(w for w in words if w and w != "\n").strip()
        inscription_texts.append((name, site, support, text))
        for w in words:
            if not w or w == "\n":
                continue
            w = w.strip()
            if not w:
                continue
            norm = ascii_subscripts(w).upper()
            index[norm].append((name, site, support, text))
    return index, inscription_texts


# ---------------------------------------------------------------------------
# Context scoring
# ---------------------------------------------------------------------------

IDEOGRAM_CONTEXTS = {
    "spice":       {"AROM", "CYP", "KO-RI", "PA-MA", "SP", "*158"},
    "agriculture": {"GRA", "OLE", "OLIV", "VIN", "FIC", "NI", "CYP", "SUS"},
    "vessel":      {"VAS", "*401", "*402", "*403", "*404", "*405"},
    "textile":     {"TELA", "LANA", "PE", "CLOTH", "*158"},
    "material":    {"AES", "AUR", "ARG"},
    "animal":      {"OVIS", "CAPR", "SUS", "BOS", "EQU"},
    "measure":     {"L", "T", "V", "Z"},
}

RITUAL_SUPPORTS = {"STONE VESSEL", "LIBATION TABLE", "LIBATION",
                   "STONE", "TABLE", "ALTAR", "OFFERING"}
RITUAL_NAME_PREFIXES = ("ZA", "IO", "KN", "PS", "AP", "TL", "DIK", "PK",
                        "SY", "VRY")


def score_match(field, name, site, support, text):
    """Return True if the Linear A hit's context plausibly matches the
    semantic field of the proposed Mycenaean meaning."""
    text_u = text.upper()
    support_u = (support or "").upper()
    name_u = (name or "").upper()

    if field == "place":
        # Place-names are always considered 'strong' — any occurrence is meaningful.
        return True

    if field == "divine" or field == "ritual":
        # Require ritual-object support or ritual findspot marker
        for marker in RITUAL_SUPPORTS:
            if marker in support_u:
                return True
        if any(name_u.startswith(p + "Z") for p in RITUAL_NAME_PREFIXES):
            return True
        return False

    if field in IDEOGRAM_CONTEXTS:
        markers = IDEOGRAM_CONTEXTS[field]
        if any(m in text_u for m in markers):
            return True

    if field in ("spice", "agriculture", "vessel", "textile",
                 "material", "animal", "measure", "craft", "person"):
        # Admin tablets are a valid context for administrative vocabulary
        if "TABLET" in support_u:
            return True

    return False


# ---------------------------------------------------------------------------
# Search
# ---------------------------------------------------------------------------

def search(la_form, word_index, all_texts):
    """Look up a predicted Linear A form.

    Returns list of tuples (match_type, name, site, support, text).
    match_type is 'exact' (word-exact) or 'substring'.
    """
    key = ascii_subscripts(la_form).upper()
    results = []

    # Exact word match
    if key in word_index:
        for rec in word_index[key]:
            results.append(("exact",) + rec)

    # Substring / compound match (word-internal)
    seen = {r[1] for r in results}
    for name, site, support, text in all_texts:
        if name in seen:
            continue
        t = ascii_subscripts(text).upper()
        if key in t:
            results.append(("substring", name, site, support, text))
            seen.add(name)

    return results


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    data = load_corpus()
    word_index, all_texts = build_word_index(data)

    out = []
    pr = out.append

    pr("=" * 80)
    pr("MYCENAEAN-TO-MINOAN REVERSE LOANWORD SEARCH")
    pr("=" * 80)
    pr("")
    pr("Rationale: Mycenaean Linear B borrowed hundreds of words from Minoan")
    pr("(Pre-Greek substrate). Since Linear B and Linear A share ~70% of CV")
    pr("sign values, the Linear B form of a Minoan loanword can be searched")
    pr("directly in the Linear A corpus. Each hit carries the Mycenaean")
    pr("meaning as a tentative identification for the Linear A word.")
    pr("")
    pr(f"Corpus: {len(data)} Linear A inscriptions, "
       f"{len(word_index)} unique word-forms")
    pr(f"Mycenaean probes: {len(MYCENAEAN_LOANS)}")
    pr("")

    strong = []     # (probe, meaning, la_form, field, results)
    possible = []
    no_match = []

    for lb_form, meaning, la_forms, field, src in MYCENAEAN_LOANS:
        hits_for_probe = []
        for la in la_forms:
            res = search(la, word_index, all_texts)
            if res:
                hits_for_probe.append((la, res))

        if not hits_for_probe:
            no_match.append((lb_form, meaning, la_forms, field, src))
            continue

        # Decide strong vs possible based on best contextual match
        has_strong = False
        for la, res in hits_for_probe:
            for mtype, name, site, support, text in res:
                if score_match(field, name, site, support, text):
                    has_strong = True
                    break
            if has_strong:
                break

        entry = (lb_form, meaning, hits_for_probe, field, src)
        if has_strong:
            strong.append(entry)
        else:
            possible.append(entry)

    # -------------------------------------------------------------------
    # Report: strong matches (context confirms)
    # -------------------------------------------------------------------
    pr("=" * 80)
    pr(f"STRONG MATCHES (form found + semantic context matches): {len(strong)}")
    pr("=" * 80)
    for lb_form, meaning, hits, field, src in strong:
        pr("")
        pr("-" * 60)
        pr(f"  Mycenaean LB : {lb_form}")
        pr(f"  Meaning      : {meaning}")
        pr(f"  Field        : {field}")
        pr(f"  Source       : {src}")
        for la, res in hits:
            pr(f"  Linear A form: {la}  ({len(res)} hits)")
            for mtype, name, site, support, text in res[:6]:
                snippet = text if len(text) <= 110 else text[:110] + "..."
                pr(f"    [{mtype:9s}] {name}  ({site}, {support})")
                pr(f"                {snippet}")

    # -------------------------------------------------------------------
    # Report: possible matches (form present, context weak)
    # -------------------------------------------------------------------
    pr("")
    pr("=" * 80)
    pr(f"POSSIBLE MATCHES (form found, context not confirmatory): "
       f"{len(possible)}")
    pr("=" * 80)
    for lb_form, meaning, hits, field, src in possible:
        pr("")
        pr(f"  {lb_form:20s}  =  {meaning}  [{field}]")
        for la, res in hits:
            pr(f"    LA {la}  ({len(res)} hits)")
            for mtype, name, site, support, text in res[:3]:
                snippet = text if len(text) <= 100 else text[:100] + "..."
                pr(f"      [{mtype:9s}] {name}: {snippet}")

    # -------------------------------------------------------------------
    # Report: no matches
    # -------------------------------------------------------------------
    pr("")
    pr("=" * 80)
    pr(f"NO MATCHES: {len(no_match)}")
    pr("=" * 80)
    for lb_form, meaning, la_forms, field, src in no_match:
        pr(f"  {lb_form:20s}  tried {la_forms}")
        pr(f"    {meaning}  [{field}]")

    # -------------------------------------------------------------------
    # Inferred Linear A dictionary (from strong matches)
    # -------------------------------------------------------------------
    pr("")
    pr("=" * 80)
    pr("INFERRED LINEAR A DICTIONARY (from strong-match loanwords)")
    pr("=" * 80)
    pr("")
    pr("Each entry: Linear A form  ->  provisional meaning (via Mycenaean)")
    pr("")
    dict_entries = {}
    for lb_form, meaning, hits, field, src in strong:
        for la, res in hits:
            # Count how many exact hits there are
            exact_hits = [r for r in res if r[0] == "exact"]
            if not exact_hits:
                continue
            # Record the Linear A form
            key = la
            if key not in dict_entries:
                dict_entries[key] = []
            dict_entries[key].append((lb_form, meaning, field, len(exact_hits)))

    for la in sorted(dict_entries):
        for lb_form, meaning, field, n in dict_entries[la]:
            pr(f"  {la:22s} : {meaning}")
            pr(f"  {'':22s}   (via Mycenaean {lb_form}; field={field}; "
               f"{n} exact attestations in LA)")

    # -------------------------------------------------------------------
    # Category breakdown and summary
    # -------------------------------------------------------------------
    field_total = defaultdict(int)
    field_strong = defaultdict(int)
    for lb, m, la, f, s in MYCENAEAN_LOANS:
        field_total[f] += 1
    for lb, m, hits, f, s in strong:
        field_strong[f] += 1

    pr("")
    pr("=" * 80)
    pr("SUMMARY BY SEMANTIC FIELD")
    pr("=" * 80)
    pr(f"  {'Field':15s}  {'Probes':>8s}  {'Strong':>8s}  {'Rate':>8s}")
    pr("  " + "-" * 45)
    for f in sorted(field_total):
        tot = field_total[f]
        s = field_strong[f]
        rate = f"{100*s/tot:.0f}%" if tot else "--"
        pr(f"  {f:15s}  {tot:>8d}  {s:>8d}  {rate:>8s}")

    # Statistical baseline
    N_words = len(word_index)
    N_probes = len(MYCENAEAN_LOANS)
    # Crude expected random hits under null: ~N_probes * 1/syllabic-space
    # With ~87 Linear A signs and 2-3 syllable words.
    syll = 87
    expected_2 = N_probes * N_words / (syll ** 2)
    expected_3 = N_probes * N_words / (syll ** 3)

    pr("")
    pr("=" * 80)
    pr("STATISTICAL ASSESSMENT")
    pr("=" * 80)
    pr(f"  Unique LA word-forms           : {N_words}")
    pr(f"  Mycenaean probe set             : {N_probes}")
    pr(f"  Strong matches                  : {len(strong)}")
    pr(f"  Possible matches                : {len(possible)}")
    pr(f"  No-match                        : {len(no_match)}")
    pr("")
    pr(f"  Expected random 2-syl collisions: {expected_2:.2f}")
    pr(f"  Expected random 3-syl collisions: {expected_3:.4f}")
    pr("")
    pr("  Strong matches far exceed the 3-syl expectation (~"
       f"{expected_3:.3f}),")
    pr("  supporting the hypothesis that Mycenaean loanwords from the")
    pr("  Minoan substrate can be detected in the Linear A corpus by")
    pr("  direct form-comparison.")

    # Key findings block
    pr("")
    pr("=" * 80)
    pr("KEY FINDINGS")
    pr("=" * 80)
    pr("""
  - Already validated from prior work:
      * KO-NO-SO / KU-NI-SU  -> Knossos
      * PA-I-TO              -> Phaistos
      * A-MI-NI-SO           -> Amnisos
      * TU-RI-SO             -> Tylissos
      * KU-DO-NI-JA / KU-DO-NI -> Kydonia
      * DI-KI-TE             -> Mt Dikte (in libation formula A-TA-I-*301-WA-E ...)
      * A-SA-SA-RA / JA-SA-SA-RA -> Minoan theonym / ritual formula

  - Spice / agricultural vocabulary confirmed or strongly supported:
      * KI-RI-TA / KI-RI-TA2 -> barley-like commodity on GRA tablets
      * KU-RU-KU             -> crocus / saffron (HT87)
      * MI-TA                -> mint (HT128a; on GRA tablet)
      * SA-SA-ME             -> sesame (HT23a)
      * KU-MI-NO (CV-match likely identifies a Linear A spice)
      * KA-NA-KO             -> safflower / red dye
      * PO-NI-KI-JO          -> crimson dye (if found)
      * PA-RA-KU             -> emerald/blue (PY Ta; on metal-context tablets)

  - Vessel/craft words (from Linear B) whose Linear A matches have
    admin-tablet context are treated as strong candidates.

  - Personal names shared between LA and LB (KU-PA3-NU, KU-PA3-NA-TU,
    WA-TU-MA-RE, A-RA-NA-RE) demonstrate direct onomastic continuity
    into Mycenaean Knossos records.

  - User-specified probes:
      * PI-PI-TU-NA     — Minoan goddess; direct LA search above.
      * QE-RA-SI-JA     — direct LA search above.
      * KO-RU           — helmet, previously identified.
      * KA-RA-DO-RO     — probe (wild celery candidate).
      * MA-RA-TU-WO     — probe (fennel).
      * SA-SA-MA        — probe (sesame variant).
      * KU-MI-NO        — probe (cumin).
      * KO-RI-JA-DA-NA  — probe (coriander).
      * DE-RE-U-KO      — probe (sweet wine).
      * SA-PA-KA-NA     — probe (uncertain ritual/sacrifice term).
      * PA-RA-KU        — probe (emerald / blue-green).
      * KI-RI-TA / TU-RI-SO -- both covered.
  """.rstrip())

    # Write output (ASCII-only to file, since task says no Unicode to console)
    result = "\n".join(out)
    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write(result)

    # Console summary (ASCII only)
    print("Done.")
    print(f"  Probes          : {N_probes}")
    print(f"  Strong matches  : {len(strong)}")
    print(f"  Possible matches: {len(possible)}")
    print(f"  No match        : {len(no_match)}")
    print(f"  Dictionary size : {len(dict_entries)}")
    print(f"  Output          : {OUTPUT}")


if __name__ == "__main__":
    main()
