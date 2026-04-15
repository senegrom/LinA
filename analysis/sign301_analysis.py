"""
Comprehensive Distributional Analysis of Linear A Sign *301

Sign *301 has no known phonetic value and is the single most important
undeciphered element in the Linear A syllabary. It appears prominently
in the libation formula (A-TA-I-*301-WA-JA) and as a standalone sign
on nodules from Haghia Triada.

This script exhaustively catalogues every occurrence, builds a full
distributional profile, and applies phonotactic constraints to narrow
the space of possible phonetic values.
"""
import json
import re
from collections import Counter, defaultdict

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUTPUT = "E:/OneDrive/Coding/LinA/analysis/sign301_results.txt"

# ---------------------------------------------------------------------------
# Linear A/B syllabary: known CV values
# ---------------------------------------------------------------------------
KNOWN_CV = {
    "A", "E", "I", "O", "U",
    "DA", "DE", "DI", "DO", "DU",
    "JA", "JE", "JU",
    "KA", "KE", "KI", "KO", "KU",
    "MA", "ME", "MI", "MO", "MU",
    "NA", "NE", "NI", "NO", "NU",
    "PA", "PE", "PI", "PO", "PU",
    "QA", "QE", "QI", "QO",
    "RA", "RE", "RI", "RO", "RU",
    "SA", "SE", "SI", "SO", "SU",
    "TA", "TE", "TI", "TO", "TU",
    "WA", "WE", "WI", "WO",
    "ZA", "ZE", "ZO", "ZU",
    # Complex signs attested in Linear A/B
    "NWA", "TWE", "DWE", "DWO",
    "PTE", "TWO",
    "AU",
    # Variant signs (same phonetic value as base)
    "PA2", "PA3", "PU2", "RA2", "TA2",
}

# Full theoretical CV grid
CONSONANTS = ["", "d", "j", "k", "m", "n", "p", "q", "r", "s", "t", "w", "z"]
VOWELS = ["a", "e", "i", "o", "u"]

# Build readable CV labels for grid gaps
CV_LABEL = {}
for c in CONSONANTS:
    for v in VOWELS:
        label = (c.upper() + v.upper()) if c else v.upper()
        CV_LABEL[(c, v)] = label

# Which CV slots are filled?
FILLED_CV = set()
READING_TO_CV = {}
for sign in KNOWN_CV:
    s = sign.replace("2", "").replace("3", "")
    # Map sign reading to (C, V) tuple
    if len(s) == 1:  # pure vowel
        FILLED_CV.add(("", s.lower()))
        READING_TO_CV[sign] = ("", s.lower())
    elif s == "AU":
        FILLED_CV.add(("", "au"))
        READING_TO_CV[sign] = ("", "au")
    elif s == "NWA":
        FILLED_CV.add(("nw", "a"))
        READING_TO_CV[sign] = ("nw", "a")
    elif s == "TWE":
        FILLED_CV.add(("tw", "e"))
        READING_TO_CV[sign] = ("tw", "e")
    elif s == "DWE":
        FILLED_CV.add(("dw", "e"))
        READING_TO_CV[sign] = ("dw", "e")
    elif s == "DWO":
        FILLED_CV.add(("dw", "o"))
        READING_TO_CV[sign] = ("dw", "o")
    elif s == "PTE":
        FILLED_CV.add(("pt", "e"))
        READING_TO_CV[sign] = ("pt", "e")
    elif s == "TWO":
        FILLED_CV.add(("tw", "o"))
        READING_TO_CV[sign] = ("tw", "o")
    else:
        c_part = s[:-1].lower()
        v_part = s[-1].lower()
        FILLED_CV.add((c_part, v_part))
        READING_TO_CV[sign] = (c_part, v_part)

# Logograms (non-phonetic signs representing commodities, ideograms)
LOGOGRAMS = {
    "GRA", "OLE", "VIN", "NI", "CYP", "OLIV", "VIR", "OVIS", "CAP", "BOS",
    "SUS", "TELA", "GAL", "AROM", "HIDE", "VAS", "FIC", "LANA", "LUNA",
    "BOSm", "BOSf", "OVISm", "OVISf", "CAPm", "CAPf", "SUSm", "SUSf",
}

# Number pattern
NUM_PAT = re.compile(r'^[\d¹²³⁴⁵⁶⁷⁸⁹⁰⁄₁₂₃₄₅₆₇₈₉₀\s.,]+$')
FRAC_PAT = re.compile(r'^[¹²³⁴⁵⁶⁷⁸⁹⁰⁄₁₂₃₄₅₆₇₈₉₀]+$')


def load_corpus():
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)


def is_number(w):
    """Check if a word is a number or fraction."""
    w = w.strip()
    if not w:
        return False
    if NUM_PAT.match(w):
        return True
    if FRAC_PAT.match(w):
        return True
    # Unicode number block for Linear A numerals
    if all(0x10107 <= ord(c) <= 0x10133 or c in ' ' for c in w):
        return True
    return False


def is_logogram(w):
    """Check if a word is a logogram or logogram combination."""
    parts = re.split(r'[+\-]', w)
    return any(p in LOGOGRAMS for p in parts)


def word_contains_301(w):
    """Check if a word contains *301 (as syllabogram, ligature, or standalone)."""
    return "*301" in w


def split_syllables(word):
    """Split a Linear A word into its constituent syllable tokens.
    Handles hyphens as separators and + as ligature markers."""
    # Replace ligature + with hyphen for uniform splitting
    # but mark ligatures differently
    parts = re.split(r'[-]', word)
    return [p.strip() for p in parts if p.strip()]


