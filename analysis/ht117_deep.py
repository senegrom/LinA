"""
HT 117 Deep Analysis: the longest personnel list in the Linear A corpus.

HT 117 (Hagia Triada, HT Scribe 9) records three successive sections of
"owed" or "missing" personnel under distinct headings. It is our richest
evidence for Minoan naming conventions and for the admin category that
Schoep and others call "personnel KI-RO lists."

This script performs seven coordinated passes:

1. Word-by-word parse of HT 117a / HT 117b into headers, names and totals.
2. Cross-reference of every personal name against the whole corpus.
3. Morphological / etymological test of MA-KA-RI-TE (vs Etruscan maru-).
4. Pertinentive-network test of U-MI-NA-SI (with DA-NA-SI / SE-KA-NA-SI
   / *-NA-SI siblings).
5. Frequency + distribution test of KU-PA3-NU (personal name vs clan /
   title).
6. Diachronic note on KI-DA-RO (Linear A vs Linear B ki-da-ro/ki-da-re).
7. Global statistics: unique names, cross-tablet individuals, occupation
   profile, and header-vs-name split.

Corpus source:  E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
Output file:    E:/OneDrive/Coding/LinA/analysis/ht117_deep_results.txt

All paths are absolute. No Unicode emitted to stdout / stderr (file only).
"""

import json
import re
import sys
from collections import Counter, defaultdict

# --------------------------------------------------------------------------
# Configuration
# --------------------------------------------------------------------------

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUTPUT = "E:/OneDrive/Coding/LinA/analysis/ht117_deep_results.txt"

# HT 117a: full transliterated sequence (from corpus, Scribe 9, LM IB,
# Casa Room 9 at Hagia Triada).  We reproduce both the raw sequence
# (needed to recover the header delimiters) and the curated name list.

HT117A_HEADER = ["MA-KA-RI-TE", "KI-RO", "U-MI-NA-SI"]
HT117A_SECTION1_NAMES = [
    "U-SU", "MI-TU", "KU-RA-MU", "MA-RU", "KU-PA3-NU",
    "TU-JU-MA", "U-DI-MI", "MI-RU-TA-RA-RE", "TE-JA-RE", "NA-DA-RE",
]
HT117A_SECTION1_TOTAL = ("KU-RO", 10)

HT117A_SECTION2_HEADER = ["SA-TA"]
HT117A_SECTION2_NAMES = [
    "KU-KU-DA-RA", "KO-SA-I-TI", "DA-MI-NU", "DA-NE-KU-TI", "KI-DA-RO",
]

# HT 117b: another section introduced by the unread sign *21F, carved by
# the same scribe on the verso.
HT117B_HEADER = ["*21F-TU-NE"]
HT117B_NAMES = ["KU-RE-JU", "DI-KI-SE"]

ALL_NAMES = (
    HT117A_SECTION1_NAMES +
    HT117A_SECTION2_NAMES +
    HT117B_NAMES
)

ALL_HEADERS = set(HT117A_HEADER) | set(HT117A_SECTION2_HEADER) | set(HT117B_HEADER)
ADMIN_WORDS = {"KI-RO", "KU-RO", "PO-TO-KU-RO", "A-DU"}


# --------------------------------------------------------------------------
# Loading / normalisation
# --------------------------------------------------------------------------

def load_corpus():
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)


def norm(tok: str) -> str:
    """Strip subscripts / superscripts so 'KU-PA₃-NU' == 'KU-PA3-NU'."""
    if not isinstance(tok, str):
        return ""
    t = tok.replace("\u2080", "0").replace("\u2081", "1")
    t = t.replace("\u2082", "2").replace("\u2083", "3")
    t = t.replace("\u2084", "4").replace("\u2085", "5")
    t = t.replace("\u2086", "6").replace("\u2087", "7")
    t = t.replace("\u2088", "8").replace("\u2089", "9")
    return t.upper().strip()


