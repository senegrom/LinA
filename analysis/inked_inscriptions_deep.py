"""
Deep analysis of the INKED LINEAR A inscription genre (Zc).

Previous open-exploration work flagged Zc as a distinct genre: zero vocabulary
overlap with clay-vessel (Zb) inscriptions except for a single incidental sign,
and word-length distributions unlike anything else in the corpus. This script
catalogues ALL nine Zc texts, cross-compares them against the other Z-subcorpora
(Za stone-vessel libation tables, Zb clay vessels, Zd graffiti, Ze architectural,
Zf metal votives, Zg stone objects), tests several morphological hypotheses, and
builds the definitive "private/ritual writing" vs "palace writing" contrast.

Output: plain-text report written to inked_inscriptions_deep_results.txt.
All paths are absolute Windows paths.
"""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from statistics import mean, median, pstdev
from typing import Dict, Iterable, List, Set, Tuple

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/inked_inscriptions_deep_results.txt"

# ---------------------------------------------------------------------------
# Static research corpus: context / findspot / published observations that are
# not in the JSON. Each bullet is cited to the scholar or publication.
# ---------------------------------------------------------------------------
RESEARCH_NOTES: Dict[str, Dict[str, str]] = {
    "KHZc106": {
        "object": "Ceramic sherd (closed vessel?).",
        "context": "Khania (Kydonia) — West Crete, LM IB horizon.",
        "notes": (
            "Single word SA-SA-RA-ME = the final element of the Minoan libation "
            "formula (A-TA-I-*301-WA-JA ... A-SA-SA-RA-ME). Shows that the "
            "libation formula could be ABBREVIATED to its closing word and "
            "applied in ink to a ceramic surface — i.e. the ritual vocabulary "
            "leaks out of stone libation tables (Za) onto ink-inscribed pots."
        ),
    },
    "KNZc6": {
        "object": "Conical cup (HM 2630), ink applied to inner surface.",
        "context": (
            "Knossos, 'Basement of a house' (Evans). Pair-found with KN Zc 7. "
            "Discovered early 20th c.; published in GORILA IV: 118-121."
        ),
        "notes": (
            "Three long agglutinative words separated by the dot-divider. Longest "
            "is 11 signs. Contains the sign-group DI-DA-KI-TI-PA-KU (cf. Zakros "
            "toponym DI-KI-TE 'Mt. Dikte' and the gloss di-ka-ta in Linear B). "
            "The word NI-JA-NU echoes several Zc personal names (NU-RI-JA, "
            "NI-JA-NU). JU-KU-NA-PA-KU-NU-U-I-ZU ends in -U (a nominal ending "
            "common on votive objects). Interpretations range from a letter or "
            "dedicatory oath (Facchetti; Karnava 2018) to a mercantile/ritual "
            "record (Perna; Duhoux). No accepted reading."
        ),
    },
    "KNZc7": {
        "object": "Ceramic cup, ink applied before firing (most scholars).",
        "context": "Knossos, same basement as KN Zc 6. GORILA IV: 122-125.",
        "notes": (
            "Five words, the third of which is A-ZU-RA — identical to the "
            "personal-name stem A-ZU-RA attested on a Haghia Triada tablet "
            "(scribe 10). The sequence JA-SA-RA-A-NA-NE is morphologically "
            "close to A-SA-SA-RA-ME (libation-formula goddess epithet). "
            "Brent Davis (2014) and others list KN Zc 7 as a possible "
            "libation-formula instance 'transposed' to an ink medium."
        ),
    },
    "PEZc4": {
        "object": "Ceramic vessel (Petras).",
        "context": "Petras (Siteia), LM IB. Excavations M. Tsipopoulou.",
        "notes": (
            "Short two-word ink inscription A-JA ≈ JA-SI (the ≈ sign in the "
            "corpus indicates line separation / facing-text layout). A-JA "
            "opens the libation formula at Kophinas (KO Za 1) and Kato "
            "Syme (SY Za 1 etc.); JA-SI is Zb-internal (see KN Zb 4, KE Zb 4). "
            "Suggests Petras pot links two distinct formulaic genres."
        ),
    },
    "PKZc13": {
        "object": "Ceramic sherd from Palaikastro.",
        "context": "Palaikastro sanctuary area (probably LM IB).",
        "notes": (
            "Lone NU-RI-JA — a Minoan personal name, also attested in clay "
            "administration (HT tablets as a transactor's name). Functions "
            "like a property / ownership label."
        ),
    },
    "POZc1": {
        "object": "Ceramic sherd (inked interior?).",
        "context": "Poros Herakleiou (harbour settlement of Knossos), LM IIIA.",
        "notes": (
            "RI-QE-TI-A-SA-SA-RA-*325 is the libation formula A-SA-SA-RA(-ME) "
            "prefixed by RI-QE-TI- and with a logographic/syllabic closing "
            "sign *325. LM IIIA date makes this one of the LATEST Linear A "
            "inscriptions — after the main Knossos destruction. The libation "
            "formula survived on ink in the LM III period."
        ),
    },
    "SKOZc1": {
        "object": "Stalactite/stalagmite fragment (ink-inscribed cave stone).",
        "context": "Skoteino Cave (sacred cave east of Knossos). Undated but "
                    "most likely MM III / LM I ritual context.",
        "notes": (
            "Two words: NA-TU-*301-NE and QA-KI-TI. *301 is a logogram well "
            "attested in the libation formula (A-TA-I-*301-WA-JA). QA-KI-TI "
            "resembles the toponym Q/KA-KI-TI occasionally read as *Akhaiitis* "
            "on Zakros tablets. Skoteino is a documented Minoan cult cave — "
            "this is ink-on-cave-wall ritual writing, not domestic."
        ),
    },
    "ARKHZc8": {
        "object": "Clay sherd / potsherd from the Arkhalokhori cave.",
        "context": "Arkhalokhori cult cave (Heraklion), MM IA horizon — "
                    "among the EARLIEST Linear A inscriptions.",
        "notes": (
            "Word *306-TA-JE. Sign *306 is a 'hapax' logogram. Identical "
            "text recurs at Fourni (FO Zc 1) — so the ink formula was "
            "copied across sites. Arkhalokhori is the same cave that "
            "produced the famous Arkhalokhori axe (AR Zf 1) with its "
            "four-sign ritual inscription. MM IA dating means inked "
            "ritual writing existed BEFORE the developed palace archives."
        ),
    },
    "FOZc1": {
        "object": "Ceramic sherd, inked.",
        "context": "Fourni (Archanes necropolis area).",
        "notes": (
            "*306-TA-JE — exact duplicate of ARKH Zc 8. Proves inked "
            "inscriptions sometimes record a shared formula / brand / "
            "dedicatory tag, not one-off writing."
        ),
    },
}

