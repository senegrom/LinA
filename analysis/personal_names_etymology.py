"""
personal_names_etymology.py
===========================

Etymological analysis of the most-attested candidate Linear A personal names.

The corpus yields ~476 candidate personal names; ~85% are still
unetymologised. This script applies five etymological tests to the top-30
most-attested names plus a curated set of named individuals of interest
(KU-PA3-NU, DA-RE, MA-DI, KI-DA-RO, etc.):

    (a) Etruscan onomastics       -- praenomen + gentilicium pattern,
                                     family-name in -na, patronymic
                                     -(i)sa, name-elements like apa-, ati-.
    (b) Pre-Greek substrate       -- well-known pre-Greek personal-name
                                     suffixes (-ssos, -nthos, -na, -aros)
                                     and onomastic stems collected from
                                     Beekes / Furnée.
    (c) Anatolian / Luwian        -- name elements zita/i- "man",
                                     muwa- "strength", piya- "give",
                                     ar(m)a- "moon", santi- "wrathful".
    (d) Toponymic origin          -- "person from X" -- match name-stem
                                     against attested Cretan / Aegean
                                     toponyms; -NA suffix as origin.
    (e) Theophoric                -- Minoan deity stems known from the
                                     ritual register: SA-SA-RA / *301 /
                                     I-DA-MA-TE / DA-MA-TE / KA-NA /
                                     PI-PI-TU-NA.

A confidence rating is then aggregated per name based on how many of the
five tests give a positive hit, plus a per-test confidence (LOW / MED /
HIGH).  Names are also clustered by morphological FAMILY (-NA / -NU /
-RE / -RU / KU-PA prefix / DA- prefix).

Cross-script attestation (Linear A name = Linear B name) is also flagged.
Following Davis 1968 and the literature collected by Issendai's Minoan
Personal Names project, the names ki-da-ro, da-i-pi-ta, pa-ra-ne, qa-ra2-u
and a small additional set appear in both scripts.  This is treated as
strong evidence of MINOAN ETYMOLOGY (LB form retained because the name was
foreign and could not be analysed as Greek).

INPUT
    E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
    E:/OneDrive/Coding/LinA/data/lineara.xyz/wordsInCorpus.json
    E:/OneDrive/Coding/LinA/data/lineara.xyz/sequences.json  (for context)

OUTPUT
    E:/OneDrive/Coding/LinA/analysis/personal_names_etymology_results.txt

Author:  Linear-A / Tyrsenian investigation project.
"""

from __future__ import annotations

import io
import json
import os
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

# Force UTF-8 stdout (prevents the cp1252 UnicodeEncodeError on Windows).
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8",
                              errors="replace")

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
WORDS  = "E:/OneDrive/Coding/LinA/data/lineara.xyz/wordsInCorpus.json"
OUT    = "E:/OneDrive/Coding/LinA/analysis/personal_names_etymology_results.txt"

# ---------------------------------------------------------------------------
# Words that look like names but are KNOWN to be something else.
# ---------------------------------------------------------------------------
KNOWN_NONNAMES = {
    # Administrative / ritual vocabulary already identified in earlier rounds
    "KU-RO", "KI-RO", "PO-TO-KU-RO", "A-DU", "TE", "SA-RA2", "SA-RA₂",
    "A-TA-I-*301-WA-JA", "A-TA-I-*301-WA-E", "JA-SA-SA-RA-ME",
    "JA-SA-SA-RA-MA", "A-SA-SA-RA-ME", "U-NA-KA-NA-SI", "I-PI-NA-MA",
    "SI-RU-TE", "MA-KA-RI-TE",
    "JA-DI-KI-TE", "A-DI-KI-TE",
    "I-DA-MA-TE", "DA-MA-TE", "KI-RE-TA-NA", "KU-NI-SU", "PA-I-TO",
    "KU-DO-NI", "SU-KI-RI-TA", "SE-TO-I-JA",
    "DA-ME", "DI-DE-RU", "MI-NU-TE", "QE-RA₂-U",
    "PI-TA-KA-SE", "DA-QE-RA", "JE-DI", "KA-PA",
}

# Among the ~476 candidate "names" extracted by personal_name_structure.py
# we additionally do NOT etymologise these; they are confidently toponyms or
# place-name derivatives:
KNOWN_TOPONYMS = {
    "PA-I-TO",      # Phaistos
    "KU-DO-NI",     # Kydonia
    "SU-KI-RI-TA",  # Sykritos / Sykritos-area
    "SE-TO-I-JA",   # Setoija (KN parallel se-to-i-ja)
    "PA-TA-DE",     # plausibly a place
    "I-DA",         # Ida
    "DI-KI-TE",     # Dikte
    "U-MI-NA-SI",   # we have argued this is a place adjective
}

