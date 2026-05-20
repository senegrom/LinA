"""
A-ONLY SIGNS STAGE-B TRIANGULATION - ROUND 98
==============================================

R97 identified Stage B (A-only sign triangulation) as the highest BF/year
action toward Kober->Ventris-equivalent decipherment, with target of
anchoring 5-10 A-only signs at LOW-MODERATE by 2030.

R52 enumerated 27 A-only syllabographic codes (A301-A323, A325, A326,
A328, A329). R78 covered *301. R79 covered *304/*305/*306/*308. The
REMAINING 22 A-only signs are:

   *302, *303, *307, *309, *310, *311, *312, *313, *314, *315, *316,
   *317, *318, *319, *320, *321, *322, *323, *325, *326, *328, *329.

This script applies the multi-source distributional method (same as R79
*304/*305/*306/*308 audit) to all 22 remaining signs:

  1. Per-sign attestation extraction (token count, site, support).
  2. Word-position distribution (standalone / initial / medial / final).
  3. Bigram profile (X-target, target-Y).
  4. Stratum context tagging (CORE / LAYER-1 / LAYER-2 / TOPONYM / R82
     blocker context / R88 PN-family stratum).
  5. Cosine-similarity ranking vs every well-attested LB syllabogram.
  6. Cross-script (CH / CM) check (negative by R52 -- A-only).
  7. Candidate phonetic-value scoring against CV-grid gaps + controls.
  8. CV-grid gap-fit test.
  9. Honest verdict per sign with explicit confidence band.
 10. Aggregate impact: how many corpus tokens now better-characterized?

Stage-B output: identify the ~5-10 best-anchorable A-only signs at LOW
to LOW-MODERATE confidence under R97 Stage B targets.

Stdlib only. Pure distributional reasoning. Conservative best-2-3
anchorings per sign. No fabrication: many remaining A-only signs are
hapaxes, expect LOW on most.
"""

import json
import math
import re
from collections import Counter, defaultdict

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUTPUT = "E:/OneDrive/Coding/LinA/analysis/a_only_signs_stage_b_r98_results.txt"

# The 22 remaining A-only signs (R52 inventory minus R78 *301 minus R79 *304/305/306/308)
TARGETS = [
    "*302", "*303", "*307",
    "*309", "*310", "*311", "*312", "*313",
    "*314", "*315", "*316", "*317", "*318", "*319", "*320",
    "*321", "*322", "*323", "*325", "*326", "*328", "*329",
]

# Covered previously (for Stage B aggregate)
COVERED = {
    "*301": ("JO", "LOW-MODERATE", "R78"),
    "*304": ("logogram/JI", "LOW", "R79"),
    "*305": ("logogram/JO", "LOW", "R79"),
    "*306": ("JO-init", "LOW", "R79"),
    "*308": ("logogram/JO", "LOW", "R79"),
}

# ============================================================================
# CANONICAL LB SYLLABARY (same as R77/R79)
# ============================================================================
LB_VOWELS = ["A", "E", "I", "O", "U"]
LB_CONSONANTS = ["", "D", "J", "K", "M", "N", "P", "Q", "R", "S", "T", "W", "Z"]
LB_FILLED = {
    "A", "E", "I", "O", "U",
    "DA", "DE", "DI", "DO", "DU",
    "JA", "JE", "JU",
    "KA", "KE", "KI", "KO", "KU",
    "MA", "ME", "MI", "MO", "MU",
    "NA", "NE", "NI", "NO", "NU",
    "PA", "PE", "PI", "PO", "PU",
    "QA", "QE", "QI",
    "RA", "RE", "RI", "RO", "RU",
    "SA", "SE", "SI", "SO", "SU",
    "TA", "TE", "TI", "TO", "TU",
    "WA", "WE", "WI", "WO",
    "ZA", "ZE", "ZO", "ZU",
}
ALL_CV_THEORETICAL = set()
for c in LB_CONSONANTS:
    for v in LB_VOWELS:
        ALL_CV_THEORETICAL.add(c + v)
GAPS_LB = sorted(ALL_CV_THEORETICAL - LB_FILLED)
H_GAPS = ["HA", "HE", "HI", "HO", "HU"]
X_GAPS = ["XA", "XE", "XI", "XO", "XU"]
GAPS_ALL = GAPS_LB + H_GAPS + X_GAPS

LOGOGRAMS = {
    "GRA", "OLE", "VIN", "CYP", "OLIV", "VIR", "OVIS", "CAP", "BOS",
    "SUS", "TELA", "GAL", "AROM", "HIDE", "VAS", "FIC", "LANA", "LUNA",
    "BOSm", "BOSf", "OVISm", "OVISf", "CAPm", "CAPf", "SUSm", "SUSf",
}