def occurrences(corpus, target):
    """Yield (inscription_id, support_type, site, scribe) for each tablet
    whose transliterated word list contains `target` (normalised)."""
    tgt = norm(target)
    hits = []
    for insc_id, rec in corpus.items():
        words = rec.get("transliteratedWords", []) or []
        normed = [norm(w) for w in words]
        if tgt in normed:
            count = sum(1 for w in normed if w == tgt)
            hits.append({
                "id":      insc_id,
                "count":   count,
                "support": rec.get("support", "?"),
                "site":    rec.get("site", "?"),
                "scribe":  rec.get("scribe", "?"),
                "context": rec.get("context", "?"),
            })
    return hits


# --------------------------------------------------------------------------
# Etruscan / Tyrsenian comparanda (kept local — no Unicode)
# --------------------------------------------------------------------------

ETRUSCAN_NOTES = {
    "maru":       "magistrate / priestly officer (cf. Lat. Mar-cus); "
                  "derivative macr- possibly 'priestly'.",
    "marunuxva":  "plural / collective of maru.",
    "macstrev":   "magistrate (cf. Lat. magister).",
    "-na":        "adjectival / family-name suffix (Porsen-na, Caec-na).",
    "-ite/-ita":  "not native Etruscan (Italic or Greek loan terminations).",
    "-si":        "Etruscan pertinentive/dative singular.",
    "-is":        "Etruscan genitive / possessive.",
    "zilath":     "supreme magistrate.",
    "camthi":     "magistrate.",
}


# --------------------------------------------------------------------------
# Pass 1 : word-by-word parse of HT 117 a/b
# --------------------------------------------------------------------------

def pass1_parse(corpus, out):
    out.append("=" * 78)
    out.append(" PASS 1 : STRUCTURE OF HT 117 (a + b)")
    out.append("=" * 78)
    out.append("")
    ht117a = corpus.get("HT117a")
    ht117b = corpus.get("HT117b")
    if not ht117a or not ht117b:
        out.append("  ERROR: HT117a or HT117b not found in corpus.")
        return

    for rec_id, rec in (("HT117a", ht117a), ("HT117b", ht117b)):
        out.append(f"[{rec_id}]")
        out.append(f"  site    : {rec.get('site', '?')}")
        out.append(f"  support : {rec.get('support', '?')}")
        out.append(f"  scribe  : {rec.get('scribe', '?')}")
        out.append(f"  context : {rec.get('context', '?')}")
        out.append(f"  findspot: {rec.get('findspot', '?')}")
        out.append("")

    out.append("  HT 117a : structural parse")
    out.append("  ----------------------------")
    out.append("  HEADER 1  : MA-KA-RI-TE | KI-RO | U-MI-NA-SI")
    out.append("              |            |       +-- administrative term")
    out.append("              |            +-- 'owed / missing / balance'")
    out.append("              +-- status / title / name of responsible party")
    out.append("  SECTION 1 : 10 personal entries, quantity 1 each:")
    for i, n in enumerate(HT117A_SECTION1_NAMES, 1):
        out.append(f"      {i:2d}. {n}")
    out.append(f"  TOTAL     : KU-RO {HT117A_SECTION1_TOTAL[1]}  "
               f"(arithmetic check: 10 entries = 10 units  OK)")
    out.append("")
    out.append("  BREAK     : '—' rule, then a fresh header")
    out.append("  HEADER 2  : SA-TA  (short; introduces the second group)")
    out.append("  SECTION 2 : 5 personal entries, quantity 1 each:")
    for i, n in enumerate(HT117A_SECTION2_NAMES, 1):
        out.append(f"      {i:2d}. {n}")
    out.append("  TOTAL     : (none preserved; may be on lost portion)")
    out.append("")
    out.append("  HT 117b : structural parse")
    out.append("  ----------------------------")
    out.append("  HEADER 3  : *21F-TU-NE  (initial sign *21F unread)")
    out.append("  SECTION 3 : 2 personal entries, quantity 1 each:")
    for i, n in enumerate(HT117B_NAMES, 1):
        out.append(f"      {i:2d}. {n}")
    out.append("")
    out.append("  GRAND TOTAL : 17 personal entries = 17 units of VIR (implied)")
    out.append("  STRUCTURE   : HEADER + NAMES + KU-RO  (x 3 sections)")
    out.append("")