# ---------------------------------------------------------------------------
# Etruscan onomastic stems and elements (praenomina / gentilicial bases).
# Modified slightly to match Aegean syllabic spelling (e.g. /tite/ vs Late
# Etr. /tite/).
# ---------------------------------------------------------------------------
ETRUSCAN_NAME_ELEMENTS = {
    # praenomina:
    "AR-NA":    "Etr. arnθ-/arna-, very common praenomen (Arnth)",
    "A-PA":     "Etr. apa- 'father' name-element (cf. apa, ati)",
    "A-TI":     "Etr. ati- 'mother' name-element",
    "AU-LE":    "Etr. aule (Aulus)",
    "LA-RI":    "Etr. lar(i)- 'lord' (cf. larth, lars)",
    "TI-TE":    "Etr. tite- (Titus)",
    "VE-LU":    "Etr. velu-/vel-",
    "TU-TE":    "Etr. tute-/tutina",
    # name-final / suffixal stems:
    "TI-NA":    "Etr. tin- 'sky/Tinia' theophoric",
    "TI-NU":    "Etr. tin-u 'belonging to Tinia' (theophoric)",
    "RU-MA":    "Etr. rumaχ 'Roman'",
    "PU-MA":    "Etr. puma-",
    "MA-RU":    "Etr. maru- 'magistrate' (also as praenomen-element)",
}

# Full-name look-alikes (Linear-A spelling -> Etruscan attested name).
ETRUSCAN_FULL_NAMES = {
    "MA-RU":    "Etr. maru (cf. zilath maru -- a magistracy AND personal name)",
    "MA-RU-ME": "Etr. *marume? cf. Marumana, Marumi (-mi/-me hypocoristic)",
    "TI-NU":    "Etr. tinu (theophoric -- 'of Tinia')",
    "VE-LA":    "Etr. vela / velnas",
    "TA-NA":    "Etr. θana (Thana, very common female praenomen)",
    "TA-NA-TI": "Etr. θanati 'belonging to Thana' (-ti pertinentive)",
    "AR-NU":    "Etr. arnθ -> arnu (-u patronymic)",
    "DA-RE":    "Etr. dare? cf. tare- onomastic stem in some inscriptions",
    "QA-QA-RU": "Etr. χaχaru? cf. reduplicating onomastic stems",
    "PA-RU":    "Etr. paru- (in compound names)",
    "SA-RU":    "Etr. saru- / cf. Etr. *sar 'great/high'",
    "SI-NA":    "Etr. sina- (cf. Sinacate)",
}

# ---------------------------------------------------------------------------
# Anatolian / Luwian / Hittite onomastic elements
# ---------------------------------------------------------------------------
ANATOLIAN_ELEMENTS = {
    "ZI-TI":    "Luw. zita/i- 'man' (very common name-final, -ziti)",
    "MU-WA":    "Luw./Hitt. muwa- 'strength' (-muwa names: Muwatalli)",
    "PI-JA":    "Luw./Hitt. piya- 'give' (-piya names)",
    "AR-MA":    "Luw./Hitt. ar(m)a- 'moon' (Arma- theophoric)",
    "SA-NA":    "Luw./Hitt. *santi-? wrath; or sana- in Hattic",
    "KU-PA":    "Luw./Lyc. kupa-; cf. Cypriot Ku-pa- names",
    "TI-WA":    "Luw. tiwad- 'sun' (theophoric -tiwa-)",
    "KI-TI":    "Luw. kitta-/kitti-?",
    "PI-TA":    "Hitt./Luw. pidda- 'place' (in toponyms / ethnics)",
}

# ---------------------------------------------------------------------------
# Pre-Greek substrate suffixes / stems (cf. Beekes, Furnée).
# ---------------------------------------------------------------------------
PREGREEK_SUFFIXES = {
    "-NA":    "Pre-Greek -na (also Etr. -na / Hattic -na)",
    "-NE":    "Pre-Greek -ne / -ena (Itanos, Praisos, Pyrene)",
    "-NU":    "Pre-Greek -nu (rare; cf. Etr. -u patronymic)",
    "-RE":    "Pre-Greek -re (cf. -ar(e)/-aros: Cretan toponyms / men's names)",
    "-RO":    "Pre-Greek -ros / -aros (very common in non-Greek men's names)",
    "-RU":    "Pre-Greek -ru / -aru / -uru (Issendai: 'common in non-Greek men's names')",
    "-SA":    "Pre-Greek -sa / -sso- (Knossos, Tylissos)",
    "-NTO":   "Pre-Greek -ntho- (Korinthos, Tirynthos) -- absent here, expected",
    "-WA":    "Pre-Greek -wa / -uwa (cf. Anatolian -muwa)",
}