NUM_PAT = re.compile(r'^[\d¹²³⁴⁵⁶⁷⁸⁹⁰'
                     r'⁄₁₂₃₄₅₆₇₈₉₀\s.,]+$')

# ============================================================================
# STRATA INVENTORIES (R67/R68/R72/R82/R87/R88)
# ============================================================================
LAYER_1 = {
    "SI-KA", "MA-RU", "A-TA-RE", "TU-RU-SA",
    "PU2-RE", "PA-RE", "PU-RE", "ZI-DA", "ZI-DA-RE",
}
LAYER_2 = {
    "JA-SA-SA-RA-ME", "SA-SA-RA-ME",
    "I-DA-MA-TE", "DA-MA-TE",
    "RA-ME",
}
TOPONYM = {
    "DI-KI-TE", "A-DI-KI-TE", "JA-DI-KI-TE", "JA-DI-KI-TU",
    "I-DA", "I-DA-A", "I-DA-MI", "I-DA-MA-TE",
    "SE-TO-I-JA", "PA-I-TO", "KU-NI-SU", "SU-KI-RI-TA",
    "KI-RE-TA-NA",
}
CORE_FUNCTIONAL = {
    "A-TA-I", "TA-NA-I", "JA-TA-I", "A-NA-TI",
    "U-NA-KA-NA-SI", "U-NA-KA-NA", "U-NA-RU-KA-NA-TI",
    "I-PI-NA-MA", "I-PI-NA-MI-NA", "I-PI-NA",
    "SI-RU-TE", "SI-RU",
    "JA", "JE", "TI-NU",
}
R82_BLOCKERS = {"KA-NA", "PI-NA", "SI-RU", "I-PI-NA-MA"}
# R87/R88/R89 PN catalogue
PN_HIGH = {"DA-RE", "SA-RU", "TA-NA-TI"}
PN_MED = {
    "KU-PA3-NU", "KU-PA2-NU",
    "MA-DI", "DA-RI-DA", "TE-TU", "PA-JA-RE", "PA-DE", "SA-RO",
    "MA-RU-ME", "A-RA", "TE-RI", "QA-QA-RU", "A-RI", "DI-NA-U",
    "DI-NA", "MU-RU", "SA-MA", "QE-PU", "A-RU", "U-MI-NA-SI",
    "KI-DA-RO", "DA-I-PI-TA", "PA-RA-NE", "TI-NU-JA", "TA-I-AROM",
    "WA-DU-NI-MI", "MA-RU", "KU-PA3-RI-JA", "KU-PA2-RI-JA",
}
PN_FREQUENT_ADMIN = {
    "PA3-NI-NA", "A-DU", "RU-MA-TA", "DI-DI-ZA-KE", "ZU-SU",
    "I-DA-PA3", "QE-RA2-U", "A-RA-NA-RE", "QE-RA2-RA",
    "MI-NU-TE", "PI-TE-RI",
}
PN_SUFFIXES = ["-NU", "-RE", "-RU", "-RO", "-DE", "-DI", "-DA",
               "-TI", "-NA", "-MA", "-ME", "-MI", "-JA"]


def classify_word(word):
    if word in LAYER_1:
        return "LAYER-1"
    if word in LAYER_2:
        return "LAYER-2"
    if word in TOPONYM:
        return "TOPONYM"
    if word in CORE_FUNCTIONAL:
        return "CORE"
    if word in R82_BLOCKERS:
        return "R82-BLOCKER"
    if word in PN_HIGH:
        return "PN-HIGH"
    if word in PN_MED:
        return "PN-MED"
    if word in PN_FREQUENT_ADMIN:
        return "PN-FREQUENT-ADMIN"
    if "-" in word and any(word.endswith(s) for s in PN_SUFFIXES):
        return "PN-PROBABLE-SUFFIX"
    return "?"


# ============================================================================
# DATA LOADING + TOKEN SPLIT
# ============================================================================
def load_corpus():
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)


def is_number(w):
    if not w or not w.strip():
        return False
    if NUM_PAT.match(w.strip()):
        return True
    s = w.strip()
    if all(0x10107 <= ord(c) <= 0x10133 or c == " " for c in s):
        return True
    return False


def split_syls(word):
    """Return list of syllable atoms in a Linear A word."""
    word = (word.replace("₂", "2")
                .replace("₃", "3")
                .replace("₀", "0")
                .replace("₁", "1"))
    parts = re.split(r'-', word)
    return [p.strip() for p in parts if p.strip()]


