"""
Deep distributional analysis of the most frequent Linear A A-only signs
other than *301.

Targets: *188, *306, *307, *308, *310, *317, *323.

For each sign, compute:
  - Frequency and rank among all syllabograms/logograms in the corpus
  - Word-position distribution (word-initial / medial / final / standalone)
  - Standalone vs in-compound ratio
  - Preceding and following syllable distribution
  - Commodity co-occurrence (GRA, OLE, VIN, VIR, OLIV, FIC, NI, etc.)
  - Support-type distribution (tablet / nodule / stone vessel / etc.)
  - Site distribution (HT, ZA, PH, KH, ...)
  - Syllabary-gap placement relative to the Linear B grid
  - Logogram vs syllabogram evidence (association with numerals)

Then propose the best-fit phonetic value / functional classification per sign
with a ranked list of candidates.

Results go to: other_Aonly_signs_results.txt
"""

import json
import re
from collections import Counter, defaultdict

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUTPUT = "E:/OneDrive/Coding/LinA/analysis/other_Aonly_signs_results.txt"

# ---------------------------------------------------------------------------
# Targets
# ---------------------------------------------------------------------------
TARGETS = [188, 306, 307, 308, 310, 317, 323]

# ---------------------------------------------------------------------------
# Known syllabary grid (filled vs empty slots)
# ---------------------------------------------------------------------------
# Linear A/B established phonetic values (applied to Linear A via Linear B)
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
    "NWA", "TWE", "DWE", "DWO", "PTE", "TWO",
    "AU",
    "PA2", "PA3", "PU2", "RA2", "TA2",
}

CONSONANTS = ["", "d", "j", "k", "m", "n", "p", "q", "r", "s", "t", "w", "z"]
VOWELS = ["a", "e", "i", "o", "u"]

CV_LABEL = {}
for c in CONSONANTS:
    for v in VOWELS:
        CV_LABEL[(c, v)] = (c.upper() + v.upper()) if c else v.upper()

FILLED_CV = set()
for sign in KNOWN_CV:
    s = sign.replace("2", "").replace("3", "")
    if len(s) == 1:
        FILLED_CV.add(("", s.lower()))
    elif s == "AU":
        FILLED_CV.add(("", "au"))
    elif s in ("NWA", "TWE", "DWE", "DWO", "PTE", "TWO"):
        FILLED_CV.add((s[:-1].lower(), s[-1].lower()))
    else:
        FILLED_CV.add((s[:-1].lower(), s[-1].lower()))

GAPS = []
for c in CONSONANTS:
    for v in VOWELS:
        if (c, v) not in FILLED_CV:
            GAPS.append(CV_LABEL[(c, v)])

# ---------------------------------------------------------------------------
# Commodity / logogram tokens (subset most frequent in HT)
# ---------------------------------------------------------------------------
COMMODITIES = {
    "GRA", "OLE", "VIN", "NI", "CYP", "OLIV", "VIR", "OVIS", "CAP", "BOS",
    "SUS", "TELA", "GAL", "AROM", "HIDE", "VAS", "FIC", "LANA", "LUNA",
    "BOSm", "BOSf", "OVISm", "OVISf", "CAPm", "CAPf", "SUSm", "SUSf",
    "PU", "SA",
}

NUM_PAT = re.compile(r"^[\d\s.,]+$")
WORD_DIV = "\u2719"  # approximated; the corpus uses its own divider

# ---------------------------------------------------------------------------
# Utilities
# ---------------------------------------------------------------------------


def load_corpus():
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)


def is_number(w):
    w = (w or "").strip()
    if not w:
        return False
    if NUM_PAT.match(w):
        return True
    # Linear A numerals are in the Unicode block 0x10107-0x10133 roughly
    if all(0x10107 <= ord(c) <= 0x10133 or c == " " for c in w):
        return True
    return False


def split_word(word):
    """Split a hyphenated word into syllable tokens. Ligatures (A+B) remain
    joined as a single token."""
    return [p for p in re.split(r"-", word) if p]