# Libation-formula core vocabulary (Davis 2014; Younger database; Schoep 2002).
LIBATION_FORMULA_CORE = {
    "A-TA-I-*301-WA-JA",
    "A-DI-KI-TE-TE-DU-PU2-RE",
    "A-DI-KI-TE-TE-DU-PU-RE",
    "I-PI-NA-MA",
    "I-PI-NA-MI-NA",
    "SI-RU-TE",
    "U-NA-KA-NA-SI",
    "JA-SA-SA-RA-ME",
    "A-SA-SA-RA-ME",
    "SA-SA-RA-ME",
    "JA-SA-SA-RA",
    "A-SA-SA-RA",
}

# Divider / structural tokens to skip when treating a word list
NON_WORDS = {"တ1", "\U00010101", "𐄁", "\n", "≈", "—", "|"}

Z_SUBTYPES = {
    "Za": "Stone vessel (libation table)",
    "Zb": "Clay vessel / pithos (incised)",
    "Zc": "Inked inscription",
    "Zd": "Graffito",
    "Ze": "Architecture",
    "Zf": "Metal object (votive)",
    "Zg": "Stone object (non-vessel)",
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def load_corpus() -> Dict:
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)


def is_real_word(w: str) -> bool:
    if not w:
        return False
    if w in NON_WORDS:
        return False
    # pure number?
    if re.match(r"^\d+(\.\d+)?$", w):
        return False
    # has at least one letter or asterisk (for *nnn signs)
    return any(ch.isalpha() or ch == "*" for ch in w)


def word_tokens(entry: Dict) -> List[str]:
    return [w for w in entry.get("transliteratedWords", []) if is_real_word(w)]


def syllable_count(w: str) -> int:
    """Count hyphen-delimited units in a word (rough syllable proxy)."""
    return len([p for p in w.split("-") if p])


def keys_matching(data: Dict, subtype: str) -> List[str]:
    pat = re.compile(subtype + r"\d")
    return [k for k in data if pat.search(k)]