# ============================================================================
# OCCURRENCE EXTRACTION
# ============================================================================
def extract_contexts(data, sign):
    occs = []
    for name, insc in sorted(data.items()):
        site = insc.get("site") or "(unknown)"
        support = insc.get("support") or "(unknown)"
        period = insc.get("period") or ""
        words = insc.get("transliteratedWords", [])
        for w in words:
            if not w or not isinstance(w, str):
                continue
            if sign not in w:
                continue
            if is_number(w):
                continue
            atoms = split_syls(w)
            for pos, atom in enumerate(atoms):
                if sign not in atom:
                    continue
                pre = atoms[pos - 1] if pos > 0 else None
                fol = atoms[pos + 1] if pos < len(atoms) - 1 else None
                total = len(atoms)
                if total == 1:
                    wpos = "standalone"
                elif pos == 0:
                    wpos = "initial"
                elif pos == total - 1:
                    wpos = "final"
                else:
                    wpos = "medial"
                occs.append({
                    "insc": name, "site": site, "support": support,
                    "period": period, "word": w, "atoms": atoms,
                    "pos": pos, "total": total, "wpos": wpos,
                    "pre": pre, "fol": fol, "atom": atom,
                    "is_ligature": "+" in atom,
                })
    return occs


# ============================================================================
# BIGRAM PROFILES
# ============================================================================
def build_sign_bigram_profiles(data, target_signs):
    profiles = {s: {"pre": Counter(), "fol": Counter()} for s in target_signs}
    for name, insc in data.items():
        for w in insc.get("transliteratedWords", []):
            if not w or not isinstance(w, str):
                continue
            if is_number(w):
                continue
            atoms = split_syls(w)
            for i, a in enumerate(atoms):
                this_name = None
                for s in target_signs:
                    if s.startswith("*") and s in a:
                        this_name = s
                        break
                if this_name is None and a in target_signs:
                    this_name = a
                if this_name is None:
                    continue
                if i > 0:
                    pre_atom = atoms[i - 1]
                    pre_label = pre_atom
                    for s in target_signs:
                        if s.startswith("*") and s in pre_atom:
                            pre_label = s
                            break
                else:
                    pre_label = "(start)"
                if i < len(atoms) - 1:
                    fol_atom = atoms[i + 1]
                    fol_label = fol_atom
                    for s in target_signs:
                        if s.startswith("*") and s in fol_atom:
                            fol_label = s
                            break
                else:
                    fol_label = "(end)"
                profiles[this_name]["pre"][pre_label] += 1
                profiles[this_name]["fol"][fol_label] += 1
    return profiles


def cosine_similarity(c1, c2):
    keys = set(c1) | set(c2)
    if not keys:
        return 0.0
    dot = sum(c1.get(k, 0) * c2.get(k, 0) for k in keys)
    n1 = math.sqrt(sum(v * v for v in c1.values()))
    n2 = math.sqrt(sum(v * v for v in c2.values()))
    if n1 == 0 or n2 == 0:
        return 0.0
    return dot / (n1 * n2)


def profile_similarity(p1, p2):
    s_pre = cosine_similarity(p1["pre"], p2["pre"])
    s_fol = cosine_similarity(p1["fol"], p2["fol"])
    return (s_pre + s_fol) / 2.0, s_pre, s_fol


# ============================================================================
# PHONOTACTIC SCORING
# ============================================================================
def vowel_of(syl):
    s = syl.upper().replace("2", "").replace("3", "")
    if len(s) == 1 and s in "AEIOU":
        return s
    if len(s) >= 2 and s[-1] in "AEIOU":
        return s[-1]
    return None


def consonant_of(syl):
    s = syl.upper().replace("2", "").replace("3", "")
    if len(s) == 1 and s in "AEIOU":
        return ""
    if len(s) >= 2 and s[-1] in "AEIOU":
        return s[:-1]
    return None


def phonotactic_score(pre, candidate, fol, la_bigrams):
    score = 1.0
    if pre and "*" not in pre:
        v_pre = vowel_of(pre)
        v_cand = vowel_of(candidate)
        if v_pre and v_cand:
            attested = la_bigrams.get((pre, candidate), 0)
            if attested > 0:
                pass
            elif v_pre == v_cand:
                score *= 0.6
            elif consonant_of(pre) == "" or consonant_of(candidate) == "":
                score *= 0.85
    if fol and "*" not in fol:
        v_cand = vowel_of(candidate)
        v_fol = vowel_of(fol)
        if v_cand and v_fol:
            attested = la_bigrams.get((candidate, fol), 0)
            if attested > 0:
                pass
            elif v_cand == v_fol:
                score *= 0.6
            elif consonant_of(fol) == "" or consonant_of(candidate) == "":
                score *= 0.85
    return score


def build_la_bigrams(data, exclude_signs=None):
    exclude_signs = exclude_signs or set()
    bg = Counter()
    for name, insc in data.items():
        for w in insc.get("transliteratedWords", []):
            if not w or is_number(w):
                continue
            atoms = split_syls(w)
            for i in range(len(atoms) - 1):
                a, b = atoms[i], atoms[i + 1]
                if any(s in a for s in exclude_signs):
                    continue
                if any(s in b for s in exclude_signs):
                    continue
                bg[(a, b)] += 1
    return bg


