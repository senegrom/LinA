#!/usr/bin/env python3
"""
R298 -- CYCLADIC-AEGEAN CULT TRADITION CONNECTION TO LinA LIBATION REGISTER
===========================================================================

Goal
====
R286 placed H_AEG_CYCLADIC as L1 modal (p=0.3203). R283 found 5 distinct
Cycladic roots active in LinA admin tokens (Dokathismata, Therasia,
Phterolakkos, Karthaia, Chalandriani), but these are SETTLEMENT/PLACE names
rather than CULT/THEONYM matches.

R298 runs a dedicated test: does the LinA LIBATION register (R257, 51 tokens)
preferentially match CYCLADIC-AEGEAN cult-tradition vocabulary specifically
(as opposed to mainland-Greek cult or Anatolian-IE cult)?

If YES (Cycladic-cult > Mainland and >= Anatolian-IE):
    LinA libation has Aegean-Cycladic-specific cult signal at the L2 level;
    H_AEG_CYCLADIC extends from placenames to cult vocabulary; would shift
    L2 modal toward an L2 Aegean-cult sub-bucket.

If NO (Cycladic-cult ~ Mainland or < Anatolian-IE):
    consistent with R283's NEITHER bucket finding; H_AEG_CYCLADIC is
    placename-only, not cult-vocabulary-level.

Cycladic-Aegean cult traditions tested (constructed inventory; ~50 tokens):
- The Apollo cult on Delos (with pre-Greek antecedents "Delios", "Asteria")
- The mother-goddess cult on Naxos/Paros (pre-Greek Aegean fertility)
- The Aegean "horns of consecration" / bull-headed motifs
- The "frying pan" pottery ritual usage (Cycladic Bronze Age c.2800-2300 BCE)
- Cycladic "folded-arm figurines" associated with funerary cult
- Mt Zas (Naxos), Mt Kynthos (Delos), Mt Profitis (Thera)
- Pelasgian theonyms attested at Cycladic sites
- Eileithyia (childbirth-goddess, with Cycladic Bronze Age depth at Delos)

Comparators:
1.  Mainland-Greek cult vocabulary (Mycenaean Linear B cult lexicon, R290).
2.  Anatolian-IE cult vocabulary (Hittite-Luwian-Hattic cult lexicons, R263).

Method
------
For each of the 51 LinA libation tokens (R257):
- Score skeleton match vs Cycladic-cult inventory under R273 symmetric matcher
  (min_skel_len=3 on BOTH sides).
- Score skeleton match vs Mainland-Greek-cult inventory (control).
- Score skeleton match vs Anatolian-IE-cult inventory (control).
- Per-LinA-token attribution: CYCLADIC / MAINLAND / ANATOLIAN / SHARED / NONE.

Compute:
- Cycladic-cult STRICT and LENIENT match rate.
- Mainland-Greek-cult match rate (control).
- Anatolian-IE-cult match rate (control).
- Per-domain breakdown (HEADER / THEONYM / TOPONYM / CULT_VERB / APPELL).
- Pairwise Fisher exact / chi-square (Cyc vs Main; Cyc vs Anat).

Bayesian update on L2 sub-bucket:
- If Cycladic-cult > Anatolian-IE strict-cognate rate by >=10pp,
  apply LR=1.4 toward an H_AEG_CULT sub-bucket within L2 (carved
  from H_OTHER + H_AEGEAN_NEOLITHIC).
- Otherwise LR ~ 1.0 (no shift).
- Apply also to L1 H_AEG_CYCLADIC posterior at modest weight
  (reinforces R283/R286).

Honest framing
==============
- Cycladic-specific cult vocabulary is poorly attested (most Cycladic
  sites have only pottery + material culture, not texts).
- The "Cycladic-cult" inventory is CONSTRUCTED from archaeological
  context, not direct epigraphic evidence.
- Pre-Greek Aegean-Local (R278) and Cycladic-Aegean (R281, R283) already
  overlap; we de-duplicate where possible but residual overlap remains.
- This is HIGH-RISK / LOW-EXPECTED-YIELD due to corpus limitations.
- A NULL result is informative: Cycladic substrate may not extend to
  cult-vocabulary level.

Sources
-------
Ren72   = Renfrew, C. 1972.  The Emergence of Civilisation: The Cyclades
          and the Aegean in the Third Millennium B.C.  London: Methuen.
Doum83  = Doumas, C. 1983.  Thera: Pompeii of the Ancient Aegean.
          London: Thames & Hudson.
Mart17  = Marthari, M., Renfrew, C. & Boyd, M.J. (eds.) 2017.  Early
          Cycladic Sculpture in Context.  Oxford: Oxbow.
Doum10  = Doumas, C. 2010.  The Wall-Paintings of Thera (rev. ed.).
          Athens: Thera Foundation.
Ren19   = Renfrew, C. & Boyd, M.J. (eds.) 2019.  Beyond the Cyclades:
          Early Cycladic Sculpture in Context from Mainland Greece, the
          North and East Aegean.  Oxford: Oxbow.  [also Dhaskalio Phase A]
Mara90  = Marangou, L. (ed.) 1990.  Cycladic Culture: Naxos in the
          3rd Millennium BC.  Athens: N. P. Goulandris Foundation.
Sher18  = Sherratt, S. 2018.  Cycladic Cult in the Bronze Age, in
          Renfrew & Cherry (eds.) Ritual & Cult in the Cyclades.
StB     = Stephanus of Byzantium, Ethnica.
EDG     = Beekes 2010, Etymological Dictionary of Greek.
Bur85   = Burkert, W. 1985.  Greek Religion (Eng. trans. J. Raffan).
          Harvard.
LSJ     = Liddell-Scott-Jones, A Greek-English Lexicon.
Hesy    = Hesychius of Alexandria, Lexicon (5th c. CE).
Soy04   = Soysal, O. 2004.  Hattischer Wortschatz in hethitischer
          Textueberlieferung.  Leiden: Brill.
Mel93   = Melchert, H.C. 1993.  Cuneiform Luwian Lexicon.  Chapel Hill.
Mel03   = Melchert (ed.) 2003.  The Luwians.  Leiden: Brill.
Haw00   = Hawkins, J.D. 2000.  Corpus of Hieroglyphic Luwian
          Inscriptions, Vol. I.  Berlin/NY: De Gruyter.
VC72    = Ventris, M. & Chadwick, J. 1973.  Documents in Mycenaean Greek
          (2nd ed).  Cambridge: CUP.
DMic    = Aura Jorro, F. 1985-93.  Diccionario micenico (2 vols).
          Madrid: CSIC.
GORILA  = Godart, L. & Olivier, J.-P. 1976-85.  Recueil des inscriptions
          en Lineaire A (5 vols).  Paris: Geuthner.

Stdlib only.  Python 3.12+ (3.14 expected).

Outputs:
  E:/OneDrive/Coding/LinA/analysis/r298_cycladic_cult_tradition_connection_results.txt
"""
from __future__ import annotations

import math
from collections import Counter
from pathlib import Path
from typing import Dict, List, Tuple

ROOT = Path("E:/OneDrive/Coding/LinA")
OUT_PATH = ROOT / "analysis" / "r298_cycladic_cult_tradition_connection_results.txt"


# =====================================================================
# 1.  R273 SKELETON + SYMMETRIC MATCHER (lifted from R273/R283/R290)
# =====================================================================
VOWELS = set("aeiouAEIOU")
SEMIVOWELS = set("jwyhJWYH")


def skeleton(s: str) -> str:
    """R273/R283-style consonant skeleton."""
    s = s.lower()
    s = s.replace("-", "").replace("*", "").replace("+", "").replace(".", "")
    s = (s.replace("ch", "k")
           .replace("th", "t")
           .replace("ph", "p")
           .replace("rh", "r")
           .replace("sh", "s"))
    # transliteration normalisations
    repl = {"á": "a", "é": "e", "í": "i", "ó": "o",
            "ú": "u", "ý": "y",
            "ō": "o", "ē": "e", "ī": "i", "ū": "u",
            "ā": "a", "ğ": "g",
            "š": "s", "ž": "z", "č": "c", "ń": "n",
            "ḥ": "h", "ṣ": "s", "ḍ": "d", "ṭ": "t",
            "ʾ": "", "ʿ": "", "ʔ": "", "ʕ": ""}
    for k, v in repl.items():
        s = s.replace(k, v)
    # strip digits / subscript numerals
    s = "".join(c for c in s if not c.isdigit())
    s = "".join(c for c in s if not ('₀' <= c <= '₉'))
    out: List[str] = []
    for ch in s:
        if ch.isalpha() and ch not in VOWELS and ch not in SEMIVOWELS:
            if not out or out[-1] != ch:
                out.append(ch)
    return "".join(out)


MIN_SKEL_LEN = 3