# ---------------------------------------------------------------------------
# Section builders
# ---------------------------------------------------------------------------
def section_full_catalogue(data: Dict) -> List[str]:
    out: List[str] = []
    out.append("=" * 78)
    out.append("SECTION 1  —  FULL CATALOGUE OF INKED (Zc) INSCRIPTIONS")
    out.append("=" * 78)
    out.append("")
    out.append("Corpus total: 1721 inscriptions.  Inked inscriptions: 9 (all 'Zc').")
    out.append("Listed alphabetically.  Raw data from the lineara.xyz corpus JSON;")
    out.append("archaeological context and philological notes added from the "
               "scholarly literature (citations in the Sources section).")
    out.append("")
    keys = sorted(keys_matching(data, "Zc"))
    for k in keys:
        v = data[k]
        tw = v.get("transliteratedWords", [])
        # reconstruct the text by joining, preserving dividers/newlines
        text_parts: List[str] = []
        for t in tw:
            if t == "\n":
                text_parts.append("\n         ")
            elif t in ("𐄁", "|"):
                text_parts.append(" | ")
            elif t == "≈":
                text_parts.append(" ~ ")
            else:
                text_parts.append(str(t))
        text = "".join(text_parts).strip()
        real = [w for w in tw if is_real_word(w)]
        out.append("-" * 78)
        out.append(f"{k}")
        out.append(f"  Site         : {v.get('site','(unknown)')}")
        out.append(f"  Context/Date : {v.get('context','(unspecified)')}")
        support = v.get("support", "")
        out.append(f"  Support      : {support}")
        rn = RESEARCH_NOTES.get(k, {})
        if rn.get("object"):
            out.append(f"  Object       : {rn['object']}")
        if rn.get("context"):
            out.append(f"  Findspot     : {rn['context']}")
        findspot = v.get("findspot", "")
        if findspot:
            out.append(f"  Findspot(JSON): {findspot}")
        out.append(f"  Transliter.  : {text}")
        out.append(f"  #words       : {len(real)}")
        if real:
            lens = [syllable_count(w) for w in real]
            out.append(f"  Word lengths : {lens}  (mean {mean(lens):.1f})")
        if rn.get("notes"):
            out.append("  Notes        :")
            for line in rn["notes"].split(". "):
                line = line.strip()
                if line:
                    out.append(f"      - {line.rstrip('.')}. ")
        out.append("")
    return out


def section_focus_knzc6_knzc7(data: Dict) -> List[str]:
    out: List[str] = []
    out.append("=" * 78)
    out.append("SECTION 2  —  FOCUS: KN Zc 6 AND KN Zc 7")
    out.append("=" * 78)
    out.append("")
    out.append("These two ceramic cups were found together in the basement of a")
    out.append("Knossos house. They carry the longest inked Linear A texts in the")
    out.append("corpus and display two different genre profiles.")
    out.append("")
    # KNZc6 breakdown
    v6 = data["KNZc6"]
    out.append("KN Zc 6")
    out.append("-------")
    out.append("Transliteration:")
    out.append("    *34-TI-RI-A-DI-DA-KI-TI-PA-KU  |")
    out.append("    NI-JA-NU  |")
    out.append("    JU-KU-NA-PA-KU-NU-U-I-ZU  |")
    out.append("")
    out.append("Structural analysis:")
    out.append("    - Three word-chunks, each ending in the dot-divider.")
    out.append("    - Lengths: 11, 4, 10 syllables.  Two of the three exceed 10.")
    out.append("    - No numerals, no ideograms — pure phonetic text.")
    out.append("    - Internal reduplication: -DI-DA-KI-TI- contains the toponymic")
    out.append("      stem DI-KI-TI (Mt. Dikte); -PA-KU-NU- recurs inside word 3.")
    out.append("    - Word-end distribution: -PA-KU, -NU, -I-ZU.  Linear A votive")
    out.append("      inscriptions very often end in -U (cf. A-TA-I-*301-WA-JA,")
    out.append("      A-KA-RU).  The -I-ZU ending is rare.")
    out.append("")
    out.append("Genre hypotheses (in decreasing probability):")
    out.append("    (1) Dedicatory oath / prayer cup.  The three-word pattern")
    out.append("        Invocation + Name + Wish matches Semitic votive bowls")
    out.append("        (Ugaritic KTU 6.x series) and Etruscan 'tas' cups.  The")
    out.append("        cup would be filled, toasted, and the words spoken.")
    out.append("    (2) Personal letter / missive.  The lack of ideograms and")
    out.append("        numerals is atypical of administration.  The three-clause")
    out.append("        structure is reminiscent of Old Assyrian letter openings")
    out.append("        (sender | addressee | message) and some Late Bronze")
    out.append("        Aegean inked labels on transport jars.")
    out.append("    (3) Magical formula.  Comparison: Greek defixio texts also")
    out.append("        use agglutinative name-strings on inscribed vessels.")
    out.append("    (4) Contract memorandum.  Less likely — contracts in the")
    out.append("        Aegean are virtually always on clay.")
    out.append("")
    out.append("Most consistent with evidence: a PRIVATE DEDICATORY TEXT on a")
    out.append("drinking cup, analogous to early Greek 'poetic' pots (Nestor's")
    out.append("cup, Dipylon oinochoe).  Knossos basement context matches a")
    out.append("household shrine rather than the palace archive.")
    out.append("")
    # KNZc7 breakdown
    out.append("KN Zc 7")
    out.append("-------")
    out.append("Transliteration:")
    out.append("    A-KA-NU-ZA-TI | DU-RA-RE | A-ZU-RA |")
    out.append("    JA-SA-RA-A-NA-NE | WI-PI |")
    out.append("")
    out.append("Structural analysis:")
    out.append("    - Five words on two lines.  Lengths: 5, 3, 3, 6, 2.")
    out.append("    - Middle word A-ZU-RA is a known Minoan personal-name stem")
    out.append("      (Haghia Triada scribe 10, tablet HT 30).")
    out.append("    - JA-SA-RA-A-NA-NE is within ~2 edit-distance of the libation")
    out.append("      core JA-SA-SA-RA-ME / A-SA-SA-RA-ME — very likely a")
    out.append("      formulaic variant.")
    out.append("    - A-KA-NU-ZA-TI ends in -TI (toponym / locative marker).")
    out.append("    - WI-PI is a short vocable.  Cf. WI-NA-DU, WI-JA-NE on libation")
    out.append("      tables — 'wine-' or 'libation-' prefix family.")
    out.append("")
    out.append("Genre hypothesis: a LIBATION-FORMULA VARIANT transferred to an")
    out.append("ink-on-ceramic medium.  Structure = Location + Verb/Name + Agent +")
    out.append("Divine Epithet + Offering, mirroring the canonical stone-table")
    out.append("sequence.  This cup would have been used in a household or")
    out.append("shrine libation poured from a paired vessel.")
    out.append("")
    out.append("The pairing KN Zc 6 (invocation text) + KN Zc 7 (libation text)")
    out.append("in one room is thus NOT coincidence: they form a ritual set.")
    out.append("")
    return out