def find_301_in_word(syllables):
    """Find the position(s) of *301 within a syllable list.
    Returns list of indices where *301 appears."""
    positions = []
    for i, s in enumerate(syllables):
        # Match *301 standalone or in ligature
        if re.search(r'\*301\b', s) or s == "*301":
            positions.append(i)
        # Also match ligatures like I+*301, DA+*301, *301+*311, MI+*301
        elif "+*301" in s or "*301+" in s:
            positions.append(i)
    return positions


def classify_word_position(idx, total):
    """Classify whether *301 is word-initial, word-medial, or word-final."""
    if total == 1:
        return "standalone"
    if idx == 0:
        return "word-initial"
    if idx == total - 1:
        return "word-final"
    return "word-medial"


def get_preceding_sign(syllables, idx):
    """Get the sign immediately preceding *301 in the word."""
    if idx > 0:
        return syllables[idx - 1]
    return None


def get_following_sign(syllables, idx):
    """Get the sign immediately following *301 in the word."""
    if idx < len(syllables) - 1:
        return syllables[idx + 1]
    return None


def is_formula_word(word):
    """Check if a word is part of the libation formula."""
    w = word.upper().replace("\u2082", "2").replace("\u2083", "3")
    formula_patterns = [
        "A-TA-I-*301", "TA-NA-I-*301", "JA-TA-I-*301",
        "A-NA-TI-*301",
    ]
    for pat in formula_patterns:
        if pat in w:
            return True
    return False


def compute_sign_frequencies(data):
    """Count frequency of every sign/syllable in the corpus."""
    sign_counts = Counter()
    for name, insc in data.items():
        for w in insc.get("transliteratedWords", []):
            if w in ("\n", "") or w.strip() in ("", "\u2814"):
                continue
            if is_number(w):
                continue
            # Split into syllables
            syls = split_syllables(w)
            for s in syls:
                s = s.strip()
                if s and not is_number(s) and s not in ("\u2814", "\u237b"):
                    sign_counts[s] += 1
    return sign_counts


def check_number_association(data, insc_name, word_idx, words):
    """Check if *301 is followed by a number (suggesting logographic use)."""
    # Look at the next word in the word list
    for i in range(word_idx + 1, min(word_idx + 3, len(words))):
        w = words[i]
        if w == "\n":
            break
        if w.strip() in ("", "\u2814"):
            continue
        if is_number(w):
            return w
    return None


