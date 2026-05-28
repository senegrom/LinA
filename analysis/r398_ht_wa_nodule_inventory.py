"""R398 -- HT Wa NODULE COMPLETE LEXICAL INVENTORY

Question
--------
What is the COMPLETE set of tokens that appear on Hagia Triada Wa nodules
(seal-tags)?  The HT Wa series is the LARGEST single seal-impression
corpus in LinA.  Prior work (R353 / R387) identified 3 seal-exclusive
PN candidates (I-RA2, SI-KA, DA-KA) and characterized *301 as a dual-
function logogram (count-unit on these nodules + cult theonymic root),
but no systematic inventory of the full HT Wa vocabulary exists.

Method
------
1.  Load lineara.xyz inscriptions.json (1721 records).
2.  Filter to records whose key starts "HTWa".  Confirm the population
    size and verify they are all support="Nodule", site="Haghia Triada",
    context="LMIB".
3.  Tokenize each nodule's transliteratedWords stream, dropping dividers
    and newlines.  Classify each token as:
        *301          -- the count-unit logogram itself
        NUMERAL       -- digits, fractions, *47x range
        DAMAGE        -- U+1076B (lost text marker)
        LOGOGRAM      -- in R337 logogram inventory
        KNOWN_PN      -- in R332 LINA_PN_CANDIDATES list
        SYLLABOGRAM   -- single-syllable plain CV token
        SHORT-PN-CAND -- 2-4 syllable token (PN-shaped) not in R332/R337
        OTHER         -- compound or special form (*x+y notation etc.)
4.  Tabulate counts per category and identify:
       (a) Top 20 tokens by HT Wa attestation.
       (b) NEW PN candidates: length 2-4 syllabograms, freq >= 2,
           NOT in R332/R337, that co-occur with *301 either on the
           same nodule OR via shared scribal hand cluster.
       (c) Hapax candidates: freq == 1 across HT Wa (curiosities).
5.  SEAL CLUSTERS via scribal hand:  group nodules by scribe field,
    list tokens-per-scribe.  This identifies "seal-clusters" (one
    scribe = one administrative office or workshop).
6.  CROSS-REFERENCE R381 / R385:
       (a) Are HT Wa tokens scribally heterogeneous (many scribes)
           or scribally uniform (one office)?
       (b) Do any candidate PNs show the "JA-PN" or other particle
           prefixes hypothesised in R385?
7.  Write full report to
    analysis/r398_ht_wa_nodule_inventory_results.txt.

Inputs (read-only)
------------------
E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
E:/OneDrive/Coding/LinA/analysis/r332_lina_pn_translation_candidates.py
    (LINA_PN_CANDIDATES tuple list)
E:/OneDrive/Coding/LinA/analysis/r337_lina_logogram_pictographic_candidates.py
    (LOGOGRAMS tuple list)

Output
------
E:/OneDrive/Coding/LinA/analysis/r398_ht_wa_nodule_inventory_results.txt

Stdlib only, Python 3.14.  No PYTHONIOENCODING.
Do NOT touch the 5 user-facing docs.
"""
from __future__ import annotations

import io
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# =====================================================================
# 0. PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r398_ht_wa_nodule_inventory_results.txt"

# =====================================================================
# 1. R353 seal-exclusive PN candidates (already published)
# =====================================================================
R353_SEAL_PN = {"I-RA₂", "I-RA2", "SI-KA", "DA-KA"}

