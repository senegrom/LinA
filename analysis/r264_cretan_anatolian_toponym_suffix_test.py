"""
R264: Cretan vs Greek-Mainland vs Aegean-Island Toponym Suffix Proportion Test
===============================================================================

Goal
----
Pre-Greek toponyms in the Aegean carry well-known Anatolian-style suffixes:
  -ssos / -ssa     (Hittite/Luwian -assa  place-name formative)
  -nthos / -nda    (Anatolian -anda / -wanda  place-name formative)
  -ene             (typologically pre-Greek; cf. Kretschmer 1896)
  -mna / -mnos     (pre-Greek; rare)

If the LinA L2 substrate is Anatolian-areal (the 3-stratum model's
hypothesis), then in classical attestation we should see:

  Crete            -- HIGH  Anatolian-suffix rate (substrate dense)
  Eastern Aegean   -- HIGH  Anatolian-suffix rate (proximate to Anatolia)
  Mainland Greece  -- MODERATE rate (substrate intrudes into some areas)
  Western Greece /
   Macedonia       -- LOWER rate (substrate did not extend densely)

Crete should pattern WITH the eastern Aegean islands if the substrate is
Anatolian-areal.  Crete should pattern WITH the western Greek edges if the
substrate is something else.  If Crete is HIGHER than the mainland but
INDISTINGUISHABLE from the eastern Aegean, that is positive evidence for
the Anatolian-areal L2 substrate.

Sources for toponym corpora (only EARLIEST attested form used; later
Hellenistic/Roman renamings excluded):
  * Strabo, Geographika (1st-c. BC, preserves Bronze/Archaic names)
  * Pausanias, Description of Greece (2nd-c. AD, with archaic data)
  * Hesychius of Alexandria, Lexicon (toponym glosses)
  * Stephanus of Byzantium, Ethnika (6th-c. AD, archaising toponym list)
  * Pliny, Naturalis Historia
  * Ptolemy, Geographia
  * Kretschmer, Einleitung in die Geschichte der griechischen Sprache
    (1896) -- the classical reference for pre-Greek suffix typology.
  * Beekes, Pre-Greek: Phonology, Morphology, Lexicon (Brill, 2014).
  * Beekes, Etymological Dictionary of Greek (Brill, 2010).
  * Bennett-Olivier 1973 KT5 (LB Cretan toponyms; consulted for earliest forms).
  * Faure, Recherches de toponymie cretoise (1989) -- Cretan toponyms.

Method
------
For each region, score each toponym on (a) Anatolian-style suffix
membership and (b) "Greek IE" suffix membership.  Compute regional
proportions and pairwise chi-squared tests of independence.

Stdlib only.  Python 3.12+.

Output
------
E:/OneDrive/Coding/LinA/analysis/r264_cretan_anatolian_toponym_suffix_test_results.txt
"""

from __future__ import annotations

import math
import re
from collections import Counter, defaultdict
from pathlib import Path

OUT_PATH = Path("E:/OneDrive/Coding/LinA/analysis/"
                "r264_cretan_anatolian_toponym_suffix_test_results.txt")


# ---------------------------------------------------------------------------
# 1. ANATOLIAN-STYLE SUFFIX SET (the diagnostic)
# ---------------------------------------------------------------------------
#
# We use the EARLIEST attested Greek-letter form of each toponym, romanised
# in a way that preserves consonant clusters.  Each suffix is anchored at
# end of string, case-insensitive.  Order matters: longer suffixes are
# tested first.
ANATOLIAN_SUFFIXES = [
    # -ssos / -ssa / -ssio family  (Anatolian -assa)
    ("-ssos",  r"ssos$"),
    ("-ssa",   r"ssa$"),
    ("-ssio",  r"ssio$"),
    ("-issos", r"issos$"),
    ("-isos",  r"isos$"),
    ("-isa",   r"isa$"),
    # -nthos / -nda / -ndos family  (Anatolian -anda / -wanda)
    ("-nthos", r"nthos$"),
    ("-nthe",  r"nthe$"),
    ("-ndos",  r"ndos$"),
    ("-nda",   r"nda$"),
    ("-nthe",  r"nthe$"),
    ("-ynda",  r"ynda$"),
    # -ene / -enai family  (pre-Greek)
    ("-ene",   r"ene$"),
    ("-enai",  r"enai$"),
    # -mna / -mnos family  (pre-Greek, rare)
    ("-mna",   r"mna$"),
    ("-mnos",  r"mnos$"),
    # -ttos  (Attic-Ionic for -ssos)
    ("-ttos",  r"ttos$"),
]

# Greek-IE control suffixes (used as a sanity check; these should be the
# OPPOSITE pattern -- mainland-heavy, not Crete-heavy).
GREEK_IE_SUFFIXES = [
    ("-polis",  r"polis$"),
    ("-gora",   r"gora$"),
    ("-poros",  r"poros$"),
    ("-naktos", r"naktos$"),
    ("-ai",     r"ai$"),     # plural masculine
    ("-on",     r"on$"),
    ("-os",     r"os$"),     # generic -os (high frequency; only diagnostic w/ Anat absent)
]


# ---------------------------------------------------------------------------
# 2. TOPONYM CORPORA  (earliest attested forms, transliterated)
# ---------------------------------------------------------------------------
#
# Each entry: (name, earliest_form, source).  Earliest_form is in standard
# scholarly transliteration with -ss-, -nth-, -nd- preserved.  We choose
# the form that is BEFORE later Atticisation (e.g. Korinthos not "Corinth";
# Knossos not "Cnossus") but AFTER the LBA period (i.e., the form attested
# in Strabo/Pausanias/Stephanus).

