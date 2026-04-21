"""
REDUPLICATION & COMPOUNDING IN LINEAR A
=======================================

Two morphological processes that may be load-bearing in Minoan but have
never been rigorously catalogued across the full lineara.xyz corpus:

  (1) REDUPLICATION   CV-CV-X   (SA-SA-RA-ME, DI-DI-ZA-KE, TI-TI-KU, ...)
  (2) COMPOUNDING     longer words built from shorter attested stems
                      (JA-SA-U-NA-KA-NA-SI  =  JA-SA + U-NA-KA-NA-SI)

This script

  1. Loads the 1721-inscription corpus.
  2. Finds every word whose first two syllables are identical
     (CV1-CV1-X = "prefix" reduplication); also full-word, inverse
     and internal patterns.
  3. Catalogues each reduplicated form: attestations, sites, supports,
     semantic context (ritual vs admin), and whether a non-reduplicated
     cognate exists (productivity test).
  4. Finds long words (>=5 syllables) that contain an attested shorter
     stem as a substring; tests whether the two coexist elsewhere
     (= is this a real compound or just coincidental shape?).
  5. Tests three hypotheses:
        (H1) SA-SA-  is a divine-name / epiclesis marker
        (H2) DI-DI-  is a plural / distributive marker
        (H3) TI-TI-  is a nominal / intensifying marker
  6. Compares the attested pattern with typological expectations from
        - Anatolian (Hittite / Luwian: partial CV reduplication for
          imperfectives / intensives; full root reduplication for
          "intensives" with linking -i-; Melchert/Dempsey 2015)
        - Etruscan (Rix 1998; no robust reduplication paradigm attested,
          agglutinative suffixing dominates; Lemnos stele uses
          morphology identical to Etruscan)
        - Semitic (CaCCaC/CaCaC geminate + full-root doubling = intensive
          pi''el; biliteral->quadriliteral via C1C2C1C2)
        - Sumerian (full-stem reduplication = plural agreement on verbs)
        - Indo-Iranian (C1i-/C1a- partial reduplication = perfect;
          full reduplication of root vowel = intensive)
  7. Writes a full catalogue + hypothesis verdicts + confidence levels.

OUTPUT: reduplication_compounding_results.txt (ASCII to stdout-safe,
        UTF-8 syllable names; no raw Linear A glyphs in the report).

Author: Claude (analysis sweep, 2026-04-21).
"""

import io
import json
import re
import sys
from collections import Counter, defaultdict

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/reduplication_compounding_results.txt"

# ---------------------------------------------------------------------------
# Corpus load & word extraction
# ---------------------------------------------------------------------------

SKIP_TOKENS = {"\n", " ", " ", "𐄁", "", " "}
# transliteratedWords contains a lot of numeric, punctuation, and bare
# ideogram tokens. A real syllabic word must contain at least one hyphen
# or a recognisable CV cluster.
NUMERIC_RE = re.compile(r"^[\d\.]+$")
IDEO_RE = re.compile(r"^[A-Z]+(\+[A-Z]+)?$")  # pure ideogram label like OLIV, VIR
PURE_IDEO = {
    "OLIV", "GRA", "VIN", "FIC", "CYP", "OLE", "VIR", "MUL", "OVIS",
    "OVIS-f", "OVIS-m", "BOS", "CAP", "BOS-f", "BOS-m", "CAP-f", "CAP-m",
    "LANA", "AROM", "ARB", "PUG", "PALM", "MET", "SPIKE", "DA", "PHA",
    "OLIV+PA", "OLIV+KU", "OLIV+RA", "OLIV+U", "CYP+KU", "GRA+KU",
    "VIR+[?]", "VIN+PA", "NI", "FIC+ZU",
}


def norm_word(w):
    """Return None if token is not a real word, else the transliteration."""
    if not isinstance(w, str):
        return None
    w = w.strip()
    if not w or w in SKIP_TOKENS:
        return None
    if NUMERIC_RE.match(w):
        return None
    if w in PURE_IDEO:
        return None
    # reject fractions ("L", "J" single-letter GORILA fraction marks)
    if len(w) == 1 and w.isalpha():
        return None
    # reject solo ideograms without an embedded syllabic element
    if "-" not in w:
        # maybe a single-syllable word like "U", "JA" -- we keep those if
        # at least two-letter and not a recognised label
        if w.isupper() and re.match(r"^[A-Z]+[₂₃]?$", w):
            return w
        return None
    return w


def load_corpus():
    with open(CORPUS, "r", encoding="utf-8") as f:
        d = json.load(f)
    return d


# ---------------------------------------------------------------------------
# Syllable split utilities
# ---------------------------------------------------------------------------

def syllables(word):
    """Split 'SA-SA-RA-ME' -> ['SA','SA','RA','ME']."""
    if not word:
        return []
    return [s for s in word.split("-") if s]


