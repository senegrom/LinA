"""
Testable predictions of the Tyrsenian hypothesis.

A good scientific hypothesis makes predictions that can be tested
against future data. This script catalogues the concrete, falsifiable
predictions our Minoan-as-Tyrsenian hypothesis makes.

Anyone encountering a new Linear A inscription should be able to check
these predictions. If they consistently fail, the hypothesis is wrong.
"""
OUT = "E:/OneDrive/Coding/LinA/analysis/testable_predictions_results.txt"

PREDICTIONS = [
    # (Prediction, Justification, How to test)
    (
        "New Linear A dedicatory inscriptions will contain -SI or -TI suffixes",
        "-SI (pertinentive 'for X') and -TI (locative 'at X') are the canonical case endings for dedicatory constructions in Tyrsenian. Any newly discovered ritual inscription should show at least one of these.",
        "Check new stone-vessel / votive inscriptions for -SI or -TI in the final word."
    ),
    (
        "Future Minoan divine-name discoveries will show the -ME/-MA suffix or the JA-/A- prefix pattern",
        "Divine names in our corpus consistently carry the -ME/-MA pronominal suffix and JA-/A- vocative prefix (matching the Tyrsenian vocative construction).",
        "Check any new suspected divine-name in a ritual context for these affixes."
    ),
    (
        "Personal names will cluster around 2-4 syllables with -NU/-RE/-RO/-RU endings",
        "The Tyrsenian onomastic system uses these name-ending suffixes (cf. Etruscan -na gentilicium, -e dative, personal-name endings).",
        "New personal names found on tablets should follow this length and ending pattern."
    ),
    (
        "New inscriptions at peak sanctuaries will contain libation formula elements (A-TA-I-*301-WA-JA, JA-SA-SA-RA-ME, I-PI-NA-MA, SI-RU-TE)",
        "These elements are highly consistent across peak sanctuary sites.",
        "Check any new sanctuary stone vessel for at least one formula element."
    ),
    (
        "Longer unknown Linear A words will decompose into recognised prefix + stem + suffix",
        "Our morphological analysis shows productive prefixing and suffixing.",
        "For any new 5+ syllable word, test whether it contains a known prefix (A-TA-, JA-, U-NA-, I-) and a known suffix (-SI, -TI, -NA, -TE, -ME, -MA, -JA, -RE)."
    ),
    (
        "Admin tablets will follow the WLN pattern (Name + Logogram + Number)",
        "This is the canonical Minoan tablet entry format, attested in ~40% of admin lines.",
        "Check any newly discovered admin tablet line for the WLN sequence."
    ),
    (
        "New Linear A tablets with KU-RO will have sum-verifiable arithmetic",
        "We verified arithmetic on HT 85a, HT 117, HT 13, HT 9a, HT 9b, HT 122b. The pattern is highly regular.",
        "For any new KU-RO tablet, sum the entry quantities and check equality (within fraction/damage tolerance)."
    ),
    (
        "Place names at new Cretan sites will show Minoan toponymic suffixes -TO, -SU, -TA, -NA",
        "Pre-Greek toponyms in later Greek end in -nthos (LA -TO), -ssos (LA -SU), -nda (LA -TA), -na (LA -NA).",
        "New suspected place names should end in one of these syllables."
    ),
    (
        "Eteocretan inscriptions (east Cretan, ~600-300 BCE) will preserve A-TA/et, -i locative, -na pertinentive",
        "These are the Minoan → Eteocretan continuity markers.",
        "Check any new Eteocretan inscription for these morphological elements."
    ),
    (
        "Cypro-Minoan texts will show -TI-dominant morphology (>30% of multi-syl words end in -TI)",
        "Our previous analysis showed -TI at 35% of Cypro-Minoan multi-syllable words, compatible with Minoan's case system preserved in Cyprus.",
        "For any substantial Cypro-Minoan find, tabulate final-syllable frequency and check the -TI rate."
    ),
    (
        "Future corpus expansion will NOT find Etruscan numbers (ci, sa, mach, huth, semph, cezp) in Linear A",
        "Minoan diverged from the Italic branch of Tyrsenian before these specific number words existed.",
        "A new Linear A number-word finding could falsify this: it should NOT look like Etruscan numerals."
    ),
    (
        "New long inscriptions will NOT show Hurrian-style case stacking (ERG + ABS on nouns)",
        "Minoan case system appears to be agglutinative-single-case, not Hurrian double-case.",
        "Any future Linear A text with apparent double case marking would falsify the Tyrsenian-not-Hurrian hypothesis."
    ),
    (
        "The Phaistos Disc will NOT be readable under a language different from Linear A",
        "Brent Davis (2018) statistical analysis + our Tyrsenian reading support same-language hypothesis.",
        "If a convincing non-Tyrsenian reading of the Disc emerges, the hypothesis weakens."
    ),
    (
        "Sign *301 will turn out to have a phonetic value of JO or something very close (like JU or JE allophone)",
        "The J-series gap in Linear B (missing JO) combined with *301's high frequency (290x) and distributional profile makes JO the strongest candidate.",
        "If a bilingual text or new distributional data reveals *301 = something totally different (say, CHO or an obstruent), the hypothesis weakens."
    ),
    (
        "Minoan place names like KU-NI-SU (proposed Knossos) will be found in Hittite or Egyptian texts with Anatolian-like spellings",
        "If Minoan was Tyrsenian with Anatolian cult influence, Cretan place names should appear in Hittite or Egyptian bureaucratic records from the Bronze Age.",
        "Check Ugaritic, Hittite, and Egyptian administrative tablets and Aegean-toponym lists for Minoan names."
    ),
]