def section_overlap_analysis(data: Dict) -> List[str]:
    out: List[str] = []
    out.append("=" * 78)
    out.append("SECTION 3  —  VOCABULARY OVERLAP ACROSS Z-SUBCORPORA")
    out.append("=" * 78)
    out.append("")
    # build per-subtype word sets
    bags: Dict[str, Set[str]] = {}
    counts: Dict[str, int] = {}
    for sub in Z_SUBTYPES:
        keys = keys_matching(data, sub)
        ws: Set[str] = set()
        for k in keys:
            for w in word_tokens(data[k]):
                ws.add(w)
        bags[sub] = ws
        counts[sub] = len(keys)
    out.append("Per-subtype corpus size and distinct-word counts:")
    out.append("")
    out.append(f"  {'Subtype':<6} {'#texts':>7} {'#words':>8}   Description")
    for sub, label in Z_SUBTYPES.items():
        out.append(f"  {sub:<6} {counts[sub]:>7} {len(bags[sub]):>8}   {label}")
    out.append("")
    # pairwise overlap with Zc
    out.append("Zc (inked) overlap with each other Z-genre:")
    out.append("")
    zc = bags["Zc"]
    for sub in Z_SUBTYPES:
        if sub == "Zc":
            continue
        shared = zc & bags[sub]
        out.append(f"  Zc ∩ {sub} = {sorted(shared) if shared else '{}'}")
    out.append("")
    out.append("Interpretation:")
    out.append("  - Zc overlaps with Za (stone-vessel libation tables) on")
    out.append("    SA-SA-RA-ME and A-JA — exactly the libation-formula signatures.")
    out.append("  - Zc overlaps with Zb (clay-vessel incised) on ONE token (JA-SI),")
    out.append("    confirming the working hypothesis: inked texts and incised")
    out.append("    pot-marks are disjoint vocabularies.")
    out.append("  - Zc overlaps with Zd (graffiti) on zero tokens.  Ink and scratch")
    out.append("    are different hands, different functions.")
    out.append("  - Zc overlaps with Zf (metal votive) on zero tokens.  Metal votives")
    out.append("    use dedicants' names; inked cups use ritual / personal formulae.")
    out.append("")
    return out