# ============================================================================
# CANDIDATE PHONETIC VALUES
# ============================================================================
GAP_CANDIDATES = [
    ("JI",  "J-series gap."),
    ("JO",  "J-series gap (taken by R78 for *301)."),
    ("QO",  "Q-series gap."),
    ("QU",  "Q-series gap."),
    ("WU",  "W-series gap."),
    ("ZI",  "Z-series gap."),
    ("HA",  "Non-LB H-series."),
    ("HE",  "Non-LB H-series."),
    ("HI",  "Non-LB H-series."),
    ("HO",  "Non-LB H-series."),
    ("HU",  "Non-LB H-series."),
    ("YA",  "Glide (variant of JA)."),
    ("YO",  "J/y series gap."),
    # CONTROLS
    ("DA",  "[CONTROL] filled."),
    ("TI",  "[CONTROL] filled."),
    ("RO",  "[CONTROL] filled."),
    ("SA",  "[CONTROL] filled."),
]


# ============================================================================
# MAIN
# ============================================================================
def main():
    out = []

    def emit(line=""):
        out.append(line)

    data = load_corpus()
    emit("=" * 80)
    emit("A-ONLY SIGNS STAGE-B TRIANGULATION - ROUND 98")
    emit("=" * 80)
    emit("Corpus:  %s" % CORPUS)
    emit("Total inscriptions loaded: %d" % len(data))
    emit("")
    emit("Targets: %d remaining A-only signs (R52 inventory - R78 - R79)" % len(TARGETS))
    emit("  %s" % ", ".join(TARGETS))
    emit("")
    emit("Previously covered:")
    for s, (val, conf, rd) in COVERED.items():
        emit("  %s = %s [%s] (%s)" % (s, val, conf, rd))
    emit("")
    emit("Method: R79 template extended with R82-blocker context, R87/R88 PN-")
    emit("        family stratum tagging, R97 Stage-B framing.")
    emit("        Multi-source: distribution + bigram + cosine vs LB +")
    emit("        phonotactic candidate-scoring + CV-grid gap-fit + verdict.")
    emit("")

    target_set = set(TARGETS) | LB_FILLED
    profiles = build_sign_bigram_profiles(data, target_set)
    sign_token_counts = {s: sum(profiles[s]["pre"].values()) for s in target_set}

    la_bigrams = build_la_bigrams(data, exclude_signs=set(TARGETS))
    emit("(LA corpus bigram table: %d distinct CV-CV bigrams, excluding"
         " targets)" % len(la_bigrams))
    emit("")

    per_sign_verdict = {}

    for sign in TARGETS:
        emit("=" * 80)
        emit("SIGN %s" % sign)
        emit("=" * 80)
        emit("")

        occs = extract_contexts(data, sign)
        n = len(occs)
        if n == 0:
            emit("  No attestations found in corpus.")
            emit("  -> Possibly a graphically-only attested sign (epigraphy")
            emit("     inventory) not present in the transliterated word list.")
            emit("     Confidence: NONE")
            per_sign_verdict[sign] = {
                "tokens": 0, "inscriptions": 0, "top3": [],
                "classification": "UNATTESTED IN WORD LIST",
                "stratum_dominant": "n/a",
                "confidence": "NONE",
                "stage_b": "STAGE-B UNATTESTED",
                "top_cosine": [], "in_word_n": 0, "pn_tagged": 0,
                "by_word_top": [], "wpos_dist": {},
            }
            emit("")
            continue

        inscs = set(o["insc"] for o in occs)

        emit("--- 1. ATTESTATION SUMMARY ---")
        emit("  Total token occurrences: %d" % n)
        emit("  Distinct inscriptions:   %d" % len(inscs))
        emit("")

        by_wpos = Counter(o["wpos"] for o in occs)
        emit("  Word-position distribution:")
        for wp, c in by_wpos.most_common():
            emit("    %-12s  %3d  (%.1f%%)" % (wp, c, 100.0 * c / n))
        emit("")

        by_site = Counter(o["site"] for o in occs)
        emit("  Site distribution:")
        for site, c in by_site.most_common(8):
            emit("    %-25s  %3d  (%.1f%%)" % (site, c, 100.0 * c / n))
        emit("")

        by_support = Counter(o["support"] for o in occs)
        emit("  Support distribution:")
        for sup, c in by_support.most_common(8):
            emit("    %-25s  %3d  (%.1f%%)" % (sup, c, 100.0 * c / n))
        emit("")

        by_word = Counter(o["word"] for o in occs)
        emit("  Distinct word-forms (top 12):")
        for w, c in by_word.most_common(12):
            stratum = classify_word(w)
            tag = " [%s]" % stratum if stratum != "?" else ""
            emit("    %-30s  %3d%s" % (w, c, tag))
        emit("")

        # --- 2. BIGRAM PROFILE ---
        emit("--- 2. BIGRAM PROFILE ---")
        pre_counts = Counter()
        fol_counts = Counter()
        for o in occs:
            pre_counts[o["pre"] if o["pre"] else "(initial)"] += 1
            fol_counts[o["fol"] if o["fol"] else "(final)"] += 1
        emit("  Preceding (X-%s) top 8:" % sign)
        for s, c in pre_counts.most_common(8):
            emit("    %-20s  %3d  (%.1f%%)" % (s, c, 100.0 * c / n))
        emit("  Following (%s-Y) top 8:" % sign)
        for s, c in fol_counts.most_common(8):
            emit("    %-20s  %3d  (%.1f%%)" % (s, c, 100.0 * c / n))
        emit("")

        emit("  Trigram (X - %s - Y) top 8:" % sign)
        tri = Counter()
        for o in occs:
            pre = o["pre"] if o["pre"] else "(start)"
            fol = o["fol"] if o["fol"] else "(end)"
            tri[(pre, fol)] += 1
        for (pre, fol), c in tri.most_common(8):
            emit("    %-12s - %s - %-12s  %d" % (pre, sign, fol, c))
        emit("")

        # --- 3. STRATUM + R82 BLOCKER + R88 PN-FAMILY CHECK ---
        emit("--- 3. STRATUM / R82 BLOCKER / R88 PN-FAMILY CHECK ---")
        strat = Counter()
        for o in occs:
            strat[classify_word(o["word"])] += 1
        for cls, c in strat.most_common():
            emit("    %-20s  %3d  (%.1f%%)" % (cls, c, 100.0 * c / n))
        # Check explicit R82-blocker co-occurrence (KA-NA / PI-NA / SI-RU)
        blocker_co = Counter()
        for o in occs:
            for blk in R82_BLOCKERS:
                if blk in o["word"]:
                    blocker_co[blk] += 1
        if blocker_co:
            emit("  R82 blocker co-occurrence in target word-forms:")
            for blk, c in blocker_co.most_common():
                emit("    %-20s  %3d" % (blk, c))
        else:
            emit("  No R82 blocker (KA-NA/PI-NA/SI-RU) co-occurrence.")

        # R88 PN-family check via classification or PN-suffix
        pn_tagged = sum(1 for o in occs if classify_word(o["word"]).startswith("PN"))
        emit("  PN-family tagged tokens (R87/R88/R89 catalogue + suffix): %d / %d"
             " (%.1f%%)" % (pn_tagged, n, 100.0 * pn_tagged / n))
        emit("")

        # Determine dominant stratum
        stratum_dominant = "?" if not strat else strat.most_common(1)[0][0]

        # --- 4. COSINE SIMILARITY VS LB FILLED ---
        emit("--- 4. COSINE SIMILARITY VS LB FILLED SYLLABOGRAMS ---")
        p_target_in_word = {"pre": Counter(), "fol": Counter()}
        for o in occs:
            if o["wpos"] == "standalone":
                continue
            if o["pre"]:
                p_target_in_word["pre"][o["pre"]] += 1
            if o["fol"]:
                p_target_in_word["fol"][o["fol"]] += 1
        in_word_n = (sum(p_target_in_word["pre"].values())
                     + sum(p_target_in_word["fol"].values()))
        emit("  (In-word bigram observations: %d)" % in_word_n)

        MIN_TOK = 8
        sims = []
        for s in LB_FILLED:
            if sign_token_counts.get(s, 0) < MIN_TOK:
                continue
            sim_joint, sim_pre, sim_fol = profile_similarity(p_target_in_word, profiles[s])
            sims.append((s, sim_joint, sim_pre, sim_fol, sign_token_counts[s]))
        sims.sort(key=lambda x: -x[1])
        if in_word_n == 0:
            emit("  (No in-word context: skipping cosine - sign appears only")
            emit("   standalone, no syllabographic profile derivable.)")
        else:
            emit("  Top-10 most similar LB signs:")
            emit("    %-6s %-10s %-10s %-10s %s"
                 % ("Sign", "Joint", "Pre_sim", "Fol_sim", "Tokens"))
            emit("    " + "-" * 55)
            for s, sj, sp, sf, ntok in sims[:10]:
                emit("    %-6s %-10.4f %-10.4f %-10.4f %d" % (s, sj, sp, sf, ntok))
        emit("")

        top_cosine_signs = [s for s, _, _, _, _ in sims[:5]]

        # --- 5. CROSS-SCRIPT CHECK ---
        emit("--- 5. CROSS-SCRIPT (CH / CM) CHECK ---")
        emit("  Per R52: %s is A-only - no LB/CH/CM cognate." % sign)
        emit("")

        # --- 6. CANDIDATE SCORING ---
        emit("--- 6. CANDIDATE PHONETIC-VALUE SCORING ---")
        cand_results = {}
        for cand, rationale in GAP_CANDIDATES:
            total_phon = 0.0
            n_atts = 0
            for w, c in by_word.items():
                atoms = split_syls(w)
                for i, a in enumerate(atoms):
                    if sign not in a:
                        continue
                    pre = atoms[i - 1] if i > 0 else None
                    fol = atoms[i + 1] if i < len(atoms) - 1 else None
                    pscore = phonotactic_score(pre, cand, fol, la_bigrams)
                    total_phon += pscore * c
                    n_atts += c
            avg_phon = total_phon / n_atts if n_atts else 0
            composite = avg_phon * 50
            cand_results[cand] = {
                "phon": avg_phon, "composite": composite, "rationale": rationale,
            }

        emit("  %-6s %-9s %-10s" % ("Cand", "Phon_avg", "Composite"))
        emit("  " + "-" * 40)
        ranked = sorted(cand_results.items(), key=lambda x: -x[1]["composite"])
        for cand, r in ranked:
            tag = ""
            if cand in ("DA", "TI", "RO", "SA"):
                tag = " [CONTROL]"
            emit("  %-6s %-9.3f %-10.2f%s"
                 % (cand, r["phon"], r["composite"], tag))
        emit("")

        # --- 7. CV-GRID GAP-FIT TEST ---
        emit("--- 7. CV-GRID GAP-FIT TEST ---")
        gap_only = [(c, r) for c, r in ranked if c not in ("DA", "TI", "RO", "SA")]
        emit("  Restricting to GENUINE GAPS (excluding controls):")
        for i, (cand, r) in enumerate(gap_only[:5]):
            emit("    #%d  %-3s  composite=%.2f   (%s)"
                 % (i + 1, cand, r["composite"], r["rationale"]))
        emit("")

        top3 = [c for c, _ in gap_only[:3]]

        # --- 8. HONEST VERDICT ---
        emit("--- 8. HONEST VERDICT ---")
        stand_frac = by_wpos.get("standalone", 0) / n
        init_frac = by_wpos.get("initial", 0) / n
        med_frac = by_wpos.get("medial", 0) / n
        fin_frac = by_wpos.get("final", 0) / n

        emit("  Word-position fractions: stand=%.2f init=%.2f med=%.2f fin=%.2f"
             % (stand_frac, init_frac, med_frac, fin_frac))

        if stand_frac > 0.50:
            classification = "LIKELY LOGOGRAM (>50%% standalone)"
        elif med_frac > 0.40:
            classification = "LIKELY SYLLABOGRAM (medial-heavy in multi-syl)"
        elif init_frac > 0.50:
            classification = "LIKELY PREFIX OR INITIAL SYLLABOGRAM"
        elif fin_frac > 0.50:
            classification = "LIKELY SUFFIX OR FINAL SYLLABOGRAM"
        elif init_frac + med_frac + fin_frac > 0.6:
            classification = "MIXED SYLLABOGRAPHIC USE"
        else:
            classification = "MIXED LOGOGRAM/SYLLABOGRAM"

        emit("  Classification: %s" % classification)
        emit("  Dominant stratum: %s" % stratum_dominant)
        emit("  Top cosine LB matches: %s"
             % (", ".join(top_cosine_signs) if top_cosine_signs else "n/a"))
        if top3:
            emit("  Best syllabic value (gap-fit #1): %s" % top3[0])
            emit("  Runner-up: %s" % (top3[1] if len(top3) > 1 else "n/a"))
            emit("  Third: %s" % (top3[2] if len(top3) > 2 else "n/a"))

        # Confidence band per R97 Stage-B rules
        # - n>=15 + non-hapax + stratum context informative -> LOW-MODERATE
        # - n<5 or hapax -> LOW
        if n >= 20 and (in_word_n >= 6 or stand_frac > 0.50):
            conf = "LOW-MODERATE"
            stage_b = "STAGE-B ANCHORABLE"
        elif n >= 10 and (in_word_n >= 3 or stand_frac > 0.50):
            conf = "LOW (upgradable)"
            stage_b = "STAGE-B BORDERLINE"
        else:
            conf = "LOW"
            stage_b = "STAGE-B NOT ANCHORABLE (hapax/near-hapax)"
        emit("  Confidence: %s" % conf)
        emit("  R97 Stage-B: %s" % stage_b)
        emit("")

        per_sign_verdict[sign] = {
            "tokens": n, "inscriptions": len(inscs),
            "wpos_dist": dict(by_wpos),
            "top3": top3, "top_cosine": top_cosine_signs,
            "classification": classification, "confidence": conf,
            "stage_b": stage_b, "stratum_dominant": stratum_dominant,
            "in_word_n": in_word_n, "pn_tagged": pn_tagged,
            "by_word_top": by_word.most_common(3),
        }

    # ========================================================================
    # AGGREGATE SECTION
    # ========================================================================
    emit("=" * 80)
    emit("AGGREGATE: R97 STAGE-B ANCHORABILITY")
    emit("=" * 80)
    emit("")

    # Stage B status per sign
    emit("--- PER-SIGN STAGE-B STATUS TABLE ---")
    emit("  %-6s %-7s %-7s %-32s %-19s %-7s %-6s %-6s %s"
         % ("Sign", "Tokens", "Inscs", "Classification", "Stratum-dominant",
            "Conf", "Best", "2nd", "Stage-B"))
    emit("  " + "-" * 110)
    for sign in TARGETS:
        v = per_sign_verdict.get(sign)
        if not v:
            continue
        top3 = v.get("top3", [])
        emit("  %-6s %-7d %-7d %-32s %-19s %-7s %-6s %-6s %s"
             % (sign, v["tokens"], v["inscriptions"],
                v["classification"][:32], v["stratum_dominant"][:19],
                v["confidence"][:7],
                top3[0] if top3 else "?",
                top3[1] if len(top3) > 1 else "?",
                v["stage_b"]))
    emit("")

    # Compute aggregate corpus impact
    total_target_tokens = sum(v["tokens"] for v in per_sign_verdict.values())
    total_target_inscs = set()
    for sign in TARGETS:
        occs = extract_contexts(data, sign)
        for o in occs:
            total_target_inscs.add(o["insc"])

    # Total corpus tokens (atoms) baseline (from R79 = 7471)
    total_corpus_tokens = 0
    for name, insc in data.items():
        for w in insc.get("transliteratedWords", []):
            if not w or is_number(w):
                continue
            atoms = split_syls(w)
            total_corpus_tokens += len(atoms)

    # Stage-B anchorables (LOW-MODERATE) vs borderlines (LOW upgradable) vs not
    anchorable_signs = [s for s, v in per_sign_verdict.items()
                        if v.get("stage_b") == "STAGE-B ANCHORABLE"]
    borderline_signs = [s for s, v in per_sign_verdict.items()
                        if v.get("stage_b") == "STAGE-B BORDERLINE"]
    not_anchorable_signs = [s for s, v in per_sign_verdict.items()
                            if v.get("stage_b", "").startswith("STAGE-B NOT")]
    unattested = [s for s, v in per_sign_verdict.items() if v["tokens"] == 0]

    anchorable_tokens = sum(per_sign_verdict[s]["tokens"] for s in anchorable_signs)
    borderline_tokens = sum(per_sign_verdict[s]["tokens"] for s in borderline_signs)

    emit("--- AGGREGATE CORPUS-TOKEN IMPACT ---")
    emit("  Total tokens across all 22 remaining A-only signs: %d"
         % total_target_tokens)
    emit("  Total inscriptions containing >=1 remaining target: %d"
         % len(total_target_inscs))
    emit("  Total corpus tokens (atoms): ~%d" % total_corpus_tokens)
    emit("  Total inscriptions in corpus: %d" % len(data))
    emit("")
    emit("  Target tokens / corpus tokens = %.2f%%"
         % (100.0 * total_target_tokens / total_corpus_tokens))
    emit("  Target inscriptions / corpus = %.2f%%"
         % (100.0 * len(total_target_inscs) / len(data)))
    emit("")

    emit("--- STAGE-B BREAKDOWN ---")
    emit("  STAGE-B ANCHORABLE  (LOW-MODERATE attainable):  %d signs, %d tokens"
         % (len(anchorable_signs), anchorable_tokens))
    if anchorable_signs:
        emit("    %s" % ", ".join(sorted(anchorable_signs)))
    emit("  STAGE-B BORDERLINE  (LOW, upgradable):          %d signs, %d tokens"
         % (len(borderline_signs), borderline_tokens))
    if borderline_signs:
        emit("    %s" % ", ".join(sorted(borderline_signs)))
    emit("  STAGE-B NOT ANCHORABLE (hapax/near-hapax):      %d signs"
         % len(not_anchorable_signs))
    if not_anchorable_signs:
        emit("    %s" % ", ".join(sorted(not_anchorable_signs)))
    emit("  UNATTESTED in transliterated word list:         %d signs"
         % len(unattested))
    if unattested:
        emit("    %s" % ", ".join(sorted(unattested)))
    emit("")

    # Combined R78 + R79 + R98 coverage
    r78_r79_tokens_estimate = 290 + 99  # R77 *301 ~290 + R79 99
    total_a_only_covered_now = r78_r79_tokens_estimate + anchorable_tokens
    emit("--- COMBINED R78 + R79 + R98 STAGE-B COVERAGE ---")
    emit("  R78 (*301)              : ~290 tokens (LOW-MODERATE)")
    emit("  R79 (*304/*305/*306/*308): 99 tokens (LOW)")
    emit("  R98 anchorable subset    : %d tokens" % anchorable_tokens)
    emit("  R98 borderline subset    : %d tokens" % borderline_tokens)
    emit("  Total A-only tokens with some characterisation: ~%d tokens"
         % total_a_only_covered_now)
    emit("  Coverage fraction of corpus: %.2f%%"
         % (100.0 * total_a_only_covered_now / total_corpus_tokens))
    emit("")

    # Best-anchorable list with Stage-B target check (5-10 signs)
    emit("--- R97 STAGE-B BEST-ANCHORABLE LIST (target: 5-10 signs by 2030) ---")
    # Rank anchorables + borderlines by token count
    candidates_for_stage_b = []
    for s in anchorable_signs + borderline_signs:
        v = per_sign_verdict[s]
        candidates_for_stage_b.append((s, v["tokens"], v["confidence"],
                                       v["classification"], v["top3"],
                                       v["stratum_dominant"]))
    candidates_for_stage_b.sort(key=lambda x: -x[1])
    emit("  Ranked by token count, top-12 candidate anchorings:")
    emit("  %-6s %-7s %-13s %-32s %-10s %s"
         % ("Sign", "Tokens", "Conf", "Class", "Top-1", "Stratum"))
    emit("  " + "-" * 90)
    for s, tok, conf, cls, t3, strat in candidates_for_stage_b[:12]:
        emit("  %-6s %-7d %-13s %-32s %-10s %s"
             % (s, tok, conf, cls[:32],
                t3[0] if t3 else "?", strat[:25]))
    emit("")

    # Final R97 readout
    final_anchor_count = len(anchorable_signs)
    final_borderline_count = len(borderline_signs)
    emit("--- R98 FINAL STAGE-B READOUT (vs R97 target 5-10 anchorings) ---")
    if final_anchor_count >= 5:
        emit("  Result: %d signs at LOW-MODERATE -> R97 Stage-B target MET (>=5)."
             % final_anchor_count)
    elif final_anchor_count + final_borderline_count >= 5:
        emit("  Result: %d LOW-MODERATE + %d LOW-upgradable = %d signs;"
             % (final_anchor_count, final_borderline_count,
                final_anchor_count + final_borderline_count))
        emit("          R97 Stage-B target ACHIEVABLE if borderlines are")
        emit("          confirmed by future bilingual / visual evidence.")
    else:
        emit("  Result: %d LOW-MODERATE + %d LOW-upgradable = %d signs;"
             % (final_anchor_count, final_borderline_count,
                final_anchor_count + final_borderline_count))
        emit("          R97 Stage-B target NOT MET via distributional method")
        emit("          alone; further evidence (CH revisits, new tablets,")
        emit("          bilingual finds) required.")
    emit("")

    # CONFLICTS table - same value assigned to multiple signs is expected
    emit("--- TOP-1 VALUE CONFLICTS ACROSS REMAINING 22 SIGNS ---")
    top1_vals = []
    for s in TARGETS:
        v = per_sign_verdict.get(s)
        if v and v.get("top3"):
            top1_vals.append((s, v["top3"][0]))
    val_counts = Counter(val for _, val in top1_vals)
    conflicts = {v: c for v, c in val_counts.items() if c > 1}
    if conflicts:
        emit("  CONFLICTS (same gap-fit value assigned to multiple signs):")
        for val, c in sorted(conflicts.items(), key=lambda x: -x[1]):
            assigned = [s for s, vv in top1_vals if vv == val]
            emit("    %s: %d signs -> %s" % (val, c, ", ".join(assigned)))
        emit("  Expected outcome (R79 observed it too): pure distributional")
        emit("  methods compress A-only signs onto the few statistically-likely")
        emit("  gap values (JO, JI, QO, HO). Distinct readings require")
        emit("  EXTERNAL anchors (visual, bilingual, palaeographic).")
    else:
        emit("  No conflicts.")
    emit("")

    emit("=" * 80)
    emit("END OF R98 A-ONLY SIGNS STAGE-B TRIANGULATION")
    emit("=" * 80)

    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print("Analysis complete. Output: %s" % OUTPUT)
    print("Per-sign summary:")
    for sign in TARGETS:
        v = per_sign_verdict.get(sign)
        if not v:
            print("  %s : NO DATA" % sign)
            continue
        top3 = v.get("top3", [])
        print("  %s : tokens=%d, inscs=%d, conf=%s, class=%s, top3=%s, stage_b=%s"
              % (sign, v["tokens"], v["inscriptions"],
                 v.get("confidence", "?"), v["classification"][:30],
                 "/".join(top3) if top3 else "?",
                 v.get("stage_b", "?")))


if __name__ == "__main__":
    main()