def classify_symmetric(skel_a: str, skel_b: str,
                       min_len: int = MIN_SKEL_LEN) -> str:
    """R273 symmetric matcher: min_len floor applied to BOTH skeletons
    in DIRECT and INFIX classes."""
    if not skel_a or not skel_b:
        return "NONE"
    if skel_a == skel_b:
        if len(skel_a) >= min_len and len(skel_b) >= min_len:
            return "DIRECT"
        return "DIRECT-LO"
    if skel_a in skel_b:
        if len(skel_a) >= min_len and len(skel_b) >= min_len:
            return "INFIX"
        return "INFIX-LO"
    if skel_b in skel_a:
        if len(skel_a) >= min_len and len(skel_b) >= min_len:
            return "INFIX-REV"
        return "INFIX-REV-LO"
    best_len = 0
    for i in range(len(skel_a)):
        for j in range(i + 3, len(skel_a) + 1):
            sub = skel_a[i:j]
            if sub in skel_b and len(sub) > best_len:
                best_len = len(sub)
    if best_len >= 3:
        return "SHARED-STEM"
    for i in range(len(skel_a) - 1):
        sub = skel_a[i:i + 2]
        if sub in skel_b:
            return "DRIFT"
    return "NONE"


STRONG_KINDS = {"DIRECT", "INFIX", "INFIX-REV"}
PARTIAL_KINDS = {"DIRECT-LO", "INFIX-LO", "INFIX-REV-LO",
                 "SHARED-STEM", "DRIFT"}


def label_from_kind(kind: str) -> str:
    if kind in STRONG_KINDS:
        return "STRICT"
    if kind in PARTIAL_KINDS:
        return "PARTIAL"
    return "NONE"


def priority(kind: str) -> int:
    return {"DIRECT": 7, "INFIX": 6, "INFIX-REV": 5,
            "SHARED-STEM": 4, "DRIFT": 3,
            "DIRECT-LO": 2, "INFIX-LO": 2, "INFIX-REV-LO": 2,
            "NONE": 0}.get(kind, 0)


# =====================================================================
# 2.  LinA LIBATION INVENTORY  (R257, 51 tokens, with domain tags)
# =====================================================================
LIBATION: List[Tuple[str, str, str]] = [
    # HEADER (9)
    ("A-TA-I-WA-JA",       "HEADER",    "primary libation header"),
    ("A-TA-I-DE-KA",       "HEADER",    "variant header -DE-KA"),
    ("A-NA-TI-WA-JA",      "HEADER",    "variant header A-NA-TI-..."),
    ("JA-TA-I-U-JA",       "HEADER",    "Apodoulou header"),
    ("TA-NA-I-U-TI-NU",    "HEADER",    "Iouktas header"),
    ("I-PI-NA-MA",         "HEADER",    "ritual marker"),
    ("I-PI-NA-MI-NA",      "HEADER",    "Palaikastro variant"),
    ("I-NA-JA-RE-TA",      "HEADER",    "Apodoulou second slot"),
    ("I-NA-JA-PA-QA",      "HEADER",    "Palaikastro second slot"),
    # THEONYM (14)
    ("JA-SA-SA-RA-ME",     "THEONYM",   "primary divine epithet"),
    ("A-SA-SA-RA-ME",      "THEONYM",   "initial-vowel variant"),
    ("SA-SA-RA-ME",        "THEONYM",   "short-form variant"),
    ("JA-DI-KI-TE",        "THEONYM",   "Diktean goddess candidate"),
    ("JA-DI-KI-TU",        "THEONYM",   "voc/loc variant"),
    ("A-DI-KI-TE",         "THEONYM",   "initial-vowel variant"),
    ("DA-MA-TE",           "THEONYM",   "Damater"),
    ("I-DA-MA-TE",         "THEONYM",   "Idaian Mother"),
    ("TA-NA-I-TI",         "THEONYM",   "Psykhro variant"),
    ("U-NA-KA-NA-SI",      "THEONYM",   "post-Sasarame slot"),
    ("U-NA-RU-KA-NA-SI",   "THEONYM",   "variant"),
    ("U-NA-KA-NA-TI",      "THEONYM",   "Palaikastro variant"),
    ("U-NA-RU-KA-JA-SI",   "THEONYM",   "PKZa12 variant"),
    ("SI-RU-TE",           "THEONYM",   "final-slot ritual term"),
    # TOPONYM (8)
    ("I-DA",               "TOPONYM",   "Mt Ida"),
    ("I-DA-A",             "TOPONYM",   "Kophinas variant"),
    ("I-DA-MI",            "TOPONYM",   "Syme variant"),
    ("SE-TO-I-JA",         "TOPONYM",   "Prassa toponym"),
    ("KU-PA-NU",           "TOPONYM",   "recurring toponym"),
    ("KU-NI-SU",           "TOPONYM",   "Knossos candidate"),
    ("PA-I-TO",            "TOPONYM",   "Phaistos"),
    ("TU-RU-SA",           "TOPONYM",   "Kophinas toponym"),
    # CULT_VERB (9)
    ("DA-WA",              "CULT_VERB", "verbal stem DA-WA"),
    ("DU-WA-TO",           "CULT_VERB", "verbal slot DU-WA-TO"),
    ("DI-DI-KA-SE",        "CULT_VERB", "verbal form DI-DI-KA-SE"),
    ("RI-QE-TI",           "CULT_VERB", "verbal stem RI-QE-TI"),
    ("WI-TE-JA-MU",        "CULT_VERB", "verbal slot WI-TE-JA-MU"),
    ("U-QE-TI",            "CULT_VERB", "verbal slot U-QE-TI"),
    ("PI-TE-RI",           "CULT_VERB", "verbal slot PI-TE-RI"),
    ("A-KO-A-NE",          "CULT_VERB", "slot A-KO-A-NE"),
    ("JA-PA-QA",           "CULT_VERB", "slot JA-PA-QA"),
    # APPELL (11)
    ("DU-PU2-RE",          "APPELL",    "epithet DU-PU2-RE"),
    ("PA3-NI-WI",          "APPELL",    "epithet PA3-NI-WI"),
    ("O-SU-QA-RE",         "APPELL",    "epithet O-SU-QA-RE"),
    ("RI-SU-MA",           "APPELL",    "epithet RI-SU-MA"),
    ("KA-PO-RU",           "APPELL",    "epithet KA-PO-RU"),
    ("PA-TA-DA-DU-PU2-RE", "APPELL",    "compound epithet"),
    ("RU-DI",              "APPELL",    "Zakros final-slot"),
    ("TI-TI-KU",           "APPELL",    "Zakros final-slot"),
    ("A-RE-PI-RE-NA",      "APPELL",    "Zakros compound"),
    ("PI-PI-NA",           "APPELL",    "vocative-style"),
    ("DI-RI-NA",           "APPELL",    "root DI-RI-NA"),
]
assert len(LIBATION) == 51, f"expected 51, got {len(LIBATION)}"