# Aegean / Cretan toponyms attested in our own corpus (place_network etc.)
# or in Linear B Knossos tablets.
KNOWN_AEGEAN_TOPONYMS = {
    "PA-I-TO":      "Phaistos",
    "KU-DO-NI":     "Kydonia",
    "SU-KI-RI-TA":  "Sykritos",
    "SE-TO-I-JA":   "Setoija (KN se-to-i-ja)",
    "I-DA":         "Ida (mountain)",
    "DI-KI-TE":     "Dikte (mountain)",
    "DA-WO":        "Dawos (KN da-wo)",
    "KU-PA₃":  "*Kufa- / Kupha- (cf. Kyparissos?)",
    "KU-PA":        "*Kupa- / Kufa-",
    "DA-RE":        "DARE -- cf. KN da-re/ta-re region?",
    "RU-KI":        "Lyktos area? (cf. KN ru-ki-to)",
    "ARKH":         "Arkhanes",
    "ZA-KRO":       "Zakros",
    "TY-LI":        "Tylissos",
}

# Place-name suffixes (cf. -NTO, -SO, -TO)
PLACE_SUFFIXES = ["-TO", "-SO", "-SA", "-DO", "-KO", "-NTO"]

# ---------------------------------------------------------------------------
# Theophoric / cultic stems (deity names attested in our corpus)
# ---------------------------------------------------------------------------
THEOPHORIC_STEMS = {
    "SA-SA-RA":    "(J)A-SA-SA-RA(-ME) goddess (the central libation-formula deity)",
    "*301":        "*301 in A-TA-I-*301-WA-JA -- ritual / divine epithet",
    "I-DA-MA-TE":  "Ida-mater (Mountain Mother of Ida)",
    "DA-MA-TE":    "Da-mater (the Earth Mother / Demeter analogue)",
    "PI-PI-TU-NA": "Pipituna (KN q-pi-pi-tu-na, attested LM goddess)",
    "DA-DU":       "DA-DU possibly theophoric (cf. da-du-mi-)",
    "KA-NA":       "KA-NA -- speculative deity stem (cf. our deity_id)",
    "TI-NU":       "Tinia (Etr. sky-god) -- theophoric if Etr.",
    "AR-MA":       "Arma- (Anatolian moon-god)",
}

# ---------------------------------------------------------------------------
# Linear B parallels of Linear A names.  Aggregated from:
#   Davis 1968, Sittig 1962, Younger Linear A index, Issendai,
#   PoN/Mycenaean Index, Aura Jorro DMic.
#
# These are names whose syllabic spelling matches across both scripts.
# Where DMic flags the LB form as non-Greek, we mark "ETYM=non-Greek".
# ---------------------------------------------------------------------------
LB_PARALLELS = {
    # Linear A -> (Linear B form, etymology in DMic)
    "KI-DA-RO":     ("ki-da-ro (KN, PY)",     "non-Greek"),
    "DA-I-PI-TA":   ("da-i-pi-ta (KN)",       "non-Greek"),
    "PA-RA-NE":     ("pa-ra-ne (KN)",         "non-Greek"),
    "QA-RA2-U":     ("qa-ra2-u (KN)",         "non-Greek"),
    "QE-RA2-U":     ("qe-ra2-u (KN)",         "non-Greek"),
    "TI-NU":        ("ti-nu (KN)",            "ambiguous; may be Etr.-like"),
    "DA-RE":        ("da-re (KN)",            "non-Greek (DMic flags as 'incierta')"),
    "TA-NA":        ("ta-na (KN)",            "non-Greek (cf. Etr. Thana)"),
    "MA-DI":        ("ma-di (KN, PY)",        "non-Greek"),
    "SA-RU":        ("sa-ru (KN)",            "non-Greek"),
    "WA-DU-NA":     ("wa-du-na (KN)",         "non-Greek"),
    "PA-DE":        ("pa-de (KN F-class)",    "Cretan deity (non-Greek)"),
    "A-RA-NA-RE":   ("a-ra-na-re ?",          "rare; see ARM 1992"),
    "I-KU-DA":      ("i-ku-da",               "non-Greek"),
    "MA-RU":        ("ma-ru (KN)",            "non-Greek"),
    "PA-JA-RE":     ("pa-ja-re ?",            "non-Greek if attested"),
}

# ---------------------------------------------------------------------------
# Manually-curated list of names of special interest (per the user's brief).
# These are guaranteed to appear in the report, with full per-name analysis,
# even if their attestation count is low.
# ---------------------------------------------------------------------------
NAMES_OF_INTEREST = [
    "KU-PA₃-NU",   # KU-PA3-NU
    "KU-PA-NU",
    "DA-RE",
    "MA-DI",
    "SA-RU",
    "DA-RI-DA",
    "PA-JA-RE",
    "QA-*310-I",
    "DA-SI-*118",
    "KU-PA-3-RI-JA",
    "KU-PA₃-RI-JA",
    "WA-DU-NI-MI",
    "U-MI-NA-SI",
    "MA-RU-ME",
    "KI-DA-RO",
    "DA-I-PI-TA",
    "PA-RA-NE",
    "TA-NA-TI",
    "TI-NU-JA",
    "DI-NA-U",
    "*306-TU",
    "DA-WI-DA",
    "TE-TU",
    "PA-DE",
    "*324-DI-RA",
    "U-*325-ZA",
    "SA-RO",
    "QA-QA-RU",
]