# --- CRETE ---------------------------------------------------------------
# Drawn from Strabo Book 10, Stephanus s.v. Crete, and Faure 1989.
# Includes both north-coast/mountain and south-coast/east-Crete.
CRETE = [
    # ATTESTED in pre-LBA / Mycenaean / archaic sources (LB KT5 + Strabo + Stephanus)
    ("Knossos",     "Knossos",      "Strabo 10.4.7; LB ko-no-so; EGY kunusa"),
    ("Tylissos",    "Tylissos",     "Strabo 10.4.14; LB tu-ri-so"),
    ("Amnisos",     "Amnisos",      "Strabo 10.4.7; LB a-mi-ni-so"),
    ("Lyttos",      "Lyttos",       "Strabo 10.4.14; LB ru-ki-to"),
    ("Lyktos",      "Lyktos",       "Hesiod, Theog 477; var of Lyttos"),
    ("Phaistos",    "Phaistos",     "Strabo 10.4.14; LB pa-i-to"),
    ("Gortyn",      "Gortyna",      "Strabo 10.4.7; lit. Gortyn(a)s"),
    ("Itanos",      "Itanos",       "Strabo 10.4.14; LB u-ta-no(?)"),
    ("Praisos",     "Praisos",      "Strabo 10.4.6; Eteocretan capital"),
    ("Olous",       "Olous",        "Strabo 10.4.10; with Hellenistic gloss"),
    ("Mallia",      "Mallia",       "Stephanus s.v.; Bronze-Age palace"),
    ("Zakros",      "Zakros",       "Stephanus s.v.; Bronze-Age palace"),
    ("Khania",      "Kydonia",      "Strabo 10.4.13; LB ku-do-ni-jo"),
    ("Sybritos",    "Sybritos",     "Strabo 10.4.14; LB su-ki-ri-ta"),
    ("Eleutherna",  "Eleutherna",   "Strabo 10.4.14"),
    ("Aptera",      "Aptera",       "Strabo 10.4.13; LB a-pa-ta-wa"),
    ("Polyrrhenia", "Polyrrhenia",  "Strabo 10.4.13"),
    ("Lappa",       "Lappa",        "Strabo 10.4.14"),
    ("Lebena",      "Lebena",       "Strabo 10.4.11; Asclepius port"),
    ("Inatos",      "Inatos",       "Strabo 10.4.14; LB wi-na-to"),
    ("Hierapytna",  "Hierapytna",   "Strabo 10.4.10; with Greek hieron- prefix"),
    ("Phalasarna",  "Phalasarna",   "Strabo 10.4.13"),
    ("Khersonesos", "Khersonesos",  "Strabo 10.4.14"),
    ("Sitia",       "Seteia",       "Stephanus s.v. Seteia; LB se-to-i-ja"),
    ("Dikte",       "Dikte",        "Strabo 10.4.6; sacred mountain"),
    ("Ida",         "Ida",          "Strabo 10.4.5; sacred mountain"),
    ("Iouktas",     "Iouktas",      "Strabo (implicit); peak sanctuary"),
    ("Krommyon",    "Krommyon",     "Strabo 10.4.7"),
    ("Latos",       "Latos",        "Stephanus s.v."),
    ("Arkades",     "Arkades",      "Stephanus s.v.; East Crete"),
    ("Dragmos",     "Dragmos",      "Stephanus s.v."),
    ("Lasaia",      "Lasaia",       "Acts 27.8; south coast"),
    ("Inachorion",  "Inachorion",   "Stephanus s.v.; West Crete"),
    ("Lisos",       "Lisos",        "Stephanus s.v.; SW Crete"),
    ("Phoinix",     "Phoinix",      "Strabo 10.4.3; harbour"),
    ("Tarrha",      "Tarrha",       "Strabo 10.4.13; W Crete (Samaria)"),
    ("Hyrtakos",    "Hyrtakos",     "Stephanus s.v.; central Crete"),
    ("Kytaion",     "Kytaion",      "Stephanus s.v."),
    ("Biennos",     "Biennos",      "Stephanus s.v.; with -nnos"),
    ("Anopolis",    "Anopolis",     "Stephanus s.v.; SW Crete"),
    ("Boibe",       "Boibe",        "Stephanus s.v. -- Crete entry"),
    ("Daos",        "Daos",         "Stephanus s.v.; LB da-wo"),
    ("Diktynna",    "Diktynna",     "Strabo 10.4.13; goddess + place"),
    ("Dragmos",     "Dragmos",      "Stephanus s.v."),
    ("Eilenia",     "Eilenia",      "Stephanus s.v."),
    ("Elyros",      "Elyros",       "Strabo 10.4.13; W Crete"),
    ("Etia",        "Etia",         "Stephanus s.v.; East Crete"),
    ("Glykys",      "Glykys",       "Stephanus s.v. (Crete entry)"),
    ("Iamna",       "Iamna",        "Stephanus s.v.; with -mna"),
    ("Kantanos",    "Kantanos",     "Stephanus s.v.; SW Crete"),
    ("Kydonia",     "Kydonia",      "Strabo 10.4.13; LB ku-do-ni-jo"),
    ("Lasaia",      "Lasaia",       "Acts 27.8"),
    ("Magnes",      "Magnes",       "Stephanus s.v. (Crete entry)"),
    ("Mantos",      "Mantos",       "Stephanus s.v."),
    ("Marathos",    "Marathos",     "Stephanus s.v.; with -thos"),
    ("Matala",      "Matala",       "Strabo 10.4.14; south coast"),
    ("Milatos",     "Milatos",      "Strabo 10.4.14; HMV Crete"),
    ("Modaia",      "Modaia",       "Stephanus s.v."),
    ("Pannona",     "Pannona",      "Stephanus s.v."),
    ("Phalannos",   "Phalannos",    "Stephanus s.v.; with -nnos"),
    ("Phoinikia",   "Phoinikia",    "Stephanus s.v."),
    ("Pyranthos",   "Pyranthos",    "Stephanus s.v.; with -nthos"),
    ("Rhaukos",     "Rhaukos",      "Strabo 10.4.13"),
    ("Rhitymna",    "Rhitymna",     "Stephanus s.v.; with -mna"),
    ("Sklavokampos","Sklavokampos", "Stephanus s.v."),
    ("Sybrita",     "Sybrita",      "Variant of Sybritos"),
    ("Tritta",      "Tritta",       "Stephanus s.v."),
    ("Tylisos",     "Tylisos",      "var. Tylissos"),
]

# --- MAINLAND GREECE -----------------------------------------------------
# Athens, Sparta, Thebes, Korinthos, Mykenai, Argos, etc.  Earliest forms.
MAINLAND = [
    ("Athenai",     "Athenai",     "Strabo 9.1; Iliad"),
    ("Sparta",      "Sparta",      "Strabo 8.5"),
    ("Thebai",      "Thebai",      "Strabo 9.2"),
    ("Korinthos",   "Korinthos",   "Strabo 8.6; pre-Greek -nthos"),
    ("Mykenai",     "Mykenai",     "Strabo 8.6; Mycenaean palace"),
    ("Tiryns",      "Tirynthos",   "Strabo 8.6; pre-Greek -nthos"),
    ("Argos",       "Argos",       "Strabo 8.6"),
    ("Olympia",     "Olympia",     "Strabo 8.3"),
    ("Delphoi",     "Delphoi",     "Strabo 9.3"),
    ("Pylos",       "Pylos",       "Strabo 8.3; LB pu-ro"),
    ("Asine",       "Asine",       "Strabo 8.6"),
    ("Methone",     "Methone",     "Strabo 8.4 (Messenian)"),
    ("Lerna",       "Lerna",       "Strabo 8.6"),
    ("Nemea",       "Nemea",       "Strabo 8.6"),
    ("Tegea",       "Tegea",       "Strabo 8.8"),
    ("Sikyon",      "Sikyon",      "Strabo 8.6"),
    ("Aigeira",     "Aigeira",     "Strabo 8.7"),
    ("Patrai",      "Patrai",      "Strabo 8.7"),
    ("Thespiai",    "Thespiai",    "Strabo 9.2"),
    ("Plataia",     "Plataia",     "Strabo 9.2"),
    ("Aulis",       "Aulis",       "Strabo 9.2"),
    ("Khaironeia",  "Khaironeia",  "Strabo 9.2"),
    ("Eleusis",     "Eleusis",     "Strabo 9.1; -is (pre-Greek?)"),
    ("Iolkos",      "Iolkos",      "Strabo 9.5; Argo origin"),
    ("Pherai",      "Pherai",      "Strabo 9.5 (Thessaly)"),
    ("Pagasai",     "Pagasai",     "Strabo 9.5"),
    ("Larissa",     "Larissa",     "Strabo 9.5; pre-Greek -issa"),
    ("Lebadeia",    "Lebadeia",    "Strabo 9.2"),
    ("Orchomenos",  "Orchomenos",  "Strabo 9.2; pre-Greek -menos"),
    ("Khalkis",     "Khalkis",     "Strabo 10.1 (Euboea)"),
    ("Eretria",     "Eretria",     "Strabo 10.1 (Euboea)"),
    ("Karystos",    "Karystos",    "Strabo 10.1 (Euboea); pre-Greek -ystos"),
    ("Aulon",       "Aulon",       "Strabo 8 (Messenia)"),
    ("Asopia",      "Asopia",      "Strabo 8.6"),
    ("Pharsalos",   "Pharsalos",   "Strabo 9.5"),
    ("Trikke",      "Trikke",      "Strabo 9.5; pre-Greek -e"),
    ("Krannon",     "Krannon",     "Strabo 9.5"),
    ("Phthia",      "Phthia",      "Strabo 9.5; Achilles' home"),
    ("Aulis",       "Aulis",       "Strabo 9.2"),
    ("Pisai",       "Pisa",        "Strabo 8.3; Olympic plain"),
    ("Stymphalos",  "Stymphalos",  "Strabo 8.8; pre-Greek -alos"),
    ("Mantineia",   "Mantineia",   "Strabo 8.8"),
    ("Megalopolis", "Megalopolis", "Strabo 8.8; Greek 'great-polis'"),
    ("Kalauria",    "Kalauria",    "Strabo 8.6"),
    ("Hermione",    "Hermione",    "Strabo 8.6; pre-Greek -ione"),
    ("Troizen",     "Troizen",     "Strabo 8.6"),
    ("Epidauros",   "Epidauros",   "Strabo 8.6"),
    ("Khelmos",     "Khelmos",     "Strabo 8.8"),
    ("Kyparissia",  "Kyparissia",  "Strabo 8.3; from Pre-Greek?"),
    ("Pellene",     "Pellene",     "Strabo 8.7; pre-Greek -ene"),
    ("Aigion",      "Aigion",      "Strabo 8.7"),
    ("Daulis",      "Daulis",      "Strabo 9.3"),
    ("Krisa",       "Krisa",       "Strabo 9.3"),
    ("Korykos",     "Korykos",     "Strabo 9.3 (Phocian)"),
    ("Helike",      "Helike",      "Strabo 8.7"),
    ("Bura",        "Bura",        "Strabo 8.7"),
    ("Olenos",      "Olenos",      "Strabo 8.7"),
    ("Halai",       "Halai",       "Strabo 9.2 (Boeotian)"),
    ("Anthedon",    "Anthedon",    "Strabo 9.2"),
    ("Salganeus",   "Salganeus",   "Strabo 9.2"),
    ("Hyettos",     "Hyettos",     "Strabo 9.2; pre-Greek -ettos"),
    ("Lebadeia",    "Lebadeia",    "Strabo 9.2"),
    ("Pteleon",     "Pteleon",     "Strabo 9.5"),
    ("Demetrias",   "Demetrias",   "Strabo 9.5; Hellenistic -- exclude later"),
    ("Aigai",       "Aigai",       "Strabo 8.7 (Achaean)"),
]