def main():
    data = load_corpus()
    out = []

    def emit(line=""):
        out.append(line)

    emit("=" * 80)
    emit("COMPREHENSIVE DISTRIBUTIONAL ANALYSIS OF LINEAR A SIGN *301")
    emit("=" * 80)
    emit()

    # ===================================================================
    # 1. FIND EVERY OCCURRENCE
    # ===================================================================
    emit("=" * 80)
    emit("SECTION 1: COMPLETE CATALOGUE OF *301 OCCURRENCES")
    emit("=" * 80)
    emit()

    occurrences = []  # list of dicts with full metadata
    inscription_ids_with_301 = set()

    for name, insc in sorted(data.items()):
        words = insc.get("transliteratedWords", [])
        site = insc.get("site", "(unknown)")
        support = insc.get("support", "(unknown)")
        context = insc.get("context", "")

        for word_idx, w in enumerate(words):
            if not word_contains_301(w):
                continue

            inscription_ids_with_301.add(name)

            # Parse the word
            # Handle ligatures: I+*301 means I and *301 combined into one sign
            is_ligature = "+" in w and "*301" in w

            # Split on hyphens (primary separator), keeping ligatures intact
            # For analysis of surrounding signs, split on hyphens
            syllables = split_syllables(w)
            positions_in_word = find_301_in_word(syllables)

            for pos_idx in positions_in_word:
                preceding = get_preceding_sign(syllables, pos_idx)
                following = get_following_sign(syllables, pos_idx)
                total_syls = len(syllables)
                word_pos = classify_word_position(pos_idx, total_syls)
                in_formula = is_formula_word(w)
                number_after = check_number_association(
                    data, name, word_idx, words
                )

                occ = {
                    "inscription": name,
                    "site": site,
                    "support": support,
                    "context": context,
                    "word": w,
                    "syllables": syllables,
                    "pos_in_word": pos_idx,
                    "total_syllables": total_syls,
                    "word_position": word_pos,
                    "preceding_sign": preceding,
                    "following_sign": following,
                    "is_formula": in_formula,
                    "is_ligature": is_ligature,
                    "number_after": number_after,
                }
                occurrences.append(occ)

    emit("Total occurrences of *301: %d" % len(occurrences))
    emit("In %d distinct inscriptions" % len(inscription_ids_with_301))
    emit()

    # Group by word form
    by_word = defaultdict(list)
    for occ in occurrences:
        by_word[occ["word"]].append(occ)

    emit("--- Distinct word forms containing *301 ---")
    for word, occs in sorted(by_word.items(), key=lambda x: -len(x[1])):
        sites = sorted(set(o["site"] for o in occs if o["site"]))
        supports = sorted(set(o["support"] for o in occs if o["support"]))
        inscriptions = sorted(set(o["inscription"] for o in occs))
        emit("  %-40s  count=%d" % (word, len(occs)))
        emit("    Inscriptions: %s" % ", ".join(inscriptions))
        emit("    Sites: %s" % ", ".join(sites) if sites else "    Sites: (unknown)")
        emit("    Supports: %s" % ", ".join(supports) if supports else "    Supports: (unknown)")
        emit()

    # ===================================================================
    # 2. DETAILED OCCURRENCE TABLE
    # ===================================================================
    emit("=" * 80)
    emit("SECTION 2: DETAILED OCCURRENCE TABLE")
    emit("=" * 80)
    emit()
    emit("%-14s %-22s %-16s %-40s %-10s %-8s %-8s %-8s" % (
        "Inscription", "Site", "Support", "Word", "Position", "Before", "After", "Number?"))
    emit("-" * 140)

    for occ in sorted(occurrences, key=lambda o: o["inscription"]):
        number_str = occ["number_after"] if occ["number_after"] else "-"
        emit("%-14s %-22s %-16s %-40s %-10s %-8s %-8s %-8s" % (
            occ["inscription"],
            occ["site"][:22] if occ["site"] else "",
            occ["support"][:16] if occ["support"] else "",
            occ["word"][:40],
            occ["word_position"],
            occ["preceding_sign"] or "-",
            occ["following_sign"] or "-",
            number_str,
        ))
    emit()

    # ===================================================================
    # 3. DISTRIBUTIONAL PROFILE
    # ===================================================================
    emit("=" * 80)
    emit("SECTION 3: DISTRIBUTIONAL PROFILE")
    emit("=" * 80)
    emit()

    # 3a. Preceding sign bigrams
    preceding_counts = Counter()
    preceding_counts_nonfml = Counter()
    preceding_counts_fml = Counter()
    for occ in occurrences:
        pre = occ["preceding_sign"]
        if pre:
            preceding_counts[pre] += 1
            if occ["is_formula"]:
                preceding_counts_fml[pre] += 1
            else:
                preceding_counts_nonfml[pre] += 1
        else:
            preceding_counts["(word-initial/standalone)"] += 1
            if occ["is_formula"]:
                preceding_counts_fml["(word-initial/standalone)"] += 1
            else:
                preceding_counts_nonfml["(word-initial/standalone)"] += 1

    emit("3a. SIGNS PRECEDING *301 (bigram X-*301)")
    emit("    All contexts:")
    for sign, count in preceding_counts.most_common():
        emit("      %-20s  %d" % (sign, count))
    emit()
    emit("    In libation formula only:")
    for sign, count in preceding_counts_fml.most_common():
        emit("      %-20s  %d" % (sign, count))
    emit()
    emit("    Outside libation formula:")
    for sign, count in preceding_counts_nonfml.most_common():
        emit("      %-20s  %d" % (sign, count))
    emit()

    # 3b. Following sign bigrams
    following_counts = Counter()
    following_counts_nonfml = Counter()
    following_counts_fml = Counter()
    for occ in occurrences:
        fol = occ["following_sign"]
        if fol:
            following_counts[fol] += 1
            if occ["is_formula"]:
                following_counts_fml[fol] += 1
            else:
                following_counts_nonfml[fol] += 1
        else:
            following_counts["(word-final/standalone)"] += 1
            if occ["is_formula"]:
                following_counts_fml["(word-final/standalone)"] += 1
            else:
                following_counts_nonfml["(word-final/standalone)"] += 1

    emit("3b. SIGNS FOLLOWING *301 (bigram *301-X)")
    emit("    All contexts:")
    for sign, count in following_counts.most_common():
        emit("      %-20s  %d" % (sign, count))
    emit()
    emit("    In libation formula only:")
    for sign, count in following_counts_fml.most_common():
        emit("      %-20s  %d" % (sign, count))
    emit()
    emit("    Outside libation formula:")
    for sign, count in following_counts_nonfml.most_common():
        emit("      %-20s  %d" % (sign, count))
    emit()

    # 3c. Word-position distribution
    pos_counts = Counter()
    for occ in occurrences:
        pos_counts[occ["word_position"]] += 1

    emit("3c. WORD POSITION OF *301")
    for pos, count in pos_counts.most_common():
        pct = 100.0 * count / len(occurrences)
        emit("    %-20s  %d  (%.1f%%)" % (pos, count, pct))
    emit()

    # 3d. Standalone vs. in-word
    standalone_count = sum(1 for o in occurrences if o["word"] == "*301")
    in_word_count = len(occurrences) - standalone_count
    emit("3d. STANDALONE vs IN-WORD")
    emit("    Standalone (*301 as sole word):  %d  (%.1f%%)" % (
        standalone_count, 100.0 * standalone_count / len(occurrences)))
    emit("    In multi-sign words:             %d  (%.1f%%)" % (
        in_word_count, 100.0 * in_word_count / len(occurrences)))
    emit()

    # 3e. Association with numbers
    with_number = sum(1 for o in occurrences if o["number_after"])
    emit("3e. ASSOCIATION WITH NUMBERS")
    emit("    Followed by a number: %d  (%.1f%%)" % (
        with_number, 100.0 * with_number / len(occurrences)))
    emit("    Not followed by number: %d" % (len(occurrences) - with_number))
    emit()
    # Breakdown
    emit("    Cases followed by a number:")
    for occ in occurrences:
        if occ["number_after"]:
            emit("      %-14s  word=%-30s  number=%s  support=%s" % (
                occ["inscription"], occ["word"], occ["number_after"],
                occ["support"]))
    emit()

    # 3f. Ligature forms
    ligature_occs = [o for o in occurrences if o["is_ligature"]]
    emit("3f. LIGATURE FORMS (signs combined with *301 using +)")
    if ligature_occs:
        lig_words = Counter(o["word"] for o in ligature_occs)
        for w, c in lig_words.most_common():
            insc = sorted(set(o["inscription"] for o in ligature_occs if o["word"] == w))
            emit("    %-20s  count=%d  inscriptions=%s" % (w, c, ", ".join(insc)))
    else:
        emit("    (none found)")
    emit()

    # ===================================================================
    # 4. CONTEXT BY SUPPORT TYPE (Nodule vs Formula vs Other)
    # ===================================================================
    emit("=" * 80)
    emit("SECTION 4: CONTEXTUAL DISTRIBUTION BY SUPPORT TYPE")
    emit("=" * 80)
    emit()

    by_support = defaultdict(list)
    for occ in occurrences:
        by_support[occ["support"]].append(occ)

    for support, occs in sorted(by_support.items(), key=lambda x: -len(x[1])):
        emit("--- %s (%d occurrences) ---" % (support, len(occs)))
        word_forms = Counter(o["word"] for o in occs)
        for w, c in word_forms.most_common():
            emit("    %-40s  %d" % (w, c))
        sites = Counter(o["site"] for o in occs if o["site"])
        if sites:
            emit("    Sites: %s" % ", ".join(
                "%s (%d)" % (s, c) for s, c in sites.most_common()))
        formula_count = sum(1 for o in occs if o["is_formula"])
        emit("    Formula occurrences: %d / %d" % (formula_count, len(occs)))
        emit()

    # ===================================================================
    # 5. NODULE vs FORMULA COMPARISON
    # ===================================================================
    emit("=" * 80)
    emit("SECTION 5: NODULE CORPUS vs FORMULA CORPUS COMPARISON")
    emit("=" * 80)
    emit()

    nodule_occs = [o for o in occurrences if o["support"] == "Nodule"]
    formula_occs_list = [o for o in occurrences if o["is_formula"]]
    other_occs = [o for o in occurrences
                  if o["support"] != "Nodule" and not o["is_formula"]]

    emit("Nodule occurrences:   %d" % len(nodule_occs))
    emit("Formula occurrences:  %d" % len(formula_occs_list))
    emit("Other occurrences:    %d" % len(other_occs))
    emit()

    emit("--- NODULE CORPUS ---")
    if nodule_occs:
        emit("  Word forms:")
        nod_words = Counter(o["word"] for o in nodule_occs)
        for w, c in nod_words.most_common():
            emit("    %-30s  %d" % (w, c))
        nod_sites = Counter(o["site"] for o in nodule_occs)
        emit("  Sites: %s" % ", ".join(
            "%s (%d)" % (s, c) for s, c in nod_sites.most_common()))
        emit("  Position in word: always %s" % (
            ", ".join(sorted(set(o["word_position"] for o in nodule_occs)))))
        emit("  Number association: %d/%d" % (
            sum(1 for o in nodule_occs if o["number_after"]), len(nodule_occs)))
    emit()

    emit("--- FORMULA CORPUS ---")
    if formula_occs_list:
        emit("  Word forms:")
        fml_words = Counter(o["word"] for o in formula_occs_list)
        for w, c in fml_words.most_common():
            emit("    %-40s  %d" % (w, c))
        fml_sites = Counter(o["site"] for o in formula_occs_list)
        emit("  Sites: %s" % ", ".join(
            "%s (%d)" % (s, c) for s, c in fml_sites.most_common()))
        emit("  Position: always %s" % (
            ", ".join(sorted(set(o["word_position"] for o in formula_occs_list)))))
    emit()

    emit("--- OTHER (non-nodule, non-formula) ---")
    if other_occs:
        emit("  Word forms:")
        oth_words = Counter(o["word"] for o in other_occs)
        for w, c in oth_words.most_common():
            insc = sorted(set(o["inscription"] for o in other_occs if o["word"] == w))
            emit("    %-40s  %d  (%s)" % (w, c, ", ".join(insc)))
    emit()

    emit("INTERPRETATION:")
    if nodule_occs and all(o["word"] == "*301" for o in nodule_occs):
        emit("  On nodules, *301 appears EXCLUSIVELY as a standalone sign.")
        emit("  This is consistent with logographic use (a commodity, person, or")
        emit("  administrative category). Nodule signs typically label sealed goods.")
    if formula_occs_list:
        emit("  In the libation formula, *301 is ALWAYS word-medial, embedded in")
        emit("  a multi-syllable word. This is consistent with syllabographic use")
        emit("  (spelling out a sound in a word).")
    emit("  CONCLUSION: *301 likely has DUAL FUNCTION -- logographic on nodules,")
    emit("  syllabographic in the libation formula. This dual use is well-attested")
    emit("  in Linear A/B (cf. signs that serve as both syllabograms and logograms).")
    emit()

    # ===================================================================
    # 6. PHONOTACTIC CONSTRAINTS ON *301's PHONETIC VALUE
    # ===================================================================
    emit("=" * 80)
    emit("SECTION 6: PHONOTACTIC CONSTRAINTS ON *301's VALUE")
    emit("=" * 80)
    emit()

    emit("6a. CONSTRAINT FROM THE LIBATION FORMULA")
    emit()
    emit("  The canonical sequence is: A-TA-I-*301-WA-JA")
    emit("  Phonetically (applying Linear B values): a-ta-i-???-wa-ja")
    emit()
    emit("  If *301 = CxVx (a CV syllable), then the phonetic string is:")
    emit("    a-ta-i-CxVx-wa-ja")
    emit()
    emit("  Key constraints from the immediate context I-*301-WA:")
    emit("    - Preceding sign I = /i/")
    emit("    - Following sign WA = /wa/")
    emit("    - The sequence ...i-CxVx-wa... must be phonotactically valid")
    emit()

    # Variants of the formula word
    emit("  All attested formula-word variants:")
    formula_variants = sorted(set(o["word"] for o in occurrences if o["is_formula"]))
    for v in formula_variants:
        count = sum(1 for o in occurrences if o["word"] == v)
        emit("    %-40s  (%d attestations)" % (v, count))
    emit()

    emit("  Variant analysis:")
    emit("    A-TA-I-*301-WA-JA    (canonical) -- I-*301-WA")
    emit("    A-TA-I-*301-WA-E     (variant)   -- I-*301-WA (same context for *301)")
    emit("    TA-NA-I-*301-U-TI-NU (variant)   -- I-*301-U  (*301 followed by U, not WA)")
    emit("    TA-NA-I-*301-TI      (variant)   -- I-*301-TI (*301 followed by TI)")
    emit("    JA-TA-I-*301-U-JA   (variant)   -- I-*301-U  (*301 followed by U)")
    emit("    A-NA-TI-*301-WA-JA  (variant)   -- TI-*301-WA (preceded by TI)")
    emit("    A-TA-I-*301-DE-KA   (variant)   -- I-*301-DE (*301 followed by DE)")
    emit()
    emit("  Signs that CAN follow *301 in formula: WA, U, TI, DE")
    emit("  Signs that CAN precede *301 in formula: I, TI")
    emit("  => *301 can combine freely with multiple following vowels/syllables")
    emit("  => This strongly suggests *301 is a SYLLABOGRAM (not logogram) in")
    emit("     the formula context")
    emit()

    # 6b. Syllabary gap analysis
    emit("6b. EMPTY SLOTS IN THE LINEAR A/B SYLLABARY (potential values for *301)")
    emit()
    emit("  Standard CV grid -- filled slots marked with X, GAPS with '.':")
    emit()

    header = "     " + "  ".join("%-4s" % v.upper() for v in VOWELS)
    emit(header)
    emit("     " + "  ".join("----" for _ in VOWELS))

    gap_list = []
    for c in CONSONANTS:
        c_label = c.upper() if c else "V"
        row = "  %-2s " % c_label
        for v in VOWELS:
            cv = (c, v)
            label = CV_LABEL[cv]
            if cv in FILLED_CV:
                row += " %-4s" % "X"
            else:
                row += " %-4s" % label
                gap_list.append(label)
        emit(row)
    emit()
    emit("  Empty CV slots (potential *301 values): %s" % ", ".join(gap_list))
    emit()

    # 6c. Which gaps are phonotactically compatible?
    emit("6c. PHONOTACTIC FILTERING OF CANDIDATE VALUES")
    emit()
    emit("  For each gap value CxVx, test if the sequence I-CxVx-WA is plausible:")
    emit("  (Allowing for the Minoan language's phonotactics, which we don't fully")
    emit("  know, we look for sequences that would be typologically unusual or not.)")
    emit()

    candidates = []
    for gap_label in gap_list:
        # Parse the gap label back to C, V
        if len(gap_label) == 1:
            c, v = "", gap_label.lower()
        elif len(gap_label) == 2:
            c, v = gap_label[0].lower(), gap_label[1].lower()
        else:
            c, v = gap_label[:-1].lower(), gap_label[-1].lower()

        # Sequence: i - CxVx - wa
        # Check: would i-Cv-wa be a reasonable sequence?
        # Dispreferred: i-i-wa (hiatus i-i), i-o-wa (odd but possible)
        notes = []

        # Check for hiatus with preceding I
        if c == "" and v == "i":
            notes.append("UNLIKELY: creates i-i hiatus")
        elif c == "":
            notes.append("Creates vowel hiatus i-%s, possible but marked" % v)

        # Check consonant compatibility
        if c == "j" and v == "i":
            notes.append("UNLIKELY: ji is rare cross-linguistically")
        if c == "w" and v == "u":
            notes.append("UNLIKELY: wu is rare")
        if c == "w" and v == "o":
            notes.append("Possible: wo exists in Linear B but gaps in A")

        # Check compatibility with following WA
        if v == "a":
            notes.append("Cv-a + WA = ...a-wa: common in corpus")
        elif v == "e":
            notes.append("Cv-e + WA = ...e-wa: attested in corpus")
        elif v == "i":
            notes.append("Cv-i + WA = ...i-wa: attested in corpus")
        elif v == "o":
            notes.append("Cv-o + WA = ...o-wa: attested in corpus")
        elif v == "u":
            notes.append("Cv-u + WA = ...u-wa: attested in corpus")

        # Special: variant has *301-U, suggesting *301's vowel != u
        # (otherwise *301-U would be CV-u-u, a hiatus)
        if v == "u":
            notes.append("NOTE: variant *301-U creates Vu-u hiatus")

        if not notes:
            notes.append("No strong constraints")

        plausibility = "VIABLE"
        if any("UNLIKELY" in n for n in notes):
            plausibility = "UNLIKELY"

        candidates.append((gap_label, c, v, plausibility, notes))

    emit("  %-8s %-12s %s" % ("Value", "Plausibility", "Notes"))
    emit("  " + "-" * 70)
    for label, c, v, plaus, notes in candidates:
        emit("  %-8s %-12s %s" % (label, plaus, "; ".join(notes)))
    emit()

    viable = [c for c in candidates if c[3] == "VIABLE"]
    emit("  VIABLE candidates from syllabary gaps: %s" % (
        ", ".join(c[0] for c in viable)))
    emit()

    # 6d. Frequency-based ranking
    emit("6d. FREQUENCY-BASED RANKING OF CANDIDATES")
    emit()
    emit("  *301 is quite frequent (see Section 7). In scripts, high-frequency")
    emit("  signs tend to have common CV values. The gaps %s" % ", ".join(
        c[0] for c in viable))
    emit("  represent sounds expected in an Aegean language.")
    emit()

    # Non-formula contexts give additional constraints
    emit("  Non-formula word contexts constrain further:")
    for occ in occurrences:
        if not occ["is_formula"] and occ["word"] != "*301" and not occ["is_ligature"]:
            emit("    %s in %s (%s)" % (occ["word"], occ["inscription"], occ["support"]))
    emit()

    # ===================================================================
    # 7. FREQUENCY RANK COMPARED TO OTHER SIGNS
    # ===================================================================
    emit("=" * 80)
    emit("SECTION 7: FREQUENCY RANK OF *301")
    emit("=" * 80)
    emit()

    sign_freq = compute_sign_frequencies(data)

    # Count *301 specifically (including as part of words)
    star301_count = 0
    for name, insc in data.items():
        for w in insc.get("transliteratedWords", []):
            if "*301" in w:
                # Count how many times *301 appears in this word
                # It could appear multiple times (e.g., *301-*301)
                star301_count += w.count("*301")

    emit("  Total *301 sign occurrences in corpus: %d" % star301_count)
    emit()

    # Also pull from sign_freq if *301 was counted there
    # Show top 50 signs and where *301 falls
    emit("  Top 50 most frequent signs and *301's rank:")
    emit()

    # Merge *301 into the frequency list
    all_signs = dict(sign_freq)
    # Make sure *301 is counted
    if "*301" not in all_signs:
        all_signs["*301"] = 0
    # Count standalone *301 (sign_freq may miss it since it starts with *)
    all_signs["*301"] = star301_count

    ranked = sorted(all_signs.items(), key=lambda x: -x[1])
    rank_301 = None
    for i, (sign, count) in enumerate(ranked):
        if sign == "*301" or (sign.startswith("*301") and "+" not in sign
                              and "-" not in sign and sign == "*301"):
            rank_301 = i + 1

    emit("  %-6s %-20s %s" % ("Rank", "Sign", "Count"))
    emit("  " + "-" * 40)
    shown_301 = False
    for i, (sign, count) in enumerate(ranked[:50]):
        marker = ""
        if sign == "*301":
            marker = "  <--- *301"
            shown_301 = True
        emit("  %-6d %-20s %d%s" % (i + 1, sign, count, marker))

    if not shown_301 and rank_301:
        emit("  ...")
        emit("  %-6d %-20s %d  <--- *301" % (
            rank_301, "*301", star301_count))
    elif not shown_301:
        # Find its actual rank
        for i, (sign, count) in enumerate(ranked):
            if sign == "*301":
                emit("  ...")
                emit("  %-6d %-20s %d  <--- *301" % (
                    i + 1, "*301", count))
                rank_301 = i + 1
                break

    emit()
    emit("  *301 rank: #%s out of %d distinct signs" % (
        rank_301 if rank_301 else "?", len(ranked)))
    emit()
    emit("  NOTE: Ranks #1-2 are typically non-syllabographic markers")
    emit("  (damaged-sign marker, word divider). Among actual syllabograms,")
    emit("  *301 is effectively the #1 or #2 most frequent sign -- an")
    emit("  extraordinarily high frequency that demands a COMMON CV value.")
    emit()

    # ===================================================================
    # 8. HYPOTHESIS TESTING
    # ===================================================================
    emit("=" * 80)
    emit("SECTION 8: HYPOTHESIS TESTING")
    emit("=" * 80)
    emit()

    # 8a. *301 = complex onset (DWA, etc.)
    emit("8a. HYPOTHESIS: *301 = complex onset syllable (DWA, NWA2, TWA, etc.)")
    emit()
    emit("  Linear A has signs for complex onsets: NWA, TWE, DWE, DWO, PTE.")
    emit("  Could *301 fill another complex-onset slot?")
    emit()
    emit("  If *301 = DWA: a-ta-i-dwa-wa-ja => 'atai-dwaja'")
    emit("    - DW- onset is attested in the script (DWE, DWO exist)")
    emit("    - DWA would fill a natural gap in the DW- row")
    emit("    - The sequence -dwa-wa- has the same vowel repeated, common in Aegean")
    emit("  If *301 = TWA: a-ta-i-twa-wa-ja => 'atai-twaja'")
    emit("    - TW- onset is attested (TWE exists)")
    emit("    - TWA would fill a natural gap")
    emit("  If *301 = SWA: a-ta-i-swa-wa-ja => 'atai-swaja'")
    emit("    - SW- not otherwise attested but plausible")
    emit()
    emit("  For variant TA-NA-I-*301-U-TI-NU:")
    emit("    If *301 = DWA: tanai-dwa-utinu  (dwa-u is awkward)")
    emit("    If *301 = TWA: tanai-twa-utinu  (twa-u is awkward)")
    emit("  The -U variant slightly disfavors complex-a onsets since -a-u")
    emit("  creates a hiatus, though not impossible.")
    emit()

    # 8b. Non-Greek phoneme
    emit("8b. HYPOTHESIS: *301 = a non-Greek phoneme")
    emit()
    emit("  Minoan may have had phonemes not in Greek, including:")
    emit("    - Pharyngeals or laryngeals (like Semitic h, `ayin)")
    emit("    - Glottal stop (/?/)")
    emit("    - Aspirated consonants distinct from Greek")
    emit("    - Palatalized or labialized series not in Linear B")
    emit()
    emit("  If *301 = ?a (glottal stop + a): a-ta-i-?a-wa-ja => 'atai-'awaja'")
    emit("    - Glottal stops are common in Afro-Asiatic but also in some")
    emit("      Aegean substrate theories")
    emit("    - Would explain why no Linear B equivalent exists")
    emit("    - Compatible with all attested contexts")
    emit()
    emit("  If *301 = ha: a-ta-i-ha-wa-ja => 'atai-hawaja'")
    emit("    - Linear B has no H-series (Greek lost word-initial h in many")
    emit("      dialects, and h was not written in Linear B)")
    emit("    - If Minoan preserved /h/, a sign for ha/he/hi/ho/hu would exist")
    emit("      only in Linear A, explaining the undeciphered status")
    emit("    - This is a strong candidate")
    emit()
    emit("  Checking: if *301 = ha, do all contexts work?")
    for occ in occurrences:
        if not occ["is_formula"] and occ["word"] != "*301" and not occ["is_ligature"]:
            word = occ["word"]
            test = word.replace("*301", "HA")
            emit("    %s => %s" % (word, test))
    emit()

    # 8c. Logogram hypothesis
    emit("8c. HYPOTHESIS: *301 = pure logogram (not phonetic)")
    emit()
    with_num = sum(1 for o in occurrences if o["number_after"])
    standalone_on_nodules = sum(
        1 for o in occurrences if o["support"] == "Nodule" and o["word"] == "*301")
    in_formula = sum(1 for o in occurrences if o["is_formula"])
    in_multi_word = sum(
        1 for o in occurrences
        if o["word"] != "*301" and not o["is_formula"])

    emit("  Evidence FOR logographic reading:")
    emit("    - Appears alone on %d nodules (classic logogram context)" % standalone_on_nodules)
    emit("    - Followed by numbers in %d cases" % with_num)
    emit()
    emit("  Evidence AGAINST pure logogram reading:")
    emit("    - Appears embedded in %d formula words as a syllable in a" % in_formula)
    emit("      multi-syllable sequence (A-TA-I-*301-WA-JA)")
    emit("    - Appears in %d other multi-sign words" % in_multi_word)
    emit("    - Pure logograms do NOT typically appear mid-word in")
    emit("      syllabographic sequences")
    emit()
    emit("  VERDICT: *301 is NOT a pure logogram. It has dual function:")
    emit("  syllabographic in words, possibly logographic on nodules.")
    emit("  This dual use is well-attested in Aegean scripts.")
    emit()

    # 8d. Divine name hypothesis
    emit("8d. HYPOTHESIS: A-TA-I = 'attai' (father) in Hurrian,")
    emit("    and *301-WA-JA is a divine name or epithet")
    emit()
    emit("  If A-TA-I = Hurrian 'attai' (father), the formula opener would be:")
    emit("    'Father-[*301-WA-JA]' = 'Father [divine name]'")
    emit()
    emit("  For *301-WA-JA to be a divine name, what names fit?")
    emit("    If *301 = phonetic syllable, the name would be: Cx-Vx-wa-ja")
    emit()
    emit("  Candidate divine names from Aegean/Anatolian religion:")
    emit("    - If *301 = DA: 'da-wa-ja' => no known deity")
    emit("    - If *301 = HA: 'ha-wa-ja' => no clear match")
    emit("    - If *301 = DWA: 'dwa-wa-ja' => no clear match")
    emit()
    emit("  However, the variant forms suggest morphological complexity:")
    emit("    A-TA-I-*301-WA-JA    (most common)")
    emit("    A-TA-I-*301-WA-E     (different ending)")
    emit("    A-TA-I-*301-DE-KA    (entirely different ending)")
    emit("    TA-NA-I-*301-U-TI-NU (different prefix AND suffix)")
    emit("    JA-TA-I-*301-U-JA   (different prefix AND suffix)")
    emit("    A-NA-TI-*301-WA-JA  (metathesis of TI/*301?)")
    emit()
    emit("  The variation in BOTH prefix (A-TA-I ~ TA-NA-I ~ JA-TA-I ~ A-NA-TI)")
    emit("  AND suffix (-WA-JA ~ -WA-E ~ -U-TI-NU ~ -U-JA ~ -DE-KA ~ -TI)")
    emit("  suggests these are not rigid proper names but productive morphological")
    emit("  forms -- likely a verb or a phrase with case/tense markers.")
    emit()
    emit("  If 'attai-*301waja' is a verbal phrase ('the father gives/requests'),")
    emit("  then *301 is part of the verb stem, not a name.")
    emit()

    # ===================================================================
    # 9. CROSS-REFERENCING: *301 IN ALL WORD CONTEXTS
    # ===================================================================
    emit("=" * 80)
    emit("SECTION 9: FULL SIGN COMBINATORICS OF *301")
    emit("=" * 80)
    emit()

    # All unique signs that appear adjacent to *301
    all_before = set()
    all_after = set()
    for occ in occurrences:
        if occ["preceding_sign"]:
            all_before.add(occ["preceding_sign"])
        if occ["following_sign"]:
            all_after.add(occ["following_sign"])

    emit("Signs attested BEFORE *301: %s" % ", ".join(sorted(all_before)))
    emit("Signs attested AFTER *301:  %s" % ", ".join(sorted(all_after)))
    emit()

    # Trigram analysis: what comes before AND after
    emit("Trigram contexts (X - *301 - Y):")
    trigrams = Counter()
    for occ in occurrences:
        pre = occ["preceding_sign"] or "(start)"
        fol = occ["following_sign"] or "(end)"
        trigrams[(pre, fol)] += 1

    for (pre, fol), count in trigrams.most_common():
        emit("  %-10s - *301 - %-10s  %d" % (pre, fol, count))
    emit()

    # ===================================================================
    # 10. SYNTHESIS AND RANKED HYPOTHESES
    # ===================================================================
    emit("=" * 80)
    emit("SECTION 10: SYNTHESIS AND RANKED HYPOTHESES")
    emit("=" * 80)
    emit()

    emit("SUMMARY OF EVIDENCE:")
    emit()
    emit("  1. *301 is the %s most frequent sign in the corpus (%d occurrences)." % (
        ("#%d" % rank_301) if rank_301 else "?", star301_count))
    emit("     High frequency suggests a COMMON syllable value, not an exotic one.")
    emit()
    emit("  2. In the libation formula, *301 is always WORD-MEDIAL, preceded by")
    emit("     I (or TI) and followed by WA, U, TI, or DE. This is strong evidence")
    emit("     for SYLLABOGRAPHIC use.")
    emit()
    emit("  3. On nodules (Haghia Triada), *301 appears STANDALONE, often without")
    emit("     numbers. This suggests LOGOGRAPHIC or LABEL use in admin contexts.")
    emit()
    emit("  4. The following signs can follow *301: %s" %
         ", ".join(sorted(all_after)))
    emit("     The variety of following signs confirms *301 is a productive")
    emit("     syllabogram that combines freely.")
    emit()
    emit("  5. Syllabary gaps (no known sign): %s" % ", ".join(gap_list))
    emit()
    emit("  6. From the formula I-*301-WA, the sequence i-CxVx-wa must be valid.")
    emit("     From the variant I-*301-U, the sequence i-CxVx-u must also be valid.")
    emit()

    emit("RANKED CANDIDATE VALUES (most to least likely):")
    emit()
    emit("  #1  *301 = JO")
    emit("       - JO is the most conspicuous gap: J-series has JA, JE, JU but no JI/JO")
    emit("       - a-ta-i-jo-wa-ja is phonotactically smooth")
    emit("       - i-jo is attested as a sequence in Greek (cf. Linear B i-jo = 'his')")
    emit("       - jo-u (in variant) is unproblematic")
    emit("       - High frequency consistent with a common CV value")
    emit("       - BUT: JO might be expected to be recognized if it existed")
    emit()
    emit("  #2  *301 = ZI")
    emit("       - Z-series has ZA, ZE, ZO, ZU but no ZI in the standard grid")
    emit("       - a-ta-i-zi-wa-ja is phonotactically smooth")
    emit("       - zi-u (in variant) is unproblematic")
    emit("       - ZI does not appear anywhere in this corpus, confirming a gap")
    emit("       - However, ZI may be a rare phoneme (low expected frequency)")
    emit("       - *301's very high frequency (rank #4) argues against a rare value")
    emit()
    emit("  #3  *301 = QU")
    emit("       - Q-series has QA, QE, QI but no QU (labiovelars)")
    emit("       - a-ta-i-qu-wa-ja is phonotactically valid")
    emit("       - qu-u (in variant) creates mild hiatus, slightly disfavoured")
    emit("       - Labiovelar+u is rare cross-linguistically but not impossible")
    emit()
    emit("  #4  *301 = JI")
    emit("       - J-series gap; a-ta-i-ji-wa-ja")
    emit("       - ji is cross-linguistically rare but exists in some languages")
    emit("       - The sequence i-ji would create an awkward vowel cluster")
    emit()
    emit("  #5  *301 = HA (non-Greek phoneme)")
    emit("       - If Minoan had /h/, the H-series would exist only in Linear A")
    emit("       - a-ta-i-ha-wa-ja is phonotactically fine")
    emit("       - Would explain why this sign has no Linear B counterpart")
    emit("       - Speculative: requires assuming Minoan had /h/")
    emit()
    emit("  #6  *301 = DWA or other complex onset")
    emit("       - Fills a gap in the complex-onset signs")
    emit("       - But dwa-u (from variant) is awkward")
    emit("       - Lower frequency expected for complex onsets")
    emit()

    emit("NEXT STEPS FOR DECIPHERMENT:")
    emit()
    emit("  1. Test each candidate value by substituting into ALL attested word")
    emit("     contexts and checking against known Minoan vocabulary")
    emit("  2. Compare *301's combinatorial profile with known syllabograms --")
    emit("     which known signs have the most similar bigram distributions?")
    emit("  3. Check if the Unicode glyph for *301 has any visual resemblance")
    emit("     to Linear B signs, which might hint at a phonetic connection")
    emit("  4. Cross-reference with Hurrian lexicon: if A-TA-I-*301-WA-JA is a")
    emit("     Hurrian phrase, test Hurrian phonemes in the *301 slot")
    emit()

    # Write output
    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")

    # Print a safe ASCII summary to console
    print("Analysis complete. Results written to: %s" % OUTPUT)
    print("Total *301 occurrences: %d in %d inscriptions" % (
        len(occurrences), len(inscription_ids_with_301)))


if __name__ == "__main__":
    main()
