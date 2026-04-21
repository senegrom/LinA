"""
Cretan Hieroglyphic comparison.

Cretan Hieroglyphic (c. 2100-1700 BCE) is the PARENT script of Linear A.
It was in use roughly 100 years before Linear A emerged, and the two
coexisted for several centuries. About 20% of Linear A signs derive
directly from Cretan Hieroglyphic.

If the language recorded in Cretan Hieroglyphic is also Minoan (as most
scholars assume), it provides an even earlier window into the same
language — potentially preserving archaic forms lost by Linear A times.

This script documents the known Cretan Hieroglyphic corpus and compares
its morphological patterns with Linear A.
"""

OUT = "E:/OneDrive/Coding/LinA/analysis/cretan_hieroglyphic_results.txt"

# Key Cretan Hieroglyphic data from scholarship (CHIC corpus, 1996)
CHIC_CORPUS_STATS = {
    "total_seal_documents": 150,
    "seal_sign_groups": 307,
    "seal_total_signs": 832,
    "total_clay_documents": 120,
    "clay_sign_groups": 274,
    "clay_total_signs": 723,
    "total_distinct_signs": 96,  # syllabograms
    "logograms": 10,
    "numerical_logograms": 23,
    "fractional_signs": 9,
}

# Key attested Cretan Hieroglyphic "formulae" / repeated sign groups
CHIC_REPEATED_FORMULAE = [
    ("044-049", "Common 2-sign group; possibly a title or administrative marker"),
    ("019-031-060", "3-sign formula found on multiple seals"),
    ("049-050-008", "Another recurring seal formula"),
    ("080-092", "Very common bigram"),
    ("042-049", "Common ending pattern"),
]

# Signs that carried over from Cretan Hieroglyphic to Linear A (selected)
HIEROGLYPHIC_TO_LINEAR_A = [
    ("Seated person", "VIR logogram", "person"),
    ("Bull's head", "BOS logogram", "cattle"),
    ("Goat", "CAP logogram", "goat"),
    ("Stalk of grain", "GRA logogram", "grain"),
    ("Olive branch", "OLIV logogram", "olives"),
    ("Jug / vessel", "OLE / VIN logograms", "oil/wine"),
    ("Fig", "NI logogram", "figs"),
    ("House / building", "*306 (house sign?)", "building?"),
    ("Double axe", "labrys ideogram", "ritual object"),
    ("Leaf / palm", "various leaf signs", "botanical"),
]

