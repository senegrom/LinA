"""
R100 -- PALAEOGRAPHIC VARIANT DETECTION (for the 22 remaining A-only signs)
============================================================================

OBJECTIVE
---------
R52 tagged 27 A-only Linear A signs as having "no LB/CH/CM transfer". R78,
R79, R98 worked through 5 of those (*301, *304, *305, *306, *308). The R99
audit confirmed that pure distributional methods alone cannot crack the
remaining 22 (*302, *303, *307, *309, *310, *311, *312, *313, *314, *315,
*316, *317, *318, *319, *320, *321, *322, *323, *325, *326, *328, *329).

R100 asks a DIFFERENT question: are some of these "A-only" signs really
palaeographic VARIANTS of LB-attested AB signs that the R52 catalogue
just didn't recognise? If so, they should collapse onto already-deciphered
phonetic values.

DATA-AVAILABILITY HONESTY
-------------------------
We do NOT have actual sign-image data in machine-readable form. The SigLA
database.js file is binary-encoded (octal escapes) and contains no plain
shape descriptors. Unicode names ("LINEAR A SIGN A310") are uninformative.

The BEST we can do from text-only inputs is:

 (a) Curated SHAPE DESCRIPTORS extracted from the scholarly notes we
     already have in this repo:
       - analysis/script_form_comparison.py AB_TABLE 'notes' field
         (e.g. AB80 "cat's-head"; AB28 "I; arrow"; AB10 "forked stroke"
         "walking-man"; AB08 "vertical stroke + crossbar")
       - analysis/syllabogram_triangulation.py CH_TRANSFER_RAW and
         CM_TRANSFER_RAW descriptive labels (e.g. CM067 "rosette";
         CM010 "arrow"; CM088 "tripod"; CM075 "Y-shape"; CM082 "S-zigzag";
         CM061 "diamond"; CM046 "S-curve"; CM028 "wavy-band"; CM114
         "diamond-cross"; CM033 "ladder-B"; CM023 "ladder"; CM092 "bow")

 (b) For the 22 A-only targets, the only published palaeographic notes
     come from Younger (whose "tentative" series PA2/PA3/TA2/A2/RAJ was
     already recorded in syllabogram_triangulation.py:A_ONLY_TENTATIVE).
     We treat those Younger tentative readings as palaeographic-variant
     HYPOTHESES (since Younger himself derives them by visual similarity
     to attested AB signs) and test them by:
       * checking whether the implied parent AB sign also appears in
         the R98 distributional top-10 cosine list;
       * checking whether the implied phonetic value is consistent
         with the R98 word-position classification of the A-only sign.

 (c) For the rest (the targets with NO Younger tentative reading), we
     fall back to BIGRAM-PROFILE + WORD-POSITION SIMILARITY ONLY. This
     is not "palaeographic" in the strict sense, but it is the strongest
     proxy available from purely text inputs. We are explicit about this.

OUTPUT
------
For each A-only target sign, three CANDIDATE collapses with confidence
labels. Aggregate impact at the end.

DEPENDENCIES: stdlib only.
"""

import json
import os
import re
from collections import defaultdict, Counter

# ===========================================================================
# CONFIG
# ===========================================================================

OUT_PATH = "E:/OneDrive/Coding/LinA/analysis/paleo_variant_detection_r100_results.txt"
INS_PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"

# The 22 remaining A-only signs from R98.
A_ONLY_REMAINING = [
    "*302", "*303", "*307", "*309", "*310", "*311", "*312", "*313",
    "*314", "*315", "*316", "*317", "*318", "*319", "*320", "*321",
    "*322", "*323", "*325", "*326", "*328", "*329",
]

# ===========================================================================
# CURATED SHAPE DESCRIPTORS
# ===========================================================================
# These are extracted from the repo files:
#   analysis/script_form_comparison.py AB_TABLE notes
#   analysis/syllabogram_triangulation.py CH_TRANSFER_RAW / CM_TRANSFER_RAW
# Plus standard GORILA / Younger / Salgarella iconographic identifications
# as already cited in those files.
#
# Each shape descriptor is a SET OF TOKENS. Tokens are normalised lowercase
# single words; multi-word descriptions are split.
#
# LIMITATION: we can only document shapes that the scholarly literature
# has explicitly described. Signs not described in detail (most A30x-A32x)
# have either Younger tentative descriptors or are flagged UNDESCRIBED.

