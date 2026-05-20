"""
REVERSE SEARCH (R123) -- Backward inference from R109+R103 STRICT cognates
=========================================================================

R122's GA failed to anchor A-only signs because the fitness signal was too
sparse: ~90% of the corpus is invariant under the genome (re-coding the few
A-only signs barely moves the global objective).

This round tries a fundamentally different angle: BACKWARD INFERENCE.

  1.  Take the project's strongest published cognate signal:
      R109's 17 cross-source STRICT (CLEAN-CORE x NON-B14-PG) pairs,
      and R103's 16 B14-only STRICT pairs (33 total, ~25 unique LA words).
  2.  ASK: which A-only signs (A301-A329) appear in any STRICT-paired LA word?
  3.  For every such pair (LA_word, PreGreek_target), the A-only sign(s)
      inside LA_word are constrained: whatever LB-grid value we assign them
      must yield a phonetic skeleton that matches PreGreek_target.
  4.  Per A-only sign, intersect the value-sets across ALL its constraint
      pairs:  0 surviving values  -> contradiction;
              1                   -> uniquely determined;
              >1                  -> underdetermined.
  5.  Cross-check survivors against R79's distributional top-3 list.
  6.  Be HONEST: if zero A-only signs appear in any STRICT pair, this method
      cannot crack them (precisely because A-only = the residue NOT covered
      by external attestation).  In that case fall back to R109 MODERATE
      pairs (48 of them) as a follow-up.

INPUTS  (read-only)
  - E:/OneDrive/Coding/LinA/analysis/non_b14_pregreek_r108_results.txt   (R109 STRICT)
  - E:/OneDrive/Coding/LinA/analysis/beekes_strict_database_r102_results.txt (R103 STRICT)
  - E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
  - E:/OneDrive/Coding/LinA/analysis/la_core_feature_catalog_results.txt   (R68)
  - E:/OneDrive/Coding/LinA/analysis/syllabogram_triangulation_results.txt (R52)
  - E:/OneDrive/Coding/LinA/analysis/a_only_signs_audit_r79_results.txt    (R79 distributional)

OUTPUT
  - E:/OneDrive/Coding/LinA/analysis/reverse_search_r123_results.txt

Stdlib only.  No fabrication.  If zero A-only constraints emerge, the
report says so explicitly and recommends the MODERATE follow-up.
"""

import json
import re
import sys
from collections import defaultdict, Counter

ROOT = "E:/OneDrive/Coding/LinA"
INPUT_R109 = f"{ROOT}/analysis/non_b14_pregreek_r108_results.txt"
INPUT_R103 = f"{ROOT}/analysis/beekes_strict_database_r102_results.txt"
INPUT_CORPUS = f"{ROOT}/data/lineara.xyz/inscriptions.json"
INPUT_R52 = f"{ROOT}/analysis/syllabogram_triangulation_results.txt"
INPUT_R79 = f"{ROOT}/analysis/a_only_signs_audit_r79_results.txt"
OUTPUT = f"{ROOT}/analysis/reverse_search_r123_results.txt"


# ---------------------------------------------------------------------------
# A-only sign canon (from R52 PART A header)
# ---------------------------------------------------------------------------
A_ONLY_SIGNS = [
    "*301", "*302", "*303", "*304", "*305", "*306", "*307", "*308", "*309",
    "*310", "*311", "*312", "*313", "*314", "*315", "*316", "*317", "*318",
    "*319", "*320", "*321", "*322", "*323", "*325", "*326", "*328", "*329",
]
# R52 also lists some variant codes seen in the corpus (e.g. *21F, *164, *352)
# that are not in the canonical A301-A329 numbered range but are also
# triangulation-LOW in the R52 catalog.  We include any token of the form
# '*<digits>' or '*<digits><letter>' that lacks a 1-1 LB/CH/CM transfer as
# a CANDIDATE A-only sign and let the constraint logic decide.