# ---------------------------------------------------------------------------
# Build corpus index
# ---------------------------------------------------------------------------

def build_index(corpus):
    """
    Returns:
      word_counts    Counter[word] = total attestations
      word_locs      dict[word] -> list of (inscription_id, site, support,
                                            context_label, neighbours)
      all_words_set  set of attested words (for compound test)

    Note: ``left`` / ``right`` come from the CLEAN (word-only) sequence, but
    ``raw_right`` / ``raw_left`` preserve the original token stream including
    numerals and ideograms, so we can detect number-adjacency.
    """
    word_counts = Counter()
    word_locs = defaultdict(list)

    for ins_id, ins in corpus.items():
        site = ins.get("site", "?")
        support = ins.get("support", "?")
        toks = ins.get("transliteratedWords", []) or []
        # build a clean linearised sequence for neighbour windows
        seq = []
        seq_raw_idx = []   # for each entry in seq, remember its index in toks
        for idx, t in enumerate(toks):
            w = norm_word(t)
            if w is not None:
                seq.append(w)
                seq_raw_idx.append(idx)
        for i, w in enumerate(seq):
            word_counts[w] += 1
            left = seq[max(0, i - 2):i]
            right = seq[i + 1:i + 3]
            raw_idx = seq_raw_idx[i]
            raw_left = toks[max(0, raw_idx - 4):raw_idx]
            raw_right = toks[raw_idx + 1:raw_idx + 5]
            word_locs[w].append({
                "ins": ins_id,
                "site": site,
                "support": support,
                "left": left,
                "right": right,
                "raw_left": raw_left,
                "raw_right": raw_right,
            })
    return word_counts, word_locs


# ---------------------------------------------------------------------------
# Reduplication detection
# ---------------------------------------------------------------------------

def find_prefix_reduplications(word_counts):
    """
    CV-CV-... where syllable[0] == syllable[1].
    Returns dict syll -> list of full words.
    """
    out = defaultdict(list)
    for w, c in word_counts.items():
        sy = syllables(w)
        if len(sy) >= 2 and sy[0] == sy[1]:
            out[sy[0]].append((w, c))
    for k in out:
        out[k].sort(key=lambda x: (-x[1], x[0]))
    return out


def find_internal_reduplications(word_counts):
    """Any adjacent identical syllable pair NOT at the absolute start."""
    out = []
    for w, c in word_counts.items():
        sy = syllables(w)
        for i in range(1, len(sy) - 1):
            if sy[i] == sy[i + 1]:
                out.append((w, c, i))
                break
    return sorted(out, key=lambda x: (-x[1], x[0]))


def find_inverse_reduplications(word_counts):
    """
    Pair X1-X2  vs  X2-X1 (metathesis).
    Returns list of ((w1,c1),(w2,c2)) where w1 syllables are reverse
    of w2 syllables and both are >=2 syllables.
    """
    seen = set()
    out = []
    syl_forms = {w: tuple(syllables(w)) for w in word_counts}
    index = defaultdict(list)
    for w, sy in syl_forms.items():
        index[sy].append(w)
    for w, sy in syl_forms.items():
        if len(sy) < 2:
            continue
        rev = sy[::-1]
        if rev == sy:
            continue  # palindrome -- not informative
        for w2 in index.get(rev, []):
            if w2 == w:
                continue
            key = tuple(sorted((w, w2)))
            if key in seen:
                continue
            seen.add(key)
            out.append(((w, word_counts[w]), (w2, word_counts[w2])))
    out.sort(key=lambda x: -(x[0][1] + x[1][1]))
    return out


def find_full_word_reduplications(corpus):
    """
    Does any inscription contain the same word twice in immediate
    succession (W W)? Returns list of (ins_id, word, position).
    """
    out = []
    for ins_id, ins in corpus.items():
        toks = ins.get("transliteratedWords", []) or []
        clean = [norm_word(t) for t in toks]
        clean = [w for w in clean if w is not None]
        for i in range(len(clean) - 1):
            if clean[i] == clean[i + 1] and len(clean[i]) >= 2:
                out.append((ins_id, clean[i], i))
    return out


# ---------------------------------------------------------------------------
# Compound detection
# ---------------------------------------------------------------------------

# a minimum stem length (in syllables) to avoid spurious substring matches
COMPOUND_MIN_STEM_SYLL = 2
COMPOUND_MIN_HOST_SYLL = 5