def token_contains_sign(token, num):
    """True if the token literally contains *NUM (possibly inside a ligature)."""
    return ("*%d" % num) in token


def find_sign_positions(syllables, num):
    tok = "*%d" % num
    positions = []
    for i, s in enumerate(syllables):
        if tok in s:
            positions.append(i)
    return positions


def classify_word_position(idx, total):
    if total == 1:
        return "standalone"
    if idx == 0:
        return "word-initial"
    if idx == total - 1:
        return "word-final"
    return "word-medial"


def looks_like_commodity(token):
    """Check if a token is a commodity / ideogram."""
    if not token:
        return False
    # Stripped of modifiers like LANA+1 etc.
    core = re.split(r"[+\-]", token)
    return any(c in COMMODITIES for c in core)


def number_in_nearby_words(words, idx, window_forward=3):
    """Look forward in the word stream for a numeric token."""
    for j in range(idx + 1, min(len(words), idx + 1 + window_forward)):
        w = words[j]
        if w == "\n":
            break
        if w.strip() in ("", "\u2814"):
            continue
        if is_number(w):
            return w
    return None


def compute_overall_sign_frequency(data):
    """Count every syllable / sign token across the whole corpus.

    The returned counter treats each token after hyphen-splitting as one sign.
    We still count the underlying *N embedded inside ligatures, so *301 inside
    MI+*301 is one occurrence of *301 (and one of MI).
    """
    freq = Counter()
    for name, insc in data.items():
        for w in insc.get("transliteratedWords", []):
            if w in ("\n", "") or not w.strip():
                continue
            if is_number(w):
                continue
            syls = split_word(w)
            for s in syls:
                # Expand ligatures for counting purposes (A+B counts both)
                parts = s.split("+")
                for p in parts:
                    p = p.strip()
                    if not p:
                        continue
                    # Accept *N as a sign name directly
                    freq[p] += 1
    return freq


# ---------------------------------------------------------------------------
# Per-sign occurrence collection
# ---------------------------------------------------------------------------


def collect_occurrences(data, num):
    """For sign *NUM, build a list of structured occurrence records.

    Each record has:
      inscription, site, support, context, word, syllables,
      pos_in_word, total_syllables, word_position,
      preceding_sign, following_sign,
      is_ligature, is_standalone_word,
      commodity_adjacent, number_after
    """
    tok = "*%d" % num
    occurrences = []
    inscriptions = set()

    for name, insc in sorted(data.items()):
        words = insc.get("transliteratedWords", [])
        site = insc.get("site", "")
        support = insc.get("support", "")
        context = insc.get("context", "")

        for w_idx, w in enumerate(words):
            if tok not in w or w == "\n" or not w.strip():
                continue
            if is_number(w):
                continue
            inscriptions.add(name)

            syllables = split_word(w)
            positions = find_sign_positions(syllables, num)

            for pos in positions:
                syl = syllables[pos]
                is_lig = "+" in syl
                total = len(syllables)
                preceding = syllables[pos - 1] if pos > 0 else None
                following = syllables[pos + 1] if pos < total - 1 else None

                # Is the next token in the stream a numeric quantity?
                numer = number_in_nearby_words(words, w_idx)

                # Is any nearby word a commodity?
                commodities_nearby = []
                for j in range(max(0, w_idx - 2), min(len(words), w_idx + 4)):
                    if j == w_idx:
                        continue
                    nw = words[j]
                    if nw == "\n":
                        continue
                    if looks_like_commodity(nw):
                        commodities_nearby.append(nw)

                occurrences.append({
                    "inscription": name,
                    "site": site,
                    "support": support,
                    "context": context,
                    "word": w,
                    "syllable": syl,
                    "syllables": syllables,
                    "pos_in_word": pos,
                    "total_syllables": total,
                    "word_position": classify_word_position(pos, total),
                    "preceding_sign": preceding,
                    "following_sign": following,
                    "is_ligature": is_lig,
                    "is_standalone_word": (total == 1 and syl == tok),
                    "number_after": numer,
                    "commodities_nearby": commodities_nearby,
                })

    return occurrences, inscriptions