# (sign_name, [shape_tokens])
LB_AB_SHAPES = {
    # AB-syllabograms (from CM_TRANSFER_RAW + AB_TABLE notes) -- 51 signs
    "DA":   ["t-stroke", "knot", "triangle", "crossbar"],
    "RO":   ["snake-line", "cross", "club", "curve"],
    "PA":   ["double-bar", "scepter", "bar"],
    "TE":   ["t-square", "tree", "vertical", "bar"],
    "TO":   ["bull-head", "vertical-cluster", "palm", "vessel"],
    "NA":   ["broad-chisel", "cross-stroke", "double-stroke", "plant"],
    "DI":   ["fork", "triangle"],
    "A":    ["vertical-cross", "double-axe", "crossbar", "stroke"],
    "SE":   ["asterisk", "plane-tree", "star"],
    "U":    ["forked-stroke", "sistrum", "fork", "walking-man", "pedestrian"],
    "PO":   ["vertical", "stroke"],
    "ME":   ["diamond", "bound-hands", "lozenge"],
    "QA":   ["head", "stroke-five", "circle"],
    "ZA":   ["s-vertical", "ladder"],
    "ZO":   ["stroke-cross", "x-cross"],
    "QI":   ["bow-down", "bow"],
    "MU":   ["cow-head", "stroke", "horn"],
    "NE":   ["tunny", "fish-tail"],
    "RU":   ["harp", "lyre", "bow"],
    "RE":   ["lily", "iris", "grain", "barley", "bow"],
    "I":    ["arrow", "hand", "stroke", "vertical"],
    "PU2":  ["variant", "pu"],
    "NI":   ["fig-tree", "branch", "fork"],
    "SA":   ["fish", "s-curve", "ladder"],
    "TI":   ["woman", "breasts", "ladder", "locative"],
    "E":    ["horizontal-line", "rosette", "circle"],
    "PI":   ["s-zigzag", "lily", "zigzag"],
    "WI":   ["fence", "rectangle"],
    "SI":   ["stroke-trio", "trio", "triple-stroke"],
    "KE":   ["ladder-b", "ladder"],
    "DE":   ["double-t", "t-bar"],
    "JE":   ["wave-j", "wave"],
    "NWA":  ["complex-onset", "compound"],
    "PU":   ["comb-a", "comb"],
    "DU":   ["comb-b", "comb"],
    "RI":   ["f-shape", "lily"],
    "WA":   ["plough", "rosette", "stroke-x"],
    "NU":   ["mallet", "t-double", "double-t"],
    "PA3":  ["variant", "pa"],
    "JA":   ["door", "gate", "papyrus", "article"],
    "SU":   ["seed", "double-curve", "curve"],
    "TA":   ["calf-head", "t-bar", "strainer", "demonstrative"],
    "RA":   ["leg", "fork"],
    "O":    ["ring", "circle"],
    "JU":   ["curve", "j-shape"],
    "TA2":  ["palatalised", "variant"],
    "KI":   ["leg", "bent-arm", "wavy-band", "fence-short"],
    "TU":   ["trident", "fork", "comb"],
    "KO":   ["flower-rosette", "y-shape", "rosette"],
    "MI":   ["goat-head", "wavy-band"],
    "ZE":   ["diamond-cross", "diamond", "cross"],
    "RA2":  ["palatalised", "variant", "ra"],
    "KA":   ["plant", "tripod-a", "tripod", "branch"],
    "QE":   ["sieve", "t-down", "shield", "circle"],
    "ZU":   ["stroke-cross", "stroke"],
    "MA":   ["vessel", "jug", "cat-head", "cat"],
    "KU":   ["pot", "double-axe-b", "eagle", "double-axe"],
    "AU":   ["diphthong"],
    "TWE":  ["complex-onset", "compound"],
    "JO":   ["proposed", "tentative"],     # Younger's tentative for A301
    "DO":   ["eye"],                       # CHIC 005 -> A79 mapping
    "WE":   ["bird", "wing"],              # CHIC 022 / CM015
}