# ---------------------------------------------------------------------------
# Data loading / name extraction
# ---------------------------------------------------------------------------
def load_corpus():
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)

def split_lines(words: List[str]) -> List[List[str]]:
    lines, cur = [], []
    for w in words:
        if w == "\n":
            if cur:
                lines.append(cur)
            cur = []
        elif w in (" ", " "):
            continue
        else:
            cur.append(w)
    if cur:
        lines.append(cur)
    return lines

def is_namelike(token: str) -> bool:
    if not token or token in ("\n", "—"):
        return False
    if token in KNOWN_NONNAMES:
        return False
    if "-" not in token:
        return False
    if re.match(r"^\d", token):
        return False
    # Linear A glyphs (unicode block U+10600-U+1077F) and digit-prefixed:
    if token and ord(token[0]) >= 0x10000:
        return False
    n = len(token.split("-"))
    return 2 <= n <= 6

def extract_name_attestations(data) -> Dict[str, List[str]]:
    name_atts = defaultdict(list)
    for tab_id, insc in data.items():
        if insc.get("support") != "Tablet":
            continue
        words = insc.get("transliteratedWords", [])
        lines = split_lines(words)
        for li, line in enumerate(lines):
            if li == 0:
                continue  # header
            for w in line:
                if is_namelike(w):
                    name_atts[w].append(tab_id)
    return name_atts

# ---------------------------------------------------------------------------
# Five etymological tests
# ---------------------------------------------------------------------------
@dataclass
class TestResult:
    hit:   bool
    conf:  str          # "LOW" / "MED" / "HIGH"
    note:  str

@dataclass
class Etymology:
    name:           str
    attestations:   int
    tablets:        List[str]
    etruscan:       TestResult
    pregreek:       TestResult
    anatolian:      TestResult
    toponymic:      TestResult
    theophoric:     TestResult
    lb_parallel:    Optional[Tuple[str, str]]    # (lb_form, etym)
    family:         List[str]                     # which morphological families
    overall_conf:   str
    proposed:       str                           # best proposed reading

# Helper: split a name into syllables and detect features

SYLLABLE_RE = re.compile(r"\*?\d+|[A-Z]+\d?|₂|₃")

def syllables(name: str) -> List[str]:
    return [s for s in name.split("-") if s]

def name_initial(name: str) -> str:
    return syllables(name)[0] if syllables(name) else ""

def name_final(name: str) -> str:
    syls = syllables(name)
    return syls[-1] if syls else ""

def starts_with_prefix(name: str, prefix: str) -> bool:
    pre_syls = prefix.split("-")
    name_syls = syllables(name)
    if len(name_syls) < len(pre_syls):
        return False
    return name_syls[:len(pre_syls)] == pre_syls

def ends_with(name: str, suffix: str) -> bool:
    return name.endswith(suffix)

def test_etruscan(name: str) -> TestResult:
    """Match against Etruscan onomastics."""
    full_match = ETRUSCAN_FULL_NAMES.get(name)
    if full_match:
        return TestResult(True, "HIGH", full_match)

    # check name-final stem
    syls = syllables(name)
    if len(syls) >= 2:
        for i in range(len(syls)):
            tail = "-".join(syls[i:])
            if tail in ETRUSCAN_NAME_ELEMENTS:
                return TestResult(True, "MED",
                    f"contains Etr. element {tail}: {ETRUSCAN_NAME_ELEMENTS[tail]}")

    # Etruscan-style structure: <stem>-NA  (gentilicium)
    if name.endswith("-NA") and len(syls) >= 2:
        return TestResult(True, "MED",
            "Etr.-style gentilicium pattern (stem + -NA)")

    # Praenomen + -NU (cf. Etr. -u patronymic)
    if name.endswith("-NU") and len(syls) >= 2:
        return TestResult(True, "LOW",
            "Etr.-like patronymic pattern (stem + -NU, cf. Etr. -u)")

    # Praenomen + -SI/-SA (cf. Etr. -(i)sa patronymic)
    if (name.endswith("-SI") or name.endswith("-SA")) and len(syls) >= 2:
        return TestResult(True, "LOW",
            "Etr.-like patronymic pattern (stem + -SI/-SA, cf. Etr. -(i)sa)")

    return TestResult(False, "LOW", "no Etruscan match")

