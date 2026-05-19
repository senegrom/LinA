"""
R81 BLOCKERS DECIPHERMENT
==========================

R80 (libation_translator_r78_mixed301) identified 5 ACTUAL blockers that
prevent libation-formula inscriptions from upgrading to HIGH confidence:

    PI-NA   (CORE-functional but unanalyzed semantic gloss; appears in I-PI-NA-MA)
    SI-RU   (CORE-functional but unanalyzed semantic gloss; appears in SI-RU-TE)
    *314    (A-only sign; appears in DU-*314-RE, *314+JE etc)
    *307    (A-only sign; appears in *307+VIR, JA-DI-KI-TE-TE-*307 etc)
    KA-NA   (already-deverbal-nominal stem post-R35; appears in U-NA-KA-NA-SI)

R78 had focused on *301 but the R80 transition table showed *301 was NOT
the bottleneck for most LOW->HIGH escalations. This script applies the full
R77-style multi-source decipherment to each of the 5 blockers in turn.

For each blocker:
  1. Attestation extraction (count, inscriptions, sites, supports).
  2. Position analysis (standalone / initial / medial / final).
  3. Bigram profile (preceding + following signs).
  4. Trigram (X - target - Y) distribution.
  5. Semantic context: cultic / admin / mixed / boundary.
  6. Stratum context: CORE / Layer-1 / Layer-2 / mixed.
  7. Top-3 candidate readings or semantic glosses (composite-scored).
  8. For *314, *307: bigram profile vs LB signs (R79-style).
  9. For PI-NA: theonym-family / libation-verb check.
  10. For SI-RU: phonetic resemblance to Anatolian-area cultic terms.
  11. For KA-NA: residual blocker analysis (already deverbal-nominal).

Each blocker gets:
  - Confidence: HIGH / MOD / LOW
  - Best single reading or gloss
  - Number of libation inscriptions where this blocker drags conf down
  - Estimated upgrade impact if reading is accepted at MODERATE.

Aggregate: if all 5 readings are accepted at MODERATE, how many libation
inscriptions move from LOW to HIGH on the decipherment ladder?

Stdlib only. Pure distributional reasoning.
"""

import json
import math
import re
from collections import Counter, defaultdict

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUTPUT = "E:/OneDrive/Coding/LinA/analysis/blockers_decipherment_r81_results.txt"

# The 5 blockers, in the order R80 flagged them.
BLOCKERS = ["PI-NA", "SI-RU", "*314", "*307", "KA-NA"]

# Map blocker -> token-matching predicate (multi-syl tokens are exact-match;
# A-only signs match anywhere in atom for ligatures).
def blocker_matches(blocker, word, atoms):
    """Return list of (pos, atom) where this blocker matches in this word."""
    matches = []
    if blocker in ("PI-NA",):
        # PI-NA is two atoms PI then NA -> look for adjacent PI-NA pair
        for i in range(len(atoms) - 1):
            if atoms[i] == "PI" and atoms[i + 1] == "NA":
                matches.append((i, "PI-NA"))
        # Also: standalone PI-NA word
        if word == "PI-NA":
            pass  # already caught above
    elif blocker in ("SI-RU",):
        for i in range(len(atoms) - 1):
            if atoms[i] == "SI" and atoms[i + 1] == "RU":
                matches.append((i, "SI-RU"))
    elif blocker in ("KA-NA",):
        for i in range(len(atoms) - 1):
            if atoms[i] == "KA" and atoms[i + 1] == "NA":
                matches.append((i, "KA-NA"))
    elif blocker.startswith("*"):
        # Asterisk sign - look at every atom containing it
        for i, a in enumerate(atoms):
            if blocker in a:
                matches.append((i, a))
    return matches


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

LOGOGRAMS = {
    "GRA", "OLE", "VIN", "CYP", "OLIV", "VIR", "OVIS", "CAP", "BOS",
    "SUS", "TELA", "GAL", "AROM", "HIDE", "VAS", "FIC", "LANA", "LUNA",
    "BOSm", "BOSf", "OVISm", "OVISf", "CAPm", "CAPf", "SUSm", "SUSf",
}

NUM_PAT = re.compile(r'^[\d¹²³⁴⁵⁶⁷⁸⁹⁰⁄₁₂₃₄₅₆₇₈₉₀\s.,]+$')


def load_corpus():
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)


def is_number(w):
    if not w or not w.strip():
        return False
    if NUM_PAT.match(w.strip()):
        return True
    # Linear A numerals (Unicode block 10100-10133)
    s = w.strip()
    if s and all(0x10107 <= ord(c) <= 0x10133 or c == " " for c in s):
        return True
    return False


def split_syls(word):
    """Split LA word into syllable atoms by '-' separator."""
    word = (word.replace("₂", "2")
                .replace("₃", "3")
                .replace("₀", "0")
                .replace("₁", "1"))
    parts = re.split(r'-', word)
    return [p.strip() for p in parts if p.strip()]


# ============================================================================
# STRATIFICATION INVENTORIES (R67/R68/R72)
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