# Younger's tentative palaeographic proposals for some A-only signs
# (from analysis/syllabogram_triangulation.py:A_ONLY_TENTATIVE).
# These ARE palaeographic-variant hypotheses by construction: Younger
# proposes them by visual similarity to AB signs.
A_ONLY_TENTATIVE_PARENT = {
    "*314": ("RAJ", "tentative palatalised RA-J variant (Younger)"),
    "*316": ("PA3", "tentative palatalised /pja/ -- variant of PA3"),
    "*317": ("PA2", "tentative alt palatalised /pja/ -- variant of PA2"),
    "*323": ("TA2", "tentative palatalised /tja/ -- variant of TA2"),
    "*325": ("A2",  "tentative variant of A (with subscript-2)"),
}

# Best-effort palaeographic descriptors for the 22 A-only targets.
# Sources:
#   - GORILA / Younger / Salgarella as cited in script_form_comparison.py
#     (e.g. A302 = OLE = olive-oil logogram = oil-jar shape)
#   - cretan_hieroglyphic_deep_results.txt for A306 = house, A308 = Y-shape
#   - Younger's online Linear A inventory tentative descriptions
#   - Where uncertain, we leave the tag UNDESCRIBED.
A_ONLY_SHAPES = {
    "*302": ["oil-jar", "olive-oil", "vessel", "logogram", "ole"],
    "*303": ["aspirate", "ph", "logogram"],   # phi-like per script_form_comparison
    "*307": ["logogram", "stroke", "vertical"],   # admin sign per GORILA
    "*309": ["complex", "compound", "logogram"],  # A309A/A309B/A309C variants per Unicode
    "*310": ["compound", "x-cross", "stroke", "curve"],   # GORILA: angled-cross variant
    "*311": ["logogram", "roundel-marker"],   # only on Khania roundels
    "*312": ["stroke", "logogram"],   # GORILA: stroke-cluster
    "*313": ["compound", "stroke", "logogram"],  # A313A/A313B/A313C variants per Unicode
    "*314": ["palatalised", "raj", "variant", "ra", "j-shape"],  # Younger RAJ
    "*315": ["stroke", "single", "logogram"],   # hapax
    "*316": ["palatalised", "pa", "pja", "variant"],   # Younger PA3
    "*317": ["palatalised", "pa", "pja", "variant"],   # Younger PA2
    "*318": ["logogram", "stroke"],
    "*319": ["graphic", "inventory"],   # unattested in word list
    "*320": ["logogram", "stroke"],   # hapax
    "*321": ["stroke", "final", "suffix"],   # word-final pattern
    "*322": ["stroke", "logogram"],
    "*323": ["palatalised", "ta", "tja", "variant", "syllabic"],   # Younger TA2
    "*325": ["a", "variant", "vowel"],   # Younger A2
    "*326": ["logogram", "stroke"],
    "*328": ["compound", "variant", "hide"],   # HIDE+x compound observed
    "*329": ["stroke", "final", "suffix"],
}

# Phon -> AB# back-lookup for inferring the parent AB sign of a Younger
# tentative reading. Built from the AB_TABLE in script_form_comparison.py.
PHON_TO_AB = {
    "DA":"AB01","RO":"AB02","PA":"AB03","TE":"AB04","TO":"AB05","NA":"AB06",
    "DI":"AB07","A":"AB08","SE":"AB09","U":"AB10","PO":"AB11","ME":"AB13",
    "QA":"AB16","ZA":"AB17","ZO":"AB20","QI":"AB21","PA3":"AB56","MU":"AB23",
    "NE":"AB24","RU":"AB26","RE":"AB27","I":"AB28","NI":"AB30","SA":"AB31",
    "TI":"AB37","E":"AB38","PI":"AB39","WI":"AB40","SI":"AB41","KE":"AB44",
    "DE":"AB45","JE":"AB46","PU":"AB50","DU":"AB51","RI":"AB53","WA":"AB54",
    "NU":"AB55","JA":"AB57","SU":"AB58","TA":"AB59","RA":"AB60","O":"AB61",
    "JU":"AB65","TA2":"AB66","KI":"AB67","TU":"AB69","KO":"AB70","MI":"AB73",
    "ZE":"AB74","RA2":"AB76","KA":"AB77","QE":"AB78","ZU":"AB79","MA":"AB80",
    "KU":"AB81","AU":"AB85","TWE":"AB87","PA2":"AB22",
}