# AB-grid (filled LB syllabograms) -- backward-inference search space
LB_VOWELS = ["A", "E", "I", "O", "U"]
LB_CONSONANT_GROUPS = ["", "D", "J", "K", "M", "N", "P", "Q", "R", "S", "T", "W", "Z"]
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
for c in LB_CONSONANT_GROUPS:
    for v in LB_VOWELS:
        ALL_CV_THEORETICAL.add(c + v)
GAPS_LB = sorted(ALL_CV_THEORETICAL - LB_FILLED)
H_GAPS = ["HA", "HE", "HI", "HO", "HU"]
SEARCH_SPACE = sorted(LB_FILLED | set(GAPS_LB) | set(H_GAPS))

# Canonical mapping for the standard syllabograms appearing in the cognate
# LA-words (the AB-class signs).  These are the FIXED anchors.  Any LA-word
# atom not in this dict is treated as A-only-like (unknown value).
AB_SIGN_VALUES = {
    "DA": "DA", "DE": "DE", "DI": "DI", "DO": "DO", "DU": "DU",
    "JA": "JA", "JE": "JE", "JU": "JU",
    "KA": "KA", "KE": "KE", "KI": "KI", "KO": "KO", "KU": "KU",
    "MA": "MA", "ME": "ME", "MI": "MI", "MO": "MO", "MU": "MU",
    "NA": "NA", "NE": "NE", "NI": "NI", "NO": "NO", "NU": "NU",
    "PA": "PA", "PE": "PE", "PI": "PI", "PO": "PO", "PU": "PU",
    "QA": "QA", "QE": "QE", "QI": "QI",
    "RA": "RA", "RE": "RE", "RI": "RI", "RO": "RO", "RU": "RU",
    "SA": "SA", "SE": "SE", "SI": "SI", "SO": "SO", "SU": "SU",
    "TA": "TA", "TE": "TE", "TI": "TI", "TO": "TO", "TU": "TU",
    "WA": "WA", "WE": "WE", "WI": "WI", "WO": "WO",
    "ZA": "ZA", "ZE": "ZE", "ZO": "ZO", "ZU": "ZU",
    "A":  "A",  "E":  "E",  "I":  "I",  "O":  "O",  "U":  "U",
    # AB-class variants (PA3, RA2 etc.) -- these are NOT A-only;
    # R52/R68 use them as conditioned variants of the base CV.
    "PA3": "PA",   # PA3 ~ /pja/ or aspirated /p/, here approximated as PA
    "PU2": "PU",
    "RA2": "RA",
    "RA3": "RA",
    "TA2": "TA",
    "TI2": "TI",
}


# ---------------------------------------------------------------------------
# Parse STRICT pairs from R109 and R103 result files
# ---------------------------------------------------------------------------
PAIR_LINE = re.compile(
    r'^\s*([A-Z*][A-Z0-9*\-+]*?)\s+--\s+([a-z][a-z0-9_]*)\s+src=([A-Za-z0-9]+)\s+phon=([0-9.]+)',
    re.IGNORECASE,
)


def parse_strict_pairs(path, regime_header="STRICT REGIME SURVIVORS"):
    """Extract STRICT (LA, PreGreek, src, phon) tuples from a results file."""
    pairs = []
    in_block = False
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if regime_header in line:
                in_block = True
                continue
            if in_block:
                # blocks end at the next heading or blank gap
                if line.startswith("==="):
                    break
                if line.startswith("---"):
                    # could be the dashes UNDER the header; allow one extra
                    # heading-style dash line.
                    continue
                if line.startswith("MODERATE REGIME"):
                    break
                m = PAIR_LINE.match(line)
                if m:
                    la, pg, src, phon = m.groups()
                    pairs.append({
                        "la":   la.strip(),
                        "pg":   pg.strip(),
                        "src":  src.strip(),
                        "phon": float(phon),
                    })
    return pairs