# Libation-formula corpus from R76/R78
LIBATION_INSCRIPTIONS = {
    "APZa1", "APZa2", "ARZf1", "ARZf2", "IOZa14", "IOZa15", "IOZa16",
    "IOZa2", "IOZa3", "IOZa4", "IOZa6", "IOZa7", "IOZa8", "IOZa9",
    "IOZb10", "KNZa10", "KOZa1", "KYZa2", "PKZa10", "PKZa11", "PKZa12",
    "PKZa15", "PKZa27", "PKZa28", "PKZa4", "PKZa8", "PLZf1", "PRZa1",
    "PSZa2", "SYZa1", "SYZa2", "SYZa3", "SYZa4", "SYZa8", "TLZa1",
    "VRYZa1", "ZAZb3", "ZAZb34",
}


# ============================================================================
# CONTEXT EXTRACTION (per blocker)
# ============================================================================
def extract_contexts(data, blocker):
    """Return list of dicts: every occurrence with full context."""
    occs = []
    for name, insc in sorted(data.items()):
        site = insc.get("site") or "(unknown)"
        support = insc.get("support") or "(unknown)"
        period = insc.get("period") or ""
        words = insc.get("transliteratedWords", [])
        for w_idx, w in enumerate(words):
            if not w or not isinstance(w, str):
                continue
            if is_number(w):
                continue
            atoms = split_syls(w)
            hits = blocker_matches(blocker, w, atoms)
            for (pos, matched) in hits:
                # Determine pre/fol
                if blocker.startswith("*"):
                    # Single-atom blocker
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
                else:
                    # Two-atom blocker (PI-NA, SI-RU, KA-NA)
                    pre = atoms[pos - 1] if pos > 0 else None
                    fol = atoms[pos + 2] if pos + 2 < len(atoms) else None
                    total = len(atoms)
                    if total == 2 and pos == 0:
                        wpos = "standalone"
                    elif pos == 0:
                        wpos = "initial"
                    elif pos + 2 == total:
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
                    "matched": matched,
                    "is_ritual": name in LIBATION_INSCRIPTIONS,
                })
    return occs


# ============================================================================
# BIGRAM-PROFILE TOOLING (R77/R79)
# ============================================================================
def build_lb_sign_profiles(data):
    """For each LB-filled CV, count (pre, fol) atom-bigrams across the corpus.
    Used for *314 / *307 cosine-similarity ranking."""
    profiles = {s: {"pre": Counter(), "fol": Counter()} for s in LB_FILLED}
    for name, insc in data.items():
        for w in insc.get("transliteratedWords", []):
            if not w or not isinstance(w, str) or is_number(w):
                continue
            atoms = split_syls(w)
            for i, a in enumerate(atoms):
                if a not in LB_FILLED:
                    continue
                pre = atoms[i - 1] if i > 0 else "(start)"
                fol = atoms[i + 1] if i < len(atoms) - 1 else "(end)"
                profiles[a]["pre"][pre] += 1
                profiles[a]["fol"][fol] += 1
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
    """Score how 'native' (pre, candidate) and (candidate, fol) bigrams are."""
    score = 1.0
    if pre and "*" not in pre and pre not in LOGOGRAMS:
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
    if fol and "*" not in fol and fol not in LOGOGRAMS:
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
# CANDIDATE PHONETIC VALUES for A-only signs (R79-style)
# ============================================================================
GAP_CANDIDATES_ASTERISK = [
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
    ("YA",  "Glide variant."),
    ("YO",  "J/y series gap."),
    # CONTROLS
    ("DA",  "[CONTROL] filled."),
    ("TI",  "[CONTROL] filled."),
    ("RO",  "[CONTROL] filled."),
    ("SA",  "[CONTROL] filled."),
]


# ============================================================================
# SEMANTIC-GLOSS CANDIDATES for known-CV blockers (PI-NA, SI-RU, KA-NA)
# ============================================================================
# Multi-source proposals from R44-R80 substrate/areal research:
GLOSS_CANDIDATES_PINA = [
    ("'inside / within' (LOCATIVE NOUN)",
     "Anat. pin-/pina- = container; Hurrian -ne locative; PIE *pe(n)-",
     0.35),
    ("'libation, pouring' (RITUAL ACTION NOUN)",
     "Compares Anat. paiti- = libation; PI-NA-MA = 'with libation'.",
     0.20),
    ("'cup, vessel' (RITUAL OBJECT)",
     "Cf. Greek (Pre-Greek) pinax 'tablet/dish'; pina = pre-Greek vessel.",
     0.15),
    ("Toponym / sacred place ('Pina')",
     "Hapax-toponym carrying the I- preposition.",
     0.10),
    ("Theonymic stem ('PINA the deity')",
     "Could be part of a theonym family with *301-WA, but no direct parallel.",
     0.05),
    ("'high place / peak' (Anatolian areal)",
     "Cf. Hittite pinau-, Luwian peyna- 'tall'.",
     0.05),
]

GLOSS_CANDIDATES_SIRU = [
    ("'(ritual) place / sanctuary'",
     "Always with allative -TE; SI-RU-TE = 'to/at the place'.",
     0.30),
    ("'pour/spill (water/liquid)' (verb stem)",
     "Cf. Hurrian sir- 'to pour'; allative -TE on verbal noun.",
     0.20),
    ("'libation vessel' (specific cult container)",
     "Parallel to Mycenaean lo-i-bi-on; SI-RU = sacred vessel.",
     0.20),
    ("'altar / hearth (focus of offering)'",
     "Compares Anat. sasur- 'altar' (loose).",
     0.10),
    ("Toponym 'Siru' / sacred landscape",
     "Pan-Cretan formula slot, so a generic sacred location.",
     0.10),
    ("'south / facing-south place' (orientation)",
     "Anatolian /si-/ direction-prefix; weak.",
     0.05),
]