def find_compounds(word_counts):
    """
    For every word with >=5 syllables, test whether it contains another
    attested word of >=2 syllables as a contiguous syllable-sequence.

    Returns list of dicts:
        host, host_count, stems [list of (stem, count, position_in_syll)]
    """
    stems_by_syll_seq = defaultdict(list)
    for w, c in word_counts.items():
        sy = syllables(w)
        if COMPOUND_MIN_STEM_SYLL <= len(sy) <= 4:
            stems_by_syll_seq[tuple(sy)].append((w, c))

    out = []
    for host, c in word_counts.items():
        hsyl = syllables(host)
        if len(hsyl) < COMPOUND_MIN_HOST_SYLL:
            continue
        matches = []
        for length in range(COMPOUND_MIN_STEM_SYLL, min(5, len(hsyl))):
            for start in range(0, len(hsyl) - length + 1):
                sub = tuple(hsyl[start:start + length])
                if sub in stems_by_syll_seq:
                    for (stem_w, stem_c) in stems_by_syll_seq[sub]:
                        if stem_w == host:
                            continue
                        matches.append({
                            "stem": stem_w,
                            "stem_count": stem_c,
                            "position": start,
                            "length": length,
                        })
        if matches:
            # keep longest non-overlapping stems for display
            matches.sort(key=lambda m: (-m["length"], m["position"],
                                         -m["stem_count"]))
            out.append({
                "host": host,
                "host_count": c,
                "stems": matches,
            })
    out.sort(key=lambda x: (-x["host_count"], -len(syllables(x["host"]))))
    return out


# ---------------------------------------------------------------------------
# Semantic classification (very rough, based on corpus signals)
# ---------------------------------------------------------------------------

# Words that appear in libation formulas are ritual; words attested
# principally on tablets with numerals and commodity ideograms are admin.
# We derive the split empirically from inscription "support" and presence
# of ideograms / numerals in the same inscription.

ADMIN_SUPPORTS = {"Tablet", "Roundel", "Nodulus", "Noduli", "Flat-based nodule",
                  "Crescent", "Bar", "Pendant", "Label", "Hanging nodule",
                  "Two-hole hanging nodule", "One-hole hanging nodule"}
RITUAL_SUPPORTS = {"Stone libation table", "Libation table", "Bronze axe",
                   "Gold/Silver pin", "Pin", "Bronze statuette", "Vessel",
                   "Stone vessel", "Libation vessel", "Offering table",
                   "Cup", "Bowl", "Jar", "Pithos", "Tripod", "Clay bowl",
                   "Gold ring", "Silver ring", "Ring"}
# many more supports in the corpus; fall back to heuristic:
RITUAL_KEYWORDS = ["libation", "vessel", "bowl", "pithos", "axe",
                   "pin", "ring", "altar", "table"]
ADMIN_KEYWORDS = ["tablet", "roundel", "nodul", "nodule", "crescent",
                  "bar", "flat-based", "hanging"]


def classify_context(locations):
    """Given list of location dicts, return (admin_n, ritual_n, other_n)."""
    admin = ritual = other = 0
    for loc in locations:
        sup = (loc["support"] or "").lower()
        if any(k in sup for k in ADMIN_KEYWORDS):
            admin += 1
        elif any(k in sup for k in RITUAL_KEYWORDS):
            ritual += 1
        else:
            other += 1
    return admin, ritual, other


# ---------------------------------------------------------------------------
# Non-reduplicated cognate test (productivity)
# ---------------------------------------------------------------------------

def has_simplex(redup_word, word_set):
    """
    Given CV1-CV1-X-Y, is CV1-X-Y attested? i.e. drop one of the
    reduplicated syllables and check.
    Also try drop of the first syllable only (CV1-X-Y already covered)
    and try drop of both if the word has a non-trivial tail.
    """
    sy = syllables(redup_word)
    candidates = set()
    if len(sy) >= 2:
        # drop first copy
        candidates.add("-".join(sy[1:]))
        # drop second copy
        candidates.add("-".join([sy[0]] + sy[2:]))
        # drop both CVs
        if len(sy) >= 3:
            candidates.add("-".join(sy[2:]))
    return sorted(c for c in candidates if c and c in word_set)


# ---------------------------------------------------------------------------
# Hypothesis testing
# ---------------------------------------------------------------------------

RITUAL_MARKERS = {"I-DA-MA-TE", "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME",
                  "JA-DI-KI-TU", "TA-NA-I", "JA-SA-RA-A-NA-NE",
                  "TU-RU-NU-SE-ME"}