def main():
    out = []
    out.append("=" * 80)
    out.append("TESTABLE PREDICTIONS OF THE TYRSENIAN-MINOAN HYPOTHESIS")
    out.append("=" * 80)
    out.append(f"""
A scientific hypothesis must be falsifiable. Our analysis concludes
that Minoan is a Tyrsenian language with ~65% grammatical understanding.
This document enumerates {len(PREDICTIONS)} concrete predictions that
future evidence can test.

If several of these predictions fail, the hypothesis must be revised.
""")

    for i, (pred, justify, test) in enumerate(PREDICTIONS, 1):
        out.append(f"\n" + "=" * 80)
        out.append(f"PREDICTION {i}")
        out.append("=" * 80)
        out.append(f"\nCLAIM:")
        out.append(f"  {pred}")
        out.append(f"\nJUSTIFICATION:")
        out.append(f"  {justify}")
        out.append(f"\nHOW TO TEST:")
        out.append(f"  {test}")

    out.append("\n" + "=" * 80)
    out.append("HOW TO EVALUATE THE HYPOTHESIS IN THE FUTURE")
    out.append("=" * 80)
    out.append("""
1. Collect new Linear A inscriptions as they are excavated.
2. For each, check how many of the above predictions HOLD vs FAIL.
3. If >80% of predictions hold, the hypothesis is further supported.
4. If 50-80% hold, the hypothesis is partially correct but needs revision.
5. If <50% hold, the Tyrsenian hypothesis should be REJECTED.

Most critical single-test scenarios:

• A bilingual Minoan-Akkadian (or Minoan-Egyptian) inscription would
  DEFINITIVELY settle the language question in a single document.
• A new long ritual inscription without any -SI/-TI/-NA suffixes would
  strongly undermine the Tyrsenian hypothesis.
• A second attested deity with clearly Etruscan-cognate name (beyond
  SA-SA-RA ~ ishasara) would strongly SUPPORT the hypothesis.

The COST of falsification is manageable: the analysis framework could
be adapted for whatever family turns out to be correct (Anatolian,
Tyrsenian, isolate, or other), with most structural findings
(morphology, admin organisation, divine cult, fraction system)
remaining valid regardless.
""")

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print(f"Done. Results in {OUT}")
    print(f"  {len(PREDICTIONS)} testable predictions catalogued")

if __name__ == "__main__":
    main()