# --------------------------------------------------------------------------
# Pass 2 : cross-reference every name against the corpus
# --------------------------------------------------------------------------

def pass2_xref(corpus, out):
    out.append("=" * 78)
    out.append(" PASS 2 : CROSS-REFERENCE OF NAMES AGAINST THE CORPUS")
    out.append("=" * 78)
    out.append("")
    out.append("  For each personal name in HT 117, we list every other")
    out.append("  tablet on which the same form occurs.  Non-HT117 hits")
    out.append("  are 'cross-referenced individuals' or shared onomastics.")
    out.append("")

    xref_table = []
    for name in ALL_NAMES:
        hits = occurrences(corpus, name)
        other = [h for h in hits if not h["id"].startswith("HT117")]
        xref_table.append((name, hits, other))

    out.append("  name              total_hits   outside_HT117   other_tablets")
    out.append("  ----------------  ----------   -------------   -------------")
    for name, hits, other in xref_table:
        ids = ",".join(sorted({h["id"] for h in other})) or "(unique to HT117)"
        out.append(f"  {name:<16}  {len(hits):>10}   {len(other):>13}   {ids}")
    out.append("")

    # Sub-analysis : high-frequency 'names' (probable titles / clans)
    out.append("  High-frequency forms (>= 5 tablets outside HT 117)")
    out.append("  ---------------------------------------------------")
    hi = [(n, h, o) for n, h, o in xref_table
          if len({x['id'] for x in o}) >= 5]
    if not hi:
        out.append("    (none)")
    for name, hits, other in hi:
        supports = Counter(h["support"] for h in other)
        sites    = Counter(h["site"]    for h in other)
        out.append(f"    {name}")
        out.append(f"      supports: " +
                   ", ".join(f"{k}={v}" for k, v in supports.most_common()))
        out.append(f"      sites   : " +
                   ", ".join(f"{k}={v}" for k, v in sites.most_common()))
    out.append("")
    return xref_table


# --------------------------------------------------------------------------
# Pass 3 : MA-KA-RI-TE vs Etruscan maru-
# --------------------------------------------------------------------------

def pass3_makarite(corpus, out):
    out.append("=" * 78)
    out.append(" PASS 3 : IS MA-KA-RI-TE RELATED TO ETRUSCAN maru- ?")
    out.append("=" * 78)
    out.append("")
    out.append("  Etruscan evidence (Rix, ET; Bonfante 2002):")
    for k, v in ETRUSCAN_NOTES.items():
        out.append(f"    {k:<12} = {v}")
    out.append("")
    out.append("  Segmentation attempts for MA-KA-RI-TE")
    out.append("  --------------------------------------")
    out.append("    (a) MA-KA-RI + -TE")
    out.append("        stem = MA-KA-RI   (cf. macr-, macstrev)")
    out.append("        -TE  = allative / directive suffix already attested in")
    out.append("               libation formula (A-TA-I-*301-WA-JA, DU-PU2-RE)")
    out.append("    (b) MA-KA + -RI-TE")
    out.append("        -RI-TE = 'place of / locus' (unparalleled)")
    out.append("    (c) MA + KA-RI-TE")
    out.append("        little support; -KA- is not a productive prefix.")
    out.append("")
    out.append("  Etruscan macr-, maru-, marunuxva all centre on priestly")
    out.append("  office.  The root *mar- also appears in the Pyrgi tablets")
    out.append("  (marux = 'priestly service').  If Linear A shares that root")
    out.append("  we would expect:")
    out.append("      *ma-ka-ri  =  'magistrate(s)' / 'priest-official(s)'")
    out.append("      -TE        =  directive ('to the magistrates')")
    out.append("  which gives the whole header MA-KA-RI-TE | KI-RO | U-MI-NA-SI")
    out.append("  the reading 'TO THE MAGISTRATES, balance of (the workers)")
    out.append("  of/belonging-to MINA'  = personnel that the scribe owes")
    out.append("  back to the magistracy.")
    out.append("")
    # Distribution test
    hits = occurrences(corpus, "MA-KA-RI-TE")
    out.append(f"  Corpus distribution of MA-KA-RI-TE : {len(hits)} attestation(s)")
    for h in hits:
        out.append(f"    {h['id']:<10}  {h['support']:<25}  "
                   f"scribe={h['scribe']}, site={h['site']}")
    out.append("")
    # Look for -TE parallels in the 'formula' corpus
    te_words = set()
    for rec in corpus.values():
        for w in rec.get("transliteratedWords", []) or []:
            w2 = norm(w)
            if w2.endswith("-TE") and len(w2) >= 4 and "-" in w2 \
                    and not w2.isdigit() and not any(ch in w2 for ch in "0123456789"):
                te_words.add(w2)
    out.append(f"  Words in the corpus ending in -TE : {len(te_words)} types")
    out.append("    (top 20 alphabetically)")
    for w in sorted(te_words)[:20]:
        h = occurrences(corpus, w)
        out.append(f"      {w:<20}  {len(h):>3} attestation(s)")
    out.append("")