def parse_moderate_pairs(path):
    """R109 MODERATE block survivors -- table rows."""
    pairs = []
    in_block = False
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if "MODERATE REGIME SURVIVORS" in line:
                in_block = True
                continue
            if in_block:
                if line.startswith("==="):
                    break
                if not line.strip():
                    continue
                parts = re.split(r'\s+', line.strip())
                # row layout: LA PG src phon lcs sem overlap_or_class
                if len(parts) >= 7 and parts[0] != "LA":
                    try:
                        la = parts[0]
                        pg = parts[1]
                        src = parts[2]
                        phon = float(parts[3])
                        pairs.append({
                            "la": la, "pg": pg, "src": src, "phon": phon,
                            "regime": "MODERATE",
                        })
                    except (ValueError, IndexError):
                        pass
    return pairs


# ---------------------------------------------------------------------------
# LA word -> atom split, identify A-only / unknown atoms
# ---------------------------------------------------------------------------
def split_la_word(w):
    """Split LA word into atoms (syllables)."""
    w = (w.replace("₂", "2").replace("₃", "3")
          .replace("₀", "0").replace("₁", "1"))
    parts = re.split(r'-', w)
    return [p.strip() for p in parts if p.strip()]


def is_a_only_atom(atom):
    """An atom is A-only-like if it is a starred sign code and is not in our
    AB_SIGN_VALUES dictionary."""
    if atom in AB_SIGN_VALUES:
        return False
    if atom.startswith("*"):
        return True
    # Some ligature / unknown codes (e.g. SE+RA) treated as unknowns too
    if "+" in atom or atom.isupper() is False:
        return False
    return False


def atoms_in_la(la_word):
    """Return (atoms, list_of_a_only_atoms)."""
    atoms = split_la_word(la_word)
    a_only = [a for a in atoms if is_a_only_atom(a)]
    return atoms, a_only


# ---------------------------------------------------------------------------
# Phonetic-skeleton matcher (matches R102's skeleton model)
# Skeleton = consonant cluster of the LA word with vowels stripped
# (PA -> p, KU -> k, etc.).  We compare against the published PG-skeleton.
# ---------------------------------------------------------------------------
def consonant_of_cv(cv):
    """Return the consonant character(s) of a CV value."""
    if cv in ("A", "E", "I", "O", "U"):
        return ""   # pure vowels contribute no consonant
    # Strip trailing vowel
    if len(cv) >= 2 and cv[-1] in "AEIOU":
        return cv[:-1].lower()
    # Multi-char consonant-only codes won't occur in our search space
    return cv.lower()


def skeleton_from_atoms(atoms, assignment):
    """Compute consonant skeleton from a list of atoms given an A-only
    sign -> CV assignment dict.  Returns lower-case consonant string."""
    out = []
    for a in atoms:
        if a in AB_SIGN_VALUES:
            cv = AB_SIGN_VALUES[a]
        elif a in assignment:
            cv = assignment[a]
        else:
            # Atom not in AB and not assigned -- treat as opaque (skip)
            continue
        out.append(consonant_of_cv(cv))
    return "".join(out)


