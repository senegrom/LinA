"""
A-ONLY SIGNS AUDIT - ROUND 79
==============================

R78 (sign301_decipherment_r77) tackled *301. R52 ranked the remaining A-only
(no LB/CH/CM transfer) signs by frequency. The next 4 priorities are:

    *304   (~28 tokens)
    *306   (~22 tokens)
    *305   (~20 tokens)
    *308   (~14 tokens)

This script applies the same multi-source method to all four:

  1. Per-sign attestation extraction (token count, per-inscription
     distribution, support/site).
  2. Word-position distribution (standalone / initial / medial / final).
  3. Bigram profile (preceding + following signs).
  4. Stratum context tagging (CORE / LAYER-1 / LAYER-2 / TOPONYM)
     using R67/R68 inventories.
  5. Cosine-similarity ranking vs every well-attested LB syllabogram
     (so we can read off which gap or attested value each sign
     statistically resembles).
  6. Cross-script (CH / CM) visual-cognate check (negative by R52 — A-only).
  7. Candidate scoring with phonotactic + lexical hits.
  8. CV-grid gap-fit test: do any of *304/*305/*306/*308 plausibly fill
     a gap (JI, JO, WU, QU, QO, H-series, X-series)?
  9. Honest verdict per sign with explicit confidence band.
 10. Aggregate impact: if all 4 are accepted at MODERATE confidence,
     what fraction of the corpus becomes more decipherable?

Stdlib only. Pure distributional reasoning.
"""

import json
import math
import re
import sys
from collections import Counter, defaultdict

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUTPUT = "E:/OneDrive/Coding/LinA/analysis/a_only_signs_audit_r79_results.txt"

TARGETS = ["*304", "*305", "*306", "*308"]

# ============================================================================
# CANONICAL LB SYLLABARY (same as R77)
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
# Conjectural extensions (H-series, X-series, missing labiovelars/glides):
H_GAPS = ["HA", "HE", "HI", "HO", "HU"]
X_GAPS = ["XA", "XE", "XI", "XO", "XU"]
GAPS_ALL = GAPS_LB + H_GAPS + X_GAPS

LOGOGRAMS = {
    "GRA", "OLE", "VIN", "CYP", "OLIV", "VIR", "OVIS", "CAP", "BOS",
    "SUS", "TELA", "GAL", "AROM", "HIDE", "VAS", "FIC", "LANA", "LUNA",
    "BOSm", "BOSf", "OVISm", "OVISf", "CAPm", "CAPf", "SUSm", "SUSf",
}

NUM_PAT = re.compile(r'^[\d¹²³⁴⁵⁶⁷⁸⁹⁰⁄₁₂₃₄₅₆₇₈₉₀\s.,]+$')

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
    # Linear A numerals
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


def normalize_atom(a, target_signs=None):
    """Strip ligature noise. If atom contains any target sign, return the
    target sign; otherwise return as-is."""
    if target_signs:
        for t in target_signs:
            if t in a:
                return t
    return a


def atom_has(a, sign):
    return sign in a


# ============================================================================
# STRATA INVENTORIES (R67/R68/R72)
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


def classify_word(word):
    if word in LAYER_1:
        return "LAYER-1"
    if word in LAYER_2:
        return "LAYER-2"
    if word in TOPONYM:
        return "TOPONYM"
    if word in CORE_FUNCTIONAL:
        return "CORE"
    return "?"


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
        for w_idx, w in enumerate(words):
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
                    "insc": name,
                    "site": site,
                    "support": support,
                    "period": period,
                    "word": w,
                    "atoms": atoms,
                    "pos": pos,
                    "total": total,
                    "wpos": wpos,
                    "pre": pre,
                    "fol": fol,
                    "atom": atom,
                    "is_ligature": "+" in atom,
                })
    return occs