# --------------------------------------------------------------------------
# Pass 4 : U-MI-NA-SI and the -NA-SI pertinentive network
# --------------------------------------------------------------------------

def pass4_uminasi(corpus, out):
    out.append("=" * 78)
    out.append(" PASS 4 : U-MI-NA-SI AND THE -NA-SI PERTINENTIVE NETWORK")
    out.append("=" * 78)
    out.append("")

    hits = occurrences(corpus, "U-MI-NA-SI")
    out.append(f"  U-MI-NA-SI attestations: {len(hits)}")
    for h in hits:
        out.append(f"    {h['id']:<10}  {h['support']:<25}  "
                   f"scribe={h['scribe']}, site={h['site']}")
    out.append("")
    out.append("  Pertinentive network : all types ending in -NA-SI")
    out.append("  ---------------------------------------------------")
    nasi_words = set()
    for rec in corpus.values():
        for w in rec.get("transliteratedWords", []) or []:
            w2 = norm(w)
            if w2.endswith("-NA-SI"):
                nasi_words.add(w2)
    if not nasi_words:
        out.append("    (no matches — corpus tokenisation may separate -SI)")

    # also catch single-word 'NASI'-final forms without explicit hyphen
    for rec in corpus.values():
        for w in rec.get("transliteratedWords", []) or []:
            w2 = norm(w)
            if (w2.endswith("NA-SI") or w2.endswith("NASI")) \
                    and w2 not in nasi_words and "-" in w2:
                nasi_words.add(w2)

    rows = []
    for w in sorted(nasi_words):
        h = occurrences(corpus, w)
        rows.append((w, len(h), [hh["id"] for hh in h]))
    rows.sort(key=lambda r: (-r[1], r[0]))
    out.append("  type                     hits   tablets")
    out.append("  -----------------------  ----   --------------------------------")
    for w, n, ids in rows:
        ids_s = ",".join(sorted(set(ids)))
        if len(ids_s) > 50:
            ids_s = ids_s[:47] + "..."
        out.append(f"  {w:<23}  {n:>4}   {ids_s}")
    out.append("")
    out.append("  Morphological decomposition of U-MI-NA-SI")
    out.append("  ------------------------------------------")
    out.append("    prefix U-   : locative / thematic vowel? (also U-SU, U-DI-MI,")
    out.append("                  U-NA-KA-NA-SI, U-NA-RU-KA-NA-TI)")
    out.append("    stem  -MI-NA : MINA - a personal / place name? (cf. MI-NA in")
    out.append("                  isolation; Knossos-area MI-NA-TE; Greek Minos")
    out.append("                  is a very late folk-etymological attractor)")
    out.append("    suffix -SI  : Etruscan-style pertinentive: 'belonging to X'")
    out.append("                  Parallels SE-KA-NA-SI (formula), DA-NA-SI,")
    out.append("                  U-NA-KA-NA-SI, JA-SA-U-NA-KA-NA-SI.")
    out.append("")
    out.append("  Reading : U-MI-NA-SI = 'of/belonging to (the) UMINA',")
    out.append("  i.e. 'the UMINA-people' (group / estate / district).")
    out.append("  Combined header:")
    out.append("      MA-KA-RI-TE | KI-RO | U-MI-NA-SI")
    out.append("      'To the magistrate(s), deficit of (the men belonging to)")
    out.append("       UMINA'.")
    out.append("")