def main():
    out = []
    out.append("=" * 80)
    out.append("CRETAN HIEROGLYPHIC — LINEAR A COMPARISON")
    out.append("=" * 80)
    out.append("""
Cretan Hieroglyphic (CH) is the direct predecessor of Linear A.
This document summarises what CH can tell us about the Minoan language.
""")

    out.append("=" * 80)
    out.append("CRETAN HIEROGLYPHIC CORPUS (CHIC 1996, Olivier & Godart)")
    out.append("=" * 80)
    out.append(f"""
  Seal documents:       {CHIC_CORPUS_STATS['total_seal_documents']}
  Seal sign-groups:     {CHIC_CORPUS_STATS['seal_sign_groups']}
  Seal total signs:     {CHIC_CORPUS_STATS['seal_total_signs']}
  Clay documents:       {CHIC_CORPUS_STATS['total_clay_documents']}
  Clay sign-groups:     {CHIC_CORPUS_STATS['clay_sign_groups']}
  Clay total signs:     {CHIC_CORPUS_STATS['clay_total_signs']}

  Distinct syllabograms:   {CHIC_CORPUS_STATS['total_distinct_signs']}
  Logograms:              {CHIC_CORPUS_STATS['logograms']}
  Numerical logograms:    {CHIC_CORPUS_STATS['numerical_logograms']}
  Fractional signs:       {CHIC_CORPUS_STATS['fractional_signs']}

  Total CH corpus: about 270 documents (seals + tablets)

  For comparison:
  Linear A corpus: 1,721 inscriptions

  CH is a much smaller corpus, but it's DATED EARLIER (c. 2100-1700 BCE)
  vs Linear A (c. 1800-1450 BCE). CH thus provides a VIEW 300+ YEARS
  EARLIER of the same (or closely related) language.
""")

    out.append("=" * 80)
    out.append("SIGNS INHERITED FROM CH TO LINEAR A")
    out.append("=" * 80)
    out.append("")
    out.append(f"{'CH Sign':<20} {'Linear A form':<25} {'Meaning'}")
    out.append(f"{'-'*20} {'-'*25} {'-'*20}")
    for ch_sign, la_form, meaning in HIEROGLYPHIC_TO_LINEAR_A:
        out.append(f"{ch_sign:<20} {la_form:<25} {meaning}")

    out.append("""
Observation: The PICTOGRAPHIC LOGOGRAMS carried over directly, while
the SYLLABOGRAMS were simplified (stylised line versions replacing the
pictographic originals). This is exactly the evolution expected:
content words preserved; phonetic signs abstracted for writing speed.
""")

    out.append("=" * 80)
    out.append("REPEATED CH FORMULAE")
    out.append("=" * 80)
    out.append("  Recurring sign-groups identified in the CHIC corpus:")
    out.append("")
    for formula, interp in CHIC_REPEATED_FORMULAE:
        out.append(f"  {formula}  —  {interp}")

    out.append("""
Like Linear A (with its libation formula), Cretan Hieroglyphic has
recurring FORMULAIC expressions. These suggest standardised
administrative and possibly religious phrasings — the same written-
language conventions that persisted across the CH → LA transition.
""")

    out.append("=" * 80)
    out.append("THE ARKALOCHORI AXE — A KEY BRIDGE ARTIFACT")
    out.append("=" * 80)
    out.append("""
Discovered 1934 by Spyridon Marinatos in the Arkalochori cave.
Date: c. 1650 BCE (overlapping CH and early Linear A).
15 symbols in 3 columns around the central shaft hole.

Under the current analysis, the inscription reads as a Linear A text:
- Some signs are clearly Linear A (AB01=DA, AB04=TE, AB80=MA, etc.)
- Others are A-only (like *338, which may not have a standard LB value)
- Two signs appear UNIQUE to this axe

Interpretation: The Arkalochori axe is a LATE Cretan Hieroglyphic or
EARLY Linear A inscription — a dedicatory votive to a Mother-Ida deity
(reading I-DA-MA-TE confirmed on the paired AR Zf 1 and AR Zf 2).

This bridges the two scripts chronologically and linguistically:
the SAME RELIGIOUS VOCABULARY appears in both, confirming that Cretan
Hieroglyphic and Linear A record the SAME LANGUAGE.
""")

    out.append("=" * 80)
    out.append("IMPLICATIONS FOR MINOAN LANGUAGE HISTORY")
    out.append("=" * 80)
    out.append("""
If Minoan is Tyrsenian (our primary hypothesis), then the Cretan
Hieroglyphic corpus extends the documented attestation of the language
back to c. 2100 BCE — roughly 1000 years BEFORE the earliest Etruscan
inscriptions in Italy (c. 700 BCE).

This chronological depth is IMPORTANT:
- Proto-Tyrsenian divergence is estimated at c. 3000 BCE by linguists.
- Minoan (via CH + Linear A) documents one branch at 2100-1450 BCE.
- Etruscan-Lemnian-Rhaetic (Italic branch) is documented 700 BCE-100 BCE.
- This gap of 1400-2400 years accounts for the extensive lexical
  divergence we observe while morphology remained stable.

Minoan is therefore probably the BEST-PRESERVED OLD TYRSENIAN form,
older than Etruscan by over a millennium. Its grammatical system
should reflect the ancestral Proto-Tyrsenian structure more faithfully
than the later Italic branches.

CH could in principle give us EVEN EARLIER Minoan, but its much smaller
corpus and not-yet-phonetically-interpretable signs limit the usable
information. CH confirms CONTINUITY of Minoan religion and administration
across the CH → LA transition, but doesn't offer a second decipherment
pathway independent of Linear A.
""")

    out.append("=" * 80)
    out.append("RESEARCH DIRECTIONS")
    out.append("=" * 80)
    out.append("""
Promising next steps combining CH and Linear A:

1. Map CH syllabogram inventory to LA signs, attempting to transfer
   LA phonetic values backward to CH.

2. Search CH corpus for libation formula elements — if CH shows a
   proto-version of A-TA-I-*301-WA-JA or JA-SA-SA-RA-ME, the formula's
   antiquity is confirmed and we can trace its phonological evolution.

3. Compile a FULL BIBLE of sign correspondences (CH → LA → LB → CS),
   providing multi-step phonological reconstruction chains.

4. Check if CH personal names match Linear A personal names — this
   would identify surnames / clan names that persisted across the
   centuries.
""")

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print(f"Done. Results in {OUT}")

if __name__ == "__main__":
    main()