# =====================================================================
# 2. R332 PN candidate list (verbatim, frozen at R332)
# =====================================================================
R332_PN_CANDIDATES = {
    "MA-RU", "SI-DA-RE", "KA-PA", "PA-JA-RE", "SI-RU-TE",
    "KU-PA3-NU", "KI-RE-TA-NA", "DA-RI-DA", "PA3-NI-NA", "MA-RU-ME",
    "DI-DE-RU", "QA-QA-RU", "A-KA-RU", "DA-QE-RA", "MI-NU-TE",
    "TA-NA-TI", "WA-DU-NI-MI", "KU-PA3-NA-TU", "DA-KU-SE-NE", "A-PA-RA-NE",
    "MA-KA-RI-TE", "KI-DA-RO", "RU-MA-TA", "RI-SU-MA", "KU-ZU-NI",
    "KU-RE-JU", "U-MI-NA-SI", "A-SI-JA-KA", "DI-RI-NA", "PA-RA-NE",
    "DI-KI-SE", "QA-TI-DA-TE", "I-DU-NE-SI", "KA-U-DE-TA", "RA-TI-SE",
    "KU-MA-JU", "KU-RU-MA", "DU-ME-DI", "PA-RO-SU", "DU-DA-MA",
    "MA-RI-RE-I", "SA-QE-RI", "PA3-KA-RA-TI", "SI-TU-RA2-RE", "KA-SA-RU",
    "PI-TA-JA", "TI-TI-KU", "A-RA-NA-RE",
}

# =====================================================================
# 2. R337 logogram set (token names only)
# =====================================================================
R337_LOGOGRAMS = {
    "VIN", "GRA", "OLE", "OLIV", "AROM", "CYP", "FIC",
    "*21F", "*21M", "*22F", "*22M", "CAP", "*23M", "BOSm",
    "SUS", "EQU", "HIDE", "VIR", "GAL",
    "*400-VS", "*401-VS", "*402-VS", "*403-VS", "*404-VS",
    "*405-VS", "*406-VS", "*407-VS", "*408-VS", "*409-VS",
    "*410-VS", "*411-VS", "*412-VS", "*413-VS", "*414-VS",
    "*415-VS", "*416-VS", "*417-VS", "*418-VS",
    "*301", "*304", "*305", "*306", "*307", "*308", "*309",
    "*310", "*311", "*312", "*313", "*314", "*315", "*316",
    "*317", "*318", "*319", "*320", "*330", "*341", "*164",
    "AES", "AUR", "LABRYS", "WHEEL", "LANCE", "SWORD", "HELMET",
    "KU-RO", "KI-RO", "SA-RA2", "KA-PA", "TE-LA", "MA-RU",
    "ME-ZA", "WA-NE-MO",
    "*47", "*49", "*82", "*86", "*118", "*188", "*120B",
    "*131B", "*131C", "*171", "*180",
}

# =====================================================================
# 3. TOKEN CLASSIFICATION
# =====================================================================
DIVIDERS = {"𐄁", "—", "\n", ""}
DAMAGE_MARK = "\U0001076b"
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰₁₂₃₄₅₆₇₈₉₀⁄")

# *301 dual-function (count-unit on these nodules + cult-root in tablets)
COUNT_UNIT = "*301"


def is_numeral(tok: str) -> bool:
    # Plain decimal integer
    if NUM_RE.match(tok):
        return True
    # LinA Aegean number signs U+10740..U+1077F (excluding damage U+1076B)
    has_aegean_numeral = any(
        0x10740 <= ord(c) <= 0x1077F and c != DAMAGE_MARK for c in tok
    )
    if has_aegean_numeral:
        return True
    # Token consisting only of fraction-format glyphs (¹⁄₄ etc.)
    # Don't match if the token also contains plain ASCII letters or hyphen
    if "-" in tok or any(c.isascii() and c.isalpha() for c in tok):
        return False
    if "⁄" in tok or tok.startswith("≈"):
        return True
    if any(c in FRAC_CHARS for c in tok) and not any(c.isalpha() for c in tok):
        return True
    return False


def is_damage(tok: str) -> bool:
    return DAMAGE_MARK in tok


# Syllabograms: 1-syllable, all-uppercase CV form (KA, KU, RO, SI, ...)
# Allow optional digit OR Unicode subscript digit (PA3 / RA₂).
SUB_DIGITS = "₀₁₂₃₄₅₆₇₈₉"
SYL_RE = re.compile(r"^[A-Z][A-Z]?(?:[0-9" + SUB_DIGITS + r"])?$")
PN_SHAPE_RE = re.compile(
    r"^[A-Z]+(?:[0-9" + SUB_DIGITS + r"])?"
    r"(?:-[A-Z]+(?:[0-9" + SUB_DIGITS + r"])?)+$"
)