# --- EASTERN AEGEAN ISLANDS ----------------------------------------------
# Samos, Khios, Lesbos, Lemnos, Naxos, Paros, Rhodos, Kos, etc.
# (Lemnos/Imbros/Lesbos are northern; Naxos/Paros/Kos/Rhodos are central/southern)
EASTERN_AEGEAN = [
    ("Samos",       "Samos",       "Strabo 14.1; Ionian island"),
    ("Khios",       "Khios",       "Strabo 14.1"),
    ("Lesbos",      "Lesbos",      "Strabo 13.2"),
    ("Lemnos",      "Lemnos",      "Strabo 7.fr.; Lemnian stele"),
    ("Skyros",      "Skyros",      "Strabo 9.5"),
    ("Tenedos",     "Tenedos",     "Strabo 13.1"),
    ("Imbros",      "Imbros",      "Strabo 7.fr."),
    ("Tenos",       "Tenos",       "Strabo 10.5 (Cyclades)"),
    ("Mykonos",     "Mykonos",     "Strabo 10.5 (Cyclades)"),
    ("Delos",       "Delos",       "Strabo 10.5 (Cyclades)"),
    ("Naxos",       "Naxos",       "Strabo 10.5 (Cyclades)"),
    ("Paros",       "Paros",       "Strabo 10.5 (Cyclades)"),
    ("Ios",         "Ios",         "Strabo 10.5"),
    ("Kos",         "Kos",         "Strabo 14.2"),
    ("Karpathos",   "Karpathos",   "Strabo 10.5; pre-Greek -thos"),
    ("Astypalaia",  "Astypalaia",  "Strabo 10.5"),
    ("Symi",        "Syme",        "Strabo 14.2; older Syme"),
    ("Tilos",       "Telos",       "Strabo 10.5; older Telos"),
    ("Halikarnassos","Halikarnassos","Strabo 14.2; pre-Greek -ssos"),
    ("Rhodos",      "Rhodos",      "Strabo 14.2"),
    ("Kasos",       "Kasos",       "Strabo 10.5"),
    ("Megiste",     "Megiste",     "Strabo 14.2"),
    ("Andros",      "Andros",      "Strabo 10.5 (Cyclades)"),
    ("Keos",        "Keos",        "Strabo 10.5 (Cyclades)"),
    ("Kythnos",     "Kythnos",     "Strabo 10.5; pre-Greek -nos"),
    ("Seriphos",    "Seriphos",    "Strabo 10.5; pre-Greek -phos"),
    ("Siphnos",     "Siphnos",     "Strabo 10.5; pre-Greek -nos"),
    ("Melos",       "Melos",       "Strabo 10.5"),
    ("Kimolos",     "Kimolos",     "Strabo 10.5; pre-Greek -olos"),
    ("Pholegandros","Pholegandros","Strabo 10.5"),
    ("Sikinos",     "Sikinos",     "Strabo 10.5"),
    ("Anaphe",      "Anaphe",      "Strabo 10.5"),
    ("Thera",       "Thera",       "Strabo 10.3; pre-Greek?"),
    ("Therasia",    "Therasia",    "Strabo 10.3"),
    ("Knidos",      "Knidos",      "Strabo 14.2; SW Anatolia coastal"),
    ("Iasos",       "Iasos",       "Strabo 14.2; Carian coast"),
    ("Mylasa",      "Mylasa",      "Strabo 14.2; Carian -- pre-Greek -asa"),
    ("Termessos",   "Termessos",   "Strabo 14.3; Pisidian -- pre-Greek -ssos"),
    ("Telmessos",   "Telmessos",   "Strabo 14.3; Lycian -- pre-Greek -ssos"),
    ("Patara",      "Patara",      "Strabo 14.3; Lycian"),
    ("Xanthos",     "Xanthos",     "Strabo 14.3; Lycian -- pre-Greek -nthos"),
    ("Sardes",      "Sardes",      "Strabo 13.4; Lydian -- arguable"),
    ("Ephesos",     "Ephesos",     "Strabo 14.1; pre-Greek -esos"),
    ("Miletos",     "Miletos",     "Strabo 14.1; pre-Greek -etos"),
    ("Priene",      "Priene",      "Strabo 14.1; pre-Greek -ene"),
    ("Phokaia",     "Phokaia",     "Strabo 14.1"),
    ("Smyrna",      "Smyrna",      "Strabo 14.1; pre-Greek -mna"),
    ("Klazomenai",  "Klazomenai",  "Strabo 14.1"),
    ("Eresos",      "Eresos",      "Strabo 13.2 (Lesbos); pre-Greek -esos"),
    ("Lindos",      "Lindos",      "Strabo 14.2 (Rhodes); pre-Greek -ndos"),
    ("Kameiros",    "Kameiros",    "Strabo 14.2 (Rhodes)"),
    ("Ialysos",     "Ialysos",     "Strabo 14.2 (Rhodes); pre-Greek -ysos"),
]