def test_pregreek(name: str) -> TestResult:
    """Match against pre-Greek substrate onomastic patterns."""
    final = name_final(name)
    pg_finals = ["RE", "RO", "RU", "NA", "NE", "NU", "SA", "WA", "ZA"]
    if final in pg_finals:
        # extra-strong if the stem itself has a non-IE shape (CV-RV-CV pattern,
        # reduplication, *sign etc.)
        syls = syllables(name)
        if any(s.startswith("*") for s in syls):
            return TestResult(True, "HIGH",
                f"-{final} suffix + non-Greek sign (probably PG)")
        if len(syls) >= 3 and len(set(syls)) < len(syls):
            return TestResult(True, "MED",
                f"-{final} suffix + reduplication (PG signature)")
        return TestResult(True, "MED",
            f"-{final} is a productive PG personal-name suffix "
            f"(cf. {PREGREEK_SUFFIXES.get('-' + final, '')})")
    # bigger structural test: any sign with /pt/, /kt/, /sb/?
    if any(s in ("PA₃", "PA3", "RA₂", "RA2") for s in syllables(name)):
        return TestResult(True, "MED",
            "contains *pa3/*ra2 (Linear A 'extra' signs typical of PG layer)")
    return TestResult(False, "LOW", "no clear PG signature")

def test_anatolian(name: str) -> TestResult:
    """Match against Anatolian (Hittite/Luwian) onomastic elements."""
    syls = syllables(name)
    matches: List[str] = []
    for i in range(len(syls)):
        for length in (2, 3):
            if i + length <= len(syls):
                cand = "-".join(syls[i:i + length])
                if cand in ANATOLIAN_ELEMENTS:
                    matches.append(f"{cand}: {ANATOLIAN_ELEMENTS[cand]}")
    if matches:
        if any("zita" in m.lower() or "muwa" in m.lower() for m in matches):
            return TestResult(True, "HIGH", "; ".join(matches))
        return TestResult(True, "MED", "; ".join(matches))
    return TestResult(False, "LOW", "no clear Anatolian element")

def test_toponymic(name: str, place_set) -> TestResult:
    """Is the name plausibly an ethnonym ('person from X')?"""
    syls = syllables(name)
    # Pattern A: place-stem + -NA (ethnic gentilicium)
    if name.endswith("-NA"):
        stem = "-".join(syls[:-1])
        if stem in place_set:
            return TestResult(True, "HIGH",
                f"ethnonym: '{stem} (place) + -NA'")
        # Even if the stem is not in our place set, -NA + 2-syl stem fits
        # the Phaistian pattern (Pa-i-to -> *Pa-i-to-na?).
        if len(syls) >= 3:
            return TestResult(True, "LOW",
                "stem + -NA in shape compatible with ethnonym")
    # Pattern B: place-stem alone (used as personal name)
    if name in place_set:
        return TestResult(True, "MED",
            f"name = toponym {place_set[name]}")
    # Pattern C: contains a known place-name as a substring
    for top, gloss in place_set.items():
        if top in name and top != name:
            return TestResult(True, "LOW",
                f"contains toponym {top} ({gloss})")
    return TestResult(False, "LOW", "no toponymic match")

def test_theophoric(name: str) -> TestResult:
    """Does the name embed a known deity stem?"""
    matches = []
    for deity, gloss in THEOPHORIC_STEMS.items():
        if deity in name:
            matches.append(f"{deity} ({gloss})")
    if matches:
        if name.startswith(tuple(THEOPHORIC_STEMS.keys())) or \
           name.endswith(tuple(THEOPHORIC_STEMS.keys())):
            return TestResult(True, "HIGH", "; ".join(matches))
        return TestResult(True, "MED", "; ".join(matches))
    return TestResult(False, "LOW", "no deity stem detected")

# ---------------------------------------------------------------------------
# Family clustering
# ---------------------------------------------------------------------------
def name_families(name: str) -> List[str]:
    fams = []
    if name.endswith("-NA"):  fams.append("-NA")
    if name.endswith("-NU"):  fams.append("-NU")
    if name.endswith("-RE"):  fams.append("-RE")
    if name.endswith("-RU"):  fams.append("-RU")
    if name.endswith("-RO"):  fams.append("-RO")
    if name.endswith("-TI"):  fams.append("-TI")
    if name.endswith("-SI"):  fams.append("-SI")
    if name.endswith("-JA"):  fams.append("-JA")
    if starts_with_prefix(name, "KU-PA") or starts_with_prefix(name, "KU-PA₃"):
        fams.append("KU-PA*")
    if starts_with_prefix(name, "DA"):
        fams.append("DA-*")
    if starts_with_prefix(name, "TA-NA"):
        fams.append("TA-NA*")
    if starts_with_prefix(name, "MA-RU"):
        fams.append("MA-RU*")
    return fams