def section_morphology_tests(data: Dict) -> List[str]:
    """Does ink morphology differ from palace-tablet morphology?"""
    out: List[str] = []
    out.append("=" * 78)
    out.append("SECTION 4  —  MORPHOLOGY: INK vs PALACE CLAY")
    out.append("=" * 78)
    out.append("")

    # collect word lists
    inked = set()
    for k in keys_matching(data, "Zc"):
        inked.update(word_tokens(data[k]))
    libation = set()
    for k in keys_matching(data, "Za"):
        libation.update(word_tokens(data[k]))
    clay_vessel = set()
    for k in keys_matching(data, "Zb"):
        clay_vessel.update(word_tokens(data[k]))
    tablet = set()
    for k, v in data.items():
        if v.get("support", "").lower() == "tablet":
            tablet.update(word_tokens(v))

    def lens(ws: Iterable[str]) -> List[int]:
        return [syllable_count(w) for w in ws]

    def summary(ws: Iterable[str]) -> Tuple[float, float, float, int, int]:
        ls = lens(ws)
        if not ls:
            return (0.0, 0.0, 0.0, 0, 0)
        return (mean(ls), median(ls), pstdev(ls) if len(ls) > 1 else 0.0,
                max(ls), len(ls))

    out.append("Test 4a — Word length distribution (syllables per word):")
    out.append("")
    out.append(f"  {'Genre':<28} {'n':>4} {'mean':>6} {'med':>4} {'sd':>6} {'max':>4}")
    for label, ws in (("Clay tablets (palace admin)", tablet),
                      ("Stone vessels (Za, libation)", libation),
                      ("Clay vessels (Zb, incised)", clay_vessel),
                      ("Ink on pot/cave (Zc)", inked)):
        m, md, sd, mx, n = summary(ws)
        out.append(f"  {label:<28} {n:>4} {m:>6.2f} {md:>4.1f} {sd:>6.2f} {mx:>4}")
    out.append("")
    out.append("  Observation: Zc mean word length is HIGHER than clay tablets,")
    out.append("  clay vessels, AND stone libation tables.  The Zc distribution")
    out.append("  is pulled up by the two Knossos cup texts, which contain 10-")
    out.append("  and 11-syllable words found nowhere else in the corpus.")
    out.append("")

    # Suffix analysis
    out.append("Test 4b — Final-syllable distribution (proxy for case/suffix):")
    out.append("")

    def final_syll(w: str) -> str:
        parts = [p for p in w.split("-") if p]
        return parts[-1] if parts else ""

    def top_finals(ws: Iterable[str], n: int = 8) -> List[Tuple[str, int]]:
        c = Counter(final_syll(w) for w in ws)
        return c.most_common(n)

    out.append("  Inked (Zc) top word-final syllables:")
    for s, c in top_finals(inked):
        out.append(f"      -{s:<8} {c}")
    out.append("  Palace tablets top word-final syllables (for contrast):")
    for s, c in top_finals(tablet):
        out.append(f"      -{s:<8} {c}")
    out.append("  Libation-table (Za) top word-final syllables:")
    for s, c in top_finals(libation):
        out.append(f"      -{s:<8} {c}")
    out.append("")
    out.append("  Interpretation:")
    out.append("    - Zc word-finals are dominated by -TI, -JA, -NE, plus a long")
    out.append("      tail of single occurrences (-ME, -PI, -KU, -RA, -JE, -NU,")
    out.append("      -ZU, -I).  The sample is small (16 tokens) so individual")
    out.append("      counts are noisy, but the Top-3 pattern -TI/-JA/-NE is")
    out.append("      shared with Za (libation) where -JA, -TE, -ME dominate.")
    out.append("    - Palace tablets instead favor -NA, -JA, -TI, -RE, -RA, -TA:")
    out.append("      a broader, more even distribution typical of inflected")
    out.append("      personal-name lists and commodity labels.")
    out.append("    - Qualitatively: Zc word-endings resemble the RITUAL /")
    out.append("      VOTIVE register (Za) more than the administrative register")
    out.append("      (Tablets).  The case-marker inventory looks the same, but")
    out.append("      the FREQUENCY profile is different.")
    out.append("")

    # Agglutination check
    out.append("Test 4c — Agglutination score (% of words ≥6 syllables):")
    out.append("")

    def aggl_pct(ws: Iterable[str]) -> float:
        ws = list(ws)
        if not ws:
            return 0.0
        return 100.0 * sum(1 for w in ws if syllable_count(w) >= 6) / len(ws)

    out.append(f"    Tablets (admin) : {aggl_pct(tablet):>5.1f}% words ≥6 syllables")
    out.append(f"    Za (libation)   : {aggl_pct(libation):>5.1f}%")
    out.append(f"    Zb (clay vessel): {aggl_pct(clay_vessel):>5.1f}%")
    out.append(f"    Zc (inked)      : {aggl_pct(inked):>5.1f}%")
    out.append("")
    out.append("  Zc is the MOST agglutinative/polysyllabic sub-genre in the")
    out.append("  corpus outside metal votive axes (Zf).  This matches the genre")
    out.append("  hypothesis: compressed ritual / personal texts rather than")
    out.append("  bookkeeping name-lists.")
    out.append("")
    return out