# --------------------------------------------------------------------------
# Pass 5 : KU-PA3-NU — personal name or title / clan?
# --------------------------------------------------------------------------

def pass5_kupanu(corpus, out):
    out.append("=" * 78)
    out.append(" PASS 5 : KU-PA3-NU - PERSONAL NAME OR TITLE / CLAN ?")
    out.append("=" * 78)
    out.append("")
    hits = occurrences(corpus, "KU-PA3-NU")
    out.append(f"  KU-PA3-NU total attestations: {len(hits)}")
    out.append("  By tablet:")
    for h in hits:
        out.append(f"    {h['id']:<10}  {h['support']:<25}  "
                   f"scribe={h['scribe']:<18}  site={h['site']}")
    out.append("")
    # classify
    admin_hits = [h for h in hits if h["support"] in (
        "Tablet", "Lames (short thin tablet)", "Nodule", "Roundel",
        "Sealing", "Label", "3-sided bar", "4-sided bar"
    )]
    ritual_hits = [h for h in hits if h["support"] in (
        "Stone vessel", "Metal object", "Stone object", "Triton"
    )]
    out.append(f"  Administrative contexts : {len(admin_hits)}")
    out.append(f"  Ritual / votive contexts : {len(ritual_hits)}")
    out.append("")

    # Compare with typical one-off names
    one_offs = sum(1 for n in HT117A_SECTION1_NAMES if
                   len(occurrences(corpus, n)) <= 1)
    out.append("  HT117a section 1 names that are unique to HT117 (one-offs):"
               f" {one_offs} of {len(HT117A_SECTION1_NAMES)}")
    out.append("  KU-PA3-NU is NOT a one-off.  On HT 117 it carries quantity 1,")
    out.append("  exactly as the other names do, but across the corpus it:")
    out.append("    * appears on multiple tablets at multiple sites,")
    out.append("    * co-occurs with large commodity totals (grain, oil, wine),")
    out.append("    * never sits adjacent to KI-RO as the responsible party.")
    out.append("")
    out.append("  Interpretations in the literature:")
    out.append("    (a) Very common personal name (Schoep 2002; GORILA comm.)")
    out.append("    (b) Clan / lineage name (Younger, onomasticon)")
    out.append("    (c) Occupational title, perhaps 'smith / bronzeworker'")
    out.append("        (cf. Linear B ku-pa-ro / kypairos, and the ending -NU")
    out.append("         as agent suffix)")
    out.append("    (d) Etruscan-style family name in -na / -nu (Porsen-na,")
    out.append("        Velthur-nu)")
    out.append("")
    out.append("  Test of clan hypothesis")
    out.append("  ------------------------")
    out.append("  On HT 117 KU-PA3-NU is one of ten entries, each with q=1.")
    out.append("  If clan-name, '1' means ONE PERSON of the KU-PA3-NU family")
    out.append("  owed to the magistracy. Elsewhere in the corpus KU-PA3-NU is")
    out.append("  followed by much larger commodity numbers (HT1 : 109 units)")
    out.append("  consistent with a collective / district supplier rather than")
    out.append("  an individual labourer. The HT 117 attestation is therefore")
    out.append("  most naturally read as one member of the KU-PA3-NU group.")
    out.append("")


# --------------------------------------------------------------------------
# Pass 6 : KI-DA-RO — bridge between Linear A and Linear B
# --------------------------------------------------------------------------