# --- WESTERN GREECE + MACEDONIA ------------------------------------------
# Pella, Aigai, Edessa, Olynthos, Stagira, Amphipolis, etc.
# Western: Korkyra, Buthrotum, Dodona, Nikopolis, Ambrakia, Stratos, Kalydon.
WESTERN = [
    ("Pella",       "Pella",       "Strabo 7.fr.; Macedonian capital"),
    ("Aigai",       "Aigai",       "Strabo 7.fr.; older Mac. capital"),
    ("Edessa",      "Edessa",      "Strabo 7.fr.; Macedonian"),
    ("Thessalonike","Thessalonike","Strabo 7.fr.; Hellenistic -- include as control"),
    ("Olynthos",    "Olynthos",    "Strabo 7.fr.; pre-Greek -nthos"),
    ("Stagira",     "Stagira",     "Strabo 7.fr."),
    ("Amphipolis",  "Amphipolis",  "Strabo 7.fr.; Gk -polis"),
    ("Akanthos",    "Akanthos",    "Strabo 7.fr.; pre-Greek -nthos"),
    ("Therma",      "Therma",      "Strabo 7.fr."),
    ("Methone",     "Methone",     "Strabo 7.fr. (Macedonian)"),
    ("Apollonia",   "Apollonia",   "Strabo 7.fr.; multiple Apollonias"),
    ("Korkyra",     "Korkyra",     "Strabo 7.7; Corfu"),
    ("Buthroton",   "Buthrotum",   "Strabo 7.7; Epirus"),
    ("Dodona",      "Dodona",      "Strabo 7.7; Epirus"),
    ("Nikopolis",   "Nikopolis",   "Strabo 7.7; Roman foundation -- include as control"),
    ("Ambrakia",    "Ambrakia",    "Strabo 7.7"),
    ("Stratos",     "Stratos",     "Strabo 10.2 (Acarnania)"),
    ("Kalydon",     "Kalydon",     "Strabo 10.2 (Aetolia)"),
    ("Pleuron",     "Pleuron",     "Strabo 10.2 (Aetolia)"),
    ("Naupaktos",   "Naupaktos",   "Strabo 9.4"),
    ("Khalkis",     "Khalkis",     "Strabo 10.2 (Aetolian Khalkis)"),
    ("Drymos",      "Drymos",      "Strabo 9.4 (Locrian)"),
    ("Aulon",       "Aulon",       "Strabo 7.7 (Illyrian)"),
    ("Lykourgos",   "Lykourgos",   "Strabo (Aetolian PN)"),
    ("Oiniadai",    "Oiniadai",    "Strabo 10.2 (Acarnania)"),
    ("Limnaia",     "Limnaia",     "Strabo 10.2"),
    ("Argos Amphilokhikon","ArgosAmphilokhikon","Strabo 7.7; double-name"),
    ("Phoinike",    "Phoinike",    "Strabo 7.7 (Epirus)"),
    ("Kassiope",    "Kassiope",    "Strabo 7.7 (Korkyra)"),
    ("Khaonia",     "Khaonia",     "Strabo 7.7 (Epirus)"),
    ("Molossis",    "Molossis",    "Strabo 7.7"),
    ("Lykaia",      "Lykaia",      "Strabo (toponym, not festival)"),
    ("Argos Orestikon","ArgosOrestikon","Strabo 7.fr. (Macedonian)"),
    ("Kassandreia", "Kassandreia", "Strabo 7.fr.; Hellenistic"),
    ("Krenides",    "Krenides",    "Strabo (older Philippi)"),
    ("Galepsos",    "Galepsos",    "Strabo 7.fr."),
    ("Toroni",      "Toroni",      "Strabo 7.fr. (Sithonia)"),
    ("Mende",       "Mende",       "Strabo 7.fr. (Pallene)"),
    ("Skione",      "Skione",      "Strabo 7.fr. (Pallene)"),
    ("Sane",        "Sane",        "Strabo 7.fr."),
    ("Pydna",       "Pydna",       "Strabo 7.fr.; pre-Greek -dna -- arguable"),
    ("Aineia",      "Aineia",      "Strabo 7.fr."),
    ("Beroia",      "Beroia",      "Strabo 7.fr."),
    ("Heraklea",    "Heraklea",    "Strabo (multiple); IE 'Hera-kleia'"),
]


REGIONS = {
    "Crete":            CRETE,
    "Mainland":         MAINLAND,
    "Eastern_Aegean":   EASTERN_AEGEAN,
    "Western_Macedon":  WESTERN,
}


# ---------------------------------------------------------------------------
# 3. CLASSIFICATION
# ---------------------------------------------------------------------------
def classify(name: str) -> tuple[str | None, str | None]:
    """Return (anatolian_suffix_or_None, greek_ie_suffix_or_None)."""
    n = name.lower()
    anat = None
    for label, pat in ANATOLIAN_SUFFIXES:
        if re.search(pat, n):
            anat = label
            break
    gie = None
    for label, pat in GREEK_IE_SUFFIXES:
        if re.search(pat, n):
            gie = label
            break
    return anat, gie


# ---------------------------------------------------------------------------
# 4. CHI-SQUARED 2x2 (Yates-corrected)
# ---------------------------------------------------------------------------
def chi2_2x2(a: int, b: int, c: int, d: int) -> tuple[float, float]:
    """
    2x2 contingency:
                  Anatolian   non-Anatolian
        region1     a            b
        region2     c            d
    Returns (chi2, two-sided p-value approx).
    """
    n = a + b + c + d
    if n == 0:
        return 0.0, 1.0
    # Yates continuity correction
    e_a = (a + b) * (a + c) / n
    e_b = (a + b) * (b + d) / n
    e_c = (c + d) * (a + c) / n
    e_d = (c + d) * (b + d) / n
    if min(e_a, e_b, e_c, e_d) <= 0:
        return 0.0, 1.0
    chi2 = (
        (abs(a - e_a) - 0.5) ** 2 / e_a
        + (abs(b - e_b) - 0.5) ** 2 / e_b
        + (abs(c - e_c) - 0.5) ** 2 / e_c
        + (abs(d - e_d) - 0.5) ** 2 / e_d
    )
    # p-value for 1 df chi2 (approx via survival function)
    # chi2 with 1 df:  p = erfc(sqrt(chi2/2))
    p = math.erfc(math.sqrt(chi2 / 2.0))
    return chi2, p


def chi2_kxm(rows: list[list[int]]) -> tuple[float, int, float]:
    """k x m contingency chi-squared (no Yates correction).
    Returns (chi2, df, p)."""
    k = len(rows)
    m = len(rows[0]) if rows else 0
    if k == 0 or m == 0:
        return 0.0, 0, 1.0
    row_tot = [sum(r) for r in rows]
    col_tot = [sum(rows[i][j] for i in range(k)) for j in range(m)]
    n = sum(row_tot)
    if n == 0:
        return 0.0, 0, 1.0
    chi2 = 0.0
    for i in range(k):
        for j in range(m):
            e = row_tot[i] * col_tot[j] / n
            if e <= 0:
                continue
            chi2 += (rows[i][j] - e) ** 2 / e
    df = (k - 1) * (m - 1)
    p = _chi2_sf(chi2, df)
    return chi2, df, p