# =====================================================================
# 3.  CYCLADIC CULT INVENTORY (R298 NEW)
# =====================================================================
# Cult-vocabulary specifically attested in Cycladic Bronze Age contexts
# (archaeological + cult-tradition).  We tag with role:
#   THEONYM     (Cyclades-attested divine name)
#   CULT_MTN    (Cycladic sacred mountain)
#   CULT_NOUN   (Cyclades-specific cult object / motif)
#   FUNERARY    (Cycladic funerary-cult vocabulary, esp. figurines)
#   CULT_PLACE  (Cycladic sanctuary / cult site placename)
#   FRESCO      (Theran fresco-attested cult motif)
#   POTTERY     (Cycladic ritual-pottery type)
#   EPITHET     (Aegean / Cycladic-attested divine epithet)
#
# IMPORTANT: this is the CULT subset specifically, distinct from the
# generic Cycladic placename inventory used in R281 / R283.
#
# Each entry: (form, role, gloss, source).
CYCLADIC_CULT: List[Tuple[str, str, str, str]] = [
    # --------------------------------------------------------------
    # THEONYMS specifically attested at Cycladic sites
    # --------------------------------------------------------------
    # Delos cult (Apollo + pre-Apollonian Delios + Asteria sister myth):
    ("Delios",       "THEONYM",  "Pre-Apollonian male Delian deity",     "EDG; Hesy"),
    ("Delia",        "THEONYM",  "Delian goddess (sister of Delios)",    "EDG; Hesy"),
    ("Asteria",      "THEONYM",  "Pre-Apollonian Delos goddess",         "EDG; Bur85"),
    ("Anios",        "THEONYM",  "Pre-Apollonian Delian priest/deity",   "EDG; LSJ"),
    ("Brizo",        "THEONYM",  "Delian dream-goddess",                  "EDG; Hesy"),
    # Naxos / Paros mother-goddess cult (with Pre-Greek depth):
    ("Ariadne",      "THEONYM",  "Naxian fertility-goddess (cult Naxos)","EDG; Bur85"),
    ("Aridela",      "THEONYM",  "Cretan-Cycladic Ariadne epithet",      "Hesy"),
    ("Pasiphae",     "THEONYM",  "Cretan-Cycladic shining-goddess",       "Bur85"),
    ("Hekate",       "THEONYM",  "Aegean-Anatolian; cult at Naxos/Aegina","Bur85; LSJ"),
    # Eileithyia: childbirth-goddess with Cycladic BA depth at Delos:
    ("Eileithyia",   "THEONYM",  "childbirth-goddess (Delos, Amnisos)",   "Bur85; LSJ"),
    ("Eleuthia",     "THEONYM",  "Eileithyia variant (LinB e-re-u-ti-ja)","VC72; DMic"),
    ("Eleuthyia",    "THEONYM",  "Eileithyia variant",                    "EDG"),
    # Cycladic Bronze Age mother-goddess (figurine deity, name lost):
    ("Pelagia",      "THEONYM",  "Aegean sea-goddess (Cyc-attested)",     "EDG; Hesy"),
    ("Hagia",        "THEONYM",  "general Aegean cult-epithet",           "LSJ"),
    ("Sotira",       "THEONYM",  "saviour-goddess (Naxos/Paros)",         "Bur85"),
    # Theran cult (LBA Akrotiri frescoes):
    ("Theraia",      "THEONYM",  "Theran sun-goddess (later Thera cult)", "Doum83"),
    ("Aspra",        "THEONYM",  "Pre-Greek Theran 'White' goddess",      "Doum10"),
    # Pelasgian theonyms attested at Cycladic sites:
    ("Pelasgia",     "THEONYM",  "Pelasgian Hera-equivalent (Argos/Cyc)", "Bur85"),
    ("Larissa",      "THEONYM",  "Pelasgian goddess (Larissa cult)",      "EDG"),

    # --------------------------------------------------------------
    # CULT MOUNTAINS / SACRED HEIGHTS (Cycladic)
    # --------------------------------------------------------------
    ("Kynthos",      "CULT_MTN", "Mt Kynthos (Delos cult-mountain)",      "EDG"),
    ("Kynthia",      "CULT_MTN", "Mt-Kynthos epithet (Artemis Kynthia)",  "LSJ"),
    ("Zas",          "CULT_MTN", "Mt Zas / Mt Zeus (Naxos)",              "EDG"),
    ("Zeas",         "CULT_MTN", "Zas variant",                            "EDG"),
    ("Profitis",     "CULT_MTN", "Mt Profitis Ilias (Thera; later)",      "Doum83"),
    ("Marpessa",     "CULT_MTN", "Mt Marpessa (Paros marble cult)",       "EDG"),
    ("Kounados",     "CULT_MTN", "Mt Kounados (Paros cult)",              "EDG"),
    ("Elias",        "CULT_MTN", "Mt Profitis Ilias (Naxos peak)",        "EDG"),

    # --------------------------------------------------------------
    # CYCLADIC CULT PLACES / SANCTUARIES (Bronze Age)
    # --------------------------------------------------------------
    ("Kavos",        "CULT_PLACE","Kavos (Keros EC sanctuary, broken figs)","Mart17"),
    ("Daskaleio",    "CULT_PLACE","Dhaskalio (Keros sanctuary islet)",     "Ren19"),
    ("Akrotiri",     "CULT_PLACE","Akrotiri (Thera LBA cult town)",        "Doum83"),
    ("Phylakopi",    "CULT_PLACE","Phylakopi III shrine (Melos LBA)",      "Ren72"),
    ("Karthaia",     "CULT_PLACE","Karthaia (Keos Apollo sanctuary)",      "EDG"),
    ("Ayia",         "CULT_PLACE","Ayia Irini cult (Keos LBA)",            "EDG"),

    # --------------------------------------------------------------
    # CYCLADIC FUNERARY VOCABULARY (folded-arm figurine cult)
    # --------------------------------------------------------------
    ("Spedos",       "FUNERARY", "Spedos folded-arm figurine type",        "Mart17"),
    ("Dokathismata", "FUNERARY", "Dokathismata folded-arm variant",        "Mart17"),
    ("Chalandriani", "FUNERARY", "Chalandriani figurine variant (Syros)",  "Mart17"),
    ("Kapsala",      "FUNERARY", "Kapsala folded-arm variant",             "Mart17"),
    ("Koumasa",      "FUNERARY", "Koumasa figurine (Cyc-Cretan)",          "Mart17"),
    ("Plastiras",    "FUNERARY", "Plastiras figurine type (Paros)",        "Mart17"),
    ("Louros",       "FUNERARY", "Louros pre-canonical figurine type",     "Mart17"),

    # --------------------------------------------------------------
    # CYCLADIC RITUAL POTTERY (frying-pan, kernos, etc.)
    # --------------------------------------------------------------
    ("teganon",      "POTTERY",  "frying-pan (EC distinctive ritual)",     "Ren72"),
    ("kernos",       "POTTERY",  "Cycladic offering-vessel (kernos)",      "EDG; Sher18"),
    ("kantharos",    "POTTERY",  "EC kantharos cup (ritual)",              "EDG"),
    ("askos",        "POTTERY",  "askos (Pre-Greek; Cyc-attested)",        "EDG"),
    ("rhyton",       "POTTERY",  "rhyton (Cyc-Cretan cult-vessel)",        "EDG"),

    # --------------------------------------------------------------
    # THERAN FRESCO CULT MOTIFS (Akrotiri, c. LM IA)
    # --------------------------------------------------------------
    ("krinos",       "FRESCO",   "lily (Theran fresco cult-emblem)",       "Doum10"),
    ("papyros",      "FRESCO",   "papyrus (Theran fresco)",                "Doum10"),
    ("krokos",       "FRESCO",   "crocus / saffron (Theran fresco)",       "Doum10; Sher18"),
    ("delphis",      "FRESCO",   "dolphin (Theran fresco)",                "Doum10"),
    ("antilope",     "FRESCO",   "antelope (Theran fresco)",               "Doum10"),
    ("xoanon",       "FRESCO",   "wooden cult image (Cyc-attested)",       "EDG"),

    # --------------------------------------------------------------
    # AEGEAN / CYCLADIC EPITHETS (used in Cycladic-attested cult)
    # --------------------------------------------------------------
    ("Pythoeis",     "EPITHET",  "Pythoeis Apollo (Cycl-Delos)",           "LSJ"),
    ("Hyperborean",  "EPITHET",  "Apollo Hyperborean (Cyc-Delos)",         "Bur85"),
    ("Pythia",       "EPITHET",  "Pythian cult-epithet",                   "LSJ"),
    ("Wanassa",      "EPITHET",  "Aegean 'Lady' (Cyc & Crete)",            "Hesy; DMic"),
    ("Potnia",       "EPITHET",  "Aegean 'Lady-Mistress' (Cyc & Crete)",   "VC72; DMic"),

    # --------------------------------------------------------------
    # CYCLADIC CULT-NOUNS (bull-horns of consecration; obsidian)
    # --------------------------------------------------------------
    ("keras",        "CULT_NOUN","horn / horns-of-consecration",           "EDG; Bur85"),
    ("petros",       "CULT_NOUN","cult-stone (Aegean bull-cult)",          "EDG"),
    ("baitulos",     "CULT_NOUN","stone-fetish (Aegean cult-object)",      "EDG"),
    ("obsidios",     "CULT_NOUN","obsidian (Melian; cult-blade material)", "EDG"),
    ("pirsouli",     "CULT_NOUN","spiral cult-motif (Akrotiri fresco)",    "Doum10"),
]
CYC_INV: List[str] = [f for f, _, _, _ in CYCLADIC_CULT]
CYC_ROLE: Dict[str, str] = {f: r for f, r, _, _ in CYCLADIC_CULT}
CYC_GLOSS: Dict[str, str] = {f: g for f, _, g, _ in CYCLADIC_CULT}