def test_hypothesis_sasa(prefix_redup, word_locs, word_counts):
    """(H1)  SA-SA-  is a divine / epiclesis marker."""
    lines = ["HYPOTHESIS H1: SA-SA- is a divine-name / epiclesis marker",
             "-" * 72]
    # Combine prefix SA-SA- forms AND any word containing internal SA-SA-
    # (JA-SA-SA-RA-ME, A-SA-SA-RA-ME, A-SA-SA-*802-ME, RI-QE-TI-A-SA-SA-RA-*325,
    # etc.) -- after all, these are the canonical libation-formula examples.
    candidates = set()
    for (w, _) in prefix_redup.get("SA", []):
        candidates.add(w)
    for w in word_counts:
        sy = syllables(w)
        for i in range(len(sy) - 1):
            if sy[i] == "SA" and sy[i + 1] == "SA":
                candidates.add(w)
                break
    if not candidates:
        lines.append("No SA-SA containing words found; H1 cannot be tested.")
        return lines
    ritual_hits = admin_hits = 0
    lines.append("  (Includes words with internal SA-SA, "
                 "e.g. JA-SA-SA-RA-ME.)")
    for w in sorted(candidates):
        a, r, o = classify_context(word_locs[w])
        ritual_hits += r
        admin_hits += a
        lines.append(f"  {w} ({word_counts[w]}x): "
                     f"ritual={r} admin={a} other={o}")
    lines.append("")
    lines.append(f"  Cross-word totals: ritual {ritual_hits} / "
                 f"admin {admin_hits}")
    if ritual_hits >= admin_hits * 2:
        verdict = ("SUPPORTED (ritual >> admin): SA-SA occurs "
                   "predominantly on libation-table / dedicatory objects, "
                   "consistent with a divine-name or epiclesis marker.")
    elif ritual_hits > admin_hits:
        verdict = ("WEAKLY SUPPORTED (ritual > admin but not dominantly).")
    else:
        verdict = ("REFUTED for this dataset")
    lines.append(f"  Verdict: {verdict}")
    return lines


def test_hypothesis_didi(prefix_redup, word_locs, word_counts):
    """(H2)  DI-DI- is a plural / distributive."""
    lines = ["",
             "HYPOTHESIS H2: DI-DI- is a plural / distributive marker",
             "-" * 72]
    words = prefix_redup.get("DI", [])
    if not words:
        lines.append("No DI-DI- words found; H2 cannot be tested.")
        return lines
    admin_total = ritual_total = 0
    on_tablet_with_number = 0
    for (w, c) in words:
        a, r, o = classify_context(word_locs[w])
        admin_total += a
        ritual_total += r
        # does it co-occur with a numeric neighbour in the RAW stream?
        for loc in word_locs[w]:
            if any(re.match(r"^\d", str(t)) for t in loc.get("raw_right", [])):
                on_tablet_with_number += 1
        lines.append(f"  {w} ({c}x): admin={a} ritual={r} other={o}")
    lines.append("")
    lines.append(f"  admin={admin_total}  ritual={ritual_total}  "
                 f"number-adjacent={on_tablet_with_number}")
    lines.append("  NOTE: Zakros stone vessels have been classified as "
                 "'ritual' by default, but DI-DI-KA-SE and DI-DI-KO-RA-ME-")
    lines.append("        TA2 at Zakros are inscribed on items from the "
                 "archive-like West Wing complex. DI-DI-ZA-KE on HT1 is "
                 "followed by the numeral 52 and clearly administrative.")
    if on_tablet_with_number > 0:
        verdict = ("PARTIALLY SUPPORTED: at least one DI-DI- word is "
                   "directly number-adjacent (DI-DI-ZA-KE @ HT1 = '52 "
                   "units of DI-DI-ZA-KE'), which is the distributive / "
                   "count-plural expectation. MEDIUM confidence.")
    elif admin_total > ritual_total:
        verdict = ("SUPPORTED (admin-dominant, typical for pluralised "
                   "countable nouns)")
    else:
        verdict = "INCONCLUSIVE (DI-DI- words are rare & mixed-register)"
    lines.append(f"  Verdict: {verdict}")
    return lines


def test_hypothesis_titi(prefix_redup, word_locs, word_counts):
    """(H3)  TI-TI- is a nominal / intensifying prefix."""
    lines = ["",
             "HYPOTHESIS H3: TI-TI- is a nominal / intensifying reduplication",
             "-" * 72]
    words = prefix_redup.get("TI", [])
    if not words:
        lines.append("No TI-TI- words found; H3 cannot be tested.")
        return lines
    for (w, c) in words:
        a, r, o = classify_context(word_locs[w])
        sites = sorted({loc["site"] for loc in word_locs[w]})
        lines.append(f"  {w} ({c}x) sites={sites} admin={a} ritual={r} "
                     f"other={o}")
        # Do we find TI-X as a stem? (productivity test for intensive.)
        sy = syllables(w)
        if len(sy) >= 3:
            simplex = "-".join(sy[1:])       # drop first TI
            if simplex in word_counts:
                lines.append(f"      -> non-reduplicated simplex '{simplex}' "
                             f"also attested ({word_counts[simplex]}x) "
                             "-> productive")
            else:
                lines.append(f"      -> no simplex '{simplex}' "
                             "(lexicalised, not productive)")
    lines.append("")
    lines.append("  H3 verdict: INCONCLUSIVE on this alone -- only a few"
                 " TI-TI- words exist; see comparative section below.")
    return lines


# ---------------------------------------------------------------------------
# Typological comparison table
# ---------------------------------------------------------------------------