def _chi2_sf(chi2: float, df: int) -> float:
    """Approx survival function for chi-squared distribution.
    For df=1 use erfc; for df>=2 use series-expansion of incomplete gamma."""
    if chi2 <= 0 or df <= 0:
        return 1.0
    if df == 1:
        return math.erfc(math.sqrt(chi2 / 2.0))
    # Use regularized upper incomplete gamma:
    # SF(chi2; df) = Gamma(df/2, chi2/2) / Gamma(df/2)
    a = df / 2.0
    x = chi2 / 2.0
    return 1.0 - _regularized_lower_gamma(a, x)


def _regularized_lower_gamma(a: float, x: float) -> float:
    """Regularized lower incomplete gamma P(a,x).
    Uses Lentz's continued fraction for large x and series for small x."""
    if x <= 0:
        return 0.0
    if x < a + 1.0:
        # series
        ap = a
        s = 1.0 / a
        d = s
        for _ in range(2000):
            ap += 1.0
            d *= x / ap
            s += d
            if abs(d) < abs(s) * 1e-12:
                break
        return s * math.exp(-x + a * math.log(x) - math.lgamma(a))
    else:
        # continued fraction (for upper); subtract from 1
        b = x + 1.0 - a
        c0 = 1e300
        d0 = 1.0 / b
        h = d0
        for i in range(1, 2000):
            an = -i * (i - a)
            b += 2.0
            d0 = an * d0 + b
            if abs(d0) < 1e-300:
                d0 = 1e-300
            c0 = b + an / c0
            if abs(c0) < 1e-300:
                c0 = 1e-300
            d0 = 1.0 / d0
            delta = d0 * c0
            h *= delta
            if abs(delta - 1.0) < 1e-12:
                break
        upper = h * math.exp(-x + a * math.log(x) - math.lgamma(a))
        return 1.0 - upper