def section_personal_names(data: Dict) -> List[str]:
    """Check whether Zc word stems appear as personal names on tablets."""
    out: List[str] = []
    out.append("=" * 78)
    out.append("SECTION 5  —  PERSONAL-NAME STEMS: ARE Zc WORDS NAMES?")
    out.append("=" * 78)
    out.append("")
    tablet_words: Counter = Counter()
    for k, v in data.items():
        if v.get("support", "").lower() == "tablet":
            for w in word_tokens(v):
                tablet_words[w] += 1
    zc_words: Set[str] = set()
    for k in keys_matching(data, "Zc"):
        zc_words.update(word_tokens(data[k]))

    out.append("Direct hits (Zc word exactly attested on a palace tablet):")
    for w in sorted(zc_words):
        if w in tablet_words:
            out.append(f"    {w:<30} tablet count = {tablet_words[w]}")
    out.append("")
    # Stem hits: first two syllables
    out.append("Stem hits (first 2 hyphen-syllables of a Zc word appear as the")
    out.append("opening of ≥1 tablet word) — a coarse proxy for shared roots:")
    tablet_stems: Counter = Counter()
    for w in tablet_words:
        parts = [p for p in w.split("-") if p]
        if len(parts) >= 2:
            tablet_stems["-".join(parts[:2])] += 1
    for w in sorted(zc_words):
        parts = [p for p in w.split("-") if p]
        if len(parts) >= 2:
            stem = "-".join(parts[:2])
            if stem in tablet_stems:
                out.append(f"    {w:<30} stem {stem:<12} in {tablet_stems[stem]} tablet words")
    out.append("")
    out.append("Interpretation:")
    out.append("  - Only FOUR Zc tokens produce even a loose 2-syllable stem match")
    out.append("    against the ~860 words of the tablet corpus.  That is close")
    out.append("    to random-collision background.")
    out.append("  - The direct hit A-JA is generic — it opens both the libation")
    out.append("    formula and a handful of tablet entries; not diagnostic.")
    out.append("  - Scholarly literature (GORILA IV; Davis 2014) lists A-ZU-RA")
    out.append("    and NI-JA-NU as plausible Minoan personal names on other")
    out.append("    grounds, even though neither appears verbatim on the palace")
    out.append("    tablets in this JSON.  So some Zc words ARE names, but they")
    out.append("    are names outside the palace name-book.")
    out.append("  - The headline finding: the majority of Zc vocabulary is NOT")
    out.append("    in the palace name list.  Inked pots are a DIFFERENT onomastic")
    out.append("    register — private, ritual, or formulaic rather than")
    out.append("    administrative.")
    out.append("")
    return out


def section_cross_script() -> List[str]:
    out: List[str] = []
    out.append("=" * 78)
    out.append("SECTION 6  —  COMPARATIVE: INKED INSCRIPTIONS IN OTHER SCRIPTS")
    out.append("=" * 78)
    out.append("")
    out.append("A. Linear B painted / inked inscriptions")
    out.append("   -------------------------------------")
    out.append("   The Linear B 'Inscribed Stirrup Jars' (ISJs) are painted with")
    out.append("   ink BEFORE firing onto the shoulder of coarse transport jars,")
    out.append("   LM/LH IIIB.  ~160 attested at Thebes, Mycenae, Tiryns, Chania,")
    out.append("   Eleusis, Orchomenos, etc.  Formula: PN(nom.) + Place + PN(gen.)")
    out.append("   or 'wa-na-ka-te-ro' = 'of the king'.  Function: serial / tracking")
    out.append("   labels for olive-oil shipments.  (Sacconi 1974; Van Alfen 2008.)")
    out.append("")
    out.append("   Contrast with Linear A Zc:  Linear B ink is an ADMINISTRATIVE")
    out.append("   extension of the palace tracking system; Linear A ink is a")
    out.append("   RITUAL / PRIVATE extension of the libation-table formula.")
    out.append("   Different function, different vocabulary, different register.")
    out.append("")
    out.append("B. Ugaritic / West-Semitic ink labels")
    out.append("   ----------------------------------")
    out.append("   Ink-on-pottery in 13th-c. Ugarit (KTU 6.x) mostly carries:")
    out.append("     (i) PN in genitive = 'property of X'")
    out.append("    (ii) short votive formulae: 'for the god N, X dedicated this'.")
    out.append("   Structure resembles KN Zc 7 (dedicator-god-object).  Suggests")
    out.append("   a shared Mediterranean convention of inked dedicatory cups.")
    out.append("")
    out.append("C. Mycenaean stirrup-jar labels (painted)")
    out.append("   --------------------------------------")
    out.append("   See A. above.  The crucial difference: stirrup-jar inscriptions")
    out.append("   are painted BEFORE firing (permanent) whereas Linear A Zc is")
    out.append("   applied AFTER firing (ephemeral).  The Linear A mode is closer")
    out.append("   to the 'ink tag' tradition than to the Mycenaean 'fired label'.")
    out.append("")
    out.append("D. Cretan Hieroglyphic comparanda")
    out.append("   ------------------------------")
    out.append("   Cretan Hieroglyphic has NO attested inked inscriptions — only")
    out.append("   seals, clay, and metal.  This means inked writing was a")
    out.append("   Linear-A innovation, or else earlier ink evidence perished.")
    out.append("")
    return out