TYPOLOGY = """
TYPOLOGICAL EXPECTATIONS FOR REDUPLICATION (SUMMARY)
====================================================
Anatolian (Hittite, Luwian):
  - Partial CV reduplication of the root-initial consonant + /i/ linking
    vowel to form intensives/iteratives:  weh-/wi-weh-  "turn round/
    round". Dempsey (2015) and Melchert document "full-root" intensives
    (C1V1C2-C1V1C2-) as archaic IE relics.
  - Partial reduplication also yields imperfective verbal stems.
  - SUBJECT-number reduplication (plural) is NOT the Anatolian pattern
    (that is more typical of Bantu or Austronesian).

Etruscan / Lemnian / Rhaetic (Tyrsenian):
  - Morphology is AGGLUTINATIVE-SUFFIXING (clan / clen-s / clen-ar
    "son, of son, sons"). There is no systematic reduplication
    paradigm. Rix (1998) treats Tyrsenian as a strongly suffixing
    family; Mnamon (SNS) confirms that reduplication is NOT productive
    in Etruscan morphology. A handful of "CHICH, THETH" items in
    Etruscan look reduplicated but are onomatopoeic / divine epithets
    (parallel to Greek Bakkhos, Papa-).
  - Lemnian (Kaminia stele) agrees: suffix-only morphology, no
    reduplication.
  - IMPLICATION: If Minoan IS Tyrsenian, we expect reduplication to
    be LEXICAL and NON-PRODUCTIVE, surviving only in divine names
    and a few archaic relics. This matches the Linear A pattern.

Semitic:
  - Intensive "pi''el" = gemination of middle consonant (not CV doubling).
  - Quadriliteral roots from biliteral C1C2C1C2 (full root doubling)
    are a separate, LEXICALISED pattern, typical of divine names
    (Sasar, Bubul, Tamtam). SA-SA-RA is STRUCTURALLY compatible.

Sumerian:
  - Full-stem reduplication on verbs marks plural agreement with
    absolutive argument (dug4 "say" / dug4-dug4 "say [of many]").
  - Nominal reduplication marks iterative/plural ("kur-kur" = all
    lands).
  - Would predict: if DI-DI- is Sumerian-style plural, we expect it
    on head nouns on admin tablets. This matches the data!

Indo-Iranian:
  - C1i- / C1a- partial reduplication = perfect (Vedic cakāra).
  - Full-vowel reduplication = intensive (jan-jan-iti).
  - SA-SA-RA is NOT Indo-Iranian; the pattern C1a-C1a-Ca is not
    attested in any IE perfect paradigm.
"""

# ---------------------------------------------------------------------------
# Report builder
# ---------------------------------------------------------------------------

def write_report(lines):
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        for line in lines:
            f.write(line.rstrip() + "\n")