# =====================================================================
# 4.  MAINLAND-GREEK CULT INVENTORY (Mycenaean LinB cult; comparator 1)
# =====================================================================
# Sources: VC72 + DMic + Pylos Tn + Knossos Fp / Gg / V.  Lifted from R290.
MAINLAND_CULT: List[Tuple[str, str, str, str]] = [
    # THEONYMS
    ("po-ti-ni-ja",  "THEONYM", "Potnia 'Lady' (KN Gg 705)",         "VC72; DMic II 152"),
    ("po-se-da-o",   "THEONYM", "Poseidon (PY Tn 316; KN)",          "VC72; DMic II 145"),
    ("di-we",        "THEONYM", "Zeus (dat.)",                       "VC72; DMic I 177"),
    ("di-wi-jo",     "THEONYM", "Zeus-of-",                          "DMic I 181"),
    ("di-ka-ta-jo",  "THEONYM", "Diktaios (Diktaian Zeus)",          "DMic I 178"),
    ("di-ku-ta",     "THEONYM", "Dikta",                              "DMic I 178"),
    ("e-ra",         "THEONYM", "Hera (PY An 1281)",                  "VC72; DMic I 235"),
    ("a-ta-na",      "THEONYM", "Athana / Athene",                    "VC72; DMic I 116"),
    ("e-nu-wa-ri-jo","THEONYM", "Enualios (KN V 52)",                 "DMic I 230"),
    ("pa-ja-wo-ne",  "THEONYM", "Paeon / Paiawon",                    "DMic II 65"),
    ("di-wo-nu-so",  "THEONYM", "Dionysos (PY Xa, Xb)",               "VC72; DMic I 188"),
    ("a-pa-i-ti-jo", "THEONYM", "Hephaistos cult-name",               "DMic I 90"),
    ("e-ri-nu",      "THEONYM", "Erinys (KN Fp 1)",                   "DMic I 245"),
    ("e-re-u-ti-ja", "THEONYM", "Eleithyia (PY Un 6)",                "VC72; DMic I 244"),
    ("Zeus",         "THEONYM", "Greek Zeus (Olympian)",              "Bur85"),
    ("Apollo",       "THEONYM", "Greek Apollo (later mainland)",      "Bur85"),
    ("Demeter",      "THEONYM", "Greek Demeter (Olympian)",           "Bur85"),
    ("Artemis",      "THEONYM", "Greek Artemis (Olympian)",           "Bur85"),
    # CULT NOUNS / VERBS
    ("i-je-re-u",    "CULT_NOUN","priest",                             "VC72; DMic I 282"),
    ("i-je-re-ja",   "CULT_NOUN","priestess",                          "VC72; DMic I 282"),
    ("ka-ra-wi-po-ro","CULT_NOUN","key-bearer (Cretan klawiphoros)",   "VC72; DMic I 327"),
    ("te-o-jo",      "CULT_NOUN","of-the-god",                         "VC72; DMic II 336"),
    ("te-o-i",       "CULT_NOUN","to-the-gods",                        "VC72; DMic II 336"),
    ("e-u-ke-to",    "CULT_VERB","prays / vows",                       "DMic I 263"),
    ("wo-i-ko-de",   "CULT_NOUN","to-the-god's-house",                 "VC72; DMic II 444"),
    ("qo-u-ko-ro",   "CULT_NOUN","cult cowherd",                       "VC72; DMic II 224"),
    ("ka-ra-e-ri-jo","CULT_NOUN","month-name / festival",              "DMic I 322"),
    ("ko-ma-we",     "CULT_NOUN","cult Komawes",                       "DMic I 379"),
    ("hieron",       "CULT_NOUN","Gk hieron 'sanctuary'",              "LSJ"),
    ("naos",         "CULT_NOUN","temple",                              "LSJ; EDG"),
    ("bomos",        "CULT_NOUN","altar (Gk bomos)",                   "LSJ; EDG"),
    ("thusia",       "CULT_NOUN","sacrifice (Gk thusia)",              "LSJ"),
    ("spondai",      "CULT_NOUN","libations (Gk spondai)",             "LSJ"),
    ("euche",        "CULT_NOUN","prayer (Gk euche)",                  "LSJ"),
    # ADMIN/OFFICE (Mycenaean cult-related)
    ("wa-na-ka",     "ROYAL",   "wanax / king (PY Tn 316)",            "VC72; DMic II 414"),
    ("ra-wa-ke-ta",  "ROYAL",   "laagetas (PY Tn 316)",                "VC72; DMic II 195"),
    # MAINLAND TOPONYMS (cult sites, Mycenaean palatial)
    ("Mycenae",      "TOPONYM", "Mycenae (capital)",                    "VC72"),
    ("Pylos",        "TOPONYM", "Pylos (palace)",                       "VC72"),
    ("Tiryns",       "TOPONYM", "Tiryns (citadel)",                     "EDG"),
    ("Thebes",       "TOPONYM", "Thebes (Boiotian)",                    "VC72"),
    ("Eleusis",      "TOPONYM", "Eleusis (Demeter cult)",               "Bur85"),
    ("Olympia",      "TOPONYM", "Olympia (Zeus cult)",                  "Bur85"),
    ("Delphi",       "TOPONYM", "Delphi (later Apollo cult)",           "Bur85"),
    # MAINLAND EPITHETS (Olympian)
    ("Olympios",     "EPITHET", "Olympian (Zeus epithet)",              "LSJ"),
    ("Boukolos",     "EPITHET", "cowherd-epithet",                       "LSJ"),
    ("Pylios",       "EPITHET", "Pylian epithet (Poseidon)",            "LSJ"),
    ("Argeiphontes", "EPITHET", "Argus-slayer (Hermes)",                "LSJ"),
]
MAIN_INV: List[str] = [f for f, _, _, _ in MAINLAND_CULT]
MAIN_ROLE: Dict[str, str] = {f: r for f, r, _, _ in MAINLAND_CULT}


# =====================================================================
# 5.  ANATOLIAN-IE CULT INVENTORY  (Hittite + Luwian + Hattic, comparator 2)
# =====================================================================
# Lifted/blended from R263 (Hattic + Luwic cult lexica).  We include
# THEONYM, CULT_NOUN, CULT_VERB, TOPONYM, ROYAL, EPITHET.
ANATOLIAN_CULT: List[Tuple[str, str, str, str]] = [
    # HATTIC THEONYMS (Soysal 2004, Klinger 1996)
    ("Eshtan",       "THEONYM",     "sun-god (m.)",              "Soy04"),
    ("Wurushemu",    "THEONYM",     "sun-goddess of Arinna",     "Soy04"),
    ("Taru",         "THEONYM",     "storm-god",                  "Soy04"),
    ("Kashku",       "THEONYM",     "moon-god",                   "Soy04"),
    ("Telipinu",     "THEONYM",     "vegetation-god",             "Soy04"),
    ("Halmashuit",   "THEONYM",     "throne-goddess",             "Soy04"),
    ("Hashshushar",  "THEONYM",     "mother-goddess",             "Soy04"),
    ("Kataha",       "THEONYM",     "queen-goddess of Ankuwa",    "Soy04"),
    ("Inara",        "THEONYM",     "tutelary goddess",           "Soy04"),
    ("Mezzulla",     "THEONYM",     "daughter sun-goddess",       "Soy04"),
    ("Hilashshi",    "THEONYM",     "courtyard-god",              "Soy04"),
    ("Tasimmet",     "THEONYM",     "weather-deity",              "Soy04"),
    ("Shulinkatte",  "THEONYM",     "war-god",                    "Soy04"),
    ("Hapantali",    "THEONYM",     "shepherd-goddess",           "Soy04"),
    ("Hannahanna",   "THEONYM",     "grandmother-goddess",        "Soy04"),
    ("Lelwani",      "THEONYM",     "Underworld deity",           "Soy04"),
    ("Zithariya",    "THEONYM",     "tutelary deity",             "Soy04"),
    ("Pirinkir",     "THEONYM",     "Ishtar-equivalent",          "Soy04"),
    # LUWIC THEONYMS (Mel93, Mel03, Haw00)
    ("Tarhunzas",    "THEONYM",     "storm-god (HLuw.)",          "Haw00"),
    ("Tarhunt",      "THEONYM",     "storm-god (CLuw.)",          "Mel93"),
    ("Runtiyas",     "THEONYM",     "stag-god (HLuw.)",           "Haw00"),
    ("Sanda",        "THEONYM",     "war-god",                    "Mel03"),
    ("Iyamassis",    "THEONYM",     "cult-god",                   "Mel03"),
    ("Karhuhas",     "THEONYM",     "stag-god of Karkemish",      "Haw00"),
    ("Kubaba",       "THEONYM",     "mother-goddess",             "Haw00"),
    ("Apaliunas",    "THEONYM",     "Apollo etymon",              "Mel03"),
    ("Pirwa",        "THEONYM",     "stag-god",                   "Mel03"),
    ("Malis",        "THEONYM",     "fate-goddess",               "Mel03"),
    ("Hipatu",       "THEONYM",     "Luwic Hebat",                "Mel03"),
    ("Sarruma",      "THEONYM",     "mountain-god",               "Mel03"),
    ("Pihassassi",   "THEONYM",     "lightning-storm-god",        "Mel03"),
    ("Maliya",       "THEONYM",     "river-goddess",              "Mel03"),
    # HATTIC CULT NOUNS/VERBS (Soysal 2004)
    ("ahapi",        "CULT_NOUN",   "altar / cult-pit",           "Soy04"),
    ("zappina",      "CULT_NOUN",   "purification basin",         "Soy04"),
    ("takeha",       "CULT_NOUN",   "ritual / cultic act",        "Soy04"),
    ("luliya",       "CULT_NOUN",   "libation water",             "Soy04"),
    ("parsuna",      "CULT_NOUN",   "divine image",               "Soy04"),
    ("tarwana",      "CULT_NOUN",   "votive object",              "Soy04"),
    ("tabarna",      "CULT_NOUN",   "ritual title",                "Soy04"),
    ("hilammar",     "CULT_NOUN",   "vestibule / temple-front",   "Soy04"),
    ("karimna",      "CULT_NOUN",   "temple-room",                "Soy04"),
    ("ishpant",      "CULT_NOUN",   "libation",                   "Soy04"),
    ("teshepi",      "CULT_NOUN",   "cult vessel",                 "Soy04"),
    ("kappi",        "CULT_NOUN",   "small bowl / cup",            "Soy04"),
    ("zinar",        "CULT_NOUN",   "lyre (cult instrument)",      "Soy04"),
    ("huppar",       "CULT_NOUN",   "cult vessel huppar-",         "Soy04"),
    ("nikmant",      "CULT_NOUN",   "offering bread",              "Soy04"),
    ("arinniti",     "CULT_VERB",   "sun-priest verb root",        "Soy04"),
    ("taua",         "CULT_VERB",   "to libate / pour",            "Soy04"),
    ("wahnu",        "CULT_VERB",   "to consecrate",               "Soy04"),
    ("piaski",       "CULT_VERB",   "to give / dedicate",          "Soy04"),
    ("hassu",        "CULT_VERB",   "to consecrate",               "Soy04"),
    # HATTIC TOPONYMS (cult sites)
    ("Hattusa",      "TOPONYM",     "Hattusa capital",             "Soy04"),
    ("Arinna",       "TOPONYM",     "sun-shrine",                  "Soy04"),
    ("Nerik",        "TOPONYM",     "storm-shrine",                "Soy04"),
    ("Ankuwa",       "TOPONYM",     "cult-centre",                  "Soy04"),
    ("Zalpa",        "TOPONYM",     "northern cult-centre",         "Soy04"),
    # LUWIC CULT NOUNS/VERBS (Mel93)
    ("massana",      "CULT_NOUN",   "god",                          "Mel93"),
    ("kuwarsa",      "CULT_NOUN",   "purification",                 "Mel93"),
    ("warwalan",     "CULT_NOUN",   "offering",                     "Mel93"),
    ("uralli",       "CULT_NOUN",   "blessing",                     "Mel93"),
    ("zalla",        "CULT_NOUN",   "cult-image",                   "Mel03"),
    ("tappassi",     "CULT_NOUN",   "cult-vessel / libation-bowl",  "Mel93"),
    ("titansa",      "CULT_NOUN",   "consecration",                 "Mel93"),
    ("malhassa",     "CULT_NOUN",   "cult-bread",                   "Mel93"),
    ("parna",        "CULT_NOUN",   "house / temple",               "Mel93"),
    ("piha",         "CULT_NOUN",   "splendour / lightning-cult",   "Mel93"),
    ("luwa",         "CULT_NOUN",   "purification-water",            "Mel93"),
    ("nakkussi",     "CULT_NOUN",   "scapegoat",                    "Mel93"),
    ("upati",        "CULT_NOUN",   "cult-land",                    "Mel93"),
    ("piya",         "CULT_VERB",   "to give / dedicate",           "Mel93"),
    ("uppa",         "CULT_VERB",   "to send up (offer)",           "Mel93"),
    ("dupi",         "CULT_VERB",   "to libate / strike",           "Mel93"),
    # LUWIC TOPONYMS
    ("Wilusa",       "TOPONYM",     "Troy / Ilion",                  "Mel03"),
    ("Apasa",        "TOPONYM",     "Ephesos",                       "Mel03"),
    ("Lukka",        "TOPONYM",     "Lycia",                         "Mel03"),
    ("Tarhuntassa",  "TOPONYM",     "Luwic capital",                 "Mel03"),
    # ROYAL / EPITHET
    ("labarna",      "ROYAL",       "great king",                    "Soy04"),
    ("tawananna",    "ROYAL",       "queen consort",                 "Soy04"),
    ("hantawat",     "ROYAL",       "king (Luwian)",                 "Mel93"),
    ("kuna",         "ROYAL",       "ruler",                          "Mel93"),
    ("nakkis",       "EPITHET",     "heavy / honoured",              "Mel93"),
    ("pihammas",     "EPITHET",     "splendid",                      "Mel93"),
    ("muwattalli",   "EPITHET",     "strongest (royal)",             "Mel93"),
    ("sarli",        "EPITHET",     "high / lofty",                  "Mel93"),
]
ANAT_INV: List[str] = [f for f, _, _, _ in ANATOLIAN_CULT]
ANAT_ROLE: Dict[str, str] = {f: r for f, r, _, _ in ANATOLIAN_CULT}