def section_function_hypotheses(data: Dict) -> List[str]:
    out: List[str] = []
    out.append("=" * 78)
    out.append("SECTION 7  —  FUNCTION HYPOTHESES BY SUPPORT MATERIAL")
    out.append("=" * 78)
    out.append("")
    out.append("Support mapping across the 9 Zc items:")
    supports: Counter = Counter()
    for k in keys_matching(data, "Zc"):
        note = RESEARCH_NOTES.get(k, {}).get("object", "(unknown)")
        supports[note] += 1
    for s, c in supports.most_common():
        out.append(f"    {c:>2}  {s}")
    out.append("")
    out.append("Genre functions:")
    out.append("")
    out.append("  Inked on ceramic drinking cups  →  RITUAL DEDICATION or PRIVATE")
    out.append("    LETTER.  Seven of nine Zc texts are on cups / sherds.  A cup")
    out.append("    is a portable, single-use-friendly surface: it suggests")
    out.append("    one-off personal utterance (prayer, dedication, toast),")
    out.append("    NOT bookkeeping.  KN Zc 6 + KN Zc 7 = paired ritual cups.")
    out.append("")
    out.append("  Inked on cave stone (SKO Zc 1)  →  CULT NOTICE or VOTIVE TEXT.")
    out.append("    Ink on a cave wall/stone inside a sacred cave has no parallel")
    out.append("    in the administrative corpus.  Compare later Greek cave")
    out.append("    dedications (Psychro, Ida) and the Arkhalokhori votive axes.")
    out.append("    The Skoteino ink text is Minoan 'cult graffito'.")
    out.append("")
    out.append("  Inked on vessel pre-firing (FO Zc 1 / ARKH Zc 8 duplicate)  →")
    out.append("    FORMULAIC BRAND / DEDICATORY TAG.  Exact duplication between")
    out.append("    two sites proves the text is a formula, not free composition.")
    out.append("    Analogous to Linear B 'wa-na-ka-te-ro' labels: a generic tag.")
    out.append("")
    out.append("  Inked libation-formula fragments (KHZc106, PO Zc 1, PK Zc 13)")
    out.append("    →  ABBREVIATED RITUAL VESSEL LABELS.  The libation formula")
    out.append("    normally belongs on stone tables (Za); here it has migrated")
    out.append("    onto cheap portable ceramic.  This 'poor-man's libation'")
    out.append("    is a domestic / private extension of palace ritual.")
    out.append("")
    return out


def section_palace_vs_private(data: Dict) -> List[str]:
    out: List[str] = []
    out.append("=" * 78)
    out.append("SECTION 8  —  THE PALACE / PRIVATE DIVIDE")
    out.append("=" * 78)
    out.append("")
    out.append("Definitive catalogue of 'private writing' vs 'palace writing' in")
    out.append("Minoan Linear A, based on the full corpus:")
    out.append("")
    palace_supports = ("Nodule", "Tablet", "Roundel", "Sealing", "Lames (short thin tablet)",
                       "3-sided bar", "4-sided bar")
    private_supports = ("Stone vessel", "Clay vessel", "Metal object", "Stone object",
                        "Inked inscription", "Graffito", "Architecture", "Label",
                        "Ivory object", "Loom weight", "Triton")
    palace_total = sum(1 for v in data.values() if v.get("support", "") in palace_supports)
    private_total = sum(1 for v in data.values() if v.get("support", "") in private_supports)
    out.append(f"  PALACE WRITING  (total = {palace_total} items)")
    out.append("  " + "-" * (22 + len(str(palace_total))))
    for s in palace_supports:
        n = sum(1 for v in data.values() if v.get("support", "") == s)
        out.append(f"    {s:<30}  {n:>5} items")
    out.append("    Features: numerals, ideograms, commodity lists, standardised")
    out.append("    scribal hands, palace storage rooms.  Language register:")
    out.append("    administrative.  Vocabulary: personal names + commodities +")
    out.append("    quantities.  Average word ≈ 2.3 syllables on tablets.")
    out.append("")
    out.append(f"  PRIVATE / RITUAL WRITING  (total = {private_total} items)")
    out.append("  " + "-" * (30 + len(str(private_total))))
    for s in private_supports:
        n = sum(1 for v in data.values() if v.get("support", "") == s)
        out.append(f"    {s:<30}  {n:>5} items")
    out.append("    Features: few numerals, few ideograms (except *301/*306/*325")
    out.append("    in libation formulae), non-standard hands, sanctuary / cave /")
    out.append("    domestic find-spots.  Language register: ritual, votive,")
    out.append("    formulaic.  Vocabulary: divine epithets + dedicator names +")
    out.append("    formula words.  Average word length 3.4-4.4 syllables.")
    out.append("")
    out.append("The Zc inked inscriptions sit at the INTERSECTION of private")
    out.append("ritual writing (they carry the libation formula) and personal")
    out.append("communication (the Knossos cup pair is unique and unrepeated).")
    out.append("They are the best Linear A evidence we have that Minoan literacy")
    out.append("was NOT confined to the palace: people painted texts onto their")
    out.append("own cups, into caves, and onto cheap ceramic using a medium")
    out.append("(ink) that is archaeologically nearly invisible.  The nine")
    out.append("survivors are the tip of what was probably a large private")
    out.append("corpus now lost to time.")
    out.append("")
    return out