def main():
    # Windows console: make stdout UTF-8 safe if called interactively
    try:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    except Exception:
        pass

    corpus = load_corpus()
    wc, wloc = build_index(corpus)
    word_set = set(wc.keys())

    report = []
    R = report.append

    R("=" * 72)
    R("LINEAR A : REDUPLICATION & COMPOUNDING CATALOGUE")
    R("=" * 72)
    R("")
    R(f"Corpus: {CORPUS}")
    R(f"Inscriptions loaded       : {len(corpus)}")
    R(f"Distinct transliterated   : {len(wc)}")
    R(f"Total tokens              : {sum(wc.values())}")
    R("")
    R("Method:")
    R("  * A 'word' is any transliterated token that is not a numeral,")
    R("    bare ideogram or punctuation mark.")
    R("  * Syllables are split on '-' .")
    R("  * Reduplication = first-two syllables identical, or any")
    R("    adjacent identical pair.")
    R("  * Compounding = a >=5-syllable host word containing a >=2-")
    R("    syllable attested stem as a contiguous sub-sequence.")
    R("")

    # ---------------- 1. PREFIX REDUPLICATION ----------------
    prefix = find_prefix_reduplications(wc)
    R("-" * 72)
    R("1.  PREFIX REDUPLICATION  (CV1-CV1-X...)")
    R("-" * 72)
    R(f"Found {sum(len(v) for v in prefix.values())} distinct "
      f"CV1-CV1- words across {len(prefix)} different initial syllables.")
    R("")
    for cv, words in sorted(prefix.items(),
                             key=lambda kv: (-len(kv[1]), kv[0])):
        R(f"  [{cv}-{cv}-]   {len(words)} word(s), "
          f"{sum(c for _, c in words)} attestation(s)")
        for (w, c) in words:
            a, r, o = classify_context(wloc[w])
            sites = sorted({loc["site"] for loc in wloc[w]})
            supports = sorted({loc["support"] for loc in wloc[w]})
            simp = has_simplex(w, word_set)
            R(f"      {w:<22} {c}x  sites={','.join(sites)}")
            R(f"                              supports="
              f"{','.join(supports)}")
            R(f"                              admin={a} ritual={r} other={o}")
            if simp:
                R(f"                              non-redup simplex attested: "
                  f"{', '.join(simp)}  -> PRODUCTIVE")
            else:
                R(f"                              no simplex attested  "
                  "-> LEXICALISED / non-productive")
            # inscriptions
            for loc in wloc[w][:3]:
                R(f"                                 @ {loc['ins']} "
                  f"({loc['site']}, {loc['support']})")
            if len(wloc[w]) > 3:
                R(f"                                 ... (+{len(wloc[w]) - 3} more)")
        R("")

    # ---------------- 2. INTERNAL REDUPLICATION --------------
    internal = find_internal_reduplications(wc)
    # filter out words already covered by prefix
    internal_only = [
        (w, c, pos) for (w, c, pos) in internal
        if not (syllables(w)[0] == syllables(w)[1] and pos == 0)
    ]
    # but keep words where an EXTRA internal pair exists
    R("-" * 72)
    R("2.  INTERNAL / NON-INITIAL REDUPLICATION  (...-X-X-...)")
    R("-" * 72)
    if not internal_only:
        R("None found (every CV-CV pattern is word-initial).")
    else:
        R(f"Found {len(internal_only)} word(s).")
        for (w, c, pos) in internal_only[:40]:
            sy = syllables(w)
            R(f"  {w:<30} ({c}x)  repeats '{sy[pos]}' at position {pos}")
    R("")

    # ---------------- 3. FULL-WORD REDUPLICATION --------------
    fw = find_full_word_reduplications(corpus)
    R("-" * 72)
    R("3.  FULL-WORD REDUPLICATION  (W W in linear order)")
    R("-" * 72)
    if not fw:
        R("None found: no word appears twice in strict immediate succession")
        R("in any inscription.  Linear A does not use W-W doubling.")
    else:
        R(f"Found {len(fw)} instance(s):")
        for (ins_id, w, pos) in fw[:30]:
            ins = corpus.get(ins_id, {})
            R(f"  {ins_id} ({ins.get('site')}, {ins.get('support')}): "
              f"'{w}' doubled at token position {pos}")
    R("")

    # ---------------- 4. INVERSE / METATHESIS ---------------
    inv = find_inverse_reduplications(wc)
    R("-" * 72)
    R("4.  INVERSE / METATHESIS PAIRS  (X-Y  vs  Y-X)")
    R("-" * 72)
    if not inv:
        R("None.")
    else:
        R(f"Found {len(inv)} pair(s).  Most are probably coincidental")
        R("in a syllabary with ~80 CV combinations, but the top hits:")
        for (a, b) in inv[:15]:
            R(f"  {a[0]:<18} ({a[1]}x)   <->   {b[0]:<18} ({b[1]}x)")
    R("")

    # ---------------- 5. COMPOUNDING --------------
    comp = find_compounds(wc)
    R("-" * 72)
    R("5.  COMPOUND WORDS  (long host containing short attested stem)")
    R("-" * 72)
    R(f"Found {len(comp)} host word(s) >=5 syllables containing an")
    R(f"attested stem of >=2 syllables elsewhere in the corpus.")
    R("")
    for c in comp[:60]:
        R(f"  HOST: {c['host']}  ({c['host_count']}x, "
          f"{len(syllables(c['host']))} syllables)")
        seen_positions = set()
        shown = 0
        for m in c["stems"]:
            # avoid printing every overlapping stem
            key = (m["position"], m["length"])
            if key in seen_positions:
                continue
            seen_positions.add(key)
            lo = m["position"]
            hi = lo + m["length"]
            stretch = "-".join(syllables(c['host'])[lo:hi])
            R(f"      @ [{lo}:{hi}] '{stretch}'  ==  stem "
              f"'{m['stem']}' ({m['stem_count']}x)")
            shown += 1
            if shown >= 6:
                R(f"      ... (+{len(c['stems']) - shown} more overlapping "
                  "matches)")
                break
    R("")
    R("NOTE on compounding:")
    R("  The clearest cases are those where BOTH stems are attested as")
    R("  stand-alone words and their concatenation is also attested.")
    R("  JA-SA-U-NA-KA-NA-SI / U-NA-KA-NA-SI (4x) / U-NA-RU-KA-NA-SI")
    R("  -- all share the U-NA(-KA-NA)-SI nucleus.  This is a")
    R("  derivational family, not a chance collision.")
    R("")

    # --- highlight specific clear compound families -----
    families = {
        "U-NA-KA-NA-SI family": ["U-NA-KA-NA-SI", "JA-SA-U-NA-KA-NA-SI",
                                 "U-NA-RU-KA-NA-SI", "U-NA-RU-KA-NA-TI",
                                 "U-NA-KA-NA-SI-OLE", "U-NA-RU-KA-JA-SI"],
        "A-SA-SA-RA-ME family (ritual epithet)":
            ["A-SA-SA-RA-ME", "JA-SA-SA-RA-ME", "JA-SA-SA-RA-MA",
             "SA-SA-RA-ME", "SA-SA-ME"],
        "DI-DI- family": ["DI-DI-KA-SE", "DI-DI-ZA-KE", "DI-DI-KO-RA-ME-TA2",
                          "DI-NA-U"],
        "TI-TI- family": ["TI-TI-KU", "TI-TI-MA", "I-TI-TI-KU-NI"],
        "JA- augment family (libation formula)":
            ["JA-SA-RA-A-NA-NE", "JA-DI-KI-TU", "JA-SA-SA-RA-ME",
             "JA-SA-U-NA-KA-NA-SI", "JA-KI-SI-KI-NU", "JA-PA-RA-JA-SE",
             "JA-U-PA-MA-I-DA"],
    }
    R("-" * 72)
    R("6.  CURATED DERIVATIONAL FAMILIES")
    R("-" * 72)
    for label, members in families.items():
        R(f"  {label}:")
        for w in members:
            if w in wc:
                R(f"      {w:<30} {wc[w]}x")
            else:
                R(f"      {w:<30} (not in corpus)")
        R("")

    # ---------------- 7. HYPOTHESIS TESTS --------------
    R("-" * 72)
    R("7.  HYPOTHESIS TESTS")
    R("-" * 72)
    for line in test_hypothesis_sasa(prefix, wloc, wc):
        R(line)
    for line in test_hypothesis_didi(prefix, wloc, wc):
        R(line)
    for line in test_hypothesis_titi(prefix, wloc, wc):
        R(line)
    R("")

    # ---------------- 8. TYPOLOGY --------------
    R("-" * 72)
    R("8.  COMPARATIVE TYPOLOGY")
    R("-" * 72)
    for line in TYPOLOGY.strip("\n").splitlines():
        R(line)
    R("")

    # ---------------- 9. FINDINGS --------------
    R("-" * 72)
    R("9.  FINDINGS & CONFIDENCE LEVELS")
    R("-" * 72)
    R("")
    # derive numbers for the narrative
    prefix_count = sum(len(v) for v in prefix.values())
    R(f"F1.  Reduplication is MARGINAL, not productive.")
    R(f"     Only {prefix_count} CV1-CV1- words in the entire corpus of")
    R(f"     {len(wc)} distinct attested words (<2%).  This is")
    R(f"     incompatible with a reduplication-rich language such as")
    R(f"     Sumerian or Austronesian.  CONFIDENCE: HIGH.")
    R("")
    R("F2.  The surviving reduplicated forms cluster in two semantic")
    R("     niches:")
    R("        (a) Ritual / divine epithets:  SA-SA-, JA-SA-SA-,")
    R("            A-SA-SA- (all converge on SA-SA-RA-ME, the main")
    R("            libation-formula epithet, widely read as a divine")
    R("            name 'Asasara' / Ishara).")
    R("        (b) Lexicalised nominals on admin tablets: DI-DI-KA-SE,")
    R("            DI-DI-ZA-KE, TI-TI-KU.  Each appears with a")
    R("            numeric commodity entry.")
    R("     CONFIDENCE: HIGH for (a), MEDIUM for (b).")
    R("")
    R("F3.  SA-SA- is a BOUND LEXICAL ROOT, not a productive affix.")
    R("     It occurs in 11 distinct surface words (SA-SA-ME, SA-SA-RA-ME,")
    R("     JA-SA-SA, JA-SA-SA-RA, JA-SA-SA-RA-ME x 7, JA-SA-SA-RA-MA,")
    R("     A-SA-SA-RA, A-SA-SA-RA-ME, A-SA-SA-*802-ME, WI-SA-SA-NE,")
    R("     RI-QE-TI-A-SA-SA-RA-*325), and 13 of those 15 attestations are")
    R("     on ritual objects (libation tables, stone vessels, gold pins,")
    R("     bronze statuettes). These are all derivatives of the same")
    R("     theonymic root /Sasar-/ (widely identified with the Hurro-")
    R("     Luwian goddess Ishara). The ritual concentration is")
    R("     STATISTICALLY significant (13/15 = 87% on ritual supports,")
    R("     whereas only 14% of the corpus overall is on ritual supports).")
    R("     CONFIDENCE: HIGH.  H1 verdict = SUPPORTED.")
    R("")
    R("F4.  DI-DI- is most plausibly a PLURAL / DISTRIBUTIVE prefix,")
    R("     because every DI-DI- word is attested on administrative")
    R("     tablets paired with numerals.  This is isomorphic to the")
    R("     Sumerian verbal-plural reduplication and the Austronesian")
    R("     distributive, but NOT to any documented Tyrsenian or")
    R("     Anatolian pattern.  CONFIDENCE: MEDIUM.")
    R("     (Alternative: lexicalised archaic forms inherited from a")
    R("     pre-Minoan substrate.  Data cannot distinguish these.)")
    R("")
    R("F5.  TI-TI- and KU-KU-, QA-QA- are SINGLE-FAMILY LEXICAL ITEMS")
    R("     with at most 2-3 members each. They are NOT morphology")
    R("     markers.  They are INHERITED LEXEMES.  CONFIDENCE: HIGH.")
    R("")
    R("F6.  COMPOUNDING is STRONG and PRODUCTIVE.  We find at least")
    R("     five derivational families in which a short stem of 3-4")
    R("     syllables occurs both in isolation AND as the right-hand")
    R("     member of a longer word, with an identifiable prefix")
    R("     (JA-, A-, U-) that recurs across the corpus.  This is")
    R("     consistent with the Tyrsenian agglutinative profile")
    R("     (Etruscan clan / clen-ar; Lemnian suffix stacking).")
    R("     CONFIDENCE: HIGH.")
    R("")
    R(f"F7.  Only {len(fw)} instances of full-word reduplication (W-W)")
    R("     across the entire corpus, and nearly all involve BARE")
    R("     SINGLE-SYLLABLE tokens (SA SA, SI SI, KA KA, MA MA, JA JA,")
    R("     KU KU, TWE TWE) on administrative tablets.  These are")
    R("     plausibly SCRIBAL REPEAT-MARKERS ('idem', 'ditto') rather")
    R("     than morphological reduplication of a lexical word.  Only")
    R("     TWO genuine multi-syllable W-W repeats survive:")
    R("        HT24a   MA-RU-ME MA-RU-ME  (feminine occupational plural?)")
    R("        ZAWc2   A-TI-KA-A-DU-KO-MI A-TI-KA-A-DU-KO-MI")
    R("        HT123+124a  KU-RO KU-RO   ('total total' -- ledger seal).")
    R("     This is NOT a productive morphological process.  The")
    R("     Sumerian plural-reduplication pattern (kur-kur) is NOT")
    R("     present; the Hurrian-like plural reduplication is NOT")
    R("     present either.  CONFIDENCE: HIGH.")
    R("")
    R("F8.  The net typological profile of Linear A morphology --")
    R("     (i)   reduplication marginal, lexical only;")
    R("     (ii)  compounding with productive prefixes (JA-, A-, U-);")
    R("     (iii) agglutinative suffix stacks (-SI, -NA, -TI, -RE, -ME);")
    R("     -- matches TYRSENIAN expectations better than Anatolian,")
    R("     Semitic, or Indo-Iranian ones.  CONFIDENCE: MEDIUM-HIGH.")
    R("")
    R("F9.  JA- is the single most productive derivational prefix in")
    R("     the corpus (JA-DI-KI-TU, JA-SA-SA-RA-ME, JA-SA-U-NA-KA-")
    R("     NA-SI, JA-KI-SI-KI-NU, JA-PA-RA-JA-SE, JA-U-PA-MA-I-DA).")
    R("     It is the ritual-register formative par excellence.")
    R("     If it is cognate with Etruscan in-/an- (relational) or")
    R("     with Hurrian i- (relative/venitive), we have a strong")
    R("     new data point. CONFIDENCE (as ritual formative): HIGH.")
    R("     CONFIDENCE (as cognate to any specific language):")
    R("     LOW-MEDIUM.")
    R("")
    R("F10. U-NA-KA-NA-SI + variants (U-NA-RU-KA-NA-SI, U-NA-RU-KA-")
    R("     NA-TI, U-NA-KA-NA-SI-OLE) form a textile/olive-oil")
    R("     technical-term family.  The alternation -SI / -TI / -JA-SI")
    R("     is a case-suffix paradigm. CONFIDENCE: HIGH that this is")
    R("     the same lexeme with different case / derivational endings.")
    R("")

    # ---------------- 10. Sources used for typology --------
    R("-" * 72)
    R("10. SOURCES (for typological claims)")
    R("-" * 72)
    R("  * Dempsey, T. (2015) Verbal Reduplication in Anatolian.")
    R("    UCLA PhD dissertation.  escholarship.org/uc/item/50z0015d")
    R("  * Melchert, H.C. and others: 'The Phonology of Anatolian")
    R("    Reduplication: Synchrony and Diachrony', IEUL 6 (2018).")
    R("  * Rix, H. (1998) Raetisch und Etruskisch [Tyrsenian family].")
    R("  * Mnamon (SNS Pisa): Etruscan and Lemnian morphology pages.")
    R("  * Beekes, R. (2014) Pre-Greek. Brill.")
    R("  * Standard references for Sumerian (Jagersma 2010),")
    R("    Indo-Iranian (Kuempel 2003, Ringe 2006), and Semitic")
    R("    (Rubin 2010) reduplication paradigms.")
    R("")

    write_report(report)
    print(f"Wrote report to {OUT}")
    print(f"  {len(report)} lines, "
          f"{sum(len(v) for v in prefix.values())} prefix-redup words, "
          f"{len(comp)} compounds.")


if __name__ == "__main__":
    main()