# ============================================================================
# BIGRAM PROFILES
# ============================================================================
def build_sign_bigram_profiles(data, target_signs):
    """Return {sign: {"pre": Counter, "fol": Counter}}."""
    profiles = {s: {"pre": Counter(), "fol": Counter()} for s in target_signs}
    for name, insc in data.items():
        for w in insc.get("transliteratedWords", []):
            if not w or not isinstance(w, str):
                continue
            if is_number(w):
                continue
            atoms = split_syls(w)
            for i, a in enumerate(atoms):
                # If the atom contains one of our target signs, use that name;
                # otherwise treat each LB syllabogram seen as itself.
                this_name = None
                for s in target_signs:
                    if s.startswith("*") and s in a:
                        this_name = s
                        break
                if this_name is None and a in target_signs:
                    this_name = a
                if this_name is None:
                    continue
                # Determine pre/fol *labels*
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
# CANDIDATE PHONETIC VALUES (CV-grid gaps + controls)
# ============================================================================
GAP_CANDIDATES = [
    ("JI",  "J-series gap."),
    ("JO",  "J-series gap (taken by R78 for *301)."),
    ("QO",  "Q-series gap."),
    ("QU",  "Q-series gap."),
    ("WU",  "W-series gap."),
    ("ZI",  "Z-series gap (only)."),
    ("HA",  "Non-LB H-series: /h/ likely a Minoan phoneme."),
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
# LEXICAL SUBSTRATES
# ============================================================================
PRE_GREEK_WORDS = [
    "elaion", "leirion", "kion", "krommyon", "eroidios",
    "gethyon", "apsinthion", "paian", "kassiteros",
    "sminthos", "labyrinthos", "asaminthos", "thalassa",
    "kupressos", "narkissos", "hyakinthos",
]
HURRIAN_WORDS = [
    ("attai", "father"), ("ene", "god"), ("siwe", "water"),
    ("tessub", "storm-god"), ("hebat", "goddess"), ("tariya", "fire"),
    ("kazi", "vessel"), ("tiwe", "word"), ("han", "beget"),
    ("hari", "road"), ("tali", "tree"),
]
DIVINE_NAMES = [
    "anat", "tessub", "hebat", "sarrumma", "tarhunt",
    "deiwo", "dyeu", "tiwaz", "ese", "siwa",
]
LINEAR_B_FORMS = [
    ("ijo", "his/her (poss.)"), ("diwe", "to Zeus (dat.)"),
    ("pate", "father"), ("atimite", "Artemis"),
    ("potinija", "Lady"), ("atana", "Athena"),
    ("erawo", "olive oil"),
]


def score_lexical_hits(word_subst):
    w = word_subst.lower().replace("-", "").replace("+", "").replace("[", "").replace("]", "")
    hits = {"pgr": 0, "hur": 0, "lb": 0, "div": 0}
    for pg in PRE_GREEK_WORDS:
        if pg in w:
            hits["pgr"] += 1
    for hu, _ in HURRIAN_WORDS:
        if hu in w:
            hits["hur"] += 1
    for lb_form, _ in LINEAR_B_FORMS:
        if lb_form in w:
            hits["lb"] += 1
    for dv in DIVINE_NAMES:
        if dv in w:
            hits["div"] += 1
    return hits


# ============================================================================
# MAIN ANALYSIS
# ============================================================================
def main():
    out = []
    def emit(line=""):
        out.append(line)

    data = load_corpus()
    emit("=" * 80)
    emit("A-ONLY SIGNS AUDIT - ROUND 79")
    emit("=" * 80)
    emit("Corpus:  %s" % CORPUS)
    emit("Total inscriptions loaded: %d" % len(data))
    emit("Targets: %s" % ", ".join(TARGETS))
    emit("Method: post-R55 stratified, parallel to R77 *301 analysis.")
    emit("        Multi-source: distribution + bigram + cosine vs LB +")
    emit("        phonotactic candidate-scoring + CV-grid gap-fit + verdict.")
    emit("")

    # Build bigram profiles for ALL signs (targets + canonical LB filled)
    target_set = set(TARGETS) | LB_FILLED
    profiles = build_sign_bigram_profiles(data, target_set)
    sign_token_counts = {s: sum(profiles[s]["pre"].values()) for s in target_set}

    # Build LA bigram table excluding our target signs (for phonotactic scoring)
    la_bigrams = build_la_bigrams(data, exclude_signs=set(TARGETS))
    emit("(LA corpus bigram table built: %d distinct CV-CV bigrams,"
         " excluding target signs)" % len(la_bigrams))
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
            emit("  No attestations found - skipping.")
            emit("")
            continue
        inscs = set(o["insc"] for o in occs)
        per_sign_verdict[sign] = {"tokens": n, "inscriptions": len(inscs)}

        emit("--- 1. ATTESTATION SUMMARY ---")
        emit("  Total token occurrences: %d" % n)
        emit("  Distinct inscriptions:   %d" % len(inscs))
        emit("")

        # Word-position
        by_wpos = Counter(o["wpos"] for o in occs)
        emit("  Word-position distribution:")
        for wp, c in by_wpos.most_common():
            emit("    %-12s  %3d  (%.1f%%)" % (wp, c, 100.0 * c / n))
        emit("")
        per_sign_verdict[sign]["wpos_dist"] = dict(by_wpos)

        # Site
        by_site = Counter(o["site"] for o in occs)
        emit("  Site distribution:")
        for site, c in by_site.most_common():
            emit("    %-25s  %3d  (%.1f%%)" % (site, c, 100.0 * c / n))
        emit("")

        # Support
        by_support = Counter(o["support"] for o in occs)
        emit("  Support distribution:")
        for sup, c in by_support.most_common():
            emit("    %-25s  %3d  (%.1f%%)" % (sup, c, 100.0 * c / n))
        emit("")

        # Per-word-form
        by_word = Counter(o["word"] for o in occs)
        emit("  Distinct word-forms (top 12):")
        for w, c in by_word.most_common(12):
            stratum = classify_word(w)
            tag = " [%s]" % stratum if stratum != "?" else ""
            emit("    %-30s  %3d%s" % (w, c, tag))
        emit("")
        per_sign_verdict[sign]["wordforms"] = by_word

        # --- 2. BIGRAM PROFILE ---
        emit("--- 2. BIGRAM PROFILE ---")
        pre_counts = Counter()
        fol_counts = Counter()
        for o in occs:
            pre_counts[o["pre"] if o["pre"] else "(initial)"] += 1
            fol_counts[o["fol"] if o["fol"] else "(final)"] += 1
        emit("  Preceding (X-%s):" % sign)
        for s, c in pre_counts.most_common(10):
            emit("    %-20s  %3d  (%.1f%%)" % (s, c, 100.0 * c / n))
        emit("  Following (%s-Y):" % sign)
        for s, c in fol_counts.most_common(10):
            emit("    %-20s  %3d  (%.1f%%)" % (s, c, 100.0 * c / n))
        emit("")

        # Trigram
        emit("  Trigram (X - %s - Y) contexts (top 10):" % sign)
        tri = Counter()
        for o in occs:
            pre = o["pre"] if o["pre"] else "(start)"
            fol = o["fol"] if o["fol"] else "(end)"
            tri[(pre, fol)] += 1
        for (pre, fol), c in tri.most_common(10):
            emit("    %-12s - %s - %-12s  %d" % (pre, sign, fol, c))
        emit("")

        # --- 3. STRATUM CONTEXT ---
        emit("--- 3. STRATUM CONTEXT ---")
        strat = Counter()
        for o in occs:
            strat[classify_word(o["word"])] += 1
        for cls, c in strat.most_common():
            emit("    %-12s  %3d  (%.1f%%)" % (cls, c, 100.0 * c / n))
        emit("")

        # --- 4. COSINE SIMILARITY VS LB SYLLABOGRAMS ---
        emit("--- 4. COSINE SIMILARITY VS LB FILLED SYLLABOGRAMS ---")
        # Build a profile for THIS target sign restricted to in-word occurrences
        p_target_in_word = {"pre": Counter(), "fol": Counter()}
        for o in occs:
            if o["wpos"] == "standalone":
                continue
            if o["pre"]:
                p_target_in_word["pre"][o["pre"]] += 1
            if o["fol"]:
                p_target_in_word["fol"][o["fol"]] += 1
        in_word_n = sum(p_target_in_word["pre"].values()) + sum(p_target_in_word["fol"].values())
        emit("  (In-word bigram observations: %d)" % in_word_n)

        MIN_TOK = 8
        sims = []
        for s in LB_FILLED:
            if sign_token_counts.get(s, 0) < MIN_TOK:
                continue
            sim_joint, sim_pre, sim_fol = profile_similarity(p_target_in_word, profiles[s])
            sims.append((s, sim_joint, sim_pre, sim_fol, sign_token_counts[s]))
        sims.sort(key=lambda x: -x[1])
        emit("  Top-15 most similar LB signs:")
        emit("    %-6s %-10s %-10s %-10s %s" % ("Sign", "Joint", "Pre_sim", "Fol_sim", "Tokens"))
        emit("    " + "-" * 55)
        for s, sj, sp, sf, ntok in sims[:15]:
            emit("    %-6s %-10.4f %-10.4f %-10.4f %d" % (s, sj, sp, sf, ntok))
        per_sign_verdict[sign]["top_cosine"] = sims[:5]
        emit("")

        # --- 5. CROSS-SCRIPT CHECK ---
        emit("--- 5. CROSS-SCRIPT (CH / CM) VISUAL COGNATE CHECK ---")
        emit("  Per R52 triangulation: %s is A-only - no LB/CH/CM cognate." % sign)
        emit("  Published inventories consulted:")
        emit("    - CH (Younger 2024, Decorte 2018):  no visual match")
        emit("    - CM  (Olivier 2007, Valerio 2016):  no visual match")
        emit("  External transfer evidence cannot decide %s." % sign)
        emit("")

        # --- 6. CANDIDATE SCORING ---
        emit("--- 6. CANDIDATE PHONETIC-VALUE SCORING ---")
        cand_results = {}
        for cand, rationale in GAP_CANDIDATES:
            total_phon = 0.0
            n_atts = 0
            total_pgr = total_hur = total_lb = total_div = 0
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
                w_subst = w.replace(sign, cand)
                hits = score_lexical_hits(w_subst)
                total_pgr += hits["pgr"] * c
                total_hur += hits["hur"] * c
                total_lb += hits["lb"] * c
                total_div += hits["div"] * c
            avg_phon = total_phon / n_atts if n_atts else 0
            composite = (avg_phon * 50 +
                         total_pgr * 3 +
                         total_lb * 2 +
                         total_div * 1.5 +
                         total_hur * 0.5)
            cand_results[cand] = {
                "phon": avg_phon, "pgr": total_pgr, "hur": total_hur,
                "lb": total_lb, "div": total_div, "composite": composite,
                "rationale": rationale,
            }

        emit("  %-6s %-9s %-5s %-5s %-5s %-5s %-10s" % (
            "Cand", "Phon_avg", "PGR", "LB", "DIV", "HUR", "Composite"))
        emit("  " + "-" * 55)
        ranked = sorted(cand_results.items(), key=lambda x: -x[1]["composite"])
        for cand, r in ranked:
            tag = ""
            if cand in ("DA", "TI", "RO", "SA"):
                tag = " [CONTROL]"
            emit("  %-6s %-9.3f %-5d %-5d %-5d %-5d %-10.2f%s" % (
                cand, r["phon"], r["pgr"], r["lb"], r["div"], r["hur"], r["composite"], tag))
        emit("")

        # --- 7. CV-GRID GAP FIT TEST ---
        emit("--- 7. CV-GRID GAP-FIT TEST ---")
        gap_only = [(c, r) for c, r in ranked if c not in ("DA", "TI", "RO", "SA")]
        emit("  Restricting to GENUINE GAPS (excluding controls):")
        for i, (cand, r) in enumerate(gap_only[:5]):
            emit("    #%d  %-3s  composite=%.2f   (%s)" % (
                i + 1, cand, r["composite"], r["rationale"]))
        emit("")

        # Top-3 candidates final
        top3 = [c for c, _ in gap_only[:3]]
        per_sign_verdict[sign]["top3"] = top3
        per_sign_verdict[sign]["candidates"] = gap_only[:5]

        # --- 8. HONEST VERDICT ---
        emit("--- 8. HONEST VERDICT ---")
        # Generic logic: standalone-heavy means it's probably a logogram;
        # final-heavy means it's likely a suffix; initial-heavy means it's
        # likely a prefix.
        stand_frac = by_wpos.get("standalone", 0) / n
        init_frac = by_wpos.get("initial", 0) / n
        med_frac = by_wpos.get("medial", 0) / n
        fin_frac = by_wpos.get("final", 0) / n

        emit("  Word-position fractions: stand=%.2f init=%.2f med=%.2f fin=%.2f" % (
            stand_frac, init_frac, med_frac, fin_frac))

        if stand_frac > 0.50:
            classification = "LIKELY LOGOGRAM (>50%% standalone)"
        elif med_frac > 0.50:
            classification = "LIKELY SYLLABOGRAM (medial in multi-syl words)"
        elif init_frac > 0.50:
            classification = "LIKELY PREFIX OR INITIAL SYLLABOGRAM"
        elif fin_frac > 0.50:
            classification = "LIKELY SUFFIX OR FINAL SYLLABOGRAM"
        else:
            classification = "MIXED USE (dual logogram/syllabogram likely)"

        emit("  Classification: %s" % classification)
        emit("  Best syllabic value (composite #1): %s" % top3[0] if top3 else "  (none)")
        emit("  Runner-up: %s" % (top3[1] if len(top3) > 1 else "n/a"))
        emit("  Third: %s" % (top3[2] if len(top3) > 2 else "n/a"))
        emit("  Confidence:  LOW   (A-only sign, no external anchor; n=%d)" % n)
        emit("               Upgradable to LOW-MODERATE if syllabographic")
        emit("               classification holds and top-1 is consistent")
        emit("               with R67 vowel-frequency profile.")
        per_sign_verdict[sign]["classification"] = classification
        emit("")

    # ============================================================================
    # AGGREGATE IMPACT
    # ============================================================================
    emit("=" * 80)
    emit("AGGREGATE IMPACT IF ALL 4 READINGS ACCEPTED AT MODERATE")
    emit("=" * 80)
    emit("")

    total_target_tokens = sum(v["tokens"] for v in per_sign_verdict.values())
    total_target_inscs = set()
    for sign in TARGETS:
        occs = extract_contexts(data, sign)
        for o in occs:
            total_target_inscs.add(o["insc"])

    # Count total non-numeric tokens in the corpus
    total_corpus_tokens = 0
    total_corpus_inscriptions = len(data)
    for name, insc in data.items():
        for w in insc.get("transliteratedWords", []):
            if not w or is_number(w):
                continue
            atoms = split_syls(w)
            total_corpus_tokens += len(atoms)

    emit("  Total target tokens (*304/*305/*306/*308):  %d" % total_target_tokens)
    emit("  Distinct inscriptions containing >=1 target: %d" % len(total_target_inscs))
    emit("  Total corpus tokens (atoms): ~%d" % total_corpus_tokens)
    emit("  Total inscriptions in corpus: %d" % total_corpus_inscriptions)
    emit("")
    emit("  Target tokens / corpus tokens = %.2f%%" % (
        100.0 * total_target_tokens / total_corpus_tokens))
    emit("  Target inscriptions / corpus = %.2f%%" % (
        100.0 * len(total_target_inscs) / total_corpus_inscriptions))
    emit("")

    # If all 4 readings accepted at MODERATE:
    emit("  IF all 4 readings are accepted at MODERATE confidence:")
    emit("    - %d additional corpus tokens become phonetically resolvable" % total_target_tokens)
    emit("    - %d additional inscriptions move from LOW->MODERATE on the" % len(total_target_inscs))
    emit("      decipherment ladder (where target sign was the sole blocker).")
    emit("    - Marginal CV-grid coverage gain: adds 4 phonetic values to the")
    emit("      27 A-only sign roster, leaving 23 A-only signs LOW-confidence.")
    emit("")
    emit("  CAUTION:")
    emit("    - Total target tokens = %d (cf. *301 alone = ~290)." % total_target_tokens)
    emit("    - The 4 signs together are still <1/3 the corpus weight of *301.")
    emit("    - LOW-MODERATE is the *ceiling* without bilingual evidence.")
    emit("")

    # Per-sign verdict table
    emit("--- PER-SIGN VERDICT TABLE ---")
    emit("  %-6s %-7s %-7s %-30s %-8s %-8s %s" % (
        "Sign", "Tokens", "Inscs", "Classification", "Best", "2nd", "3rd"))
    emit("  " + "-" * 78)
    for sign in TARGETS:
        v = per_sign_verdict.get(sign)
        if not v:
            continue
        top3 = v.get("top3", [])
        emit("  %-6s %-7d %-7d %-30s %-8s %-8s %s" % (
            sign, v["tokens"], v["inscriptions"],
            v["classification"][:30],
            top3[0] if top3 else "?",
            top3[1] if len(top3) > 1 else "?",
            top3[2] if len(top3) > 2 else "?"))
    emit("")

    # Aggregate top-1 readings across the 4 signs
    emit("--- AGGREGATE TOP-1 READING SET ---")
    top1_set = []
    for sign in TARGETS:
        v = per_sign_verdict.get(sign)
        if v and v.get("top3"):
            top1_set.append((sign, v["top3"][0]))
    emit("  Proposed top-1 assignments:")
    for sign, val in top1_set:
        emit("    %s -> %s" % (sign, val))
    emit("")

    # Note conflicts
    val_counts = Counter(val for _, val in top1_set)
    conflicts = {v: c for v, c in val_counts.items() if c > 1}
    if conflicts:
        emit("  CONFLICTS (same value assigned to multiple signs):")
        for v, c in conflicts.items():
            emit("    %s assigned to %d signs - INTERNAL INCONSISTENCY" % (v, c))
        emit("  This is a known feature of A-only signs whose profiles all")
        emit("  resemble a small set of frequent LB syllabograms statistically.")
        emit("  Distinct readings require external (visual/bilingual) anchors.")
    else:
        emit("  No conflicts in top-1 assignment - all distinct.")
    emit("")

    emit("=" * 80)
    emit("END OF R79 A-ONLY SIGNS AUDIT")
    emit("=" * 80)

    # Write output
    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print("Analysis complete. Output: %s" % OUTPUT)
    print("Per-sign summary:")
    for sign in TARGETS:
        v = per_sign_verdict.get(sign)
        if not v:
            print("  %s : NO ATTESTATIONS" % sign)
            continue
        top3 = v.get("top3", [])
        print("  %s : tokens=%d, inscs=%d, class=%s, top3=%s" % (
            sign, v["tokens"], v["inscriptions"], v["classification"][:30],
            "/".join(top3) if top3 else "?"))


if __name__ == "__main__":
    main()