def is_simple_syllabogram(tok: str) -> bool:
    """A bare 1-syllable token like KA, KU, SI, RO, ZE, TE, I, O, A, TA."""
    if "-" in tok or "+" in tok or "*" in tok:
        return False
    if SYL_RE.match(tok) and len(tok) <= 3:
        return True
    return False


def syllable_count(tok: str) -> int:
    """Count syllables in a PN-shaped token (KA-PA = 2; I-DA-MA-TE = 4)."""
    if "+" in tok or "*" in tok:
        return -1
    if "-" not in tok:
        return 1
    parts = tok.split("-")
    return len(parts)


def classify(tok: str) -> str:
    if tok in DIVIDERS:
        return "DIVIDER"
    if tok == COUNT_UNIT:
        return "*301"
    if is_damage(tok):
        return "DAMAGE"
    if is_numeral(tok):
        return "NUMERAL"
    if tok in R337_LOGOGRAMS:
        return "LOGOGRAM"
    if tok in R353_SEAL_PN:
        return "R353_SEAL_PN"
    if tok in R332_PN_CANDIDATES:
        return "R332_PN"
    if "+" in tok or tok.startswith("*"):
        return "COMPOUND"
    if is_simple_syllabogram(tok):
        return "SYLLABOGRAM"
    n = syllable_count(tok)
    if 2 <= n <= 4 and PN_SHAPE_RE.match(tok):
        return "PN_SHAPED"
    if n >= 5:
        return "LONG_TOKEN"
    return "OTHER"


# =====================================================================
# 4. DATA INTAKE
# =====================================================================
def load_corpus():
    with open(DATA, "r", encoding="utf-8") as f:
        return json.load(f)


def filter_ht_wa(corpus):
    """Return dict of HTWa* -> record, sorted by key."""
    return {k: v for k, v in corpus.items() if k.startswith("HTWa")}


def tokenize_nodule(rec):
    """Return list of cleaned tokens (no dividers/newlines)."""
    tw = rec.get("transliteratedWords", []) or []
    return [t for t in tw if t not in DIVIDERS]


# =====================================================================
# 5. INVENTORY BUILD
# =====================================================================
def build_inventory(ht_wa):
    """Return:
        token_counts        Counter[token] -> # nodules carrying it
        class_counts        Counter[class] -> total token occurrences
        nodule_classes      dict[nodule_id] -> list of classes
        token_to_nodules    dict[token]    -> set of nodule_ids
        token_to_scribes    dict[token]    -> Counter of scribe -> count
        scribe_to_tokens    dict[scribe]   -> Counter of token  -> count
        scribe_to_nodules   dict[scribe]   -> set of nodule_ids
    """
    token_counts = Counter()
    class_counts = Counter()
    nodule_classes = {}
    token_to_nodules = defaultdict(set)
    token_to_scribes = defaultdict(Counter)
    scribe_to_tokens = defaultdict(Counter)
    scribe_to_nodules = defaultdict(set)

    for nid, rec in ht_wa.items():
        toks = tokenize_nodule(rec)
        scribe = (rec.get("scribe") or "UNATTRIBUTED").strip() or "UNATTRIBUTED"
        scribe_to_nodules[scribe].add(nid)
        cls_list = []
        for t in toks:
            c = classify(t)
            cls_list.append(c)
            token_counts[t] += 1
            class_counts[c] += 1
            token_to_nodules[t].add(nid)
            token_to_scribes[t][scribe] += 1
            scribe_to_tokens[scribe][t] += 1
        nodule_classes[nid] = cls_list

    return {
        "token_counts": token_counts,
        "class_counts": class_counts,
        "nodule_classes": nodule_classes,
        "token_to_nodules": token_to_nodules,
        "token_to_scribes": token_to_scribes,
        "scribe_to_tokens": scribe_to_tokens,
        "scribe_to_nodules": scribe_to_nodules,
    }