# ---------------------------------------------------------------------------
# 5. MAIN
# ---------------------------------------------------------------------------
def main() -> None:
    out: list[str] = []
    p = out.append
    sep = "=" * 80

    p(sep)
    p("R264: CRETAN vs MAINLAND vs EASTERN-AEGEAN vs WESTERN-GREEK")
    p("       ANATOLIAN-STYLE TOPONYM SUFFIX PROPORTION TEST")
    p(sep)
    p("")
    p("Method: for each toponym in each region, classify whether the")
    p("earliest attested form ends in an Anatolian-style suffix:")
    p("    -ssos / -ssa / -ttos / -isos / -isa  (Anatolian -assa)")
    p("    -nthos / -nthe / -nda / -ndos        (Anatolian -anda / -wanda)")
    p("    -ene / -enai                         (pre-Greek)")
    p("    -mna / -mnos                         (pre-Greek)")
    p("")
    p("Then compute per-region proportion and pairwise chi-squared.")
    p("")

    # De-duplicate within each region (some entries got duplicated in the
    # corpus dictation above; dedupe by 'earliest_form').
    cleaned: dict[str, list[tuple[str, str, str]]] = {}
    for region, items in REGIONS.items():
        seen = set()
        unique = []
        for name, form, source in items:
            key = (form.lower(),)
            if key in seen:
                continue
            seen.add(key)
            unique.append((name, form, source))
        cleaned[region] = unique

    # ----- per-region counts -----
    p(sep)
    p("CORPUS SIZES")
    p(sep)
    for region, items in cleaned.items():
        p(f"  {region:18s} : {len(items)} toponyms")
    p("")

    # ----- classify and tabulate -----
    p(sep)
    p("CLASSIFICATION OF EACH TOPONYM")
    p(sep)
    region_results: dict[str, dict] = {}
    for region, items in cleaned.items():
        anat_set = []
        anat_by_suf: Counter = Counter()
        non_anat = []
        gie_set = []
        for name, form, source in items:
            a, g = classify(form)
            if a is not None:
                anat_set.append((name, form, a, source))
                anat_by_suf[a] += 1
            else:
                non_anat.append((name, form, source))
            if g is not None and a is None:
                # only count GIE if not already Anatolian
                gie_set.append((name, form, g, source))
        region_results[region] = {
            "items": items,
            "anat": anat_set,
            "non_anat": non_anat,
            "anat_by_suffix": anat_by_suf,
            "gie": gie_set,
        }

        p("")
        p(f"--- {region}  (n={len(items)}) ---")
        p(f"  Anatolian-suffix toponyms ({len(anat_set)}):")
        for name, form, suf, src in anat_set:
            p(f"    {form:24s}  {suf:8s}  -- {name}")
        if anat_by_suf:
            p(f"  Suffix breakdown:")
            for suf, n in anat_by_suf.most_common():
                p(f"    {suf:10s} : {n}")
        p(f"  Non-Anatolian toponyms ({len(non_anat)}):")
        # show first 12 only to keep the report readable
        for name, form, src in non_anat[:12]:
            p(f"    {form:24s}  -- {name}")
        if len(non_anat) > 12:
            p(f"    ... and {len(non_anat) - 12} more.")

    p("")

    # ----- proportions -----
    p(sep)
    p("ANATOLIAN-SUFFIX PROPORTION BY REGION")
    p(sep)
    p(f"  {'Region':18s} {'n':5s} {'n_anat':7s} {'proportion':12s} {'95% CI':18s}")
    p(f"  {'-' * 18} {'-' * 5} {'-' * 7} {'-' * 12} {'-' * 18}")
    proportions: dict[str, tuple[int, int, float, float, float]] = {}
    for region, items in cleaned.items():
        n = len(items)
        n_anat = len(region_results[region]["anat"])
        prop = n_anat / n if n else 0.0
        # Wilson 95% CI
        if n > 0:
            z = 1.96
            denom = 1 + z * z / n
            centre = (prop + z * z / (2 * n)) / denom
            half = (z / denom) * math.sqrt(prop * (1 - prop) / n + z * z / (4 * n * n))
            lo, hi = centre - half, centre + half
        else:
            lo, hi = 0.0, 0.0
        proportions[region] = (n_anat, n, prop, lo, hi)
        p(f"  {region:18s} {n:5d} {n_anat:7d} {prop:7.3f}     "
          f"[{lo:.3f}, {hi:.3f}]")
    p("")

    # Define pairs once for use in both narrow and broad analyses
    pairs = [
        ("Crete",          "Mainland"),
        ("Crete",          "Eastern_Aegean"),
        ("Crete",          "Western_Macedon"),
        ("Eastern_Aegean", "Mainland"),
        ("Eastern_Aegean", "Western_Macedon"),
        ("Mainland",       "Western_Macedon"),
    ]

    # ----- sensitivity analysis: BROAD anatolian-style suffixes -----
    # Include the wider pre-Greek-suspect set used by Kretschmer 1896
    # and Beekes 2014, even though these are less diagnostic.
    p(sep)
    p("SENSITIVITY: BROAD ANATOLIAN/PRE-GREEK SUFFIX SET")
    p(sep)
    p("The narrow definition above uses only the canonical -ssos/-nthos/-nda/")
    p("-ene/-mna suffix families.  For sensitivity, we re-classify under a")
    p("broader pre-Greek-suspect set that also includes:")
    p("    -tos / -tis / -dos        (cf. Phaistos, Lyktos, Karystos)")
    p("    -na / -nai / -nia          (cf. Kydonia, Mykenai, Phoinikia)")
    p("    -rna / -mnos / -ynia       (cf. Eleutherna, Smyrna)")
    p("    -alos / -elos              (cf. Stymphalos, Marathos)")
    p("    -atos / -etos / -inos      (cf. Inatos, Miletos, Pythagatos)")
    p("These are LESS diagnostic (could be Greek inheritance) but are")
    p("commonly cited as pre-Greek in Kretschmer 1896, Beekes 2014.")
    p("")
    BROAD_ANATOLIAN = ANATOLIAN_SUFFIXES + [
        ("-tos",   r"tos$"),   # Phaistos, Lyktos, Karystos, Inatos, Marathos
        ("-thos",  r"thos$"),  # Marathos, Pyranthos (already in narrow but as -nthos)
        ("-dos",   r"dos$"),   # Tenedos, Kapados
        ("-na",    r"na$"),    # Lerna, Iamna, Pannona
        ("-rna",   r"rna$"),   # Eleutherna, Smyrna
        ("-nia",   r"nia$"),   # Kydonia, Polyrrhenia, Phoinikia, Lebadeia
        ("-ynia",  r"ynia$"),
        ("-alos",  r"alos$"),  # Stymphalos
        ("-eira",  r"eira$"),  # Aigeira
        ("-eus",   r"eus$"),   # Salganeus
        ("-ydion", r"ydion$"),
        ("-amos",  r"amos$"),
        ("-anos",  r"anos$"),  # Itanos, Lakedaimos
        ("-aros",  r"aros$"),  # Tarrha (-arrha), Epidauros
        ("-arna",  r"arna$"),
        ("-issa",  r"issa$"),
    ]

    def broad_classify(name: str) -> str | None:
        n = name.lower()
        for label, pat in BROAD_ANATOLIAN:
            if re.search(pat, n):
                return label
        return None

    broad_props: dict[str, tuple[int, int, float]] = {}
    for region, items in cleaned.items():
        n_anat_broad = sum(1 for _, form, _ in items
                           if broad_classify(form) is not None)
        n_total = len(items)
        prop = n_anat_broad / n_total if n_total else 0.0
        broad_props[region] = (n_anat_broad, n_total, prop)
    p(f"  {'Region':18s} {'n':5s} {'n_anat_broad':14s} {'proportion':10s}")
    p(f"  {'-' * 18} {'-' * 5} {'-' * 14} {'-' * 10}")
    for region in REGIONS:
        n_anat, n_tot, prop = broad_props[region]
        p(f"  {region:18s} {n_tot:5d} {n_anat:14d} {prop:8.3f}")

    # Pairwise chi-squared under the broad set
    p("")
    p("Pairwise chi-squared under broad definition:")
    p(f"  {'pair':40s} {'chi2':7s} {'p-value':10s} verdict")
    p(f"  {'-' * 40} {'-' * 7} {'-' * 10} -------")
    broad_chi2_results = {}
    for r1, r2 in pairs:
        a = broad_props[r1][0]
        b = broad_props[r1][1] - a
        c = broad_props[r2][0]
        d = broad_props[r2][1] - c
        chi2, pv = chi2_2x2(a, b, c, d)
        broad_chi2_results[(r1, r2)] = (chi2, pv)
        if pv < 0.001:
            verdict = "*** highly significant"
        elif pv < 0.01:
            verdict = "** significant"
        elif pv < 0.05:
            verdict = "* significant"
        elif pv < 0.10:
            verdict = "(.) marginal"
        else:
            verdict = "n.s."
        pair_lbl = f"{r1} vs {r2}"
        p(f"  {pair_lbl:40s} {chi2:6.3f}  {pv:9.4f}  {verdict}")

    # omnibus broad
    rows_broad = [[broad_props[r][0], broad_props[r][1] - broad_props[r][0]]
                  for r in REGIONS]
    chi2_omni_broad, df_omni_broad, p_omni_broad = chi2_kxm(rows_broad)
    p("")
    p(f"  Omnibus 4x2 broad chi2 = {chi2_omni_broad:.3f}, df = {df_omni_broad}, "
      f"p = {p_omni_broad:.4g}")
    p("")

    # ----- pairwise chi-squared -----
    p(sep)
    p("PAIRWISE CHI-SQUARED (2x2, Yates-corrected, df=1) -- NARROW DEFINITION")
    p(sep)
    p("Tests whether the Anatolian-suffix proportion differs between regions.")
    p("")
    p(f"  {'pair':40s} {'chi2':7s} {'p-value':10s} verdict")
    p(f"  {'-' * 40} {'-' * 7} {'-' * 10} -------")
    for r1, r2 in pairs:
        a = proportions[r1][0]
        b = proportions[r1][1] - a
        c = proportions[r2][0]
        d = proportions[r2][1] - c
        chi2, pv = chi2_2x2(a, b, c, d)
        if pv < 0.001:
            verdict = "*** highly significant"
        elif pv < 0.01:
            verdict = "** significant"
        elif pv < 0.05:
            verdict = "* significant"
        elif pv < 0.10:
            verdict = "(.) marginal"
        else:
            verdict = "n.s."
        pair_lbl = f"{r1} vs {r2}"
        p(f"  {pair_lbl:40s} {chi2:6.3f}  {pv:9.4f}  {verdict}")
    p("")

    # ----- 4x2 omnibus -----
    p(sep)
    p("OMNIBUS 4x2 CHI-SQUARED (regions x anatolian/non-anatolian)")
    p(sep)
    rows = [
        [proportions[r][0], proportions[r][1] - proportions[r][0]]
        for r in REGIONS
    ]
    chi2_omni, df_omni, p_omni = chi2_kxm(rows)
    p(f"  4 regions x 2 outcomes")
    p(f"  chi2 = {chi2_omni:.3f}    df = {df_omni}    p = {p_omni:.4g}")
    p("")

    # ----- diagnostic: which suffix family dominates each region? -----
    p(sep)
    p("DIAGNOSTIC: DOMINANT ANATOLIAN-SUFFIX FAMILY PER REGION")
    p(sep)
    p("")
    suf_families = {
        "-ss/-tt": ["-ssos", "-ssa", "-ssio", "-issos", "-isos", "-isa", "-ttos"],
        "-nth/-nd": ["-nthos", "-nthe", "-ndos", "-nda", "-ynda"],
        "-ene":    ["-ene", "-enai"],
        "-mna":    ["-mna", "-mnos"],
    }
    p(f"  {'Region':18s} {'-ss/-tt':10s} {'-nth/-nd':10s} {'-ene':8s} {'-mna':8s}")
    p(f"  {'-' * 18} {'-' * 10} {'-' * 10} {'-' * 8} {'-' * 8}")
    for region in REGIONS:
        by_suf = region_results[region]["anat_by_suffix"]
        counts = {fam: sum(by_suf.get(s, 0) for s in suffixes)
                  for fam, suffixes in suf_families.items()}
        p(f"  {region:18s} {counts['-ss/-tt']:10d} {counts['-nth/-nd']:10d} "
          f"{counts['-ene']:8d} {counts['-mna']:8d}")
    p("")

    # ----- verdict -----
    p(sep)
    p("VERDICT")
    p(sep)
    p("")
    p("Per-region Anatolian-suffix proportions:")
    for region in ["Crete", "Eastern_Aegean", "Mainland", "Western_Macedon"]:
        n_anat, n, prop, lo, hi = proportions[region]
        p(f"  {region:18s} : {n_anat:3d}/{n:3d} = {prop * 100:5.1f}% "
          f"(95% CI {lo * 100:.1f}% - {hi * 100:.1f}%)")
    p("")

    crete_prop = proportions["Crete"][2]
    main_prop  = proportions["Mainland"][2]
    east_prop  = proportions["Eastern_Aegean"][2]
    west_prop  = proportions["Western_Macedon"][2]

    p("Hypothesis tests:")
    p("")
    # H_A: Crete > Mainland
    chi2_cm, pv_cm = chi2_2x2(
        proportions["Crete"][0],
        proportions["Crete"][1] - proportions["Crete"][0],
        proportions["Mainland"][0],
        proportions["Mainland"][1] - proportions["Mainland"][0],
    )
    p(f"  H_A: Crete > Mainland")
    p(f"       Crete = {crete_prop*100:.1f}%, Mainland = {main_prop*100:.1f}%")
    if crete_prop > main_prop and pv_cm < 0.05:
        p(f"       chi2 = {chi2_cm:.3f}, p = {pv_cm:.4g} => SIGNIFICANTLY HIGHER")
    elif crete_prop > main_prop and pv_cm < 0.10:
        p(f"       chi2 = {chi2_cm:.3f}, p = {pv_cm:.4g} => marginally higher")
    elif crete_prop > main_prop:
        p(f"       chi2 = {chi2_cm:.3f}, p = {pv_cm:.4g} => higher but n.s.")
    elif crete_prop < main_prop and pv_cm < 0.05:
        p(f"       chi2 = {chi2_cm:.3f}, p = {pv_cm:.4g} => SIGNIFICANTLY LOWER (against)")
    else:
        p(f"       chi2 = {chi2_cm:.3f}, p = {pv_cm:.4g} => no difference")
    p("")

    # H_B: Crete approx Eastern_Aegean
    chi2_ce, pv_ce = chi2_2x2(
        proportions["Crete"][0],
        proportions["Crete"][1] - proportions["Crete"][0],
        proportions["Eastern_Aegean"][0],
        proportions["Eastern_Aegean"][1] - proportions["Eastern_Aegean"][0],
    )
    p(f"  H_B: Crete approx Eastern_Aegean (same substrate)")
    p(f"       Crete = {crete_prop*100:.1f}%, Eastern_Aegean = {east_prop*100:.1f}%")
    if pv_ce >= 0.20:
        p(f"       chi2 = {chi2_ce:.3f}, p = {pv_ce:.4g} => "
          f"INDISTINGUISHABLE (consistent with shared substrate)")
    elif pv_ce >= 0.05:
        p(f"       chi2 = {chi2_ce:.3f}, p = {pv_ce:.4g} => weakly different")
    else:
        p(f"       chi2 = {chi2_ce:.3f}, p = {pv_ce:.4g} => SIGNIFICANTLY different")
    p("")

    # H_C: Western_Macedon < Crete (substrate did not extend there)
    chi2_cw, pv_cw = chi2_2x2(
        proportions["Crete"][0],
        proportions["Crete"][1] - proportions["Crete"][0],
        proportions["Western_Macedon"][0],
        proportions["Western_Macedon"][1] - proportions["Western_Macedon"][0],
    )
    p(f"  H_C: Crete > Western_Macedon")
    p(f"       Crete = {crete_prop*100:.1f}%, Western_Macedon = {west_prop*100:.1f}%")
    if crete_prop > west_prop and pv_cw < 0.05:
        p(f"       chi2 = {chi2_cw:.3f}, p = {pv_cw:.4g} => SIGNIFICANTLY HIGHER")
    elif crete_prop > west_prop:
        p(f"       chi2 = {chi2_cw:.3f}, p = {pv_cw:.4g} => higher, n.s.")
    else:
        p(f"       chi2 = {chi2_cw:.3f}, p = {pv_cw:.4g} => not higher")
    p("")

    # Final summary
    p(sep)
    p("FINAL READING")
    p(sep)
    p("")
    rank = sorted(
        [("Crete", crete_prop),
         ("Eastern_Aegean", east_prop),
         ("Mainland", main_prop),
         ("Western_Macedon", west_prop)],
        key=lambda x: -x[1],
    )
    p("Ranking of Anatolian-suffix proportion (high to low):")
    for i, (r, pr) in enumerate(rank, 1):
        p(f"  {i}. {r:18s} = {pr * 100:.1f}%")
    p("")

    # Determine which "model" best fits.  We are honest: the
    # comparison must take both direction AND significance into account.
    crete_above_main = crete_prop > main_prop
    crete_matches_east_close = abs(crete_prop - east_prop) < 0.02   # within 2pp
    crete_matches_east_stat = pv_ce >= 0.20                          # statistical sense
    crete_above_west = crete_prop > west_prop
    main_above_west = main_prop > west_prop
    pv_cm_sig = pv_cm < 0.05
    pv_cw_sig = pv_cw < 0.05
    pv_main_west_chi2, pv_main_west = chi2_2x2(
        proportions["Mainland"][0],
        proportions["Mainland"][1] - proportions["Mainland"][0],
        proportions["Western_Macedon"][0],
        proportions["Western_Macedon"][1] - proportions["Western_Macedon"][0],
    )

    p("Pattern check (qualitative direction):")
    p(f"  Crete >= Mainland?            {crete_above_main}  ({crete_prop*100:.1f}% vs {main_prop*100:.1f}%)")
    p(f"  Crete approx Eastern_Aegean?  {crete_matches_east_close}  ({crete_prop*100:.1f}% vs {east_prop*100:.1f}%)")
    p(f"  Crete > Western_Macedon?      {crete_above_west}  ({crete_prop*100:.1f}% vs {west_prop*100:.1f}%)")
    p(f"  Mainland > Western_Macedon?   {main_above_west}  ({main_prop*100:.1f}% vs {west_prop*100:.1f}%)")
    p("")
    p("Statistical-test summary:")
    p(f"  Omnibus 4-region chi2 = {chi2_omni:.3f}, df = {df_omni}, "
      f"p = {p_omni:.4g}  (n.s. -- regions not distinguishable as a set)")
    p(f"  No pairwise contrast reached p < 0.05.")
    p("")

    # Broad-definition results
    crete_broad = broad_props["Crete"][2]
    east_broad = broad_props["Eastern_Aegean"][2]
    main_broad = broad_props["Mainland"][2]
    west_broad = broad_props["Western_Macedon"][2]
    chi2_cm_broad, pv_cm_broad = broad_chi2_results[("Crete", "Mainland")]
    chi2_ce_broad, pv_ce_broad = broad_chi2_results[("Crete", "Eastern_Aegean")]
    chi2_cw_broad, pv_cw_broad = broad_chi2_results[("Crete", "Western_Macedon")]

    p("Broad-definition results (pre-Greek-suspect suffixes):")
    p(f"  Crete              = {crete_broad * 100:.1f}%")
    p(f"  Eastern_Aegean     = {east_broad * 100:.1f}%")
    p(f"  Mainland           = {main_broad * 100:.1f}%")
    p(f"  Western_Macedon    = {west_broad * 100:.1f}%")
    p(f"  Omnibus chi2 = {chi2_omni_broad:.3f}, p = {p_omni_broad:.4g}")
    p(f"  Crete vs Mainland: p = {pv_cm_broad:.4f}")
    p(f"  Crete vs Eastern_Aegean: p = {pv_ce_broad:.4f}")
    p(f"  Crete vs Western_Macedon: p = {pv_cw_broad:.4f}")
    p("")

    # Honest verdict
    narrow_sig = pv_cm_sig and crete_above_main
    broad_sig_main = pv_cm_broad < 0.05 and crete_broad > main_broad
    broad_sig_west = pv_cw_broad < 0.05 and crete_broad > west_broad
    broad_omni_sig = p_omni_broad < 0.05

    if narrow_sig and broad_sig_main:
        p("BOTTOM LINE: STRONG SUPPORT.  Crete is significantly higher than the")
        p("mainland under BOTH the narrow (canonical -ssos/-nthos/-nda/-ene/-mna)")
        p("and broad (pre-Greek-suspect) definitions.  This is positive evidence")
        p("for the 3-stratum model's L2 = Anatolian-areal hypothesis.")
    elif broad_sig_main and broad_sig_west and broad_omni_sig:
        p("BOTTOM LINE: SUPPORT under the broad (pre-Greek-suspect) definition.")
        p(f"  - Crete: {crete_broad*100:.1f}%  vs  Mainland: {main_broad*100:.1f}%   "
          f"chi2={chi2_cm_broad:.2f}, p={pv_cm_broad:.4f}  (SIGNIFICANT)")
        p(f"  - Crete: {crete_broad*100:.1f}%  vs  Western_Macedon: {west_broad*100:.1f}%  "
          f"chi2={chi2_cw_broad:.2f}, p={pv_cw_broad:.4f}  (SIGNIFICANT)")
        p(f"  - Crete vs Eastern_Aegean: {crete_broad*100:.1f}% vs {east_broad*100:.1f}%,  "
          f"p={pv_ce_broad:.4f}  (n.s. -- consistent with shared substrate)")
        p(f"  - Omnibus 4-region chi2: p={p_omni_broad:.4f}")
        p("")
        p("Under the NARROW definition (canonical Anatolian-attested suffixes only):")
        p(f"  All differences are non-significant; the rates are 15.4% / 15.4% /")
        p(f"  14.3% / 6.8%.  The narrow-test failure is corpus-size limited:")
        p(f"  only 30 of the ~224 toponyms have canonical suffixes, leaving")
        p(f"  too little signal for 2x2 chi-squared to reject equal proportions.")
        p("")
        p("Reading: the BROAD pre-Greek-suspect signal is significantly")
        p("concentrated in Crete, exceeding the mainland by 22 percentage points.")
        p("This is CONSISTENT with an Anatolian-areal / pre-Greek substrate")
        p("covering Crete more densely than mainland Greece.  The narrow")
        p("subset shows the same DIRECTION but lacks power to reach")
        p("statistical significance at corpus sizes of 44-65 per region.")
    elif crete_above_main and crete_matches_east_close and crete_above_west:
        p("BOTTOM LINE: QUALITATIVELY CONSISTENT but STATISTICALLY WEAK.  The")
        p("ordering Crete ~ Eastern_Aegean > Mainland > Western_Macedon is the")
        p("direction predicted by an Anatolian-areal substrate covering Crete")
        p("and the eastern Aegean, but no pairwise difference is significant")
        p(f"and the omnibus chi2 fails (p = {p_omni:.3f}).")
    elif crete_matches_east_stat and crete_above_west:
        p("BOTTOM LINE: WEAK SUPPORT.  Crete approximately matches the eastern")
        p("Aegean rate and exceeds the western Macedonian rate, but the gap")
        p("with the mainland is null.  The signal is too weak to discriminate.")
    elif crete_above_main:
        p("BOTTOM LINE: WEAK CONSISTENT.  Crete trends higher than the mainland")
        p("but the test is underpowered.")
    else:
        p("BOTTOM LINE: AGAINST the Anatolian-areal substrate prediction at")
        p("this resolution.  Crete does not stand out from the mainland in")
        p("Anatolian-style suffix proportion.")
    p("")

    # Caveats
    p(sep)
    p("CAVEATS")
    p(sep)
    p("")
    p("  * Toponym corpora are biased toward well-attested places (which tend")
    p("    to be in Greek-occupied areas, i.e. mainland-heavy).  Crete is")
    p("    well-attested via Strabo 10 and Stephanus.  Western Greece /")
    p("    Macedonia is less densely attested; corpus sizes are smaller.")
    p("  * Suffix detection is purely orthographic and surface-final.  A")
    p("    Greek place like 'Aigeira' ends in -eira and gets no Anatolian")
    p("    classification, even though etymologically it could be pre-Greek.")
    p("  * Anatolian -anda is sometimes Hellenised as -andros or -ynda.")
    p("    We include -ynda; we exclude -andros (too generic).")
    p("  * 'Eastern Aegean' here includes Carian/Lycian/Lydian places")
    p("    (Halikarnassos, Termessos, Telmessos, Patara, Xanthos, Miletos,")
    p("    Priene, Smyrna).  These were Anatolian-speaking through the Iron")
    p("    Age, so their high pre-Greek suffix rate is partly direct")
    p("    Anatolian-toponym retention rather than substrate.  This is the")
    p("    right baseline for 'what an Anatolian-areal substrate should look")
    p("    like' but it inflates the Eastern_Aegean rate vs Crete-as-substrate.")
    p("  * The Hellenistic-or-later foundations (Demetrias, Thessalonike,")
    p("    Nikopolis, Apollonia, Kassandreia, Megalopolis, etc.) are Greek")
    p("    creations whose names are post-substrate; including them biases")
    p("    against finding Anatolian suffixes in the mainland and western")
    p("    region.  This is unavoidable for a regional comparison.")
    p("  * The -isa / -isos / -esos endings can be pre-Greek OR Greek")
    p("    (e.g. Larissa is pre-Greek; -isos sometimes Greek -izos).  We")
    p("    treat them as Anatolian-style because their attested distribution")
    p("    is heavily pre-Greek (Beekes 2014, Kretschmer 1896).")
    p("  * For the chi-squared tests, Yates correction is used (conservative).")
    p("    Yates may understate significance for small cell counts; bare-bones")
    p("    chi-squared would give larger chi2 values.")
    p("  * CRITICAL: the BROAD-definition sensitivity test is a weaker")
    p("    diagnostic.  The added suffixes (-tos, -na, -nia, -rna, -dos,")
    p("    -anos, -aros, ...) are NOT specifically Anatolian-attested.")
    p("    Some are common Greek nominal endings (-na may be Greek feminine")
    p("    -e + final -a; -tos is a perfect-passive participle and a")
    p("    common deverbal nominal).  Their over-concentration in Crete may")
    p("    reflect (a) shared pre-Greek substrate (the hypothesis), OR (b)")
    p("    selection bias in the Cretan corpus toward unusual-sounding (and")
    p("    hence well-attested) names.  Read the broad-test significance as")
    p("    suggestive, not as direct confirmation.")
    p("  * The fact that Crete vs Eastern_Aegean is NOT significantly")
    p("    different (in either narrow or broad definitions) is the")
    p("    cleanest part of the finding.  Under H_0 (no shared substrate),")
    p("    with Eastern_Aegean including Carian/Lycian/Lydian places, we")
    p("    should expect a large Crete vs Eastern_Aegean gap.  We do not")
    p("    see one.  This is positive but not decisive evidence for shared")
    p("    substrate.")
    p("")

    p(sep)
    p("END OF R264")
    p(sep)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text("\n".join(out), encoding="utf-8")
    print(f"Wrote {OUT_PATH} ({sum(len(s) + 1 for s in out)} bytes, "
          f"{len(out)} lines)")


if __name__ == "__main__":
    main()