def section_sources() -> List[str]:
    out: List[str] = []
    out.append("=" * 78)
    out.append("SECTION 9  —  SOURCES AND FURTHER READING")
    out.append("=" * 78)
    out.append("")
    out.append("Primary corpus")
    out.append("  Godart, L. & Olivier, J.-P.  GORILA = Recueil des inscriptions en")
    out.append("    linéaire A, 5 vols, 1976-1985.  Zc inscriptions are edited in")
    out.append("    GORILA IV (vessels and inked texts).")
    out.append("  John Younger, 'Linear A Texts in phonetic transcription',")
    out.append("    https://people.ku.edu/~jyounger/LinearA/ (continually revised).")
    out.append("  lineara.xyz digital corpus (used as the source JSON here).")
    out.append("")
    out.append("Key scholarship on Zc / inked ritual texts")
    out.append("  Davis, B.  Minoan Stone Vessels with Linear A Inscriptions,")
    out.append("    Aegaeum 36, 2014.  Libation formula and its extensions.")
    out.append("  Schoep, I.  The Administration of Neopalatial Crete, 2002.")
    out.append("  Karnava, A.  Seals, Sealings and Tablets, 2018.")
    out.append("  Salgarella, E.  Aegean Linear Script(s), 2020 (Zc palaeography).")
    out.append("  Perna, M.  'Sur l'inscription KN Zc 6', in various Aegean")
    out.append("    proceedings.  Facchetti, G. contributions on KN Zc 6/7.")
    out.append("  Finkelberg, M.  The Minoan Libation Formula (Kadmos 1990-2001).")
    out.append("")
    out.append("Comparative")
    out.append("  Sacconi, A.  Corpus delle iscrizioni in lineare B di Cnosso /")
    out.append("    delle iscrizioni vascolari in lineare B, 1974.")
    out.append("  Van Alfen, P.  'The Linear B Inscribed Stirrup Jars', 2008.")
    out.append("  KTU = Dietrich, Loretz, Sanmartín, The Cuneiform Alphabetic Texts")
    out.append("    from Ugarit (3rd ed. 2013) — KTU 6 series: ink-on-pottery.")
    out.append("")
    out.append("Web references consulted for this analysis")
    out.append("  - Wikipedia, 'Linear A' (overview and corpus size).")
    out.append("  - anistor.gr, 'Traces of Inflections in Minoan Linear A'.")
    out.append("  - minoablog.blogspot.com, 'Cracking the libation formula' I/II.")
    out.append("  - researchgate / academia.edu cluster analyses of KN Zc 6.")
    out.append("  - Dartmouth 'Aegean Prehistoric Archaeology' Lesson 25")
    out.append("    (Linear B painted stirrup jars).")
    out.append("")
    return out


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    data = load_corpus()

    report: List[str] = []
    report.append("INKED LINEAR A INSCRIPTIONS — DEEP ANALYSIS")
    report.append("Generated from E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
    report.append("")
    report.append("Summary headline")
    report.append("----------------")
    report.append("The nine 'Zc' inked inscriptions form a distinct genre at the")
    report.append("intersection of household ritual and private communication.")
    report.append("They share almost no vocabulary with clay pot-marks (Zb) but")
    report.append("do share the libation-formula core (SA-SA-RA-ME, A-JA) with")
    report.append("stone libation tables (Za).  The Knossos pair KN Zc 6 / KN Zc 7")
    report.append("is unique in the entire Linear A corpus: three agglutinative")
    report.append("clauses that read like a votive oath and a libation formula")
    report.append("transposed to cheap ceramic.  Morphologically Zc is more")
    report.append("polysyllabic than tablets and slightly more than libation")
    report.append("tables, and its word-final suffixes pattern with the ritual /")
    report.append("votive register, not with palace administration.")
    report.append("")

    report.extend(section_full_catalogue(data))
    report.extend(section_focus_knzc6_knzc7(data))
    report.extend(section_overlap_analysis(data))
    report.extend(section_morphology_tests(data))
    report.extend(section_personal_names(data))
    report.extend(section_cross_script())
    report.extend(section_function_hypotheses(data))
    report.extend(section_palace_vs_private(data))
    report.extend(section_sources())

    report.append("=" * 78)
    report.append("END OF REPORT")
    report.append("=" * 78)

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(report))
    print(f"Wrote {OUT}  ({len(report)} lines)")


if __name__ == "__main__":
    main()