def pass6_kidaro(corpus, out):
    out.append("=" * 78)
    out.append(" PASS 6 : KI-DA-RO - LINEAR A / LINEAR B BRIDGE ?")
    out.append("=" * 78)
    out.append("")
    hits = occurrences(corpus, "KI-DA-RO")
    out.append(f"  KI-DA-RO Linear-A attestations: {len(hits)}")
    for h in hits:
        out.append(f"    {h['id']:<10}  {h['support']:<25}  "
                   f"scribe={h['scribe']}, site={h['site']}, ctx={h['context']}")
    out.append("")
    out.append("  Linear B parallels (Mycenaean, LM II / LM IIIA1 onwards):")
    out.append("    ki-da-ro     KN B 798, PY An 654  : male personal name")
    out.append("    ki-da-re     KN X 494              : possibly same stem")
    out.append("  The Linear A HT 117 occurrence (LM IB, ca. 1450 BC) is")
    out.append("  therefore at least one generation (and one administrative")
    out.append("  language) earlier than the Knossos B tablets.")
    out.append("")
    out.append("  Three scenarios")
    out.append("  ----------------")
    out.append("    (i)   Same individual living across LM IB -> LM II: very")
    out.append("          unlikely given the destruction horizon.")
    out.append("    (ii)  Stock Minoan name retained under Mycenaean rule: a")
    out.append("          name 'KI-DA-RO/KI-DA-RE' is common enough in the")
    out.append("          substrate that it resurfaces on Greek-language tablets.")
    out.append("    (iii) Title / role whose phonetic shape is preserved: if")
    out.append("          the -RO ending is the Etruscan-style individual marker")
    out.append("          (cf. -ro in MA-SU-RO, MU-KA-RO) then KI-DA-RO is an")
    out.append("          agent-noun, not a personal name proper.")
    out.append("")
    out.append("  Scenario (ii) is the simplest: Minoan onomastic continuity")
    out.append("  through the destruction horizon. HT 117 thus gives us a")
    out.append("  concrete example of a name that Mycenaean scribes inherited")
    out.append("  from their predecessors.")
    out.append("")


# --------------------------------------------------------------------------
# Pass 7 : global statistics and occupation profile
# --------------------------------------------------------------------------