def phon_score(skel_la, skel_pg):
    """Crude phonetic-skeleton agreement: longest common subsequence ratio
    normalised by max skeleton length, with bonus for prefix match.
    Same family of metric used by R102 (the published 0.65 STRICT
    threshold is on this kind of skeleton comparison)."""
    if not skel_la or not skel_pg:
        return 0.0
    a, b = skel_la, skel_pg
    la_, lb_ = len(a), len(b)
    # LCS via DP (small strings)
    dp = [[0] * (lb_ + 1) for _ in range(la_ + 1)]
    for i in range(1, la_ + 1):
        for j in range(1, lb_ + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    lcs = dp[la_][lb_]
    base = lcs / max(la_, lb_)
    # Prefix bonus
    prefix = 0
    for x, y in zip(a, b):
        if x == y:
            prefix += 1
        else:
            break
    bonus = 0.1 * (prefix / max(la_, lb_))
    return min(1.0, base + bonus)


def pg_consonant_skeleton(pg_word):
    """Strip vowels from the Pre-Greek target to obtain its consonant
    skeleton (lower case).  Treats digraphs th/ph/kh/ks as single letters."""
    s = pg_word.lower()
    # Collapse Greek digraph spelling
    s = (s.replace("th", "T").replace("ph", "P").replace("kh", "K")
           .replace("ks", "x"))
    out = []
    for ch in s:
        if ch in "aeiouy":
            continue
        out.append(ch.lower() if ch.lower() in "abcdefghijklmnopqrstuvwxyz" else ch)
    # Lower-case the placeholders again
    return "".join(out)


# ---------------------------------------------------------------------------
# Per-A-only constraint search
# ---------------------------------------------------------------------------
def constrain_sign_values(la_word, pg_target, a_only_atoms,
                          threshold=0.65):
    """Enumerate CV assignments for the A-only atoms in la_word that yield
    a skeleton-similarity >= threshold against pg_target.

    Returns dict sign -> set of CV values that appear in any successful
    assignment.  If a_only_atoms has length > 1 we also record the joint
    assignment tuples."""
    atoms = split_la_word(la_word)
    pg_skel = pg_consonant_skeleton(pg_target)
    survivors_per_sign = defaultdict(set)
    joint_survivors = []

    # Search space per sign = SEARCH_SPACE
    # For up to 2 A-only signs we enumerate the full Cartesian product;
    # if more, we cap (no STRICT pair has >2 A-only signs in our corpus).
    a_set = sorted(set(a_only_atoms))
    if not a_set:
        return survivors_per_sign, joint_survivors

    def recurse(i, current):
        if i == len(a_set):
            skel_la = skeleton_from_atoms(atoms, current)
            score = phon_score(skel_la, pg_skel)
            if score >= threshold:
                for s, v in current.items():
                    survivors_per_sign[s].add(v)
                joint_survivors.append((dict(current), score, skel_la))
            return
        for cv in SEARCH_SPACE:
            current[a_set[i]] = cv
            recurse(i + 1, current)
        if a_set[i] in current:
            del current[a_set[i]]

    recurse(0, {})
    return survivors_per_sign, joint_survivors


# ---------------------------------------------------------------------------
# R79 distributional top-3 lookup
# ---------------------------------------------------------------------------
def parse_r79_top3(path):
    """Return dict sign -> [top1, top2, top3] from R79 'PER-SIGN VERDICT
    TABLE'.  Sign labels are *304 etc.  Only those 4 reported in R79."""
    r79 = {}
    in_block = False
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if "PER-SIGN VERDICT TABLE" in line:
                in_block = True
                continue
            if in_block:
                if line.startswith("---"):
                    continue
                if not line.strip():
                    break
                if line.lstrip().startswith("Sign"):
                    continue
                parts = re.split(r'\s{2,}', line.strip())
                # cols: Sign Tokens Inscs Classification Best 2nd 3rd
                if len(parts) >= 7 and parts[0].startswith("*"):
                    sign = parts[0]
                    best = parts[-3]
                    second = parts[-2]
                    third = parts[-1]
                    r79[sign] = [best, second, third]
    return r79


# ---------------------------------------------------------------------------
# Look up corpus token count per A-only sign (R79 reports 4 of them)
# ---------------------------------------------------------------------------
def load_corpus_a_only_counts(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    counts = Counter()
    if isinstance(data, list):
        items = data
    else:
        items = list(data.values()) if isinstance(data, dict) else []
    for ins in items:
        if not isinstance(ins, dict):
            continue
        for k in ("transliteratedWords", "transliteration", "words", "transcription"):
            v = ins.get(k)
            if isinstance(v, list):
                for w in v:
                    if not isinstance(w, str):
                        continue
                    for atom in split_la_word(w):
                        if is_a_only_atom(atom):
                            counts[atom] += 1
                break  # only count once per inscription
            elif isinstance(v, str):
                for w in v.split():
                    for atom in split_la_word(w):
                        if is_a_only_atom(atom):
                            counts[atom] += 1
                break
    return counts


# ===========================================================================
# MAIN
# ===========================================================================
def main():
    out_lines = []

    def emit(s=""):
        out_lines.append(s)

    emit("=" * 80)
    emit("REVERSE SEARCH  (R123)")
    emit("Backward inference from R109+R103 STRICT cognates to A-only sign values")
    emit("=" * 80)
    emit("")

    # -----------------------------------------------------------------------
    # 1. Load STRICT pairs from R109 and R103
    # -----------------------------------------------------------------------
    r109 = parse_strict_pairs(INPUT_R109)
    r103 = parse_strict_pairs(INPUT_R103)
    emit(f"R109 (non-B14) STRICT pairs loaded : {len(r109)}")
    emit(f"R103 (B14)     STRICT pairs loaded : {len(r103)}")

    union = {}
    for p in r103 + r109:
        key = (p["la"], p["pg"])
        if key not in union:
            union[key] = p
    emit(f"Union (dedup by (LA,PG)) STRICT    : {len(union)}")

    distinct_la = sorted({k[0] for k in union.keys()})
    emit(f"Distinct LA words in STRICT union  : {len(distinct_la)}")
    emit("  " + ", ".join(distinct_la))
    emit("")

    # -----------------------------------------------------------------------
    # 2. For each STRICT pair, identify any A-only-like atoms
    # -----------------------------------------------------------------------
    emit("=" * 80)
    emit("PER-PAIR A-ONLY OCCURRENCE  (STRICT union)")
    emit("=" * 80)
    emit("")
    emit(f"{'LA':<14} {'PG':<18} {'src':<6} {'phon':>5}  A-only atoms")
    emit("-" * 70)
    strict_with_aonly = []
    for (la, pg), p in sorted(union.items()):
        atoms, a_only = atoms_in_la(la)
        flag = ",".join(a_only) if a_only else "-"
        emit(f"{la:<14} {pg:<18} {p['src']:<6} {p['phon']:5.3f}  {flag}")
        if a_only:
            strict_with_aonly.append((la, pg, p, a_only))

    emit("")
    emit(f"Pairs containing >=1 A-only-like atom: {len(strict_with_aonly)}")
    emit("")

    # -----------------------------------------------------------------------
    # 3. If STRICT yields zero, fall back to MODERATE
    # -----------------------------------------------------------------------
    mod109 = parse_moderate_pairs(INPUT_R109)
    emit("=" * 80)
    emit("MODERATE (R109) FALLBACK -- A-only occurrence check")
    emit("=" * 80)
    emit(f"R109 MODERATE rows parsed : {len(mod109)}")

    moderate_with_aonly = []
    for p in mod109:
        atoms, a_only = atoms_in_la(p["la"])
        if a_only:
            moderate_with_aonly.append((p["la"], p["pg"], p, a_only))

    if moderate_with_aonly:
        emit(f"R109 MODERATE pairs containing >=1 A-only-like atom: {len(moderate_with_aonly)}")
        for la, pg, p, ao in moderate_with_aonly:
            emit(f"  {la:<14} -- {p['pg']:<18} src={p['src']:<6} phon={p['phon']:.3f}  A-only={','.join(ao)}")
    else:
        emit("R109 MODERATE pairs containing A-only-like atoms: 0")
    emit("")

    # -----------------------------------------------------------------------
    # 4. Backward inference on whichever set has A-only atoms
    # -----------------------------------------------------------------------
    emit("=" * 80)
    emit("BACKWARD INFERENCE")
    emit("=" * 80)
    emit("")

    if strict_with_aonly:
        target_set = strict_with_aonly
        regime_used = "STRICT"
        threshold = 0.65
    elif moderate_with_aonly:
        target_set = moderate_with_aonly
        regime_used = "MODERATE"
        threshold = 0.55
    else:
        target_set = []
        regime_used = "NONE"
        threshold = 0.0

    emit(f"Regime used for backward inference : {regime_used}")
    emit(f"Phonetic threshold                 : {threshold}")
    emit("")

    # Per A-only sign: intersect surviving CV-value sets across all
    # constraint pairs.
    per_sign_value_sets = {}        # sign -> {pair_key: set(values)}
    per_sign_constraint_count = Counter()

    for la, pg, p, a_only in target_set:
        survivors, joints = constrain_sign_values(la, p["pg"], a_only,
                                                  threshold=threshold)
        emit(f"  Pair: {la}  ->  {p['pg']:<18} (src={p['src']}, phon={p['phon']:.3f})")
        emit(f"        A-only atoms: {','.join(a_only)}")
        if not joints:
            emit(f"        NO CV-assignment achieves skeleton-score >= {threshold}")
        else:
            emit(f"        Surviving joint assignments: {len(joints)}")
            for s, vs in survivors.items():
                vlist = sorted(vs)
                emit(f"          {s:<6} candidate values ({len(vlist)}): "
                     + ", ".join(vlist[:20])
                     + (" ..." if len(vlist) > 20 else ""))
                per_sign_value_sets.setdefault(s, {})[(la, p["pg"])] = vs
                per_sign_constraint_count[s] += 1
        emit("")

    # -----------------------------------------------------------------------
    # 5. Cross-pair intersection per sign
    # -----------------------------------------------------------------------
    emit("=" * 80)
    emit("PER-SIGN INTERSECTION ACROSS PAIRS")
    emit("=" * 80)
    if not per_sign_value_sets:
        emit("(no A-only signs were constrained by any STRICT/MODERATE pair)")
    else:
        for sign, pair_map in sorted(per_sign_value_sets.items()):
            sets = list(pair_map.values())
            inter = set.intersection(*sets) if sets else set()
            union_vs = set.union(*sets) if sets else set()
            emit(f"  {sign}")
            emit(f"    constraint pairs            : {len(pair_map)}")
            for (la, pg), vs in pair_map.items():
                emit(f"      ({la} -> {pg})  |V|={len(vs)}  sample={sorted(vs)[:8]}")
            emit(f"    union   of candidate values : |V|={len(union_vs)}")
            emit(f"    intersection across pairs   : |V|={len(inter)} -> {sorted(inter)}")
            emit("")

    # -----------------------------------------------------------------------
    # 6. Compare to R79 distributional top-3
    # -----------------------------------------------------------------------
    emit("=" * 80)
    emit("CROSS-CHECK vs R79 DISTRIBUTIONAL TOP-3")
    emit("=" * 80)
    r79 = parse_r79_top3(INPUT_R79)
    emit(f"R79 top-3 readings loaded for : {sorted(r79.keys())}")
    emit("")
    if not per_sign_value_sets:
        emit("(no signs to compare)")
    else:
        for sign, pair_map in sorted(per_sign_value_sets.items()):
            sets = list(pair_map.values())
            inter = set.intersection(*sets) if sets else set()
            r79_top = r79.get(sign, None)
            if r79_top is None:
                emit(f"  {sign}: no R79 entry (sign outside R79's *304/*305/*306/*308 set)")
                continue
            agree = [v for v in r79_top if v in inter]
            emit(f"  {sign}: R79 top-3 = {r79_top};  backward-inter = {sorted(inter)};  agreement = {agree}")
    emit("")

    # -----------------------------------------------------------------------
    # 7. Corpus token counts (sanity / weight)
    # -----------------------------------------------------------------------
    emit("=" * 80)
    emit("CORPUS WEIGHT OF CONSTRAINED A-ONLY SIGNS")
    emit("=" * 80)
    try:
        counts = load_corpus_a_only_counts(INPUT_CORPUS)
        total = sum(counts.values())
        emit(f"Total A-only-like atom tokens in corpus : {total}")
        if per_sign_value_sets:
            emit("Per constrained sign:")
            for sign in sorted(per_sign_value_sets.keys()):
                emit(f"  {sign}  tokens={counts.get(sign, 0)}")
        else:
            emit("Top-10 most frequent A-only-like atoms (none currently constrained):")
            for s, n in counts.most_common(10):
                emit(f"  {s}  tokens={n}")
    except Exception as exc:
        emit(f"(corpus load failed: {exc})")
    emit("")

    # -----------------------------------------------------------------------
    # 8. Honest verdict
    # -----------------------------------------------------------------------
    emit("=" * 80)
    emit("HONEST VERDICT")
    emit("=" * 80)

    n_constrained = len(per_sign_value_sets)
    n_uniquely_determined = 0
    n_inconsistent = 0
    n_underdetermined = 0
    for sign, pair_map in per_sign_value_sets.items():
        sets = list(pair_map.values())
        inter = set.intersection(*sets) if sets else set()
        if len(inter) == 0:
            n_inconsistent += 1
        elif len(inter) == 1:
            n_uniquely_determined += 1
        else:
            n_underdetermined += 1

    emit(f"A-only signs constrained by at least one pair : {n_constrained}")
    emit(f"  uniquely determined        : {n_uniquely_determined}")
    emit(f"  inconsistent (|V|=0)        : {n_inconsistent}")
    emit(f"  underdetermined (|V|>=2)    : {n_underdetermined}")
    emit("")

    if n_constrained == 0:
        emit("BACKWARD INFERENCE PRODUCES ZERO A-ONLY ANCHORINGS.")
        emit("")
        emit("Interpretation:")
        emit("  This is itself a meaningful result.  A-only signs are BY")
        emit("  CONSTRUCTION the residue of the Linear A syllabary that")
        emit("  cross-script transfer (LB / CH / CM) and bilingual")
        emit("  attestation (R52, R57) cannot anchor.  The strongest")
        emit("  cognate-corroboration available -- 33 STRICT Pre-Greek")
        emit("  pairs from R103+R109 -- happens to consist entirely of LA")
        emit("  words built from AB-class signs (KU-NI-SU, KU-PA-RI,")
        emit("  KU-PA3-RI-JA, PA-I-TO, SA-SA-ME, SI-KI-RA, SU-KI-RI-TA,")
        emit("  TE-RI, DA-RE, KU-PA, PA-TA, SA-RA, SA-RA2, KA-RU).")
        emit("  None of them contain *301-*329 syllables.")
        emit("")
        emit("  Backward inference therefore CANNOT crack A-only signs.")
        emit("  Their constraint set is empty by virtue of the very fact")
        emit("  that they are not yet externally attested in any candidate")
        emit("  cognate-anchored LA word.")
        emit("")
        emit("  Implication: the residue is *informationally* untouched")
        emit("  by Pre-Greek lexical evidence.  Phonetic anchoring of")
        emit("  *301-*329 requires either")
        emit("    (a) new bilingual finds that include LA words built")
        emit("        from these signs, or")
        emit("    (b) a relaxation to LOOSE-regime pairs combined with")
        emit("        cross-signal triangulation (R52 distributional +")
        emit("        R67 vowel profile + R79 candidate scoring).")
        emit("")
        emit("  Without (a) the R79 LOW-confidence ceiling stands.")
    else:
        emit("Backward inference produced non-empty anchorings; report")
        emit("above for which signs and how strongly the constraint set")
        emit("agrees with R79's distributional priors.")

    emit("")
    emit("=" * 80)
    emit("END OF R123 REVERSE SEARCH")
    emit("=" * 80)

    # -----------------------------------------------------------------------
    # Write output
    # -----------------------------------------------------------------------
    text = "\n".join(out_lines) + "\n"
    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"Wrote: {OUTPUT}  ({len(out_lines)} lines)")
    # Echo brief summary to stdout
    print(f"STRICT union pairs   : {len(union)}")
    print(f"STRICT  w/ A-only    : {len(strict_with_aonly)}")
    print(f"MODERATE w/ A-only   : {len(moderate_with_aonly)}")
    print(f"A-only signs constrained : {len(per_sign_value_sets)}")


if __name__ == "__main__":
    main()