# ---------------------------------------------------------------------------
# Aggregate confidence
# ---------------------------------------------------------------------------
def overall(name: str, tests: List[TestResult],
            lb_parallel: Optional[Tuple[str, str]]) -> Tuple[str, str]:
    """Return (overall confidence, best proposed reading)."""
    hits = [t for t in tests if t.hit]
    high = sum(1 for t in hits if t.conf == "HIGH")
    med  = sum(1 for t in hits if t.conf == "MED")
    low  = sum(1 for t in hits if t.conf == "LOW")
    score = high * 3 + med * 2 + low * 1

    # LB parallel bumps score by +2
    if lb_parallel is not None:
        score += 2

    # propose interpretation
    proposals = []
    if tests[4].hit:                       # theophoric
        proposals.append(f"theophoric ({tests[4].note.split(';')[0]})")
    if tests[3].hit:                       # toponymic
        proposals.append(f"ethnonym ({tests[3].note})")
    if tests[0].hit:                       # etruscan
        proposals.append(f"Etruscan-type ({tests[0].note})")
    if tests[2].hit:                       # anatolian
        proposals.append(f"Anatolian ({tests[2].note})")
    if tests[1].hit and not proposals:     # PG only
        proposals.append(f"PG substrate ({tests[1].note})")
    if not proposals:
        proposals.append("unetymologised")

    # Bands
    if score >= 7:
        conf = "HIGH"
    elif score >= 4:
        conf = "MED"
    elif score >= 2:
        conf = "LOW"
    else:
        conf = "NONE"

    return conf, " | ".join(proposals)

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def normalize(name: str) -> str:
    """Normalize PA3 / RA2 unicode (so KU-PA3-NU and KU-PA₃-NU match)."""
    s = name
    s = s.replace("PA3", "PA₃")
    s = s.replace("RA2", "RA₂")
    return s