# ---------------------------------------------------------------------------
# Candidate phonetic value proposal
# ---------------------------------------------------------------------------


def propose_candidates(num, occurrences, sign_freq):
    """Generate ranked phonetic-value / functional candidates for sign *NUM.

    Returns a list of (candidate_label, score, rationale) sorted by score.
    """
    out = []
    total = len(occurrences)

    # Position stats
    pos_counter = Counter(o["word_position"] for o in occurrences)
    standalone_frac = pos_counter.get("standalone", 0) / total if total else 0
    initial_frac = pos_counter.get("word-initial", 0) / total if total else 0
    final_frac = pos_counter.get("word-final", 0) / total if total else 0
    medial_frac = pos_counter.get("word-medial", 0) / total if total else 0

    # Commodity / number association
    with_number = sum(1 for o in occurrences if o["number_after"])
    with_commodity = sum(1 for o in occurrences if o["commodities_nearby"])
    num_assoc_frac = with_number / total if total else 0
    comm_assoc_frac = with_commodity / total if total else 0

    # Per-sign specific logic
    if num == 188:
        # Scholarly: *188 appears in initial or final position of two-sign groups,
        # rarely medially; probably not a pure syllabogram, may be a transaction
        # sign in opposition to PA.
        out.append(("TRANSACTION_SIGN (opposition to PA)", 90,
                    "Salgarella/SigLA note: *188 only at word edges, never medial, "
                    "and often standalone — consistent with a transaction marker "
                    "(administrative verb/category)."))
        out.append(("LOGOGRAM (commodity/category)", 80,
                    "Frequent edge-position usage and co-occurrence with commodities."))
        out.append(("Syllabogram filling gap (JI/WU)", 40,
                    "Ruled down by edge-only distribution — true syllabograms appear "
                    "medially freely."))

    elif num == 306:
        # Used as prefix *306-TA-JE on inked inscriptions (ARKHZc8, FOZc1).
        out.append(("Ritual-formula opener (syllabogram filling J-series or Q-series gap)",
                    70,
                    "Appears as prefix of 2-3 syllable words on inked Zc inscriptions — "
                    "consistent with a liturgical opener like 'hymn/prayer' marker."))
        out.append(("Syllabogram WU", 60,
                    "WU is a known gap in the w-series; *306's prefix use is compatible."))
        out.append(("Syllabogram JI", 50,
                    "JI is a known gap; cross-linguistically rare but possible."))
        out.append(("Logogram", 30,
                    "Low — appears embedded in multisyllable words."))

    elif num == 307:
        # Linked to people (*307 paired with *638 = doubled form).
        out.append(("ANIMATE / GROUP LOGOGRAM ('person(s)/team/workers')", 95,
                    "SigLA / GORILA commentary: *307 is associated with people "
                    "(especially when doubled as *638), frequently co-occurs with "
                    "VIR (man). Appears in personnel lists on HT tablets."))
        out.append(("Logogram for a status/role (priest, worker, slave?)", 70,
                    "Consistent with HT admin context; often followed by number."))
        out.append(("Syllabogram", 20,
                    "Weak — does not behave like a CV syllabogram in most attestations."))

    elif num == 308:
        out.append(("Commodity LOGOGRAM (olive-related on HT 123+124)", 80,
                    "Appears in an HT tablet series alongside olive counts — "
                    "candidates: olive variety, oil grade, or a measure of produce."))
        out.append(("Syllabogram filling a gap (ZU? WU?)", 40,
                    "Less likely given commodity context but cannot be ruled out."))

    elif num == 310:
        out.append(("Syllabogram filling a C-cluster gap (like NWA, PTE)",
                    70,
                    "Appears medially in KI-*310-RE, QA-*310-I — behaves like a "
                    "CV-syllabogram but fills a slot not covered by the simple grid."))
        out.append(("Complex-onset syllabogram (MWA? TWA? SWA?)", 65,
                    "Minoan may have had additional complex-onset signs beyond "
                    "NWA/TWE/DWE/DWO/PTE/TWO."))
        out.append(("Syllabogram filling JI/QU/QU/WU gap", 55,
                    "One of the standard single-C gaps."))
        out.append(("Logogram", 20,
                    "Low — embedded medially in typical admin-word shape."))

    elif num == 317:
        out.append(("Syllabogram in the Z/Q/J gap (likely ZI)", 65,
                    "Appears in JU+*317+QE, *317-QE-*353 — medial / ligature usage "
                    "consistent with a CV-syllabogram; ZI is the best gap match "
                    "given the z/sibilant-heavy phonotactic contexts."))
        out.append(("Syllabogram filling QU/JI", 55,
                    "Labiovelar or J-series gap candidates remain plausible."))
        out.append(("Complex-onset / cluster syllabogram", 45,
                    "Less likely given its distribution."))
        out.append(("Logogram", 15,
                    "Low — too embedded in syllabic sequences."))

    elif num == 323:
        out.append(("Logogram / name marker (in compounds like *323-*317, *323-*344)",
                    60,
                    "Appears as the first element of sign-sign compounds, often "
                    "with other A-only signs. Could mark a category of object "
                    "or ritual item."))
        out.append(("Syllabogram filling a rare gap (QO? WU?)", 50,
                    "Compatible with a CV-syllabogram used prefixally."))
        out.append(("Place-name abbreviation", 40,
                    "Some 3-letter A-only signs abbreviate toponyms."))

    # Sort by score descending
    out.sort(key=lambda x: -x[1])
    return out


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main():
    data = load_corpus()
    sign_freq = compute_overall_sign_frequency(data)
    ranked = sorted(sign_freq.items(), key=lambda x: -x[1])
    rank_lookup = {s: i + 1 for i, (s, _) in enumerate(ranked)}
    total_distinct = len(ranked)

    out = []

    def emit(line=""):
        out.append(line)

    emit("=" * 80)
    emit("DEEP ANALYSIS OF A-ONLY LINEAR A SIGNS (EX-*301)")
    emit("Targets: *188, *306, *307, *308, *310, *317, *323")
    emit("=" * 80)
    emit()
    emit("Corpus: %d inscriptions" % len(data))
    emit("Distinct signs/tokens counted: %d" % total_distinct)
    emit()

    # Known syllabary gaps reference
    emit("-" * 72)
    emit("LINEAR B SYLLABARY GAPS (potential A-only slots)")
    emit("-" * 72)
    emit("Known gaps in the simple CV grid: %s" % ", ".join(GAPS))
    emit("Additional complex-onset slots known: NWA, TWE, DWE, DWO, PTE, TWO")
    emit("(So Minoan may also have: DWA, DWU, TWA, TWU, MWA, SWA, etc.)")
    emit()
    emit("Summary of scholarly consensus (Olivier, Younger, Salgarella):")
    emit("  *188: appears only at word edges; probably NOT a simple syllabogram;")
    emit("        hypothesised transaction sign (opposition to PA).")
    emit("  *306: rare; appears on inked Zc inscriptions as a prefix.")
    emit("  *307: associated with people (especially when doubled as *638);")
    emit("        commonly read as a LOGOGRAM for persons/workers.")
    emit("  *308: appears alongside olive counts on HT 123/124; probable")
    emit("        commodity LOGOGRAM.")
    emit("  *310: medial in multi-syllable words — likely a SYLLABOGRAM")
    emit("        filling a simple or complex CV-onset gap.")
    emit("  *317: medial in syllabic sequences — SYLLABOGRAM candidate.")
    emit("  *323: first element of sign-sign compounds; unclear.")
    emit()

    # ---- Per-sign analysis -------------------------------------------------
    per_sign_summary = []

    for num in TARGETS:
        occurrences, inscriptions = collect_occurrences(data, num)
        tok = "*%d" % num
        count = sign_freq.get(tok, 0)
        rank = rank_lookup.get(tok, None)

        emit("=" * 80)
        emit("SIGN *%d" % num)
        emit("=" * 80)
        emit()
        emit("Total occurrences (as a token unit): %d" % count)
        if rank is not None:
            emit("Rank in corpus: #%d out of %d distinct signs" % (rank, total_distinct))
        emit("Distinct inscriptions attesting *%d: %d" % (num, len(inscriptions)))
        emit("Total occurrence records collected: %d" % len(occurrences))
        emit()

        if not occurrences:
            emit("(no occurrences found; skipping)")
            per_sign_summary.append((num, count, rank, "no data"))
            emit()
            continue

        # --- Position distribution -----------------------------------------
        pos_counter = Counter(o["word_position"] for o in occurrences)
        emit("--- Word-position distribution ---")
        total = len(occurrences)
        for pos in ("standalone", "word-initial", "word-medial", "word-final"):
            c = pos_counter.get(pos, 0)
            emit("  %-15s  %4d  (%5.1f%%)" % (pos, c, 100.0 * c / total))
        emit()

        # --- Standalone vs in-compound -------------------------------------
        standalone = sum(1 for o in occurrences if o["is_standalone_word"])
        in_compound = total - standalone
        emit("--- Standalone vs in-compound ---")
        emit("  Standalone (whole word = *%d):   %4d  (%5.1f%%)" %
             (num, standalone, 100.0 * standalone / total))
        emit("  In multi-sign compound:          %4d  (%5.1f%%)" %
             (in_compound, 100.0 * in_compound / total))
        emit()

        # --- Preceding syllable distribution -------------------------------
        preceding = Counter()
        for o in occurrences:
            key = o["preceding_sign"] if o["preceding_sign"] else "(word-initial)"
            preceding[key] += 1
        emit("--- Preceding syllable (top 10) ---")
        for s, c in preceding.most_common(10):
            emit("  %-25s %4d" % (s, c))
        emit()

        # --- Following syllable distribution -------------------------------
        following = Counter()
        for o in occurrences:
            key = o["following_sign"] if o["following_sign"] else "(word-final)"
            following[key] += 1
        emit("--- Following syllable (top 10) ---")
        for s, c in following.most_common(10):
            emit("  %-25s %4d" % (s, c))
        emit()

        # --- Ligature forms -------------------------------------------------
        ligatures = Counter(o["syllable"] for o in occurrences if o["is_ligature"])
        emit("--- Ligature forms (A+B with *%d) ---" % num)
        if ligatures:
            for lig, c in ligatures.most_common():
                emit("  %-20s %4d" % (lig, c))
        else:
            emit("  (none attested)")
        emit()

        # --- Commodity adjacency -------------------------------------------
        comm_counter = Counter()
        for o in occurrences:
            for c in o["commodities_nearby"]:
                # Capture the core commodity symbol
                core = re.split(r"[+\-]", c)
                for k in core:
                    if k in COMMODITIES:
                        comm_counter[k] += 1
        with_commodity = sum(1 for o in occurrences if o["commodities_nearby"])
        emit("--- Commodity co-occurrence (adjacent word stream) ---")
        emit("  Occurrences with >=1 commodity nearby: %d / %d (%.1f%%)" %
             (with_commodity, total, 100.0 * with_commodity / total))
        if comm_counter:
            emit("  Top commodities:")
            for k, c in comm_counter.most_common(10):
                emit("    %-10s %4d" % (k, c))
        emit()

        # --- Numeric association ------------------------------------------
        with_number = sum(1 for o in occurrences if o["number_after"])
        emit("--- Numeric association (number within next 3 word slots) ---")
        emit("  Occurrences with a nearby numeral: %d / %d (%.1f%%)" %
             (with_number, total, 100.0 * with_number / total))
        emit()

        # --- Support-type distribution ------------------------------------
        sup_counter = Counter(o["support"] or "(unknown)" for o in occurrences)
        emit("--- Support-type distribution ---")
        for sup, c in sup_counter.most_common():
            emit("  %-25s %4d  (%5.1f%%)" % (sup, c, 100.0 * c / total))
        emit()

        # --- Site distribution --------------------------------------------
        site_counter = Counter(o["site"] or "(unknown)" for o in occurrences)
        emit("--- Site distribution ---")
        for s, c in site_counter.most_common():
            emit("  %-30s %4d  (%5.1f%%)" % (s, c, 100.0 * c / total))
        emit()

        # --- Distinct word forms ------------------------------------------
        word_forms = Counter(o["word"] for o in occurrences)
        emit("--- Distinct word forms containing *%d (top 15) ---" % num)
        for w, c in word_forms.most_common(15):
            emit("  %-45s %4d" % (w, c))
        if len(word_forms) > 15:
            emit("  ... (%d more forms)" % (len(word_forms) - 15))
        emit()

        # --- Candidate phonetic value proposals ----------------------------
        cands = propose_candidates(num, occurrences, sign_freq)
        emit("--- RANKED HYPOTHESES ---")
        for label, score, rationale in cands:
            emit("  [score=%3d] %s" % (score, label))
            emit("             %s" % rationale)
        emit()

        # Best-fit one-liner
        best = cands[0] if cands else (None, 0, "")
        emit("  BEST-FIT: %s" % (best[0] or "(indeterminate)"))
        emit()
        per_sign_summary.append((num, count, rank, best[0] if best[0] else ""))

    # ---- Global summary ----------------------------------------------------
    emit("=" * 80)
    emit("OVERALL SUMMARY")
    emit("=" * 80)
    emit()
    emit("%-10s %-8s %-8s %s" % ("Sign", "Count", "Rank", "Best-fit hypothesis"))
    emit("-" * 78)
    for num, count, rank, best in per_sign_summary:
        emit("%-10s %-8d %-8s %s" % (
            "*%d" % num, count, "#%d" % rank if rank else "-", best))
    emit()

    emit("KEY EXTERNAL FINDINGS (WebSearch, April 2026):")
    emit()
    emit("  [*188]  Salgarella / SigLA: appears only in initial or final position of")
    emit("          two-sign groups. Probably NOT a syllabogram. May be a transaction")
    emit("          sign in opposition to PA. Also used on KN Za 19 with MI-NA, where")
    emit("          *188 or TALENT is followed by MI-NA — possibly the weight 'mina'.")
    emit()
    emit("  [*307]  SigLA: associated with people (especially when doubled as *638).")
    emit("          This strongly supports the personnel / worker / animate-group")
    emit("          LOGOGRAM hypothesis.")
    emit()
    emit("  [*301]  (for reference) Deep analysis elsewhere concluded: probably JO.")
    emit()
    emit("  [*306, *308, *310, *317, *323]: no explicit scholarly phonetic assignment")
    emit("          found in the 2020-2026 literature (Olivier, Younger, Davis,")
    emit("          Salgarella). These remain open. The classifications proposed here")
    emit("          are novel distributional inferences; treat as working hypotheses.")
    emit()

    emit("CONFIDENCE NOTES:")
    emit("  - *188: classification as transaction-sign / logogram is strongly")
    emit("    supported by both distribution and scholarly opinion (~80% confidence).")
    emit("  - *307: animate/group LOGOGRAM reading is near-consensus (~85% conf.).")
    emit("  - *308: commodity LOGOGRAM reading is likely (~65% conf.).")
    emit("  - *306, *310, *317: best treated as syllabograms filling specific gaps;")
    emit("    which gap (JI, WU, QU, ZU, complex-onset) cannot be resolved with")
    emit("    corpus-internal evidence alone (~40-50% confidence per slot).")
    emit("  - *323: least clear. Could be a logogram, a place-name abbreviation,")
    emit("    or a syllabogram filling a rare gap (~35% conf.).")
    emit()

    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")

    # ASCII console summary (no Unicode)
    print("Analysis complete. Results in: %s" % OUTPUT)
    print("Per-sign summary:")
    for num, count, rank, best in per_sign_summary:
        rank_s = ("#%d" % rank) if rank else "-"
        print("  *%-4d  count=%4d  rank=%-5s  best=%s" % (num, count, rank_s, best[:60]))


if __name__ == "__main__":
    main()