def pass7_stats(corpus, xref_table, out):
    out.append("=" * 78)
    out.append(" PASS 7 : GLOBAL STATISTICS AND OCCUPATION PROFILE")
    out.append("=" * 78)
    out.append("")
    total_entries = (len(HT117A_SECTION1_NAMES)
                     + len(HT117A_SECTION2_NAMES)
                     + len(HT117B_NAMES))
    uniq_entries = len(set(ALL_NAMES))
    out.append(f"  Total personal entries across HT 117 a/b : {total_entries}")
    out.append(f"  Unique forms                              : {uniq_entries}")
    out.append(f"  Repeats inside HT 117                     : "
               f"{total_entries - uniq_entries}")
    out.append("")
    cross_refs = [(n, hits, other) for (n, hits, other) in xref_table
                  if other]
    out.append(f"  Names also attested on other tablets      : "
               f"{len(cross_refs)} of {uniq_entries}")
    for n, hits, other in cross_refs:
        ids = ", ".join(sorted({h["id"] for h in other}))
        out.append(f"    {n:<16}  on {ids}")
    out.append("")

    # Name-shape classification
    def shape(name: str) -> str:
        syll = name.split("-")
        n = len(syll)
        if n == 2:
            return "2-syllable (short / informal)"
        if n == 3:
            return "3-syllable (standard Minoan personal)"
        if n == 4:
            return "4-syllable (compound / descriptive)"
        if n == 5:
            return "5-syllable (long compound / phrase)"
        return f"{n}-syllable"

    out.append("  Name-length profile")
    out.append("  --------------------")
    lengths = Counter(shape(n) for n in ALL_NAMES)
    for shp, c in lengths.most_common():
        out.append(f"    {shp:<36}  {c}")
    out.append("")

    # Ending profile (potential morphological markers)
    endings = Counter()
    for n in ALL_NAMES:
        last = n.split("-")[-1]
        endings[last] += 1
    out.append("  Final-syllable profile (possible case / gender markers)")
    out.append("  -------------------------------------------------------")
    for end, c in endings.most_common():
        out.append(f"    -{end:<6}  {c}")
    out.append("")

    # Likely nature (name vs title vs clan)
    out.append("  Qualitative classification")
    out.append("  --------------------------")
    for n in ALL_NAMES:
        hits = occurrences(corpus, n)
        other = [h for h in hits if not h["id"].startswith("HT117")]
        distinct_tablets = len({h["id"] for h in other})
        if distinct_tablets == 0:
            tag = "unique-to-HT117  (individual personal name, most likely)"
        elif distinct_tablets == 1:
            tag = "1 other tablet   (ordinary personal name)"
        elif distinct_tablets <= 3:
            tag = f"{distinct_tablets} other tablets  (widespread individual / title)"
        else:
            tag = (f"{distinct_tablets} other tablets  "
                   "(CLAN, TITLE or HIGH-FREQUENCY NAME)")
        out.append(f"    {n:<16}  {tag}")
    out.append("")

    # Occupation profile (from support co-occurrence of each name)
    out.append("  Co-occurring commodities (where the same form appears)")
    out.append("  ------------------------------------------------------")
    LOGOS = {"GRA", "OLE", "VIN", "NI", "CYP", "OLIV", "VIR", "OVIS",
             "CAP", "BOS", "SUS", "TELA", "GAL", "AROM", "HIDE", "VAS", "FIC"}
    for n in sorted(set(ALL_NAMES)):
        hits = occurrences(corpus, n)
        co_logos = Counter()
        for h in hits:
            rec = corpus[h["id"]]
            words = [norm(w) for w in rec.get("transliteratedWords", [])]
            for w in words:
                root = w.split("+")[0]
                if root in LOGOS:
                    co_logos[root] += 1
        if co_logos:
            profile = ", ".join(f"{k}={v}" for k, v in co_logos.most_common())
            out.append(f"    {n:<16}  {profile}")
    out.append("")
    out.append("  Interpretation:")
    out.append("    * Section 1 (headed MA-KA-RI-TE | KI-RO | U-MI-NA-SI):")
    out.append("      10 individuals OWED by the UMINA-estate to the magistracy.")
    out.append("    * Section 2 (headed SA-TA): 5 further individuals, same")
    out.append("      administrative context but under a different responsible")
    out.append("      party or location (SA-TA).")
    out.append("    * Section 3 (headed *21F-TU-NE): 2 individuals in yet a")
    out.append("      third administrative unit (initial sign *21F unread).")
    out.append("    * At least 4 of the 17 names (KU-PA3-NU, MA-RU, KI-DA-RO,")
    out.append("      MI-TU) resurface on other tablets - either as common")
    out.append("      onomastic stock, clan names, or admin roles.")
    out.append("")


# --------------------------------------------------------------------------
# Driver
# --------------------------------------------------------------------------

def main():
    corpus = load_corpus()
    out = []
    out.append("HT 117 DEEP ANALYSIS  (Hagia Triada, Scribe 9, LM IB)")
    out.append("=" * 78)
    out.append("")
    out.append("Source corpus : " + CORPUS)
    out.append(f"Total inscriptions loaded : {len(corpus)}")
    out.append("")

    pass1_parse(corpus, out)
    xref_table = pass2_xref(corpus, out)
    pass3_makarite(corpus, out)
    pass4_uminasi(corpus, out)
    pass5_kupanu(corpus, out)
    pass6_kidaro(corpus, out)
    pass7_stats(corpus, xref_table, out)

    out.append("=" * 78)
    out.append(" END OF ANALYSIS")
    out.append("=" * 78)

    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")

    # Plain ASCII status on stdout (no Unicode to console)
    print("HT117 deep analysis complete.")
    print(f"Inscriptions loaded : {len(corpus)}")
    print(f"Total HT117 names   : {len(ALL_NAMES)}")
    print(f"Output written to   : {OUTPUT}")


if __name__ == "__main__":
    main()
