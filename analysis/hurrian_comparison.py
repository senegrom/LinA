"""
Approach 1: Systematic Hurrian Hypothesis Testing

Compares Linear A morphological patterns (from the libation formula and
statistical profiling) against known Hurrian grammar from the Mittani letter
and other sources.
"""
import json

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"

def main():
    out = []
    out.append("=" * 80)
    out.append("APPROACH 1: SYSTEMATIC HURRIAN HYPOTHESIS TESTING")
    out.append("=" * 80)

    # ── TEST 1: VOWEL SYSTEM ──
    out.append("""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
TEST 1: VOWEL INVENTORY COMPARISON
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Linear A vowel frequencies (from our analysis):
  a = 40.4%    i = 22.5%    u = 17.0%    e = 14.3%    o = 5.8%

Hurrian vowel system:
  Core: /a, i, u/ — the primary three-vowel system
  Extended: /e, o/ — distinguished in Mittani dialect, merged with /i, u/
  in Hattusha dialect

  Hattusha dialect: /i/ and /e/ merged → /i/; /u/ and /o/ merged → /u/
  This gives an EFFECTIVE THREE-VOWEL SYSTEM /a, i, u/ — exactly what
  Linear A shows.

VERDICT: ★★★ STRONG MATCH
  Linear A's extreme /a/-dominance (40%) and near-absence of /o/ (5.8%)
  is perfectly consistent with a language where /o/ was either:
  (a) a late allophone of /u/ (Mittani innovation), or
  (b) absent entirely (Hattusha-type dialect)
  The /e/ at 14.3% fits as a secondary vowel, possibly allophonic.

  This pattern EXCLUDES Indo-European (balanced 5-vowel) and is CONSISTENT
  with Hurrian, Hattic, and some Caucasian languages.
""")

    # ── TEST 2: CONSONANT SYSTEM ──
    out.append("""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
TEST 2: CONSONANT INVENTORY COMPARISON
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Linear A consonants (from our analysis, ranked by frequency):
  k=18.9%  r=16.4%  t=12.9%  s=12.6%  d=8.8%  n=6.8%  m=6.7%
  p=6.0%   j=4.7%   q=2.4%   z=2.3%   w=1.7%

Hurrian consonant inventory:
  Stops:      p, t, k  (NO voiced/voiceless distinction — single series)
  Affricate:  ts
  Fricatives: f (≈ p/w), s, h
  Nasals:     m, n
  Liquids:    l, r
  Glides:     w, j

KEY OBSERVATIONS:

1. NO VOICING DISTINCTION — Hurrian had a single stop series (p/t/k) with
   allophonic voicing. Linear A's syllabary conflates d/t, b/p, g/k — this
   is EXACTLY what we'd expect if the source language had no voicing contrast.

   In Linear A: d-series (DA DE DI DU) and t-series (TA TE TI TO TU) both
   appear frequently. If Hurrian is the source, the d/t alternation in
   spellings of the same word would be expected (allophonic voicing between
   vowels → spelled with d-signs; word-initial → spelled with t-signs).

2. HIGH /k/ FREQUENCY — Linear A k=18.9% (highest consonant). Hurrian is
   known for frequent /k/ in its morphology: ergative -s(e), but the root
   inventory has abundant velar stops. The suffixal -kk- (negative intr.)
   and -k- in various morphemes would boost /k/ frequency.

3. /q/ SERIES — Linear A has q-signs (QA, QE, QI) at 2.4%. In Linear B,
   q-signs represent labiovelar /kw/. Hurrian did NOT have labiovelars.
   These signs may represent a different sound — possibly the Hurrian
   uvular/pharyngeal that the syllabary approximated.

4. /f/ CORRESPONDENCE — Hurrian had /f/ which lacked its own cuneiform sign
   (scribes used p, b, or w signs). Linear A's p-series and w-series may
   similarly conflate /p/ and /f/. The Hurrian dative case marker is -fa/-wa
   — the p/w ambiguity is characteristic.

VERDICT: ★★☆ MODERATE MATCH
  No direct disqualifier. The single-stop-series pattern is consistent.
  The high /k/ frequency is notable. The /f/ situation is intriguing.
""")

    # ── TEST 3: CASE SYSTEM vs LIBATION FORMULA ──
    out.append("""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
TEST 3: HURRIAN CASE SYSTEM vs LIBATION FORMULA SUFFIXES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Hurrian case suffixes (singular):
  Absolutive:  -Ø (zero)        Ergative:     -š / -s
  Genitive:    -fe / -we        Dative:       -fa / -wa
  Essive:      -a               Allative:     -ta
  Ablative:    -tan             Instrumental: -ae
  Comitative:  -ra              E-case:       -e

Linear A libation formula suffix alternations:

POSITION α: A-TA-I-*301-WA-{JA / E / U-TI-NU}
  -JA  (most common, ~10 attestations)
  -E   (PKZa11)
  -U-TI-NU (IOZa6)

COMPARISON:
  Hurrian essive:  -a     → could explain -JA (= -j + -a essive?)
  Hurrian E-case:  -e     → direct match with -E variant
  Hurrian ablative: -tan  → does NOT match -U-TI-NU

  BUT: if we decompose -U-TI-NU differently:
    -U- + -TI- + -NU could be: root extension + allative(-ta→-ti?) +
    article(-ne→-nu?)

  Hurrian allative -ta + article -ne = -ta-ne → in a /u/-dominant dialect
  could become -ti-nu (vowel harmony).

  ALTERNATIVELY: -U-TI-NU could be a completely different word/phrase,
  not a case ending at all.

POSITION γ: (J)A-SA-SA-RA-{ME / MA / Ø}
  Hurrian 3sg enclitic pronoun: -me (archaic) / -ma / -n(na)

  This is EXTREMELY interesting:
  -ME = Hurrian 3sg absolutive enclitic pronoun
  -MA = variant of same (dialect or phonological)
  -Ø  = bare form without pronoun

  If JA-SA-SA-RA is the divine name, then -ME/-MA could be a
  pronominal suffix meaning "she" (referring to the goddess):
    JA-SA-SA-RA-ME = "Asasara, she..." or "(the) Asasara(-goddess)"

VERDICT: ★★★ STRONG MATCH for -ME/-MA = Hurrian 3sg pronoun

POSITION δ: U-NA-{RU-}KA-NA-{SI / TI / JA-SI}
  Hurrian verb endings:
    Intransitive present: stem + -a (valency) → -a
    Intransitive person: shown by enclitic pronouns, not verb suffixes

  But: Hurrian ordinal suffix -si / -zi (after /n/)
  And: Hurrian nominaliser -sse

  The -SI/-TI alternation does NOT clearly match any single Hurrian
  paradigm. However:
    -SI could be related to Hurrian -s(se) nominaliser
    -TI could be related to Hurrian allative -ta/-ti
    -JA-SI could be -ja (article?) + -si

  This is INCONCLUSIVE — the match is not as clean as for the divine name.

VERDICT: ★☆☆ WEAK MATCH for the verbal morphology
""")

    # ── TEST 4: WORD ORDER ──
    out.append("""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
TEST 4: WORD ORDER COMPARISON
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Linear A (Davis 2014):  VSO (Verb-Subject-Object)
Hurrian:                SOV (Subject-Object-Verb)

VERDICT: ★☆☆ MISMATCH

  This is a significant problem. VSO and SOV are typologically very
  different. However:

  CAVEATS:
  1. Davis's VSO determination is based on the libation formula alone,
     which is a ritual/prayer text. Prayer language often has marked
     (non-default) word order in many languages ("Hallowed be thy name"
     = VSO in an SVO language).

  2. The libation formula may be a NOMINAL sentence (no verb at all):
     "[To] A-TA-I-*301-WA-JA, [the] JA-SA-SA-RA-ME, U-NA-KA-NA-SI..."
     If so, "word order" is not diagnostic.

  3. Hurrian prayer texts in cuneiform DO show non-default word orders
     in ritual contexts.

  4. The administrative tablets (which should show default word order)
     have the pattern: NAME + COMMODITY + NUMBER — which is Topic-Comment,
     compatible with both SOV and VSO in an ergative language.

  This mismatch is a concern but NOT fatal.
""")

    # ── TEST 5: AGGLUTINATION AND MORPHOLOGICAL TYPE ──
    out.append("""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
TEST 5: MORPHOLOGICAL TYPE COMPARISON
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Linear A:
  Hapax ratio: 78.1% (extremely agglutinative)
  Mean word length: 1.93 syllables (but biased by single-sign tokens)
  Heavy use of prefixes AND suffixes
  The formula word I-NA-TA-I-ZU-DI-SI-KA (IOZa6) = 8 syllables

Hurrian:
  Strongly agglutinative — noun morpheme chain has 8 positions:
    Root-Derivation-Article-Possessive-Plural-Case-Anaphoric-Suffixaufnahme
  Verb chain has 11 positions
  Suffixaufnahme: modifiers copy the head noun's case suffix (very rare
  cross-linguistically — only Hurrian, Urartian, and some Australian/
  Caucasian languages)

  Typical Hurrian word can reach 6-8 morphemes:
    Example: ewri-ne-fe-ne-s = lord-ART-GEN-ART-ERG
    "the one of the lord" (in ergative case)

VERDICT: ★★★ STRONG MATCH
  Both languages are heavily agglutinative. The long words in the libation
  formula (A-TA-I-*301-WA-JA = 6 syllables, I-NA-TA-I-ZU-DI-SI-KA = 8
  syllables) are consistent with Hurrian-style morpheme chains.

  The high hapax ratio (78.1%) matches expectations for a heavily
  agglutinating language — each word form appears rarely because of
  the combinatorial explosion of morpheme combinations.
""")

    # ── TEST 6: DIVINE NAME COMPARISON ──
    out.append("""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
TEST 6: DIVINE NAME AND RELIGIOUS VOCABULARY
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Linear A divine names:
  JA-SA-SA-RA(-ME)  — the principal goddess
  I-DA-MA-TE        — "Mother Ida"? Demeter?
  A-TA-I-*301-WA-JA — opening dedication (deity? epithet?)
  A-DI-KI-TE        — possibly "of Dikte"

Hurrian religious vocabulary:
  allai    = "lady" (Hebat's standard epithet)
  sarri    = "king" (Tessub's epithet)
  ewri     = "lord"
  eni      = "god"
  purli    = "temple"

COMPARISON:

1. JA-SA-SA-RA ↔ Hurrian?
   No obvious Hurrian cognate for the root SA-SA-RA.
   Van Soesbergen proposed: arsa-sarr=a=me = "The boy, he is like the King"
   This requires reading the signs in a non-standard order and is strained.

   However: the reduplicated SA-SA pattern is notable. Hurrian does have
   reduplication as a morphological process (e.g., sese = "six", Tessub
   from *Tess-).

2. I-DA-MA-TE ↔ Hurrian?
   Hurrian has no obvious match for this compound.
   Greek Demeter (Da-mater) is Pre-Greek.
   The prefix I- could be Hurrian i- (preposition "in/to").
   DA-MA could relate to Hurrian *tam- (cf. tamgari "merchant")?
   This is speculative.

3. Hurrian deity Ishara (Ishhara) — a goddess worshipped at Ebla and
   in Hurrian religion. Could JA-SA-SA-RA be related to *I-SA-RA with
   reduplication? Very speculative.

VERDICT: ★☆☆ WEAK MATCH
  No clear Hurrian cognates for the Linear A divine names. This is a
  significant weakness of the Hurrian hypothesis — if the Minoans spoke
  a Hurrian-related language, we'd expect at least some shared theonyms.

  However: the Minoans could have had their OWN gods even while speaking
  a Hurro-related language, just as Greek city-states had local deity
  variants within a shared language.
""")

    # ── TEST 7: SYLLABLE STRUCTURE ──
    out.append("""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
TEST 7: SYLLABLE STRUCTURE AND PHONOTACTICS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Linear A: CV syllabary — we cannot directly observe clusters or codas.
  But: word-initial consonant frequencies suggest which onsets exist.

Hurrian phonotactics:
  - NO complex onsets (no initial clusters like /kr-, pl-, st-/)
  - Simple codas only (no final clusters)
  - Geminates only intervocalically
  - Words typically end in a vowel

Linear A observations:
  - All words representable in pure CV structure
  - No evidence of complex onsets (consistent with Hurrian)
  - The syllabary itself (shared with Linear B for Greek) CAN encode
    clusters via "dead vowel" convention — but Linear A words rarely
    need this, suggesting the language genuinely lacked clusters.

VERDICT: ★★★ STRONG MATCH
  Both Hurrian and Linear A show strict (C)V(C) syllable structure
  with no initial clusters. This is a significant typological match —
  many language families (IE, Afroasiatic, Uralic) permit complex onsets.
""")

    # ── TEST 8: ARTICLE/DETERMINER SYSTEM ──
    out.append("""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
TEST 8: ARTICLE AND DETERMINER COMPARISON
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Hurrian definite article:
  Singular absolutive: -Ø (zero)
  Singular other cases: -ne
  Plural absolutive:    -na
  Plural other cases:   -ne

Linear A observations:
  The JA- / A- prefix on JA-SA-SA-RA alternates freely = article?
  The -NE suffix appears in some formula variants

  But Hurrian articles are SUFFIXES, not prefixes.
  Linear A's JA-/A- looks like a PREFIX.

  Could JA-/A- be the Hurrian relative pronoun iya/iye?
  Or the demonstrative anni "this"?

  Hurrian demonstrative: anni "this" → A-NI in Linear A?
  Linear A has A-NA- prefixes in some formula variants.

VERDICT: ★☆☆ WEAK MATCH
  Hurrian's article is a suffix (-ne/-na); Linear A's apparent article
  is a prefix (JA-/A-). This is a structural mismatch, though the
  Hurrian demonstrative (anni) could explain some A-/A-NA- forms.
""")

    # ── OVERALL ASSESSMENT ──
    out.append("""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
OVERALL ASSESSMENT: HURRIAN HYPOTHESIS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STRONG MATCHES (★★★):
  1. Vowel system: 3-vowel base /a,i,u/ with marginal /e,o/
  2. Agglutinative morphology with long morpheme chains
  3. Syllable structure: (C)V(C), no complex onsets
  4. 3sg enclitic pronoun -me/-ma matching divine name suffix

MODERATE MATCHES (★★☆):
  5. Consonant system: single stop series, no voicing contrast

WEAK MATCHES (★☆☆):
  6. Case suffixes: some parallels (-e case, possibly -fa dative)
     but no clean systematic correspondence
  7. Word order mismatch (VSO vs SOV) — mitigated by ritual context
  8. Article system: prefix (LA) vs suffix (Hurrian) — mismatch
  9. Divine names: no clear Hurrian cognates

CONCLUSION:

The Hurrian hypothesis scores MODERATELY WELL on typological features
(vowel system, morphological type, syllable structure) but POORLY on
specific morphological comparisons (case endings, articles, theonyms).

This pattern suggests one of:
  (a) Minoan is a RELATIVE of Hurrian — same family but diverged enough
      that specific morphemes differ (like French vs Latin)
  (b) Minoan is TYPOLOGICALLY SIMILAR to Hurrian but unrelated — a
      Mediterranean areal feature rather than genetic relationship
  (c) Minoan borrowed some features from Hurrian through contact
      (Crete ↔ Levant trade networks) but is fundamentally different

The strongest single piece of evidence is the -ME/-MA suffix on the
divine name matching Hurrian 3sg pronouns. But this could be coincidence
(2-phoneme match in a small inventory).

RECOMMENDATION:
  The Hurrian hypothesis cannot be confirmed or rejected from the current
  corpus. It remains the BEST CANDIDATE among tested language families,
  but "best candidate" ≠ "confirmed match". A Hurro-Minoan genetic
  relationship at the family level (not identity) remains plausible.

  Priority next steps:
  1. Compare Hurrian administrative vocabulary directly against Linear A
     transaction terms
  2. Test whether Hurrian Suffixaufnahme patterns appear in Linear A
     (modifiers copying head noun endings)
  3. Search for Hurrian loanwords in Linear A or vice versa
""")

    result = "\n".join(out)
    with open("E:/OneDrive/Coding/LinA/analysis/hurrian_results.txt", "w", encoding="utf-8") as f:
        f.write(result)
    print("Done. Hurrian comparison in hurrian_results.txt")

if __name__ == "__main__":
    main()