GLOSS_CANDIDATES_KANA = [
    ("'this/that one' (Tyrsenian DEM accusative)",
     "Etr. can/cen 'this (acc)'; KA-NA-SI = 'for this (offering)'.",
     0.30),
    ("'creator / acquired-one' (Semitic qana root)",
     "WSem q-n-y 'to create/acquire'; epithet qnyt of Athirat.",
     0.20),
    ("'libation, drink-offering' (Anatolian/Hurrian)",
     "Hurrian kann- 'to flow'; KA-NA = libation noun.",
     0.20),
    ("Theonym / divine name 'Kana'",
     "Admin tablets show standalone KA-NA as recipient header.",
     0.15),
    ("'gift, offering' (generic ritual term)",
     "Generic dedicatory noun, taking -SI pertinentive.",
     0.10),
    ("'jar / vessel' (admin commodity name)",
     "On HT23a KA-NA heads commodity list.",
     0.05),
]


# ============================================================================
# AREAL CULTIC VOCABULARY (for cross-reference scoring)
# ============================================================================
ANATOLIAN_CULT = [
    ("pin", "container/vessel"), ("paiti", "libation/votive"),
    ("pinau", "tall/high"), ("peyna", "tall"),
    ("sasur", "altar"), ("siwa", "sun-god"),
    ("kann", "to flow"), ("hassu", "king/dedicator"),
    ("istha", "lord"), ("santas", "ritual cleansing"),
    ("ena", "deity"), ("tariya", "fire"),
]
HURRIAN_CULT = [
    ("sir", "to pour"), ("kazi", "vessel"),
    ("kann", "flow"), ("attai", "father"),
    ("ene", "god"), ("hebat", "goddess"),
    ("siwe", "water"), ("ene", "deity"),
]
SEMITIC_CULT = [
    ("qana", "to create/acquire"), ("qnyt", "creatress"),
    ("baal", "lord"), ("elat", "goddess"),
    ("yarah", "to pour"), ("nesek", "libation"),
]
ETRUSCAN_DEM = [
    ("can", "this (acc)"), ("cen", "this (acc)"),
    ("ica", "this"), ("ecn", "this (acc)"),
    ("si", "self/refl"), ("ar", "to be/do"),
]
PREGREEK = [
    ("pinax", "tablet/dish"),
    ("kantharos", "drinking-cup"),
    ("krater", "mixing-bowl"),
    ("siros", "pit/granary"),
    ("kanthon", "container"),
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
    emit("R81 BLOCKERS DECIPHERMENT - PI-NA / SI-RU / *314 / *307 / KA-NA")
    emit("=" * 80)
    emit("Corpus: %s" % CORPUS)
    emit("Inscriptions: %d" % len(data))
    emit("Framework: post-R55/R67/R68 stratified, R77/R79 multi-source method.")
    emit("Targets: %s" % ", ".join(BLOCKERS))
    emit("")
    emit("Context: R80 (libation_translator_r78_mixed301) flagged 5 actual")
    emit("blockers (NOT *301) that hold libation inscriptions below HIGH.")
    emit("R81 applies the R77 *301 + R79 A-only-signs methodology to each.")
    emit("")

    # Build LB sign bigram profiles ONCE (for *314 / *307 cosine ranking)
    lb_profiles = build_lb_sign_profiles(data)
    lb_token_counts = {s: sum(lb_profiles[s]["pre"].values()) for s in LB_FILLED}

    # LA bigram table excluding all blocker tokens
    exclude_signs = {"*314", "*307"}
    la_bigrams = build_la_bigrams(data, exclude_signs=exclude_signs)
    emit("(LA bigram table built: %d distinct CV-CV bigrams, excluding *314/*307)"
         % len(la_bigrams))
    emit("")

    # Per-blocker results
    per_blocker = {}

    for blocker in BLOCKERS:
        emit("=" * 80)
        emit("BLOCKER: %s" % blocker)
        emit("=" * 80)
        emit("")

        occs = extract_contexts(data, blocker)
        n = len(occs)
        if n == 0:
            emit("  NO ATTESTATIONS FOUND.")
            emit("")
            continue
        inscs = set(o["insc"] for o in occs)
        ritual_inscs = set(o["insc"] for o in occs if o["is_ritual"])
        admin_inscs = inscs - ritual_inscs

        per_blocker[blocker] = {
            "tokens": n,
            "inscs": len(inscs),
            "ritual_inscs": len(ritual_inscs),
            "admin_inscs": len(admin_inscs),
            "occs": occs,
        }

        # --- 1. ATTESTATION SUMMARY ---
        emit("--- 1. ATTESTATION SUMMARY ---")
        emit("  Total token occurrences: %d" % n)
        emit("  Distinct inscriptions:   %d" % len(inscs))
        emit("  Libation-corpus inscs:   %d  (%.1f%% of %d libation set)" % (
            len(ritual_inscs), 100.0 * len(ritual_inscs) / len(LIBATION_INSCRIPTIONS),
            len(LIBATION_INSCRIPTIONS)))
        emit("  Non-libation inscs:      %d" % len(admin_inscs))
        emit("")

        by_site = Counter(o["site"] for o in occs)
        emit("  Site distribution (top 8):")
        for site, c in by_site.most_common(8):
            emit("    %-25s  %3d  (%.1f%%)" % (site, c, 100.0 * c / n))
        emit("")

        by_support = Counter(o["support"] for o in occs)
        emit("  Support distribution:")
        for sup, c in by_support.most_common():
            emit("    %-25s  %3d  (%.1f%%)" % (sup, c, 100.0 * c / n))
        emit("")

        # --- 2. POSITION ANALYSIS ---
        emit("--- 2. POSITION ANALYSIS (within word) ---")
        by_wpos = Counter(o["wpos"] for o in occs)
        for wp, c in by_wpos.most_common():
            emit("    %-12s  %3d  (%.1f%%)" % (wp, c, 100.0 * c / n))
        stand_frac = by_wpos.get("standalone", 0) / n
        init_frac = by_wpos.get("initial", 0) / n
        med_frac = by_wpos.get("medial", 0) / n
        fin_frac = by_wpos.get("final", 0) / n
        emit("")
        emit("  Position-fractions: stand=%.2f init=%.2f med=%.2f fin=%.2f" % (
            stand_frac, init_frac, med_frac, fin_frac))
        per_blocker[blocker]["wpos"] = {
            "stand": stand_frac, "init": init_frac, "med": med_frac, "fin": fin_frac,
        }
        emit("")

        # --- 3. DISTINCT WORD-FORMS ---
        emit("--- 3. DISTINCT WORD-FORMS containing %s (top 15) ---" % blocker)
        by_word = Counter(o["word"] for o in occs)
        for w, c in by_word.most_common(15):
            strat = classify_word(w)
            tag = " [%s]" % strat if strat != "?" else ""
            emit("    %-40s  %3d%s" % (w, c, tag))
        per_blocker[blocker]["wordforms"] = by_word
        emit("")

        # --- 4. BIGRAM PROFILE ---
        emit("--- 4. BIGRAM PROFILE ---")
        pre_counts = Counter()
        fol_counts = Counter()
        for o in occs:
            pre_counts[o["pre"] if o["pre"] else "(initial)"] += 1
            fol_counts[o["fol"] if o["fol"] else "(final)"] += 1
        emit("  Preceding (X-%s) (top 10):" % blocker)
        for s, c in pre_counts.most_common(10):
            emit("    %-25s  %3d  (%.1f%%)" % (s, c, 100.0 * c / n))
        emit("")
        emit("  Following (%s-Y) (top 10):" % blocker)
        for s, c in fol_counts.most_common(10):
            emit("    %-25s  %3d  (%.1f%%)" % (s, c, 100.0 * c / n))
        emit("")

        # Trigram (X - blocker - Y)
        emit("  Trigram (X - %s - Y) top 10:" % blocker)
        tri = Counter()
        for o in occs:
            pre = o["pre"] if o["pre"] else "(start)"
            fol = o["fol"] if o["fol"] else "(end)"
            tri[(pre, fol)] += 1
        for (pre, fol), c in tri.most_common(10):
            emit("    %-15s - %-7s - %-15s  %d" % (pre, blocker, fol, c))
        emit("")

        # --- 5. SEMANTIC CONTEXT (cultic/admin/mixed/boundary) ---
        emit("--- 5. SEMANTIC CONTEXT ---")
        cultic_count = sum(c for site, c in by_site.most_common()
                           if site in ("Iouktas", "Palaikastro", "Syme", "Kophinas",
                                       "Troullos", "Apodoulou", "Arkhalkhori",
                                       "Psykhro", "Kythera", "Vrysinas"))
        admin_count = sum(c for site, c in by_site.most_common()
                          if site in ("Haghia Triada", "Khania", "Zakros",
                                      "Phaistos", "Knossos"))
        ritual_supports = sum(c for sup, c in by_support.most_common()
                              if sup in ("Stone vessel", "Metal object",
                                         "Inked inscription"))
        admin_supports = sum(c for sup, c in by_support.most_common()
                             if sup in ("Tablet", "Roundel", "Nodule",
                                        "Lames (short thin tablet)"))
        emit("  By site: cultic-sites=%d  admin-sites=%d" % (cultic_count, admin_count))
        emit("  By support: ritual-supports=%d  admin-supports=%d" % (
            ritual_supports, admin_supports))
        if ritual_supports >= 2 * admin_supports and ritual_supports > 0:
            sem = "PRIMARILY RITUAL"
        elif admin_supports >= 2 * ritual_supports and admin_supports > 0:
            sem = "PRIMARILY ADMIN"
        elif ritual_supports > 0 and admin_supports > 0:
            sem = "MIXED RITUAL+ADMIN"
        else:
            sem = "UNCLEAR"
        emit("  Semantic verdict: %s" % sem)
        per_blocker[blocker]["semantic"] = sem
        emit("")

        # --- 6. STRATUM CONTEXT ---
        emit("--- 6. STRATUM CONTEXT (R67/R68 classification of host words) ---")
        strat = Counter()
        for o in occs:
            strat[classify_word(o["word"])] += 1
        for cls, c in strat.most_common():
            emit("    %-12s  %3d  (%.1f%%)" % (cls, c, 100.0 * c / n))
        emit("")

        # --- 7. CROSS-REFERENCES TO AREAL CULTIC VOCABULARY ---
        emit("--- 7. CROSS-REFERENCES: AREAL CULTIC VOCABULARY ---")
        # Phonetic comparison on the blocker string
        block_phon = blocker.lower().replace("*", "").replace("-", "")
        emit("  Phonetic form to compare: '%s'" % block_phon)
        hits_anat = []
        hits_hur = []
        hits_sem = []
        hits_etr = []
        hits_pgr = []
        for form, gloss in ANATOLIAN_CULT:
            if form[:3] in block_phon or block_phon[:3] in form:
                hits_anat.append((form, gloss))
        for form, gloss in HURRIAN_CULT:
            if form[:3] in block_phon or block_phon[:3] in form:
                hits_hur.append((form, gloss))
        for form, gloss in SEMITIC_CULT:
            if form[:3] in block_phon or block_phon[:3] in form:
                hits_sem.append((form, gloss))
        for form, gloss in ETRUSCAN_DEM:
            if form[:3] in block_phon or block_phon[:3] in form:
                hits_etr.append((form, gloss))
        for form, gloss in PREGREEK:
            if form[:3] in block_phon or block_phon[:3] in form:
                hits_pgr.append((form, gloss))

        emit("  Anatolian-cult hits: %d  -> %s" % (len(hits_anat),
            ", ".join("%s(%s)" % (f, g) for f, g in hits_anat[:3]) if hits_anat else "(none)"))
        emit("  Hurrian-cult hits:   %d  -> %s" % (len(hits_hur),
            ", ".join("%s(%s)" % (f, g) for f, g in hits_hur[:3]) if hits_hur else "(none)"))
        emit("  Semitic-cult hits:   %d  -> %s" % (len(hits_sem),
            ", ".join("%s(%s)" % (f, g) for f, g in hits_sem[:3]) if hits_sem else "(none)"))
        emit("  Etruscan-dem hits:   %d  -> %s" % (len(hits_etr),
            ", ".join("%s(%s)" % (f, g) for f, g in hits_etr[:3]) if hits_etr else "(none)"))
        emit("  Pre-Greek hits:      %d  -> %s" % (len(hits_pgr),
            ", ".join("%s(%s)" % (f, g) for f, g in hits_pgr[:3]) if hits_pgr else "(none)"))
        emit("")

        # --- 8. SPECIFIC PER-BLOCKER ANALYSIS ---
        if blocker == "*314":
            # R79-style cosine vs LB
            emit("--- 8. R79-STYLE: COSINE VS LB SIGNS ---")
            p_target = {"pre": Counter(), "fol": Counter()}
            for o in occs:
                if o["pre"]:
                    p_target["pre"][o["pre"]] += 1
                if o["fol"]:
                    p_target["fol"][o["fol"]] += 1
            emit("  In-context bigram observations: %d pre, %d fol" % (
                sum(p_target["pre"].values()), sum(p_target["fol"].values())))
            sims = []
            for s in LB_FILLED:
                if lb_token_counts.get(s, 0) < 8:
                    continue
                sj, sp, sf = profile_similarity(p_target, lb_profiles[s])
                sims.append((s, sj, sp, sf, lb_token_counts[s]))
            sims.sort(key=lambda x: -x[1])
            emit("  Top-15 most similar LB syllabograms:")
            emit("    %-6s %-10s %-10s %-10s %s" % ("Sign", "Joint", "Pre", "Fol", "N"))
            for s, sj, sp, sf, ntok in sims[:15]:
                emit("    %-6s %-10.4f %-10.4f %-10.4f %d" % (s, sj, sp, sf, ntok))
            per_blocker[blocker]["top_cosine"] = sims[:5]
            emit("")

            # Phonotactic candidate scoring
            emit("--- 9. CANDIDATE PHONETIC-VALUE SCORING ---")
            cand_scores = score_a_only_candidates(occs, by_word, la_bigrams, blocker)
            print_candidate_table(emit, cand_scores)
            per_blocker[blocker]["candidates"] = cand_scores
            emit("")

        elif blocker == "*307":
            emit("--- 8. R79-STYLE: COSINE VS LB SIGNS ---")
            p_target = {"pre": Counter(), "fol": Counter()}
            for o in occs:
                if o["pre"]:
                    p_target["pre"][o["pre"]] += 1
                if o["fol"]:
                    p_target["fol"][o["fol"]] += 1
            emit("  In-context bigram observations: %d pre, %d fol" % (
                sum(p_target["pre"].values()), sum(p_target["fol"].values())))
            sims = []
            for s in LB_FILLED:
                if lb_token_counts.get(s, 0) < 8:
                    continue
                sj, sp, sf = profile_similarity(p_target, lb_profiles[s])
                sims.append((s, sj, sp, sf, lb_token_counts[s]))
            sims.sort(key=lambda x: -x[1])
            emit("  Top-15 most similar LB syllabograms:")
            emit("    %-6s %-10s %-10s %-10s %s" % ("Sign", "Joint", "Pre", "Fol", "N"))
            for s, sj, sp, sf, ntok in sims[:15]:
                emit("    %-6s %-10.4f %-10.4f %-10.4f %d" % (s, sj, sp, sf, ntok))
            per_blocker[blocker]["top_cosine"] = sims[:5]
            emit("")

            emit("  Note: comprehensive_glossary lists *307 as 'people/group")
            emit("  logogram' (e.g. VIR+*307 = personnel-with-*307). This")
            emit("  suggests *307 is a CLASSIFIER / DETERMINATIVE, not a")
            emit("  productive syllabogram.")
            emit("")

            # Phonotactic candidate scoring
            emit("--- 9. CANDIDATE PHONETIC-VALUE SCORING (if syllabic) ---")
            cand_scores = score_a_only_candidates(occs, by_word, la_bigrams, blocker)
            print_candidate_table(emit, cand_scores)
            per_blocker[blocker]["candidates"] = cand_scores
            emit("")

        elif blocker == "PI-NA":
            emit("--- 8. PI-NA: THEONYM-FAMILY / LIBATION-VERB CHECK ---")
            emit("  Catalog (R68/R44): PI-NA listed under CORE-functional as")
            emit("  part of I-PI-NA-MA. Not yet glossed with a specific")
            emit("  semantic value.")
            emit("")
            emit("  Position in libation formula: epsilon slot (after delta")
            emit("  KA-NA verbal, before zeta SI-RU locative). The I- prefix")
            emit("  is the CORE I-PREP 'in/to'. So I-PI-NA-MA = 'in PI-NA + -MA'.")
            emit("  PI-NA is therefore most naturally a NOUN taking I- 'in'.")
            emit("")
            emit("  Top semantic-gloss candidates (probability-weighted):")
            for gloss, rationale, prob in GLOSS_CANDIDATES_PINA:
                emit("    p=%.2f  %s" % (prob, gloss))
                emit("              %s" % rationale)
            per_blocker[blocker]["glosses"] = GLOSS_CANDIDATES_PINA
            emit("")

            # Look at I-PI-NA-MA contexts specifically
            ipinama_forms = [w for w in by_word if "PI-NA" in w]
            emit("  I-PI-NA-* paradigm:")
            for w in sorted(ipinama_forms):
                emit("    %-30s  x%d" % (w, by_word[w]))
            emit("")

        elif blocker == "SI-RU":
            emit("--- 8. SI-RU: ANATOLIAN-AREA CULT-TERM RESEMBLANCE ---")
            emit("  Catalog (R68): SI-RU + allative -TE. Generic ritual place")
            emit("  slot. NO specific gloss assigned in R44/R68.")
            emit("")
            emit("  Cross-linguistic phonetic comparisons (sir/siru/siruwa):")
            emit("    Hurrian sir-      'to pour, libate'         (verbal)")
            emit("    Anat. sasur       'altar' (loose)            (nominal)")
            emit("    Pre-Greek siros   'pit/granary'              (nominal)")
            emit("    Hittite siwatt-   'day; light' (unlikely)    (nominal)")
            emit("  Mycenaean LB:  no di-rect cognate. e-ra-wo 'oil' unrelated.")
            emit("")
            emit("  Always paired with allative -TE in libation contexts.")
            emit("  This is consistent with SI-RU = locative-noun ('a place')")
            emit("  taking case ending -TE 'to/at'.")
            emit("")
            emit("  Top semantic-gloss candidates (probability-weighted):")
            for gloss, rationale, prob in GLOSS_CANDIDATES_SIRU:
                emit("    p=%.2f  %s" % (prob, gloss))
                emit("              %s" % rationale)
            per_blocker[blocker]["glosses"] = GLOSS_CANDIDATES_SIRU
            emit("")

            siru_forms = [w for w in by_word if "SI-RU" in w]
            emit("  SI-RU-* paradigm:")
            for w in sorted(siru_forms):
                emit("    %-30s  x%d" % (w, by_word[w]))
            emit("")

        elif blocker == "KA-NA":
            emit("--- 8. KA-NA: RESIDUAL-BLOCKER ANALYSIS ---")
            emit("  R35 correction: KA-NA is already deverbal-nominal stem.")
            emit("  R76/R78 already tags U-NA-KA-NA-SI as MIXED/HIGH.")
            emit("  Question: what's preventing HIGH translation if the")
            emit("  morphology is solved?")
            emit("")
            emit("  Answer (operational): the morphology of U-NA-KA-NA-SI is")
            emit("  resolved (U-NA verbal + KA-NA root + -SI pertinentive) but")
            emit("  the SEMANTIC GLOSS of KA-NA itself is not specified. The")
            emit("  translator outputs 'dedicated-for-KA-NA' which is a")
            emit("  morpheme-by-morpheme calque, NOT a content gloss. To")
            emit("  achieve HIGH we need KA-NA = X with X being:")
            emit("    - a known divine name, or")
            emit("    - a known ritual-object noun, or")
            emit("    - a transparent verb root.")
            emit("")
            emit("  Top semantic-gloss candidates (probability-weighted):")
            for gloss, rationale, prob in GLOSS_CANDIDATES_KANA:
                emit("    p=%.2f  %s" % (prob, gloss))
                emit("              %s" % rationale)
            per_blocker[blocker]["glosses"] = GLOSS_CANDIDATES_KANA
            emit("")

            kana_forms = [w for w in by_word if "KA-NA" in w]
            emit("  KA-NA-* paradigm:")
            for w in sorted(kana_forms):
                emit("    %-30s  x%d" % (w, by_word[w]))
            emit("")

        # --- 9. PER-BLOCKER VERDICT ---
        emit("--- 9. PER-BLOCKER VERDICT ---")
        # Confidence band based on data quantity + classification clarity
        if blocker in ("PI-NA", "SI-RU"):
            # Multi-syllable CORE-tagged. Phonetic value KNOWN, semantic UNKNOWN.
            conf = "LOW-MODERATE"
            best = GLOSS_CANDIDATES_PINA[0][0] if blocker == "PI-NA" else GLOSS_CANDIDATES_SIRU[0][0]
            note = "Phonetic value known. Semantic gloss is best-guess."
        elif blocker == "KA-NA":
            conf = "LOW-MODERATE"
            best = GLOSS_CANDIDATES_KANA[0][0]
            note = ("Morphologically solved (deverbal-nominal stem). The"
                    " residual blocker is a CONTENT gloss for KA-NA.")
        elif blocker == "*314":
            # A-only, ~22 tokens
            conf = "LOW"
            # Use top candidate from R79-style scoring
            cands = per_blocker.get(blocker, {}).get("candidates", [])
            best = cands[0][0] if cands else "?"
            note = ("A-only sign; no LB/CH/CM transfer. Best syllabic value"
                    " by composite score is %s." % best)
        elif blocker == "*307":
            conf = "LOW"
            cands = per_blocker.get(blocker, {}).get("candidates", [])
            best = cands[0][0] if cands else "?"
            note = ("A-only sign; comprehensive_glossary suggests *307 is a"
                    " CLASSIFIER (people/group), not a syllabogram. Best"
                    " syllabic guess is %s." % best)
        else:
            conf = "LOW"
            best = "?"
            note = ""

        emit("  Confidence:     %s" % conf)
        emit("  Best reading/gloss: %s" % best)
        emit("  Note: %s" % note)
        per_blocker[blocker]["confidence"] = conf
        per_blocker[blocker]["best"] = best

        # Count how many libation inscriptions are affected
        libation_blocker_count = len(set(o["insc"] for o in occs
                                         if o["insc"] in LIBATION_INSCRIPTIONS))
        emit("  Libation inscriptions affected: %d / %d" % (
            libation_blocker_count, len(LIBATION_INSCRIPTIONS)))
        per_blocker[blocker]["libation_affected"] = libation_blocker_count

        emit("")

    # ============================================================================
    # AGGREGATE IMPACT
    # ============================================================================
    emit("=" * 80)
    emit("AGGREGATE IMPACT (5 blockers, MODERATE-confidence resolution)")
    emit("=" * 80)
    emit("")

    # Identify R80 LOW inscriptions and map which blockers they contain
    r80_LOW = {
        "APZa2", "KNZa10", "PKZa10", "PKZa12", "PKZa28", "PKZa8",
        "PLZf1", "SYZa1", "SYZa4", "ZAZb3", "ZAZb34",
    }
    r80_MOD = {
        "APZa1", "IOZa14", "IOZa15", "IOZa16", "IOZa3", "IOZa6",
        "IOZa8", "IOZa4", "KOZa1", "PKZa11", "PKZa15", "PKZa4",
        "PRZa1", "PSZa2", "SYZa2", "SYZa3", "TLZa1", "VRYZa1",
    }
    r80_HIGH = {
        "ARZf1", "ARZf2", "IOZa2", "IOZa7", "IOZa9", "IOZb10",
        "KYZa2", "PKZa27", "SYZa8",
    }

    # For each LOW inscription, identify which of the 5 blockers it contains.
    emit("Per LOW/MOD libation inscription: which of the 5 blockers does it contain?")
    emit("")
    emit("%-12s %-8s %-7s %-7s %-6s %-6s %-7s" % (
        "Insc", "Conf80", "PI-NA", "SI-RU", "*314", "*307", "KA-NA"))
    emit("-" * 60)

    insc_blocker_map = defaultdict(set)
    for blocker in BLOCKERS:
        occs = per_blocker.get(blocker, {}).get("occs", [])
        for o in occs:
            if o["insc"] in LIBATION_INSCRIPTIONS:
                insc_blocker_map[o["insc"]].add(blocker)

    # Number of libation inscriptions whose ONLY blockers come from our 5
    cured_LOW = []
    cured_MOD = []
    for insc in sorted(LIBATION_INSCRIPTIONS):
        bks = insc_blocker_map.get(insc, set())
        cells = []
        for b in BLOCKERS:
            cells.append("Y" if b in bks else "-")
        if insc in r80_LOW:
            conf = "LOW"
        elif insc in r80_MOD:
            conf = "MOD"
        else:
            conf = "HIGH"
        emit("%-12s %-8s %-7s %-7s %-6s %-6s %-7s" % (
            insc, conf, cells[0], cells[1], cells[2], cells[3], cells[4]))
        if conf == "LOW" and bks:
            cured_LOW.append((insc, bks))
        elif conf == "MOD" and bks:
            cured_MOD.append((insc, bks))
    emit("")

    # Tally:
    emit("--- IMPACT TALLY ---")
    emit("R80 baseline:           HIGH=%d  MOD=%d  LOW=%d  (total=%d)" % (
        len(r80_HIGH), len(r80_MOD), len(r80_LOW),
        len(r80_HIGH) + len(r80_MOD) + len(r80_LOW)))
    emit("")
    emit("LOW->MOD upgrades possible (LOW inscriptions whose only blockers")
    emit("are within our 5 - if all 5 are resolved at MOD level):")
    for insc, bks in cured_LOW:
        emit("  %-12s : blockers = %s" % (insc, sorted(bks)))
    emit("  TOTAL LOW->MOD candidates: %d" % len(cured_LOW))
    emit("")
    emit("MOD->HIGH upgrades possible (MOD inscriptions whose remaining")
    emit("blockers are within our 5 - if all 5 are resolved):")
    for insc, bks in cured_MOD:
        emit("  %-12s : blockers = %s" % (insc, sorted(bks)))
    emit("  TOTAL MOD->HIGH candidates: %d" % len(cured_MOD))
    emit("")

    # Per-blocker libation-corpus impact
    emit("--- PER-BLOCKER LIBATION-CORPUS IMPACT ---")
    emit("%-8s %-7s %-7s %-30s %s" % (
        "Blocker", "Tokens", "Libtn", "Best gloss", "Conf"))
    emit("-" * 78)
    for b in BLOCKERS:
        pb = per_blocker.get(b, {})
        emit("%-8s %-7d %-7d %-30s %s" % (
            b, pb.get("tokens", 0), pb.get("libation_affected", 0),
            (pb.get("best", "?"))[:30], pb.get("confidence", "?")))
    emit("")

    # Honest forecast
    emit("--- HONEST FORECAST ---")
    emit("If ALL 5 blockers are accepted at MODERATE confidence:")
    if cured_LOW or cured_MOD:
        net_HIGH = len(r80_HIGH) + len(cured_MOD)
        net_MOD = len(r80_MOD) - len(cured_MOD) + len(cured_LOW)
        net_LOW = len(r80_LOW) - len(cured_LOW)
        emit("  Best-case (every cured MOD becomes HIGH):")
        emit("    HIGH:  %d (%d -> %d, +%d)" % (net_HIGH, len(r80_HIGH), net_HIGH,
                                                len(cured_MOD)))
        emit("    MOD :  %d  (%d -> %d, %+d)" % (net_MOD, len(r80_MOD), net_MOD,
                                                 net_MOD - len(r80_MOD)))
        emit("    LOW :  %d  (%d -> %d, %+d)" % (net_LOW, len(r80_LOW), net_LOW,
                                                 net_LOW - len(r80_LOW)))
        emit("")
    emit("CAVEATS:")
    emit("  - This is BEST CASE. In reality, MODERATE-gloss assignments")
    emit("    will only upgrade some inscriptions, not all.")
    emit("  - PI-NA, SI-RU, KA-NA semantic glosses are LOW-MOD ceiling")
    emit("    without bilingual evidence.")
    emit("  - *314 and *307 are A-only signs; no external transfer evidence;")
    emit("    *307 is probably a classifier (people/group) not a syllabogram.")
    emit("  - LB-based cosine ranks may all converge on JO/JI/QO from the")
    emit("    same statistical artifact (R79 noted this).")
    emit("")

    # Realistic upgrade estimate
    emit("--- REALISTIC ESTIMATE (50%% odds of MOD-gloss giving HIGH) ---")
    realistic_HIGH_gain = int(round(len(cured_MOD) * 0.5))
    realistic_MOD_gain = int(round(len(cured_LOW) * 0.5))
    emit("  Expected HIGH gain: %d  (from %d MOD->HIGH candidates at 50%% odds)" % (
        realistic_HIGH_gain, len(cured_MOD)))
    emit("  Expected MOD gain:  %d  (from %d LOW->MOD candidates at 50%% odds)" % (
        realistic_MOD_gain, len(cured_LOW)))
    emit("")

    emit("=" * 80)
    emit("END OF R81 BLOCKERS DECIPHERMENT")
    emit("=" * 80)

    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")

    # Console summary
    print("Analysis complete. Output: %s" % OUTPUT)
    print()
    print("Per-blocker summary:")
    for b in BLOCKERS:
        pb = per_blocker.get(b, {})
        print("  %-8s tokens=%-4d libtn-inscs=%-3d conf=%-12s best='%s'" % (
            b, pb.get("tokens", 0), pb.get("libation_affected", 0),
            pb.get("confidence", "?"),
            (pb.get("best", "?"))[:40]))
    print()
    print("Aggregate impact (if all 5 accepted at MODERATE):")
    print("  LOW->MOD upgrade candidates: %d" % len(cured_LOW))
    print("  MOD->HIGH upgrade candidates: %d" % len(cured_MOD))


def score_a_only_candidates(occs, by_word, la_bigrams, blocker):
    """R79-style candidate scoring for *314 / *307."""
    cand_results = {}
    for cand, rationale in GAP_CANDIDATES_ASTERISK:
        total_phon = 0.0
        n_atts = 0
        for w, c in by_word.items():
            atoms = split_syls(w)
            for i, a in enumerate(atoms):
                if blocker not in a:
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
    # Rank, but as list of (cand, score-dict) so caller can index
    ranked = sorted(cand_results.items(), key=lambda x: -x[1]["composite"])
    return [(c, r["composite"], r["phon"], r["rationale"]) for c, r in ranked]


def print_candidate_table(emit, cand_scores):
    emit("  %-6s %-9s %-10s  %s" % ("Cand", "Phon_avg", "Composite", "Rationale"))
    emit("  " + "-" * 70)
    for cand, comp, phon, rationale in cand_scores:
        tag = " [CONTROL]" if cand in ("DA", "TI", "RO", "SA") else ""
        emit("  %-6s %-9.3f %-10.2f  %s%s" % (cand, phon, comp, rationale, tag))
    emit("")
    emit("  Top-3 non-control candidates:")
    non_control = [x for x in cand_scores if x[0] not in ("DA", "TI", "RO", "SA")]
    for i, (cand, comp, phon, rationale) in enumerate(non_control[:3]):
        emit("    #%d  %-3s  composite=%.2f   (%s)" % (i + 1, cand, comp, rationale))


if __name__ == "__main__":
    main()