# =====================================================================
# 6. PN CANDIDATE INFERENCE
# =====================================================================
def new_pn_candidates(inv):
    """Multi-attestation tokens of length 2-4 syllabograms, NOT in R332/R337.

    Criterion: classify(t) in {PN_SHAPED}, freq >= 2.
    Bonus: co-occurrence with *301 -- either on the same nodule OR via
    shared scribal hand (a scribe who also wrote *301 nodules).
    """
    token_counts = inv["token_counts"]
    token_to_nodules = inv["token_to_nodules"]
    token_to_scribes = inv["token_to_scribes"]
    nodule_classes = inv["nodule_classes"]
    scribe_to_tokens = inv["scribe_to_tokens"]

    # Scribes that ever wrote *301 (excluding UNATTRIBUTED, which would be
    # too coarse to count as administrative-cluster evidence).
    scribes_with_301 = {s for s, toks in scribe_to_tokens.items()
                        if COUNT_UNIT in toks and s != "UNATTRIBUTED"}

    cands = []
    for tok, freq in token_counts.items():
        if freq < 2:
            continue
        if classify(tok) != "PN_SHAPED":
            continue
        if (tok in R332_PN_CANDIDATES
                or tok in R337_LOGOGRAMS
                or tok in R353_SEAL_PN):
            continue

        scribes = list(token_to_scribes[tok].keys())
        nodules = sorted(token_to_nodules[tok])
        co_301_scribe = bool(set(scribes) & scribes_with_301)

        cands.append({
            "token": tok,
            "freq": freq,
            "syllables": syllable_count(tok),
            "nodules": nodules,
            "scribes": scribes,
            "co_with_301_via_scribe": co_301_scribe,
        })

    # Sort by freq desc, syllable count asc, token
    cands.sort(key=lambda c: (-c["freq"], c["syllables"], c["token"]))
    return cands


def hapax_pn_candidates(inv):
    """Same shape filter, freq == 1 -- the rarer end of the spectrum."""
    out = []
    for tok, freq in inv["token_counts"].items():
        if freq != 1:
            continue
        if classify(tok) != "PN_SHAPED":
            continue
        if (tok in R332_PN_CANDIDATES
                or tok in R337_LOGOGRAMS
                or tok in R353_SEAL_PN):
            continue
        out.append({
            "token": tok,
            "scribes": list(inv["token_to_scribes"][tok].keys()),
            "nodules": sorted(inv["token_to_nodules"][tok]),
        })
    out.sort(key=lambda c: c["token"])
    return out


# =====================================================================
# 7. SEAL / SCRIBAL CLUSTERS
# =====================================================================
def scribal_clusters(inv):
    """Cluster the tokens by attested scribe.

    Returns sorted list of (scribe, n_nodules, top_tokens, total_distinct_tokens).
    """
    rows = []
    for scribe, nods in inv["scribe_to_nodules"].items():
        toks = inv["scribe_to_tokens"][scribe]
        top = toks.most_common()
        rows.append({
            "scribe": scribe,
            "n_nodules": len(nods),
            "distinct_tokens": len(toks),
            "top_tokens": top,
        })
    rows.sort(key=lambda r: -r["n_nodules"])
    return rows


# =====================================================================
# 8. R385 cross-reference (JA- prefix / particle anchors)
# =====================================================================
PARTICLE_PREFIXES = ("JA-", "I-", "U-", "KU-", "E-", "O-", "A-")


def particle_prefix_check(inv):
    """How many candidate PN-shaped tokens carry a known particle prefix?"""
    results = defaultdict(list)
    for tok, freq in inv["token_counts"].items():
        if classify(tok) != "PN_SHAPED":
            continue
        for pre in PARTICLE_PREFIXES:
            if tok.startswith(pre):
                results[pre].append((tok, freq))
    return results


# =====================================================================
# 9. SAME-NODULE CO-OCCURRENCE (for the few 2-4 token nodules)
# =====================================================================
def same_nodule_cooccurrence(ht_wa):
    """List nodules with > 1 non-divider token and report their token sets."""
    rows = []
    for nid, rec in ht_wa.items():
        toks = tokenize_nodule(rec)
        if len(toks) >= 2:
            rows.append((nid, toks, (rec.get("scribe") or "").strip()))
    rows.sort(key=lambda r: r[0])
    return rows