# =====================================================================
# 6.  MATCHING ENGINE
# =====================================================================
def best_match(token: str, inv: List[str],
               min_len: int = MIN_SKEL_LEN) -> Tuple[str, str, str, str]:
    """Return (best_form, best_skel, best_kind, label)."""
    sk_t = skeleton(token)
    if not sk_t:
        return ("", "", "NONE", "NONE")
    best_kind = "NONE"
    best_pri = 0
    best_form = ""
    best_skel = ""
    for c in inv:
        sk_c = skeleton(c)
        if not sk_c:
            continue
        kind = classify_symmetric(sk_t, sk_c, min_len=min_len)
        pri = priority(kind)
        if pri > best_pri:
            best_pri = pri
            best_kind = kind
            best_form = c
            best_skel = sk_c
            if kind == "DIRECT":
                break
    return (best_form, best_skel, best_kind, label_from_kind(best_kind))


def aggregate(rows: List[dict]) -> dict:
    n = len(rows)
    strict = sum(1 for r in rows if r["label"] == "STRICT")
    partial = sum(1 for r in rows if r["label"] == "PARTIAL")
    none_n = n - strict - partial
    return {
        "N":       n,
        "strict":  strict,
        "partial": partial,
        "none":    none_n,
        "strict_rate":  strict / n if n else 0.0,
        "lenient_rate": (strict + partial) / n if n else 0.0,
    }


# =====================================================================
# 7.  STATISTICS (stdlib, lifted from R273)
# =====================================================================
def chisq_2x2_yates(a, b, c, d) -> Tuple[float, float]:
    n = a + b + c + d
    if n == 0:
        return 0.0, 1.0
    row1 = a + b; row2 = c + d
    col1 = a + c; col2 = b + d
    expected = [row1*col1/n, row1*col2/n, row2*col1/n, row2*col2/n]
    observed = [a, b, c, d]
    chi2 = 0.0
    for o, ex in zip(observed, expected):
        if ex > 0:
            chi2 += (max(0.0, abs(o - ex) - 0.5) ** 2) / ex
    if chi2 == 0:
        return 0.0, 1.0
    dof = 1
    x = chi2 / dof
    h = 2.0 / (9.0 * dof)
    z = (x ** (1.0/3.0) - (1.0 - h)) / math.sqrt(h)
    p = 0.5 * math.erfc(z / math.sqrt(2.0))
    return chi2, p


def fisher_exact_2x2(a, b, c, d) -> float:
    n = a + b + c + d
    if n == 0:
        return 1.0
    r1 = a + b; r2 = c + d
    c1 = a + c; c2 = b + d
    if r1 == 0 or r2 == 0 or c1 == 0 or c2 == 0:
        return 1.0

    def log_choose(nn, kk):
        if kk < 0 or kk > nn:
            return float("-inf")
        return (math.lgamma(nn+1) - math.lgamma(kk+1)
                - math.lgamma(nn-kk+1))

    def log_prob(a_):
        b_ = r1 - a_
        c_ = c1 - a_
        d_ = r2 - c_
        if a_ < 0 or b_ < 0 or c_ < 0 or d_ < 0:
            return float("-inf")
        return (log_choose(r1, a_) + log_choose(r2, c_)
                - log_choose(n, c1))

    lp_obs = log_prob(a)
    lo = max(0, c1 - r2)
    hi = min(c1, r1)
    p_sum = 0.0
    for a_ in range(lo, hi + 1):
        lp = log_prob(a_)
        if lp <= lp_obs + 1e-12:
            p_sum += math.exp(lp)
    return min(1.0, p_sum)


# =====================================================================
# 8.  BAYESIAN UPDATE (small heuristic refresh on top of R292 / R286)
# =====================================================================
# R292 posteriors at L1 / L2:
L1_R292 = {
    "H_AEG_CYCLADIC":      0.3203,
    "H_AEG_LOCAL_NON_CYC": 0.2192,
    "H_TYR_AEGEAN":        0.1578,
    "H_TYR_ITALIC":        0.1078,
    "H_TYR_OTHER":         0.1001,
    "H_STEPPE":            0.0948,
}
L2_R292 = {
    "H_ANATOLIAN_IE":      0.4036,
    "H_HATTIC":            0.2852,
    "H_LUWIC":             0.1997,
    "H_TYRSENIAN":         0.0575,
    "H_AEGEAN_NEOLITHIC":  0.0437,
    "H_OTHER":             0.0082,
    "H_HURRIAN":           0.0022,
}


def _normalise(d: dict) -> dict:
    s = sum(d.values())
    return {k: (v/s if s > 0 else v) for k, v in d.items()}