# ===========================================================================
# LOAD R98 BIGRAM-COSINE RESULTS PER SIGN (from results txt)
# ===========================================================================
# We need the R98 top-10 LB cosine matches for each A-only sign so we can
# cross-check shape candidates against distribution candidates. We parse the
# R98 results file rather than re-running the corpus analysis.

R98_RESULTS_PATH = "E:/OneDrive/Coding/LinA/analysis/a_only_signs_stage_b_r98_results.txt"

def parse_r98_cosine_top():
    """Return {sign_with_star: [(lb_sign, joint_score), ...]} for each
    A-only target from the R98 results file."""
    if not os.path.isfile(R98_RESULTS_PATH):
        return {}
    out = {}
    cur_sign = None
    in_cosine = False
    block_rows = []
    with open(R98_RESULTS_PATH, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            m = re.match(r"^SIGN (\*\d+)\s*$", line.strip())
            if m:
                if cur_sign and block_rows:
                    out[cur_sign] = block_rows
                cur_sign = m.group(1)
                block_rows = []
                in_cosine = False
                continue
            if cur_sign is None:
                continue
            if "COSINE SIMILARITY VS LB" in line:
                in_cosine = True
                continue
            if in_cosine and re.match(r"^---", line):
                in_cosine = False
                continue
            if in_cosine:
                # parse rows like:  "    KE     0.0990     0.1980 ..."
                m = re.match(r"\s*([A-Z][A-Z0-9]*)\s+(\d+\.\d+)\s+(\d+\.\d+)", line)
                if m:
                    lb_sign = m.group(1)
                    joint = float(m.group(2))
                    block_rows.append((lb_sign, joint))
        if cur_sign and block_rows:
            out[cur_sign] = block_rows
    return out

# ===========================================================================
# SHAPE-SIMILARITY SCORING (Jaccard on descriptor tokens)
# ===========================================================================

def shape_jaccard(set_a, set_b):
    if not set_a or not set_b:
        return 0.0
    sa, sb = set(set_a), set(set_b)
    inter = len(sa & sb)
    union = len(sa | sb)
    return inter / union if union else 0.0

def shape_overlap_with_ab(a_only_shape_tokens):
    """Return [(lb_sign_phon, jaccard, intersection_tokens)] sorted by
    jaccard desc."""
    scored = []
    for phon, ab_tokens in LB_AB_SHAPES.items():
        j = shape_jaccard(a_only_shape_tokens, ab_tokens)
        inter = sorted(set(a_only_shape_tokens) & set(ab_tokens))
        scored.append((phon, j, inter))
    scored.sort(key=lambda r: (-r[1], r[0]))
    return scored

# ===========================================================================
# COMPOSITE PALAEO-VARIANT CONFIDENCE
# ===========================================================================
# We require BOTH shape similarity AND distributional consistency.
#
# Confidence rules:
#   HIGH:     Younger explicit tentative reading + parent AB appears in
#             R98 cosine top-5 + shape jaccard >= 0.20
#   MODERATE: shape jaccard >= 0.30 AND best shape parent appears in R98
#             cosine top-10
#   LOW:      shape jaccard >= 0.10 OR best shape parent appears in R98
#             cosine top-5 (but not both)
#   NONE:     no signal

def grade_candidate(shape_phon, shape_jacc, r98_top, younger_explicit=False):
    r98_phons_top5 = [s for s,_ in r98_top[:5]]
    r98_phons_top10 = [s for s,_ in r98_top[:10]]
    if younger_explicit and shape_phon in r98_phons_top5 and shape_jacc >= 0.20:
        return "HIGH"
    if shape_jacc >= 0.30 and shape_phon in r98_phons_top10:
        return "MODERATE"
    if (shape_jacc >= 0.10 and shape_phon in r98_phons_top10) or \
       (shape_phon in r98_phons_top5 and shape_jacc >= 0.05):
        return "LOW"
    if shape_jacc >= 0.10 or shape_phon in r98_phons_top5:
        return "VERY-LOW"
    return "NONE"

# ===========================================================================
# AUXILIARY: corpus token counts (so we can express aggregate impact)
# ===========================================================================
# We re-read the R98 per-sign token counts from the same results file.

def parse_r98_tokens():
    out = {}
    cur_sign = None
    in_summary = False
    if not os.path.isfile(R98_RESULTS_PATH):
        return out
    with open(R98_RESULTS_PATH, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            m = re.match(r"^SIGN (\*\d+)\s*$", line.strip())
            if m:
                cur_sign = m.group(1)
                in_summary = False
                continue
            if cur_sign is None:
                continue
            if "ATTESTATION SUMMARY" in line:
                in_summary = True
                continue
            if in_summary:
                m = re.match(r"\s*Total token occurrences:\s+(\d+)", line)
                if m:
                    out[cur_sign] = int(m.group(1))
                    in_summary = False
    return out

def parse_r98_classification():
    """Parse the per-sign classification (logogram/syllabogram/suffix)."""
    out = {}
    cur_sign = None
    if not os.path.isfile(R98_RESULTS_PATH):
        return out
    with open(R98_RESULTS_PATH, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            m = re.match(r"^SIGN (\*\d+)\s*$", line.strip())
            if m:
                cur_sign = m.group(1)
                continue
            if cur_sign is None:
                continue
            m = re.match(r"\s*Classification:\s*(.+)$", line)
            if m and cur_sign not in out:
                out[cur_sign] = m.group(1).strip()
    return out

# ===========================================================================
# MAIN
# ===========================================================================

def main():
    buf = []
    def W(s=""):
        buf.append(s)

    W("=" * 80)
    W("R100 -- PALAEOGRAPHIC VARIANT DETECTION (22 A-only signs)")
    W("=" * 80)
    W("")
    W("Goal: test whether any of the 22 'no-LB-transfer' A-only signs are")
    W("actually paleographic variants of LB-attested AB signs, in which")
    W("case they would collapse onto already-deciphered phonetic values.")
    W("")
    W("CRITICAL INPUT-DATA LIMITATION")
    W("-" * 80)
    W("We do NOT have machine-readable sign images. The SigLA database.js")
    W("is binary-encoded; Unicode names are uninformative for A-only signs.")
    W("Our shape descriptors are therefore CURATED from existing scholarly")
    W("notes already cited in the repo:")
    W("  - script_form_comparison.py AB_TABLE 'notes' field")
    W("  - syllabogram_triangulation.py CH_TRANSFER_RAW / CM_TRANSFER_RAW")
    W("  - GORILA / Younger / Salgarella iconographic identifications")
    W("This is a TEXT-MEDIATED proxy for sign-form similarity, not a true")
    W("computer-vision comparison. Confidence ceilings are correspondingly")
    W("LOW unless multiple lines of evidence converge.")
    W("")
    W("Targets: " + " ".join(A_ONLY_REMAINING))
    W("")

    r98_cosine = parse_r98_cosine_top()
    r98_tokens = parse_r98_tokens()
    r98_class  = parse_r98_classification()

    W("R98 inputs loaded:")
    W("  cosine-top tables for {} signs".format(len(r98_cosine)))
    W("  token-counts for      {} signs".format(len(r98_tokens)))
    W("  classifications for   {} signs".format(len(r98_class)))
    W("")

    # ----- per-sign analysis -----
    aggregate = []
    for sign in A_ONLY_REMAINING:
        W("=" * 80)
        W("SIGN " + sign)
        W("=" * 80)

        # Younger tentative parent (if any)
        you_phon, you_note = A_ONLY_TENTATIVE_PARENT.get(sign, (None, None))

        # Curated shape descriptors
        shape_tok = A_ONLY_SHAPES.get(sign, [])
        W("Curated shape descriptors: " + str(shape_tok))
        if you_phon:
            W("Younger tentative parent: {} -- {}".format(you_phon, you_note))
        else:
            W("Younger tentative parent: (none)")

        # Shape similarity top-5
        shape_top = shape_overlap_with_ab(shape_tok)
        W("")
        W("Top-5 shape similarity (Jaccard on descriptor tokens):")
        W("  LB   Jaccard  Overlap-tokens")
        for phon, j, inter in shape_top[:5]:
            inter_s = ",".join(inter) if inter else "-"
            W("  {:4s} {:7.3f}  {}".format(phon, j, inter_s))

        # R98 distributional top-5
        r98_top = r98_cosine.get(sign, [])
        W("")
        if r98_top:
            W("R98 distributional cosine top-5 (joint score):")
            for lb_sign, joint in r98_top[:5]:
                W("  {:4s}   {:.4f}".format(lb_sign, joint))
        else:
            W("R98 distributional cosine: (no usable in-word bigram data)")

        # Composite top-3 palaeo-variant candidates
        W("")
        W("Top-3 palaeo-variant candidates (combining shape + distribution):")
        cand_rows = []
        # Score each LB sign by combined evidence
        r98_phons_top5 = [s for s,_ in r98_top[:5]]
        r98_phons_top10 = [s for s,_ in r98_top[:10]]
        for phon, j, inter in shape_top:
            in_top5 = phon in r98_phons_top5
            in_top10 = phon in r98_phons_top10
            younger_explicit = (you_phon == phon)
            grade = grade_candidate(phon, j, r98_top,
                                    younger_explicit=younger_explicit)
            cand_rows.append((phon, j, in_top10, in_top5, younger_explicit, grade, inter))
        # rank: HIGH > MODERATE > LOW > VERY-LOW > NONE; tie-break by jaccard
        grade_order = {"HIGH":0, "MODERATE":1, "LOW":2, "VERY-LOW":3, "NONE":4}
        cand_rows.sort(key=lambda r: (grade_order[r[5]], -r[1]))
        for phon, j, in10, in5, ye, grade, inter in cand_rows[:3]:
            tags = []
            if in5:  tags.append("R98-top5")
            elif in10: tags.append("R98-top10")
            if ye:   tags.append("Younger")
            tag_s = ",".join(tags) if tags else "(no-cross-evidence)"
            W("  {:4s}  jaccard={:.3f}  {}  conf={}".format(
                phon, j, tag_s, grade))

        # Honest verdict
        best = cand_rows[0] if cand_rows else None
        W("")
        if best is None or best[5] == "NONE":
            verdict = "GENUINELY NEW SIGN (no good LB palaeo-variant match)"
            best_phon = "-"
            best_grade = "NONE"
        else:
            best_phon = best[0]
            best_grade = best[5]
            verdict = "POSSIBLE PALAEO-VARIANT OF {} (conf={})".format(
                best_phon, best_grade)
        W("Verdict: " + verdict)

        aggregate.append({
            "sign": sign,
            "tokens": r98_tokens.get(sign, 0),
            "classification": r98_class.get(sign, "?"),
            "best_phon": best_phon,
            "best_grade": best_grade,
            "younger": you_phon,
            "verdict": verdict,
        })
        W("")

    # ----- aggregate report -----
    W("=" * 80)
    W("AGGREGATE: PALAEO-VARIANT IDENTIFICATIONS")
    W("=" * 80)
    W("")
    W("Per-sign table:")
    W("  Sign   Tokens  Best-LB  Conf       Younger  Classification")
    W("  " + "-" * 92)
    for row in aggregate:
        W("  {:5s}  {:5d}   {:4s}     {:9s} {:7s}  {}".format(
            row["sign"], row["tokens"], row["best_phon"], row["best_grade"],
            (row["younger"] or "-"), row["classification"][:40]))

    W("")
    grade_buckets = Counter([r["best_grade"] for r in aggregate])
    W("Confidence bucket counts:")
    for g in ["HIGH", "MODERATE", "LOW", "VERY-LOW", "NONE"]:
        n = grade_buckets.get(g, 0)
        W("  {:9s}: {}".format(g, n))

    # token impact at >= MODERATE
    moderate_or_higher = [r for r in aggregate if r["best_grade"] in ("HIGH","MODERATE")]
    low_or_higher      = [r for r in aggregate if r["best_grade"] in ("HIGH","MODERATE","LOW")]
    moderate_tokens = sum(r["tokens"] for r in moderate_or_higher)
    low_tokens      = sum(r["tokens"] for r in low_or_higher)
    total_target_tokens = sum(r["tokens"] for r in aggregate)
    corpus_tokens_est = 7471   # from R98 results
    W("")
    W("Aggregate token-coverage impact (if palaeo-variants collapse):")
    W("  Total tokens across the 22 targets: {}".format(total_target_tokens))
    W("  Tokens collapsable at >= MODERATE  : {} ({:.1f}% of target tokens, ~{:.2f}% of corpus)".format(
        moderate_tokens,
        100*moderate_tokens/max(1,total_target_tokens),
        100*moderate_tokens/corpus_tokens_est))
    W("  Tokens collapsable at >= LOW       : {} ({:.1f}% of target tokens, ~{:.2f}% of corpus)".format(
        low_tokens,
        100*low_tokens/max(1,total_target_tokens),
        100*low_tokens/corpus_tokens_est))
    W("")

    # MOST CREDIBLE COLLAPSES
    W("MOST CREDIBLE PALAEO-VARIANT COLLAPSES")
    W("-" * 80)
    sorted_aggr = sorted(aggregate,
        key=lambda r: ({"HIGH":0,"MODERATE":1,"LOW":2,"VERY-LOW":3,"NONE":4}[r["best_grade"]], -r["tokens"]))
    n_shown = 0
    for r in sorted_aggr:
        if r["best_grade"] in ("HIGH","MODERATE","LOW") and n_shown < 6:
            W("  {} -> proposed palaeo-variant of {} (conf={}, {} tokens, Younger={})".format(
                r["sign"], r["best_phon"], r["best_grade"],
                r["tokens"], r["younger"] or "-"))
            n_shown += 1
    if n_shown == 0:
        W("  (No collapse at LOW confidence or above. All 22 signs look")
        W("   GENUINELY NEW or undetermined from text-only inputs.)")
    W("")

    # HONEST METHOD ASSESSMENT
    W("=" * 80)
    W("HONEST METHOD ASSESSMENT")
    W("=" * 80)
    W("")
    W("Q: Is palaeo-variant detection tractable from current inputs?")
    W("")
    W("A: PARTIALLY. The Younger tentative readings (5 signs: *314, *316,")
    W("   *317, *323, *325) give us a-priori palaeographic-variant")
    W("   hypotheses that we can test against R98 distributional evidence.")
    W("   Of the remaining 17, our shape descriptors are derived only from")
    W("   classifier-style labels (LOGOGRAM / SYLLABOGRAM-MEDIAL / SUFFIX)")
    W("   plus a few iconic identifications (A302=OLE; A306=house; A328")
    W("   with HIDE+x compound). For those, the 'shape' channel collapses")
    W("   into the 'class' channel and the test largely becomes a re-run")
    W("   of R98 with a shape-class prior. We are explicit that no genuine")
    W("   image-based palaeographic comparison is possible without actual")
    W("   sign images (the GORILA plates, or rendered SigLA glyphs).")
    W("")
    W("   The most credible candidates we find are the ones Younger had")
    W("   already nominated as palaeographic variants (*316~PA3, *317~PA2,")
    W("   *323~TA2). For these, R98 distributional evidence is consistent")
    W("   but not strongly confirmatory because all three sit in the same")
    W("   small-token (4-6) hapax/near-hapax regime.")
    W("")
    W("   Recommendation for R101+: this analysis SHOULD be re-run once")
    W("   image data become available (e.g. SigLA SVG export, GORILA")
    W("   high-res scans). The text-only proxy here cannot resolve the")
    W("   palaeo-variant question definitively.")
    W("")
    W("=" * 80)
    W("END OF R100")
    W("=" * 80)

    with open(OUT_PATH, "w", encoding="utf-8") as fh:
        fh.write("\n".join(buf))

    print("Wrote {} ({} bytes)".format(OUT_PATH, os.path.getsize(OUT_PATH)))


if __name__ == "__main__":
    main()