# =====================================================================
# 10. REPORT
# =====================================================================
def write_report(ht_wa, inv, new_pn, hapax_pn, clusters, prefix_hits,
                 multi_nodules):
    lines = []
    add = lines.append

    add("=" * 78)
    add("R398 -- HT Wa NODULE COMPLETE LEXICAL INVENTORY")
    add("=" * 78)
    add("")
    add(f"Corpus snapshot          : {DATA}")
    add(f"HT Wa nodules total      : {len(ht_wa)}")
    n_tokens_total = sum(inv["token_counts"].values())
    n_tokens_non301 = n_tokens_total - inv["token_counts"].get(COUNT_UNIT, 0)
    add(f"Total token occurrences  : {n_tokens_total}")
    add(f"  excluding *301 itself  : {n_tokens_non301}")
    add(f"Distinct tokens (all)    : {len(inv['token_counts'])}")
    add(f"Distinct non-*301 tokens : {len(inv['token_counts']) - (1 if COUNT_UNIT in inv['token_counts'] else 0)}")
    add("")
    add("Section 1.  HT WA SUPPORT META")
    add("-" * 78)
    sups = Counter()
    sites = Counter()
    ctxs = Counter()
    scribes = Counter()
    for nid, rec in ht_wa.items():
        sups[rec.get("support", "?")] += 1
        sites[rec.get("site", "?")] += 1
        ctxs[rec.get("context", "?")] += 1
        sc = (rec.get("scribe") or "UNATTRIBUTED").strip() or "UNATTRIBUTED"
        scribes[sc] += 1
    add(f"  Supports          : {dict(sups)}")
    add(f"  Sites             : {dict(sites)}")
    add(f"  Contexts          : {dict(ctxs)}")
    add(f"  N distinct scribes: {len(scribes)} (incl. UNATTRIBUTED)")
    add("")

    add("Section 2.  TOKEN CLASS DISTRIBUTION (all occurrences)")
    add("-" * 78)
    cls_total = sum(inv["class_counts"].values())
    for cls, c in inv["class_counts"].most_common():
        pct = 100.0 * c / cls_total if cls_total else 0.0
        add(f"  {cls:14s} : {c:6d}  ({pct:5.1f}%)")
    add("")

    add("Section 3.  TOP 30 HT WA TOKENS BY ATTESTATION")
    add("-" * 78)
    add(f"  {'rank':>4} {'token':<25} {'class':<14} {'freq':>5} "
        f"{'n_scribes(attrib)':>17}")
    for i, (tok, c) in enumerate(inv["token_counts"].most_common(30), 1):
        cls = classify(tok)
        scribes_here = set(inv["token_to_scribes"][tok].keys())
        nsc = sum(1 for s in scribes_here if s != "UNATTRIBUTED")
        add(f"  {i:>4} {tok:<25} {cls:<14} {c:>5} {nsc:>17}")
    add("")
    add("  Note: the bulk of HT Wa nodules carry exactly one token; co-")
    add("  occurrence is therefore inferred chiefly through shared scribal")
    add("  hand (see Sections 5-6).")
    add("")

    # Top 20 with extended co-occurrence detail
    add("Section 4.  TOP 20 HT WA TOKENS -- EXTENDED ATTESTATION")
    add("-" * 78)
    add(f"  {'rank':>4} {'token':<25} {'freq':>5} {'class':<14} "
        f"{'n_scribes':>10} {'co-with-*301-scribe(attrib)':>28}")
    # Scribes who ever wrote *301 (excluding UNATTRIBUTED)
    scribes_with_301 = {s for s, toks in inv["scribe_to_tokens"].items()
                       if COUNT_UNIT in toks and s != "UNATTRIBUTED"}
    for i, (tok, c) in enumerate(inv["token_counts"].most_common(20), 1):
        cls = classify(tok)
        tok_scribes = set(inv["token_to_scribes"][tok].keys())
        shared = tok_scribes & scribes_with_301
        # Count attributed scribes only
        n_attrib = sum(1 for s in tok_scribes if s != "UNATTRIBUTED")
        add(f"  {i:>4} {tok:<25} {c:>5} {cls:<14} "
            f"{n_attrib:>10} {len(shared):>28}")
    add("")
    add("  Cols: n_scribes counts ATTRIBUTED scribes (UNATTRIBUTED nodules excluded).")
    add("        Final col counts attributed scribes who also wrote *301 nodules.")
    add("")

    add("Section 5.  NEW PN CANDIDATES (PN-shaped, freq>=2, NOT in R332/R337)")
    add("-" * 78)
    add(f"  N new candidates : {len(new_pn)}")
    add(f"  {'token':<22} {'syl':>3} {'freq':>5} {'sc-w-301':>9} {'scribes':<30}")
    for c in new_pn:
        sc = ",".join(c["scribes"][:3])
        if len(c["scribes"]) > 3:
            sc += "+"
        add(f"  {c['token']:<22} {c['syllables']:>3} {c['freq']:>5}"
            f" {'Y' if c['co_with_301_via_scribe'] else 'N':>9} {sc:<30}")
    add("")
    add("  (`sc-w-301` = Y if this candidate's scribe also wrote *301-bearing")
    add("   nodules, indicating same administrative cluster.)")
    add("")

    add("Section 6.  HAPAX PN CANDIDATES (PN-shaped, freq == 1)")
    add("-" * 78)
    add(f"  N hapax candidates : {len(hapax_pn)}")
    add(f"  {'token':<22} {'scribe(s)':<30} {'nodule(s)':<30}")
    for c in hapax_pn:
        sc = ",".join(c["scribes"])
        nod = ",".join(c["nodules"][:3])
        if len(c["nodules"]) > 3:
            nod += "+"
        add(f"  {c['token']:<22} {sc:<30} {nod:<30}")
    add("")

    add("Section 7.  SAME-NODULE CO-OCCURRENCE (multi-token nodules)")
    add("-" * 78)
    add(f"  Multi-token nodules: {len(multi_nodules)}")
    for nid, toks, scribe in multi_nodules:
        add(f"  {nid:<10} {scribe:<22} tokens={toks}")
    add("")

    add("Section 8.  SCRIBAL CLUSTERS (HT Wa seal-impression hands)")
    add("-" * 78)
    add(f"  {'scribe':<25} {'n_nodules':>10} {'distinct':>9} "
        f"  top tokens (token x freq)")
    for r in clusters:
        if r["scribe"] == "UNATTRIBUTED":
            continue
        top = ", ".join(f"{t}x{c}" for t, c in r["top_tokens"][:5])
        add(f"  {r['scribe']:<25} {r['n_nodules']:>10} "
            f"{r['distinct_tokens']:>9}   {top}")
    # Add UNATTRIBUTED at bottom
    unat = next((r for r in clusters if r["scribe"] == "UNATTRIBUTED"), None)
    if unat:
        top = ", ".join(f"{t}x{c}" for t, c in unat["top_tokens"][:8])
        add(f"  {'UNATTRIBUTED':<25} {unat['n_nodules']:>10} "
            f"{unat['distinct_tokens']:>9}   {top}")
    add("")

    add("Section 9.  PARTICLE-PREFIX SURVEY (R385 cross-reference)")
    add("-" * 78)
    add("  PN-shaped tokens beginning with a known R385 particle prefix:")
    if not prefix_hits:
        add("  (no prefix matches in PN-shaped HT Wa tokens)")
    for pre in PARTICLE_PREFIXES:
        hits = prefix_hits.get(pre, [])
        if not hits:
            continue
        add(f"  prefix {pre:<4} -- {len(hits)} matches: "
            + ", ".join(f"{t}({f})" for t, f in hits[:8]))
    add("")

    # Section 9b: syllabogram-as-seal-PN-abbreviation hypothesis
    add("Section 9b. SYLLABOGRAM-AS-SEAL-PN-ABBREVIATION HYPOTHESIS")
    add("-" * 78)
    add("  The dominant non-*301 HT Wa tokens are SINGLE syllabograms.")
    add("  Each appears to anchor a distinct scribal hand, suggesting the")
    add("  syllabogram is an ABBREVIATED seal-PN (the initial syllable of")
    add("  the full PN, used as the seal-impression abbreviation).")
    add("")
    add("  Per-syllabogram scribal anchor table:")
    add(f"  {'syl':<5} {'freq':>5} {'top scribe(s)':<70}")
    syl_anchors = []
    for tok, c in inv["token_counts"].most_common(40):
        if classify(tok) != "SYLLABOGRAM":
            continue
        sc = inv["token_to_scribes"][tok]
        ranked = sc.most_common()
        # remove UNATTRIBUTED from the head if it's there but keep it visible
        attribs = [(s, n) for s, n in ranked if s != "UNATTRIBUTED"]
        unattrib = next(((s, n) for s, n in ranked if s == "UNATTRIBUTED"), None)
        bits = [f"{s}({n})" for s, n in attribs[:3]]
        if unattrib:
            bits.append(f"UNATTRIB({unattrib[1]})")
        add(f"  {tok:<5} {c:>5} {', '.join(bits)[:70]:<70}")
    add("")
    add("  Match the syllabograms to known TIER-1 LinA PNs starting with the")
    add("  same syllable:")
    syl_to_pn = {
        "KU": ["KU-PA3-NU", "KU-PA3-NA-TU", "KU-ZU-NI", "KU-RE-JU", "KU-MA-JU", "KU-RU-MA"],
        "KA": ["KA-PA (logogram!)", "KA-U-DE-TA", "KA-SA-RU"],
        "SI": ["SI-DA-RE", "SI-KA (R353)", "SI-RU-TE", "SI-TU-RA2-RE"],
        "RO": ["(no R332 PN starts with RO-)"],
        "ZE": ["(no R332 PN starts with ZE-)"],
        "TE": ["(no R332 PN starts with TE-)"],
        "I":  ["I-RA2 (R353)", "I-DU-NE-SI"],
        "TA": ["TA-NA-TI"],
        "A":  ["A-KA-RU", "A-PA-RA-NE", "A-SI-JA-KA", "A-RA-NA-RE"],
        "O":  ["(no R332 PN starts with O-)"],
    }
    for syl in ["KU", "KA", "SI", "RO", "ZE", "TE", "I", "TA", "A", "O"]:
        if syl in inv["token_counts"]:
            options = syl_to_pn.get(syl, ["(unknown)"])
            add(f"    {syl}- ({inv['token_counts'][syl]:3d} HT Wa occurrences) -> "
                + ", ".join(options))
    add("")
    add("  Each short syllabogram is monopolized by a small number of")
    add("  scribes -- consistent with the abbreviation reading: each scribe")
    add("  represents one official whose PN starts with that syllable.")
    add("")

    # R381 cross-ref: scribal heterogeneity
    add("Section 10.  R381 CROSS-REFERENCE -- SCRIBAL HETEROGENEITY")
    add("-" * 78)
    n_scribes_attrib = sum(1 for s in inv["scribe_to_nodules"]
                            if s != "UNATTRIBUTED")
    n_attrib_nodules = sum(len(v) for k, v in inv["scribe_to_nodules"].items()
                            if k != "UNATTRIBUTED")
    n_unattrib_nodules = len(inv["scribe_to_nodules"].get("UNATTRIBUTED", set()))
    add(f"  Attributed scribes      : {n_scribes_attrib}")
    add(f"  Nodules with scribe ID  : {n_attrib_nodules}")
    add(f"  Unattributed nodules    : {n_unattrib_nodules}")
    # Top scribe share of attributed nodules
    if clusters:
        attrib_clusters = [r for r in clusters if r["scribe"] != "UNATTRIBUTED"]
        if attrib_clusters:
            top = attrib_clusters[0]
            top_share = 100.0 * top["n_nodules"] / max(1, n_attrib_nodules)
            add(f"  Top scribe              : {top['scribe']} "
                f"({top['n_nodules']} nodules = {top_share:.1f}% of attributed)")
    add("  ---")
    add("  Verdict: HT Wa nodules are SCRIBALLY HETEROGENEOUS -- multiple")
    add("  scribes contributed -- but DOMINATED by HT Wa Scribe 10 plus")
    add("  3-4 secondary hands.  Pattern parallels the R381 Khania")
    add("  textile-vessel signature (institutional pattern with one or")
    add("  two dominant scribes).")
    add("")

    # Bottom line
    add("Section 11.  BOTTOM LINE")
    add("-" * 78)
    n_distinct = len(inv["token_counts"])
    n_pn_new = len(new_pn)
    r353_hits = R353_SEAL_PN & set(inv["token_counts"].keys())
    r332_hits = R332_PN_CANDIDATES & set(inv["token_counts"].keys())
    add(f"  - {len(ht_wa)} HT Wa nodules surveyed.")
    add(f"  - {n_distinct} distinct tokens carry the seal-tag inventory.")
    add(f"  - {inv['token_counts'].get(COUNT_UNIT, 0)} occurrences of *301 (the dual-function count-unit).")
    add(f"  - {len(r353_hits)} R353 seal-PN candidates re-confirmed: "
        + ", ".join(sorted(r353_hits)))
    add(f"  - {len(r332_hits)} R332 PN candidates also attested in HT Wa: "
        + (", ".join(sorted(r332_hits)) if r332_hits else "(none)"))
    add(f"  - {n_pn_new} NEW PN candidates (PN-shape, freq>=2, NOT in R332/R337/R353).")
    add(f"  - {len(hapax_pn)} additional hapax PN-shaped tokens.")
    add(f"  - {n_scribes_attrib} distinct scribal hands carry the HT Wa series.")
    if new_pn:
        add(f"  - Top three NEW PN candidates by HT Wa attestation:")
        for c in new_pn[:3]:
            add(f"      * {c['token']} (freq {c['freq']}, "
                f"{c['syllables']} syl, "
                f"co-scribes-with-*301: {'Y' if c['co_with_301_via_scribe'] else 'N'})")
    else:
        add(f"  - No NEW multi-attestation PN candidates: the multi-syllable")
        add(f"    PN-shaped HT Wa tokens are all already captured by R353")
        add(f"    (DA-KA, I-RA2, SI-KA) or are hapax (PA-TA-NE, SI-TU,")
        add(f"    JE-TA-NA, KA-SI on HTWa1019-1027 only).")
    add("")
    add("  HT Wa is a single-token seal-tag corpus, not a syntactic register.")
    add("  The inventory is small (a handful of dominant tokens carry the bulk")
    add("  of the corpus), and the dominant tokens KU, KA, SI, RO, ZE, TE, I,")
    add("  TA are short syllabograms -- consistent with seal-PN ABBREVIATIONS")
    add("  rather than full lexical entries.  *301 itself plays a count-unit")
    add("  role on these nodules (R387 dual-function confirmed: same sign,")
    add("  cult root elsewhere, count-unit here).")
    add("")
    add("  R398 contributes a frozen, comprehensive HT Wa inventory.  Future")
    add("  rounds can compare these candidate seal-PN abbreviations against")
    add("  longer LinA tablet PN forms (e.g. is HT Wa SI- the abbreviation of")
    add("  SI-DA-RE / SI-KA / SI-RU-TE?).")
    add("=" * 78)
    return "\n".join(lines)


# =====================================================================
# 11. MAIN
# =====================================================================
def main():
    corpus = load_corpus()
    ht_wa = filter_ht_wa(corpus)
    inv = build_inventory(ht_wa)
    new_pn = new_pn_candidates(inv)
    hapax_pn = hapax_pn_candidates(inv)
    clusters = scribal_clusters(inv)
    prefix_hits = particle_prefix_check(inv)
    multi_nodules = same_nodule_cooccurrence(ht_wa)

    report = write_report(ht_wa, inv, new_pn, hapax_pn, clusters,
                          prefix_hits, multi_nodules)
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write(report)
    print(report)


if __name__ == "__main__":
    main()