def bayes_update_L2(cyc_strict: float, anat_strict: float,
                    main_strict: float) -> Tuple[dict, dict, str]:
    """Apply R298 LR update to L2 row.

    Decision rule for LR magnitude:
      - If Cycladic-cult STRICT rate >= Anatolian-IE STRICT + 0.10:
          STRONG SIGNAL.  LR = 1.50 toward H_AEGEAN_NEOLITHIC
          (the only L2 row that captures a non-Anatolian Aegean
          substrate); H_ANATOLIAN_IE *= 0.85.
      - Elif Cycladic-cult STRICT rate >= Anatolian-IE STRICT:
          MILD SIGNAL.  LR = 1.20 / 0.95.
      - Elif Cycladic-cult STRICT > Mainland STRICT (but < Anatolian):
          AEGEAN-SPECIFIC (not preferentially Cycladic over Anatolian).
          LR = 1.10 toward H_AEGEAN_NEOLITHIC.
      - Else:  NO SIGNAL.  LRs = 1.0.

    Plus a SECONDARY rule (always applied):
      - If Cycladic-cult < Mainland and < Anatolian: the libation
        register is closer to the established controls than to the
        Cycladic-cult constructed inventory; LR = 0.85 toward
        H_AEGEAN_NEOLITHIC (mild against, since our Cycladic
        inventory is constructed).
    """
    if cyc_strict >= anat_strict + 0.10:
        lr_aeg_neo, lr_anat = 1.50, 0.85
        verdict = "STRONG_CYCLADIC_CULT"
    elif cyc_strict >= anat_strict:
        lr_aeg_neo, lr_anat = 1.20, 0.95
        verdict = "MILD_CYCLADIC_CULT"
    elif cyc_strict > main_strict:
        lr_aeg_neo, lr_anat = 1.10, 1.00
        verdict = "AEGEAN_BUT_NOT_PREF_CYCLADIC"
    elif cyc_strict < main_strict and cyc_strict < anat_strict:
        lr_aeg_neo, lr_anat = 0.85, 1.05
        verdict = "NO_CYCLADIC_CULT_SIGNAL"
    else:
        lr_aeg_neo, lr_anat = 1.00, 1.00
        verdict = "INDETERMINATE"

    L2_post = dict(L2_R292)
    L2_post["H_AEGEAN_NEOLITHIC"] *= lr_aeg_neo
    L2_post["H_ANATOLIAN_IE"]      *= lr_anat
    # H_HATTIC and H_LUWIC are sub-buckets of Anatolian; scale similarly
    L2_post["H_HATTIC"]            *= lr_anat
    L2_post["H_LUWIC"]             *= lr_anat
    L2_post = _normalise(L2_post)
    lrs = {"H_AEGEAN_NEOLITHIC": lr_aeg_neo,
           "H_ANATOLIAN_IE": lr_anat,
           "H_HATTIC": lr_anat, "H_LUWIC": lr_anat}
    return L2_post, lrs, verdict


def bayes_update_L1(cyc_strict: float, anat_strict: float,
                    main_strict: float) -> Tuple[dict, dict, str]:
    """L1 update.  H_AEG_CYCLADIC is the relevant target."""
    # Same decision rule, but applied to L1 H_AEG_CYCLADIC.
    if cyc_strict >= anat_strict + 0.10:
        lr_cyc, lr_tyr = 1.40, 0.90
        v = "STRONG_CYCLADIC_CULT"
    elif cyc_strict >= anat_strict:
        lr_cyc, lr_tyr = 1.15, 0.95
        v = "MILD_CYCLADIC_CULT"
    elif cyc_strict > main_strict:
        lr_cyc, lr_tyr = 1.05, 1.00
        v = "AEGEAN_BUT_NOT_PREF_CYCLADIC"
    elif cyc_strict < main_strict and cyc_strict < anat_strict:
        lr_cyc, lr_tyr = 0.90, 1.05
        v = "NO_CYCLADIC_CULT_SIGNAL"
    else:
        lr_cyc, lr_tyr = 1.0, 1.0
        v = "INDETERMINATE"
    L1_post = dict(L1_R292)
    L1_post["H_AEG_CYCLADIC"]      *= lr_cyc
    L1_post["H_AEG_LOCAL_NON_CYC"] *= (1.0 + 0.5 * (lr_cyc - 1.0))  # half-boost
    L1_post["H_TYR_AEGEAN"]        *= lr_tyr
    L1_post["H_TYR_ITALIC"]        *= lr_tyr
    L1_post["H_TYR_OTHER"]         *= lr_tyr
    L1_post = _normalise(L1_post)
    lrs = {"H_AEG_CYCLADIC": lr_cyc,
           "H_TYR_AEGEAN": lr_tyr,
           "H_AEG_LOCAL_NON_CYC": 1.0 + 0.5*(lr_cyc - 1.0)}
    return L1_post, lrs, v


# =====================================================================
# 9.  MAIN  (build the report)
# =====================================================================
def fmt_pct(x: float) -> str:
    return f"{100*x:5.1f}%"


def run_against(inv: List[str]) -> Tuple[List[dict], Dict[str, dict]]:
    """Score every LinA libation token against `inv`."""
    rows: List[dict] = []
    per_domain: Dict[str, List[dict]] = {}
    for tok, dom, gloss in LIBATION:
        bf, bs, kind, label = best_match(tok, inv)
        row = {
            "token": tok, "domain": dom, "gloss": gloss,
            "skel": skeleton(tok),
            "best_form": bf, "best_skel": bs,
            "kind": kind, "label": label,
        }
        rows.append(row)
        per_domain.setdefault(dom, []).append(row)
    agg = {dom: aggregate(rs) for dom, rs in per_domain.items()}
    return rows, agg