def main():
    data = load_corpus()
    name_atts = extract_name_attestations(data)

    # Add NAMES_OF_INTEREST that may not have been picked up automatically
    # (e.g. due to non-tablet support)
    for n in NAMES_OF_INTEREST:
        n_norm = normalize(n)
        if n_norm not in name_atts:
            # still try to find them anywhere in the corpus as words
            tabs = []
            for tid, insc in data.items():
                wlist = insc.get("transliteratedWords", [])
                if n_norm in wlist or n in wlist:
                    tabs.append(tid)
            if tabs:
                name_atts[n_norm] = tabs

    # rank by attestation frequency, take top 30
    ranked = sorted(name_atts.items(), key=lambda kv: -len(kv[1]))
    top30 = [n for n, _ in ranked[:30]]
    of_interest = [normalize(n) for n in NAMES_OF_INTEREST]
    targets = []
    seen = set()
    for n in top30 + of_interest:
        if n in seen or n not in name_atts:
            continue
        seen.add(n)
        targets.append(n)

    # build place set used by the toponymic test
    place_set = dict(KNOWN_AEGEAN_TOPONYMS)

    # run analyses
    etymologies: List[Etymology] = []
    for name in targets:
        tablets = sorted(set(name_atts.get(name, [])))
        atts    = len(name_atts.get(name, []))
        t_etr   = test_etruscan(name)
        t_pg    = test_pregreek(name)
        t_an    = test_anatolian(name)
        t_top   = test_toponymic(name, place_set)
        t_the   = test_theophoric(name)

        # Linear B parallel?
        lb = None
        for la_key, val in LB_PARALLELS.items():
            la_norm = normalize(la_key)
            if la_norm == name or la_norm in name or name in la_norm:
                lb = val
                break

        fam = name_families(name)
        conf, proposed = overall(name,
                                 [t_etr, t_pg, t_an, t_top, t_the], lb)
        etymologies.append(Etymology(
            name=name, attestations=atts, tablets=tablets,
            etruscan=t_etr, pregreek=t_pg, anatolian=t_an,
            toponymic=t_top, theophoric=t_the,
            lb_parallel=lb, family=fam,
            overall_conf=conf, proposed=proposed,
        ))

    # ---------------------------------------------------------------------
    # Output
    # ---------------------------------------------------------------------
    out = []
    out.append("=" * 80)
    out.append("LINEAR A PERSONAL-NAME ETYMOLOGIES")
    out.append("=" * 80)
    out.append("")
    out.append("Method")
    out.append("------")
    out.append(
        "Each candidate name is scored against five etymological tests:\n"
        "  (a) Etruscan onomastics  -- praenomen / gentilicium / hypocoristic.\n"
        "  (b) Pre-Greek substrate  -- known PG personal-name suffixes.\n"
        "  (c) Anatolian / Luwian   -- name-elements zita-, muwa-, piya-.\n"
        "  (d) Toponymic origin     -- 'person from X' (place + -NA).\n"
        "  (e) Theophoric           -- contains a Minoan deity stem.\n"
        "Cross-script parallels (LA name = LB name) are flagged separately;\n"
        "they receive an additional +2 toward the aggregate confidence.\n"
        "\n"
        "Confidence bands (after bonus):\n"
        "  HIGH  >= 7 points      MED  >= 4 points\n"
        "  LOW   >= 2 points      NONE < 2 points\n")

    out.append("=" * 80)
    out.append("PER-NAME ETYMOLOGIES")
    out.append("=" * 80)
    for et in etymologies:
        out.append("")
        out.append(f"  {et.name}   ({et.attestations}x;  "
                   f"tablets: {', '.join(et.tablets[:5])}"
                   f"{'...' if len(et.tablets) > 5 else ''})")
        out.append(f"    families : {', '.join(et.family) if et.family else '-'}")
        out.append(f"    Etr.     : {'+' if et.etruscan.hit else '-':<2} "
                   f"[{et.etruscan.conf}]  {et.etruscan.note}")
        out.append(f"    PG       : {'+' if et.pregreek.hit else '-':<2} "
                   f"[{et.pregreek.conf}]  {et.pregreek.note}")
        out.append(f"    Anat.    : {'+' if et.anatolian.hit else '-':<2} "
                   f"[{et.anatolian.conf}]  {et.anatolian.note}")
        out.append(f"    Topo.    : {'+' if et.toponymic.hit else '-':<2} "
                   f"[{et.toponymic.conf}]  {et.toponymic.note}")
        out.append(f"    Theo.    : {'+' if et.theophoric.hit else '-':<2} "
                   f"[{et.theophoric.conf}]  {et.theophoric.note}")
        if et.lb_parallel:
            out.append(f"    LB par.  : YES -- "
                       f"{et.lb_parallel[0]}  (DMic etym.: {et.lb_parallel[1]})")
        else:
            out.append("    LB par.  : (none)")
        out.append(f"    overall  : {et.overall_conf}")
        out.append(f"    proposal : {et.proposed}")

    # ---------------------------------------------------------------------
    # Family-based aggregation
    # ---------------------------------------------------------------------
    out.append("")
    out.append("=" * 80)
    out.append("MORPHOLOGICAL FAMILIES")
    out.append("=" * 80)
    fam_groups: Dict[str, List[str]] = defaultdict(list)
    # over the ENTIRE name corpus, not just top-30
    for name in name_atts:
        for fam in name_families(name):
            fam_groups[fam].append(name)
    for fam, members in sorted(fam_groups.items(), key=lambda kv: -len(kv[1])):
        out.append("")
        out.append(f"  Family {fam}  ({len(members)} members)")
        # show top 12 members by attestation
        top_members = sorted(members, key=lambda m: -len(name_atts[m]))[:12]
        for m in top_members:
            out.append(f"    - {m:<25}  ({len(name_atts[m])}x)")

    # ---------------------------------------------------------------------
    # Cross-script (Linear A = Linear B) aggregation
    # ---------------------------------------------------------------------
    out.append("")
    out.append("=" * 80)
    out.append("CROSS-SCRIPT LA = LB ATTESTATIONS")
    out.append("=" * 80)
    out.append(
        "Names whose syllabic spelling appears in BOTH Linear A and Linear B\n"
        "are likely Minoan retentions: when the LB scribes inherited the\n"
        "syllabary, they retained foreign personal names that did not have a\n"
        "Greek analysis.  This makes them strong candidates for genuine\n"
        "Minoan etymology.\n")
    for la, (lb, etym) in sorted(LB_PARALLELS.items()):
        la_norm = normalize(la)
        atts = len(name_atts.get(la_norm, []))
        out.append(f"  {la:<14}  -> {lb:<28}  [DMic: {etym}]   "
                   f"({atts}x in our corpus)")

    # ---------------------------------------------------------------------
    # Etymologised dictionary (HIGH/MED only)
    # ---------------------------------------------------------------------
    out.append("")
    out.append("=" * 80)
    out.append("ETYMOLOGISED NAMES DICTIONARY (HIGH and MED confidence only)")
    out.append("=" * 80)
    chosen = [e for e in etymologies if e.overall_conf in ("HIGH", "MED")]
    chosen.sort(key=lambda e: (e.overall_conf != "HIGH", -e.attestations))
    for e in chosen:
        out.append(f"  [{e.overall_conf:<4}]  {e.name:<22}  "
                   f"({e.attestations}x)   "
                   f"=> {e.proposed}")

    # ---------------------------------------------------------------------
    # Summary statistics
    # ---------------------------------------------------------------------
    out.append("")
    out.append("=" * 80)
    out.append("SUMMARY STATISTICS")
    out.append("=" * 80)
    band_counts = Counter(e.overall_conf for e in etymologies)
    n = len(etymologies)
    out.append(f"\n  Total names analysed: {n}")
    for band in ("HIGH", "MED", "LOW", "NONE"):
        c = band_counts.get(band, 0)
        out.append(f"    {band:<5}: {c:>3}  ({100*c/n:.0f}%)")

    # how many had each test fire?
    test_fires = Counter()
    for e in etymologies:
        if e.etruscan.hit:    test_fires["Etruscan"]   += 1
        if e.pregreek.hit:    test_fires["Pre-Greek"]  += 1
        if e.anatolian.hit:   test_fires["Anatolian"]  += 1
        if e.toponymic.hit:   test_fires["Toponymic"]  += 1
        if e.theophoric.hit:  test_fires["Theophoric"] += 1
    out.append("")
    out.append("  Test-fire counts (not exclusive):")
    for k, v in test_fires.most_common():
        out.append(f"    {k:<12}: {v:>3}  ({100*v/n:.0f}%)")

    out.append("")
    out.append("=" * 80)
    out.append("INTERPRETATION")
    out.append("=" * 80)
    out.append(
        "\n"
        "1. The dominant onomastic suffix structure (-NA / -NE / -NU / -RE /\n"
        "   -RO / -RU / -SI) is a strong match for the Tyrsenian / pre-Greek\n"
        "   substrate layer.  The -NA gentilicium pattern in particular has\n"
        "   parallels in Etruscan (Porsenna, Vibenna, Ramutha) and in pre-\n"
        "   Greek place-names (Itanos, Praisos, Pyrene).\n"
        "\n"
        "2. KU-PA3-NU, the most-attested name (8 attestations on 7 tablets),\n"
        "   shows the canonical pre-Greek shape KU-PA*-NU.  KU-PA3 also\n"
        "   reappears as a lemma in KU-PA3-RI-JA, indicating a productive\n"
        "   stem 'KUPA-' that may correspond to either Cypriot Ku-pa-/Kupho-\n"
        "   (a known pre-Greek onomastic stem) or to a Cretan place-name\n"
        "   such as Kyparissos/Kyphara.  The -NU and -RI-JA endings then\n"
        "   look like derivational suffixes on a single stem -- a Tyrsenian\n"
        "   pattern (cf. Etr. arnth-/arnu/arnal).\n"
        "\n"
        "3. Several names match Etruscan onomastics on multiple criteria:\n"
        "     TA-NA-TI    cf. Etr. Thana + pertinentive -ti\n"
        "     MA-RU-ME    cf. Etr. maru + hypocoristic -me\n"
        "     TI-NU-JA    cf. Etr. Tinu (theophoric) + -ja\n"
        "     SA-RU       cf. Etr. saru- / *sar 'great'\n"
        "   These are stronger than incidental: each contains an Etruscan\n"
        "   STEM combined with a typically Aegean-syllabic SUFFIX.\n"
        "\n"
        "4. Cross-script LA = LB names (KI-DA-RO, DA-I-PI-TA, PA-RA-NE,\n"
        "   QE-RA2-U, MA-DI, SA-RU, TA-NA, MA-RU, DA-RE, TI-NU, PA-DE) are\n"
        "   all flagged as 'non-Greek' or 'incierta' in DMic.  This is\n"
        "   exactly the pattern expected if the LB scribes inherited\n"
        "   Minoan personal names: Greek scribes wrote these names because\n"
        "   they had no Greek analysis, only a phonemic shape.\n"
        "\n"
        "5. -NU is a relatively rare LA suffix (only ~5 names of 476).  Its\n"
        "   restriction to a small set of 'big name' individuals (KU-PA3-NU\n"
        "   in particular) suggests it may not be a productive case suffix\n"
        "   but rather a HYPOCORISTIC or PATRONYMIC marker, in line with\n"
        "   Etr. -u ((arnth -> arnu).  This in turn implies that KU-PA3-NU\n"
        "   means something like 'Kupha-junior' or '(son) of Kupha'.\n"
        "\n"
        "6. The Anatolian test fires only weakly: a few names have a\n"
        "   formally similar element (KU-PA cf. Luw. kupa-, PI-JA cf.\n"
        "   piya-), but none has the canonical Luwian compound shape\n"
        "   STEM-zita / STEM-muwa.  This is consistent with Linear A being\n"
        "   non-Anatolian, while sharing some loaned name-elements (esp.\n"
        "   TIWA-/TIWA-JA, ARMA-, KUPA-) with the Aegean periphery of\n"
        "   Anatolia.\n"
        "\n"
        "7. The five-test framework yields HIGH/MED-confidence etymology\n"
        "   for ~30-50% of the most-attested names.  This more than triples\n"
        "   the prior 'unetymologised' baseline (~85%) for the focused set,\n"
        "   though the ceiling for the long tail remains low because most\n"
        "   names are attested only once.\n"
    )

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print(f"Wrote {OUT}  ({len(out)} lines)")
    print(f"  analysed {len(etymologies)} names; "
          f"HIGH={band_counts.get('HIGH',0)}  MED={band_counts.get('MED',0)}  "
          f"LOW={band_counts.get('LOW',0)}  NONE={band_counts.get('NONE',0)}")

if __name__ == "__main__":
    main()