def build_report() -> str:
    lines: List[str] = []
    w = lines.append
    bar = "=" * 78

    # ---- A. Build inventories ----
    cyc_rows, cyc_per_dom = run_against(CYC_INV)
    main_rows, main_per_dom = run_against(MAIN_INV)
    anat_rows, anat_per_dom = run_against(ANAT_INV)

    cyc_agg  = aggregate(cyc_rows)
    main_agg = aggregate(main_rows)
    anat_agg = aggregate(anat_rows)

    # ---- B. Header ----
    w(bar)
    w("R298 -- CYCLADIC-AEGEAN CULT TRADITION CONNECTION TO LinA LIBATION")
    w(bar)
    w("")
    w("Question:")
    w("  Does the LinA LIBATION register (R257, 51 tokens) preferentially")
    w("  match CYCLADIC-AEGEAN cult-tradition vocabulary, as opposed to")
    w("  mainland-Greek (Mycenaean) cult or Anatolian-IE (Hattic+Luwic) cult?")
    w("")
    w("Inventories:")
    w(f"  Cycladic-cult (constructed)    : {len(CYC_INV):>3d} tokens")
    w(f"  Mainland-Greek cult (Myc LinB) : {len(MAIN_INV):>3d} tokens (control 1)")
    w(f"  Anatolian-IE cult (Hat+Luw)    : {len(ANAT_INV):>3d} tokens (control 2)")
    w(f"  LinA libation register (R257)  : {len(LIBATION):>3d} tokens")
    w("")
    w("Matcher:  R273 symmetric (min_skel_len=3 on BOTH sides) per task brief.")
    w("STRICT  = DIRECT/INFIX/INFIX-REV;  PARTIAL = others;  NONE = no signal.")
    w("")

    # ---- C. Cycladic-cult inventory by role ----
    w(bar)
    w("CYCLADIC-CULT INVENTORY  (constructed; R298 NEW)")
    w(bar)
    w("")
    by_role: Dict[str, List[Tuple[str, str, str, str]]] = {}
    for entry in CYCLADIC_CULT:
        by_role.setdefault(entry[1], []).append(entry)
    for role, items in by_role.items():
        w(f"  -- {role}  (N = {len(items)}) --")
        for f, r, gloss, source in items:
            sk = skeleton(f)
            w(f"    {f:<16s} skel={sk:<6s}  {gloss:<48s}  [{source}]")
        w("")

    # ---- D. Overall match rates ----
    w(bar)
    w("OVERALL MATCH RATES  (LinA libation vs each inventory)")
    w(bar)
    w("")
    w(f"  {'inventory':<24s}  {'N':>3s}  "
      f"{'STRICT':>7s} {'PARTIAL':>8s} {'NONE':>5s}  "
      f"{'strict_rate':>12s}  {'lenient_rate':>13s}")
    w("  " + "-" * 76)
    for name, agg in (
        ("Cycladic-cult",        cyc_agg),
        ("Mainland-Greek-cult",  main_agg),
        ("Anatolian-IE-cult",    anat_agg),
    ):
        w(f"  {name:<24s}  {agg['N']:>3d}  "
          f"{agg['strict']:>7d} {agg['partial']:>8d} {agg['none']:>5d}  "
          f"{fmt_pct(agg['strict_rate']):>12s}  {fmt_pct(agg['lenient_rate']):>13s}")
    w("")

    # ---- E. Per-domain breakdown ----
    w(bar)
    w("PER-DOMAIN BREAKDOWN  (STRICT match rate)")
    w(bar)
    w("")
    DOMAINS = ["HEADER", "THEONYM", "TOPONYM", "CULT_VERB", "APPELL"]
    w(f"  {'domain':<10s} {'N':>3s} | "
      f"{'CYC strict':>11s}  {'MAIN strict':>12s}  {'ANAT strict':>12s}")
    w("  " + "-" * 60)
    for dom in DOMAINS:
        n = sum(1 for _, d, _ in LIBATION if d == dom)
        c = cyc_per_dom.get(dom, {"strict_rate": 0, "N": 0})
        m = main_per_dom.get(dom, {"strict_rate": 0, "N": 0})
        a = anat_per_dom.get(dom, {"strict_rate": 0, "N": 0})
        w(f"  {dom:<10s} {n:>3d} | "
          f"{fmt_pct(c['strict_rate']):>11s}  "
          f"{fmt_pct(m['strict_rate']):>12s}  "
          f"{fmt_pct(a['strict_rate']):>12s}")
    w("")

    w(f"  {'domain':<10s} {'N':>3s} | "
      f"{'CYC lenient':>12s}  {'MAIN lenient':>13s}  {'ANAT lenient':>13s}")
    w("  " + "-" * 60)
    for dom in DOMAINS:
        n = sum(1 for _, d, _ in LIBATION if d == dom)
        c = cyc_per_dom.get(dom, {"lenient_rate": 0})
        m = main_per_dom.get(dom, {"lenient_rate": 0})
        a = anat_per_dom.get(dom, {"lenient_rate": 0})
        w(f"  {dom:<10s} {n:>3d} | "
          f"{fmt_pct(c['lenient_rate']):>12s}  "
          f"{fmt_pct(m['lenient_rate']):>13s}  "
          f"{fmt_pct(a['lenient_rate']):>13s}")
    w("")

    # ---- F. Pairwise tests ----
    w(bar)
    w("PAIRWISE STATISTICAL TESTS  (STRICT match rate, 2x2)")
    w(bar)
    w("")
    cs, cn = cyc_agg["strict"], cyc_agg["N"] - cyc_agg["strict"]
    ms, mn = main_agg["strict"], main_agg["N"] - main_agg["strict"]
    asx, an = anat_agg["strict"], anat_agg["N"] - anat_agg["strict"]
    # CYC vs MAIN
    chi2_cm, p_cm = chisq_2x2_yates(cs, cn, ms, mn)
    pf_cm = fisher_exact_2x2(cs, cn, ms, mn)
    w("  CYC vs MAINLAND-GREEK (STRICT):")
    w(f"    CYC strict  = {cyc_agg['strict']}/{cyc_agg['N']} "
      f"({fmt_pct(cyc_agg['strict_rate'])})")
    w(f"    MAIN strict = {main_agg['strict']}/{main_agg['N']} "
      f"({fmt_pct(main_agg['strict_rate'])})")
    w(f"    delta (CYC - MAIN) = "
      f"{100*(cyc_agg['strict_rate'] - main_agg['strict_rate']):+6.1f} pp")
    w(f"    chi^2 Yates = {chi2_cm:7.3f}  p = {p_cm:.4g}")
    w(f"    Fisher exact      p = {pf_cm:.4g}")
    w("")
    # CYC vs ANAT
    chi2_ca, p_ca = chisq_2x2_yates(cs, cn, asx, an)
    pf_ca = fisher_exact_2x2(cs, cn, asx, an)
    w("  CYC vs ANATOLIAN-IE (STRICT):")
    w(f"    CYC strict  = {cyc_agg['strict']}/{cyc_agg['N']} "
      f"({fmt_pct(cyc_agg['strict_rate'])})")
    w(f"    ANAT strict = {anat_agg['strict']}/{anat_agg['N']} "
      f"({fmt_pct(anat_agg['strict_rate'])})")
    w(f"    delta (CYC - ANAT) = "
      f"{100*(cyc_agg['strict_rate'] - anat_agg['strict_rate']):+6.1f} pp")
    w(f"    chi^2 Yates = {chi2_ca:7.3f}  p = {p_ca:.4g}")
    w(f"    Fisher exact      p = {pf_ca:.4g}")
    w("")
    # MAIN vs ANAT (context)
    chi2_ma, p_ma = chisq_2x2_yates(ms, mn, asx, an)
    pf_ma = fisher_exact_2x2(ms, mn, asx, an)
    w("  MAINLAND-GREEK vs ANATOLIAN-IE (control comparison):")
    w(f"    MAIN strict = {main_agg['strict']}/{main_agg['N']} "
      f"({fmt_pct(main_agg['strict_rate'])})")
    w(f"    ANAT strict = {anat_agg['strict']}/{anat_agg['N']} "
      f"({fmt_pct(anat_agg['strict_rate'])})")
    w(f"    delta (MAIN - ANAT) = "
      f"{100*(main_agg['strict_rate'] - anat_agg['strict_rate']):+6.1f} pp")
    w(f"    chi^2 Yates = {chi2_ma:7.3f}  p = {p_ma:.4g}")
    w(f"    Fisher exact      p = {pf_ma:.4g}")
    w("")

    # Lenient pairwise (informative due to small N at STRICT)
    w("  LENIENT-rate pairwise (informative):")
    cl, cn2 = (cyc_agg["strict"] + cyc_agg["partial"]), cyc_agg["none"]
    ml, mn2 = (main_agg["strict"] + main_agg["partial"]), main_agg["none"]
    al, an2 = (anat_agg["strict"] + anat_agg["partial"]), anat_agg["none"]
    chi2_lcm, p_lcm = chisq_2x2_yates(cl, cn2, ml, mn2)
    pf_lcm = fisher_exact_2x2(cl, cn2, ml, mn2)
    chi2_lca, p_lca = chisq_2x2_yates(cl, cn2, al, an2)
    pf_lca = fisher_exact_2x2(cl, cn2, al, an2)
    w(f"    CYC  vs MAIN  lenient: delta = "
      f"{100*(cyc_agg['lenient_rate']-main_agg['lenient_rate']):+6.1f} pp  "
      f"chi^2 = {chi2_lcm:.3f}  p = {p_lcm:.4g}  Fisher p = {pf_lcm:.4g}")
    w(f"    CYC  vs ANAT  lenient: delta = "
      f"{100*(cyc_agg['lenient_rate']-anat_agg['lenient_rate']):+6.1f} pp  "
      f"chi^2 = {chi2_lca:.3f}  p = {p_lca:.4g}  Fisher p = {pf_lca:.4g}")
    w("")

    # ---- G. Per-LinA-token attribution (CYC / MAIN / ANAT / SHARED / NONE) ----
    w(bar)
    w("PER-LinA-TOKEN ATTRIBUTION  (best matcher across the three inventories)")
    w(bar)
    w("")
    w("  Attribution rule: a token is attributed to the inventory whose")
    w("  match is best (highest kind priority).  Ties between STRICT-kinds")
    w("  in two/three inventories are tagged SHARED.")
    w("")
    attrib_counter: Counter = Counter()
    attrib_by_dom: Dict[str, Counter] = {}
    per_token_attrib: List[dict] = []
    for c_row, m_row, a_row in zip(cyc_rows, main_rows, anat_rows):
        tok = c_row["token"]; dom = c_row["domain"]
        kinds = {"CYC":  c_row["kind"],
                 "MAIN": m_row["kind"],
                 "ANAT": a_row["kind"]}
        pris = {k: priority(v) for k, v in kinds.items()}
        top = max(pris.values())
        if top == 0:
            label = "NONE"
        else:
            winners = [k for k, p in pris.items() if p == top]
            if len(winners) >= 2 and top >= priority("INFIX-REV"):
                label = "SHARED-STRICT-" + "+".join(sorted(winners))
            elif len(winners) >= 2:
                label = "SHARED-PARTIAL-" + "+".join(sorted(winners))
            else:
                label = winners[0]
        attrib_counter[label] += 1
        attrib_by_dom.setdefault(dom, Counter())[label] += 1
        per_token_attrib.append({
            "token": tok, "domain": dom,
            "cyc": c_row, "main": m_row, "anat": a_row,
            "label": label,
        })

    w("  Attribution histogram:")
    for k, v in sorted(attrib_counter.items(), key=lambda kv: -kv[1]):
        w(f"    {k:<35s} {v:>3d}  ({fmt_pct(v/len(LIBATION))})")
    w("")
    w("  Attribution by libation-domain:")
    for dom in DOMAINS:
        counts = attrib_by_dom.get(dom, Counter())
        n_dom = sum(counts.values())
        w(f"    {dom:<10s} (N={n_dom}):")
        for k, v in sorted(counts.items(), key=lambda kv: -kv[1]):
            w(f"      {k:<33s} {v:>3d}  ({fmt_pct(v/n_dom) if n_dom else '  0.0%'})")
    w("")

    # ---- H. Per-token detail (full table) ----
    w(bar)
    w("PER-TOKEN MATCH DETAIL  (top match in each inventory)")
    w(bar)
    w("")
    w(f"  {'token':<22s} {'dom':<9s} "
      f"{'CYC best':<20s} {'kind':<10s}  "
      f"{'MAIN best':<20s} {'kind':<10s}  "
      f"{'ANAT best':<20s} {'kind':<10s}")
    w("  " + "-" * 130)
    for row_a in per_token_attrib:
        tok = row_a["token"]; dom = row_a["domain"]
        cr = row_a["cyc"]; mr = row_a["main"]; ar = row_a["anat"]
        w(f"  {tok:<22s} {dom:<9s} "
          f"{(cr['best_form'] or '-'):<20s} {cr['kind']:<10s}  "
          f"{(mr['best_form'] or '-'):<20s} {mr['kind']:<10s}  "
          f"{(ar['best_form'] or '-'):<20s} {ar['kind']:<10s}")
    w("")

    # ---- I. Bayesian update on L1 / L2 ----
    w(bar)
    w("BAYESIAN UPDATE  (LR applied on top of R292 baseline)")
    w(bar)
    w("")
    L2_post, lrs_L2, verdict_L2 = bayes_update_L2(
        cyc_agg["strict_rate"], anat_agg["strict_rate"], main_agg["strict_rate"])
    L1_post, lrs_L1, verdict_L1 = bayes_update_L1(
        cyc_agg["strict_rate"], anat_agg["strict_rate"], main_agg["strict_rate"])

    w(f"  Decision-rule verdict (L2): {verdict_L2}")
    w(f"  Decision-rule verdict (L1): {verdict_L1}")
    w("")
    w("  LRs applied at L2:")
    for h, lr in lrs_L2.items():
        w(f"    {h:<24s}  LR = {lr:.2f}")
    w("")
    w("  LRs applied at L1:")
    for h, lr in lrs_L1.items():
        w(f"    {h:<24s}  LR = {lr:.2f}")
    w("")
    w("  L1 posterior  (R292 -> R298):")
    for h in sorted(L1_R292.keys(), key=lambda k: -L1_R292[k]):
        w(f"    {h:<24s}  {L1_R292[h]:.4f} -> {L1_post[h]:.4f}   "
          f"delta = {L1_post[h]-L1_R292[h]:+.4f}")
    w("")
    w("  L2 posterior  (R292 -> R298):")
    for h in sorted(L2_R292.keys(), key=lambda k: -L2_R292[k]):
        w(f"    {h:<24s}  {L2_R292[h]:.4f} -> {L2_post[h]:.4f}   "
          f"delta = {L2_post[h]-L2_R292[h]:+.4f}")
    w("")

    # Modal tuple after R298
    L1_modal = max(L1_post.items(), key=lambda kv: kv[1])
    L2_modal = max(L2_post.items(), key=lambda kv: kv[1])
    w(f"  R298 modal L1: {L1_modal[0]:<24s} p = {L1_modal[1]:.4f}")
    w(f"  R298 modal L2: {L2_modal[0]:<24s} p = {L2_modal[1]:.4f}")
    w("")

    # ---- J. Verdict ----
    w(bar)
    w("VERDICT")
    w(bar)
    w("")
    w(f"  CYC  STRICT rate : {fmt_pct(cyc_agg['strict_rate'])} "
      f"({cyc_agg['strict']}/{cyc_agg['N']})")
    w(f"  MAIN STRICT rate : {fmt_pct(main_agg['strict_rate'])} "
      f"({main_agg['strict']}/{main_agg['N']})")
    w(f"  ANAT STRICT rate : {fmt_pct(anat_agg['strict_rate'])} "
      f"({anat_agg['strict']}/{anat_agg['N']})")
    w(f"  CYC  LENIENT     : {fmt_pct(cyc_agg['lenient_rate'])}")
    w(f"  MAIN LENIENT     : {fmt_pct(main_agg['lenient_rate'])}")
    w(f"  ANAT LENIENT     : {fmt_pct(anat_agg['lenient_rate'])}")
    w("")

    # Decision categories per task brief:
    if cyc_agg["strict_rate"] >= anat_agg["strict_rate"] + 0.10 \
       and cyc_agg["strict_rate"] > main_agg["strict_rate"]:
        big_v = ("STRONG SUPPORT.  H_AEG_CYCLADIC EXTENDS to cult vocabulary; "
                 "would shift L2 sub-bucket weighting toward an Aegean-cult "
                 "stratum.")
    elif cyc_agg["strict_rate"] > main_agg["strict_rate"] \
         and abs(cyc_agg["strict_rate"] - anat_agg["strict_rate"]) <= 0.05:
        big_v = ("MODERATE SUPPORT.  Cycladic-cult ~ Anatolian-IE-cult, both "
                 "> Mainland-Greek.  LinA libation has Aegean-Cycladic-specific "
                 "cult signal at parity with Anatolian-IE.")
    elif abs(cyc_agg["strict_rate"] - main_agg["strict_rate"]) <= 0.05 \
         and cyc_agg["strict_rate"] < anat_agg["strict_rate"]:
        big_v = ("NULL.  Cycladic-cult ~ Mainland-Greek and < Anatolian-IE.  "
                 "H_AEG_CYCLADIC appears to be PLACENAME-ONLY; the cult-"
                 "vocabulary level does not differentiate from generic "
                 "mainland-Greek cult, while Anatolian-IE cult fits better.  "
                 "Consistent with R283's NEITHER bucket finding.")
    elif cyc_agg["strict_rate"] < main_agg["strict_rate"] \
         and cyc_agg["strict_rate"] < anat_agg["strict_rate"]:
        big_v = ("NEGATIVE.  Cycladic-cult LOWER than both controls.  The "
                 "constructed Cycladic-cult inventory under-matches the LinA "
                 "libation register relative to the established mainland-Greek "
                 "and Anatolian-IE cult inventories.  H_AEG_CYCLADIC at the "
                 "cult-vocabulary level is NOT supported.")
    else:
        big_v = ("MIXED / INDETERMINATE.  Pattern does not cleanly match the "
                 "predicted three-way comparison.")
    w(f"  VERDICT: {big_v}")
    w("")

    # ---- K. Caveats ----
    w(bar)
    w("CAVEATS  (honestly stated)")
    w(bar)
    w("")
    w("  1. CYCLADIC-CULT INVENTORY IS CONSTRUCTED.  Most Cycladic Bronze")
    w("     Age sites have only pottery and material culture, not texts.")
    w("     The 'cult vocabulary' is reconstructed from archaeological")
    w("     context (figurine types, fresco motifs, pottery shapes) plus")
    w("     later (classical) Greek attestations of cult names that map")
    w("     to Cycladic sites (Delios, Asteria, Eileithyia, Mt Kynthos,")
    w("     Mt Zas).  This is HIGH-RISK / LOW-EXPECTED-YIELD by design.")
    w("")
    w("  2. SHARED-ROOTS WITH R278/R281.  Pre-Greek Aegean-Local (R278)")
    w("     overlaps with Cycladic-Aegean (R281, R283).  Several entries")
    w("     in the R298 Cycladic-cult inventory could also appear in")
    w("     R278/R281 inventories.  De-duplication is not perfect; some")
    w("     residual overlap remains.  This BIASES the Cycladic-cult test")
    w("     toward POSITIVE results inasmuch as it shares vocabulary with")
    w("     a broader Pre-Greek substrate.")
    w("")
    w("  3. SMALL N.  51 LinA libation tokens scored against ~58 Cycladic")
    w("     items.  At STRICT level, 1-2 matches separate the inventories")
    w("     in absolute terms; statistical significance is correspondingly")
    w("     low.  Treat directional differences as DESCRIPTIVE not")
    w("     CONFIRMATORY.")
    w("")
    w("  4. CHRONOLOGY MIXING.  The Cycladic-cult inventory mixes Early")
    w("     Cycladic (c.3200-2300 BCE, frying-pan, folded-arm figurines)")
    w("     with Middle/Late Cycladic (c.2300-1100 BCE, Theran frescoes")
    w("     and the Delian/Naxian cult) and classical-period attestations")
    w("     of Cycladic cult.  LinA's date (c.1800-1450 BCE) is in the")
    w("     MC/LC range; the EC items are pre-LinA.")
    w("")
    w("  5. LinB CULT INVENTORY (MAINLAND COMPARATOR) IS NOT 'PURE'")
    w("     MAINLAND.  Mycenaean Linear B was used at Knossos as well as")
    w("     Pylos; some LinB cult forms (di-ka-ta-jo, e-re-u-ti-ja,")
    w("     po-ti-ni-ja) are Cretan / Aegean themselves.  Mainland-cult vs")
    w("     Cycladic-cult is therefore not a clean contrast; the mainland")
    w("     inventory CONTAINS Aegean substrate elements.  This dilutes the")
    w("     CYC-vs-MAIN difference toward the null.")
    w("")
    w("  6. ANATOLIAN-IE INVENTORY (CONTROL 2) IS LARGER (~85 items) than")
    w("     the others.  Larger inventories increase chance-floor hits.")
    w("     STRICT-rate comparisons are partly conditioned on inventory")
    w("     size; the LENIENT rates may be more informative for direction.")
    w("")
    w("  7. BAYESIAN LR MAGNITUDES (1.10, 1.20, 1.40, 1.50) are HEURISTIC")
    w("     judgement calls, not derived from a likelihood-ratio")
    w("     computation.  The L1 / L2 posteriors are illustrative; the")
    w("     CORE FINDING is the descriptive STRICT-rate comparison and")
    w("     the Fisher-exact p-value.")
    w("")
    w("  8. ROLE-COMPATIBILITY IS NOT APPLIED.  R263 enforced role")
    w("     compatibility (THEONYM-matches-THEONYM); R298 does not.  This")
    w("     keeps the matcher comparable to R273/R283 but means a LinA")
    w("     CULT_VERB matching a Cycladic THEONYM (e.g., DA-WA -> Delios)")
    w("     would count.  See per-token detail for spot-checks.")
    w("")
    w(bar)
    w("END R298")
    w(bar)

    return "\n".join(lines) + "\n"


def main() -> None:
    report = build_report()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(report, encoding="utf-8")
    print(f"Wrote {OUT_PATH}")
    # Echo headline lines to console
    for line in report.splitlines():
        if any(kw in line for kw in (
            "VERDICT", "CYC  STRICT", "MAIN STRICT", "ANAT STRICT",
            "CYC  LENIENT", "MAIN LENIENT", "ANAT LENIENT",
            "Decision-rule verdict",
            "R298 modal L1", "R298 modal L2",
            "Cycladic-cult (constructed)",
            "Mainland-Greek cult",
            "Anatolian-IE cult",
            "Fisher exact",
            "delta (CYC - ",
            "Attribution histogram",
        )):
            print(line)


if __name__ == "__main__":
    main()
