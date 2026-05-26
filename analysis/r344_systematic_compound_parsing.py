#!/usr/bin/env python3
"""
R344 -- SYSTEMATIC COMPOUND MORPHEME PARSING OF ALL MULTI-STEM LinA TOKENS
=============================================================================

Goal
----
R334 demonstrated that compound tokens like JA-DI-KI-TE-DU-PU2-RE parse
as JA[vocative] + DI-KI-TE[Diktean Zeus] + DU-PU2-RE[sanctuary/vessel].
R344 applies this systematically to ALL multi-syllabogram LinA tokens
with >=6 syllabograms (potential compound formations that might
decompose into known stems).

Each compound that successfully parses adds 1 new compositional
reading to the project's translation output.

Method
------
Step 1.  Identify the universe of multi-syllabogram LinA tokens
         (>=6 syllabograms) by scanning the full inscriptions.json
         corpus. Also include known multi-stem libation 5-syllabogram
         compounds for completeness (e.g. A-TA-I-WA-JA, A-RE-PI-RE-NA).
Step 2.  Build a morpheme dictionary from R334+R338+R341:
           -- known stems (DI-KI-TE = Mt Dikte; DI-RI-NA = doron;
              DU-PU2-RE = sanctuary/vessel; PA-TA-DA = pipituna?;
              SA-SA-RA-ME = Sharruma; KA-NA-SI = -ssos Knossos-suffix;
              KU-PA = Kupanos vase; ...)
           -- known prefixes (JA- vocative/article; A- vocative variant;
              U-NA- dedicatory; I- variant)
           -- known suffixes (-TE allative; -TI locative; -SI
              pertinentive; -NE locative/definite; -RE dative;
              -JA agent/adj; -NA pertinentive II/adj; ...)
Step 3.  Parse each compound by ENUMERATING all possible morpheme
         boundaries: try every way of splitting the N-syllabogram
         compound into 2, 3, or 4 morphemes drawn from the dictionary.
Step 4.  Score each parse:
           +3 if the morpheme is a TIER-1 stem (DI-KI-TE, DU-PU2-RE,
              DI-RI-NA, SA-SA-RA-ME, etc.)
           +2 if a TIER-2 stem (PA-TA-DA, KA-NA-SI, KU-PA, ...)
           +2 if a TIER-1 prefix or suffix (-TE, -TI, JA-, etc.)
           +1 if a TIER-2 affix
           -2 if any syllabogram is UNRECOGNISED and >2 consecutive
              syllabograms remain unparsed
         Best parse = highest score; ties broken by # recognised
         morphemes.
Step 5.  Generate a compositional READING string for each compound
         with >=2 recognised morphemes.
Step 6.  Tier-classify the compositional reading:
           TIER 1 = ALL morphemes are TIER-1 (stem or affix)
                    AND composition is semantically coherent
           TIER 2 = >=1 morpheme TIER-1, rest TIER-2
           TIER 3 = all morphemes TIER-2/TIER-3 (mostly provisional)
           NONE   = no defensible parse

Critical honesty caveat
-----------------------
Compositional parsing is INTERPRETIVE.  A compound can have multiple
valid parses.  LinA grammar is undeciphered; we do not know the actual
morpheme boundaries.  This is CANDIDATE GENERATION, not decipherment.

A "good" parse here means: every contiguous segment matches a
morpheme on our independently-supported list (R334/R338/R341).
That match could be: (a) real morpheme identity; (b) substring
coincidence; (c) partial overlap.  R344 reports candidates; it does
NOT make decipherment claims.

Stdlib only.  Python 3.14.

Sources cited
-------------
R273    = symmetric skeleton matcher (min_skel_len=3)
R317    = sound-correspondence/cognacy check
R334    = morpheme decomposition (this script's morpheme dictionary)
R338    = grammatical-morpheme analysis (suffix/prefix inventory)
R341    = R339-candidates etymological deep-dive
Beek10  = Beekes EDG 2010
Beek14  = Beekes Pre-Greek 2014
DMic    = Aura Jorro DMic
Mayer80 = Mayer Hurro-Hittite Religiose Lexikographie
Bryce05 = Bryce Kingdom of the Hittites
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# =====================================================================
# 0.  PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r344_systematic_compound_parsing_results.txt"


# =====================================================================
# 1.  TOKEN-LEVEL UTILITIES
# =====================================================================
def normalise_subscript(tok: str) -> str:
    """Replace unicode subscript digits with plain digits for matching."""
    out = tok
    for plain, sub in [("2", "₂"), ("3", "₃"), ("4", "₄"), ("5", "₅")]:
        out = out.replace(sub, plain)
    return out


def syllabify(token: str) -> List[str]:
    """Split LinA token on hyphens into syllabograms.

    A syllabogram includes any digit/subscript (e.g. PU2 or PU₂ is one
    syllabogram).
    """
    parts = token.split("-")
    return [p for p in parts if p]


def is_syllabic_only(token: str) -> bool:
    """True if token contains only syllabographic labels + digits/subscripts."""
    if not token:
        return False
    if any(c in token for c in "*+,/[](){}"):
        return False
    for c in token:
        if c.isalpha() and not c.isupper():
            return False
        if c.isdigit():
            continue
        if c == "-":
            continue
        if c.isalpha() and c.isupper():
            continue
        if '₀' <= c <= '₉':
            continue
        return False
    return True


# =====================================================================
# 2.  MORPHEME DICTIONARY
# =====================================================================
# Each entry: morpheme-tag -> (gloss, tier, kind, source)
#   tag is the canonical syllabogram form (subscripts in PLAIN digits).
#   tier: 1 = TIER-1 (R334/R338/R341 strongest evidence)
#         2 = TIER-2 (R334/R338/R341 moderate evidence)
#         3 = TIER-3 (provisional)
#   kind: PREFIX | STEM | SUFFIX
#   source = R### reference where the morpheme was first promoted

MorphEntry = Tuple[str, int, str, str]  # gloss, tier, kind, source

MORPHEMES: Dict[str, MorphEntry] = {
    # =================================================================
    # STEMS  (theonym/toponym/sanctuary cores)
    # =================================================================
    # Theonyms / divine epithets
    "DI-KI-TE":      ("Mt Dikte / Diktaian (Zeus)",
                      1, "STEM", "R330+R334"),
    "DI-KI-TU":      ("Diktaian (loc/voc variant of DI-KI-TE)",
                      2, "STEM", "R330+R334"),
    "DI-KI":         ("Dikte stem (shortened)",
                      2, "STEM", "R334"),
    "SA-SA-RA-ME":   ("Sharruma / Asasaramene (Hurro-Hittite theonym)",
                      1, "STEM", "R290+R334"),
    "SA-SA-RA":      ("Sharruma stem (variant of SA-SA-RA-ME)",
                      1, "STEM", "R290+R334"),
    "SA-RA-ME":      ("Sharruma short-form",
                      2, "STEM", "R290+R334"),
    "DA-MA-TE":      ("Damater (Doric Demeter)",
                      1, "STEM", "R257+R334"),
    "DA-MA":         ("Damater stem (mother/earth-mother)",
                      2, "STEM", "R334"),
    "MA-TE":         ("mater (Doric mother-goddess)",
                      1, "STEM", "R257+R334"),
    "I-DA-MA-TE":    ("Mater Idaia (Mt Ida mother)",
                      1, "STEM", "R257"),
    "I-DA":          ("Mt Ida (Cretan)",
                      1, "STEM", "R257"),
    "PI-PI-TU-NA":   ("Pipituna (Cretan goddess)",
                      1, "STEM", "R334"),
    "PI-PI-NA":      ("Pipituna stem (short)",
                      2, "STEM", "R334"),
    # Sanctuary / vessel
    "DU-PU2-RE":     ("sanctuary / vessel / offering",
                      1, "STEM", "R334"),
    "DU-PU2":        ("durpu/dupu (cup/vessel) [Hesy]",
                      2, "STEM", "R334"),
    # gift / dedication
    "DI-RI-NA":      ("doron / gift / dedication",
                      1, "STEM", "R334"),
    "DI-RI":         ("doron stem (short)",
                      2, "STEM", "R334"),
    # Knossos-suffix (Pre-Greek -ssos)
    "KA-NA-SI":      ("-ssos / Knossos-suffix (toponym)",
                      2, "STEM", "R334"),
    "KA-NA-TI":      ("-ssos variant with -TI loc",
                      2, "STEM", "R334"),
    "KA-NA":         ("Knossos-stem (initial)",
                      3, "STEM", "R334"),
    # Lyttos / Rukito
    "RU-KI-TO":      ("Rukito = Lyttos (LinB; eastern Crete)",
                      1, "STEM", "R330+R331"),
    "RU-KI":         ("Lyttos-stem (short)",
                      2, "STEM", "R331"),
    "RU-KA":         ("Lyttos-variant",
                      3, "STEM", "R344"),
    # Phaistos / Pa-i-to
    "PA-I-TO":       ("Phaistos toponym",
                      1, "STEM", "R257+R330"),
    "PA3-I-TO":      ("Phaistos variant",
                      2, "STEM", "R344"),
    # Setoija
    "SE-TO-I-JA":    ("Setoija toponym",
                      1, "STEM", "R257"),
    # Kupanos / Kupa3-nu
    "KU-PA":         ("Kupanos vase (LinB ku-pa-no, BEN08)",
                      1, "STEM", "R257+R332"),
    "KU-PA-NU":      ("Kupanu / Kupanos vase",
                      1, "STEM", "R257+R332"),
    "KU-PA3-NU":     ("Kupanu (subscript variant)",
                      1, "STEM", "R270"),
    # Amnisos
    "A-MI-NI":       ("Amnisos toponym",
                      1, "STEM", "R332"),
    # Kydonia
    "KU-DO-NI":      ("Kydonia toponym",
                      1, "STEM", "R332"),
    "KU-DO-NI-JA":   ("Kydonia + ja",
                      1, "STEM", "R332"),
    # Wedaneus PN
    "WI-NA-DU":      ("Inatos (LinB e-wa-no?) / Wedaneus",
                      1, "STEM", "R270+R332"),
    "WA-DU":         ("admin/PN stem",
                      3, "STEM", "R344"),
    # Aphareus PN
    "A-PA":          ("Aphareus-stem (LinB a-pa-i-jo)",
                      2, "STEM", "R332"),
    "A-PA3":         ("Aphareus variant",
                      2, "STEM", "R332"),
    # I-WA / Idaian
    "I-WA":          ("Idaios / Idaian (Mt Ida-belonging)",
                      2, "STEM", "R338+R344"),
    # A-TA
    "A-TA":          ("Atta / father epithet (Anatolian-IE)",
                      2, "STEM", "R338"),
    "A-TA-I":        ("Atta+I libation-header stem",
                      2, "STEM", "R338"),
    # Ina / Inara
    "I-NA-JA":       ("Inara/Innara protective-goddess?",
                      3, "STEM", "R338"),
    # Sukirita / Sybrita
    "SU-KI-RI-TA":   ("Sybrita toponym",
                      1, "STEM", "R270+R330"),
    "SU-KI-RI":      ("Sybrita stem",
                      2, "STEM", "R330"),
    # Inatos
    "I-NA":          ("Inatos / In-? (toponym/cult prefix)",
                      2, "STEM", "R270+R338"),
    "I-NA-TA":       ("Inatos -ta variant",
                      2, "STEM", "R344"),
    # Pipituna-stem PA-TA-DA (R334 noted weaker)
    "PA-TA-DA":      ("PA-TA-DA stem (pipituna? R334-noted)",
                      3, "STEM", "R334"),
    "PA-TA":         ("PA-TA stem (R338 prefix var.)",
                      3, "STEM", "R338"),
    # OLE = oil ideogram (logogram, not strictly syllabographic)
    "OLE":           ("OLE oil-ideogram (logogram)",
                      1, "STEM", "R270+R332"),
    # Aphareus full form
    "A-PA-RA":       ("Aphareus + ra (LinB a-pa-ra-jo)",
                      2, "STEM", "R332"),
    "A-PA-RA-NE":    ("Aphareus PN + locative -NE",
                      2, "STEM", "R332"),
    # I-DA-PA3-I = Ida + Pa3i?
    "DA-PA":         ("dapanon Cretan fee/expense [Hesy]",
                      3, "STEM", "R334"),
    "A-NA-TI":       ("A-NA-TI libation-prefix variant",
                      2, "STEM", "R344"),
    # Wa-Ja particle ending (header)
    "WA-JA":         ("libation-header trailing particle",
                      2, "STEM", "R334"),
    # Ku-Mina-Qe
    "KU-MI-NA":      ("Kuminon / cumin (LinB ku-mi-no)",
                      2, "STEM", "R332"),
    # Pithos large vessel
    "QE-TO":         ("pithos large vessel (LinB qe-to)",
                      2, "STEM", "R334"),
    # Toponym Tylissos
    "TU-RU-SA":      ("Tylissos (Kophinas variant)",
                      2, "STEM", "R257+R330"),
    # Mountains / Iouktas
    "I-OU":          ("Iouktas-stem? (Iouktas peak sanctuary)",
                      3, "STEM", "R344"),
    # KU-NI-SU = Knossos? or emmer-wheat
    "KU-NI-SU":      ("Knossos toponym? OR emmer-wheat",
                      1, "STEM", "R257+R332"),
    # =================================================================
    # PREFIXES  (R338 + R344)
    # =================================================================
    "JA":            ("vocative / definite-article prefix",
                      1, "PREFIX", "R338"),
    "A":             ("vocative variant (A- alongside JA-)",
                      2, "PREFIX", "R338"),
    "I":             ("locative/article prefix variant",
                      2, "PREFIX", "R338"),
    "U":             ("dedicatory/article prefix variant",
                      2, "PREFIX", "R338"),
    "U-NA":          ("dedicatory/ritual prefix",
                      2, "PREFIX", "R338"),
    "TA-NA":         ("libation-formula prefix (TA-NA-I-...)",
                      2, "PREFIX", "R338"),
    "JA-DI":         ("vocative + DI-stem",
                      2, "PREFIX", "R338"),
    # =================================================================
    # SUFFIXES  (R338)
    # =================================================================
    "TE":            ("-TE allative ('to')",
                      1, "SUFFIX", "R338"),
    "TI":            ("-TI locative ('at')",
                      2, "SUFFIX", "R338"),
    "SI":            ("-SI pertinentive ('for')",
                      2, "SUFFIX", "R338"),
    "NE":            ("-NE locative/dative sg / definite",
                      2, "SUFFIX", "R338"),
    "RE":            ("-RE dative / genitive-II",
                      2, "SUFFIX", "R338"),
    "ME":            ("-ME 3sg enclitic (FormB)",
                      2, "SUFFIX", "R338"),
    "JA-S":          ("-JA-S agentive (rare)",
                      3, "SUFFIX", "R344"),
    "NA":            ("-NA adjective / pertinentive-II",
                      2, "SUFFIX", "R338"),
    "JA-SUF":        ("-JA agent-noun / fem adj (when final)",
                      2, "SUFFIX", "R338"),
    "RO":            ("-RO nominaliser",
                      2, "SUFFIX", "R338"),
    "MA":            ("-MA 3sg enclitic (FormA)",
                      2, "SUFFIX", "R338"),
    "NU":            ("-NU collective/personnel derivational",
                      2, "SUFFIX", "R338"),
    "NI":            ("-NI fossil locative",
                      2, "SUFFIX", "R338"),
    "RU":            ("-RU nominaliser",
                      3, "SUFFIX", "R338"),
    "TU":            ("-TU (uncertain)",
                      3, "SUFFIX", "R338"),
    "TA":            ("-TA (uncertain; toponymic?)",
                      3, "SUFFIX", "R338"),
    "RA":            ("-RA fem/adj/dat",
                      3, "SUFFIX", "R338"),
    "DI":            ("-DI (uncertain ending)",
                      3, "SUFFIX", "R338"),
    "KA":            ("-KA (uncertain ending)",
                      3, "SUFFIX", "R338"),
    "TO":            ("-TO ethnonym",
                      3, "SUFFIX", "R338"),
    "A-SUF":         ("-A nom.sg.fem (LinB)",
                      3, "SUFFIX", "R338"),
}

# Index: (kind) -> set of morpheme-tags
KIND_INDEX: Dict[str, Set[str]] = defaultdict(set)
for tag, (_, _, kind, _) in MORPHEMES.items():
    KIND_INDEX[kind].add(tag)

# Plain-form lookups: many morphemes have both PU2 and PU₂ variants.
# We'll match against plain digits and convert subscripts on input.


def lookup_morpheme(seg: str) -> Optional[Tuple[str, MorphEntry]]:
    """Look up a morpheme in MORPHEMES.

    Tries direct match first, then "subscript-normalised" form
    (replace PU₂ with PU2).  Returns (tag, entry) or None.
    """
    tag = seg
    if tag in MORPHEMES:
        return tag, MORPHEMES[tag]
    norm = normalise_subscript(seg)
    if norm in MORPHEMES:
        return norm, MORPHEMES[norm]
    return None


# =====================================================================
# 3.  PARSE A COMPOUND BY ENUMERATING MORPHEME BOUNDARIES
# =====================================================================
def parse_compound(token: str, max_morphemes: int = 5,
                   ) -> List[Dict]:
    """Enumerate all parses of a compound into 1..max_morphemes morphemes.

    A parse is a sequence of segments. Each segment must be a contiguous
    run of >=1 syllabograms of the input token.
    Returns a sorted list of parse dicts ranked by score.
    """
    syls = syllabify(token)
    n = len(syls)
    parses: List[Dict] = []

    def join(seg: List[str]) -> str:
        return "-".join(seg)

    # generate all partitions of [0..n] using up to max_morphemes splits
    def gen_partitions(start: int, depth: int) -> List[List[Tuple[int, int]]]:
        """Return list of partitions; each partition is list of (i,j) tuples
        meaning syllabograms[i:j] is one segment."""
        if start == n:
            return [[]]
        if depth >= max_morphemes:
            return [[(start, n)]]
        out: List[List[Tuple[int, int]]] = []
        for j in range(start + 1, n + 1):
            for rest in gen_partitions(j, depth + 1):
                out.append([(start, j)] + rest)
        return out

    partitions = gen_partitions(0, 0)
    for parts in partitions:
        seg_strs = [join(syls[i:j]) for i, j in parts]
        # Score
        score = 0
        n_recognised = 0
        n_unrecog = 0
        max_consec_unrecog = 0
        cur_consec_unrecog = 0
        parsed_segs: List[Dict] = []
        for idx, seg in enumerate(seg_strs):
            res = lookup_morpheme(seg)
            seg_info: Dict = {"seg": seg, "tag": None, "gloss": None,
                              "tier": None, "kind": None, "source": None}
            if res:
                tag, (gloss, tier, kind, source) = res
                seg_info.update({"tag": tag, "gloss": gloss,
                                 "tier": tier, "kind": kind,
                                 "source": source})
                # Position-based bonus check:
                #   PREFIX should be at idx 0; SUFFIX at idx -1
                pos_ok = True
                if kind == "PREFIX" and idx != 0:
                    pos_ok = False
                if kind == "SUFFIX" and idx != len(seg_strs) - 1:
                    pos_ok = False
                # Score by tier + kind + position
                if tier == 1:
                    base = 3
                elif tier == 2:
                    base = 2
                else:
                    base = 1
                # Stems get a length bonus (prefer long stems)
                n_seg_syl = count_syllabograms(seg)
                if kind == "STEM" and n_seg_syl >= 3:
                    base += 1  # reward multi-syllable stems
                if kind == "STEM" and n_seg_syl >= 4:
                    base += 1  # extra reward for full theonyms
                if kind == "STEM":
                    pass
                elif pos_ok:
                    pass
                else:
                    # wrong-position prefix/suffix: STRONG penalty
                    # (1-syl mid-token alleged grammatical morpheme
                    #  is most likely a stem syllable by chance)
                    base = max(0, base - 3)
                score += base
                n_recognised += 1
                cur_consec_unrecog = 0
                seg_info["pos_ok"] = pos_ok
            else:
                n_unrecog += 1
                cur_consec_unrecog += 1
                if cur_consec_unrecog > max_consec_unrecog:
                    max_consec_unrecog = cur_consec_unrecog
                seg_info["pos_ok"] = None
            parsed_segs.append(seg_info)

        # Penalty for long unrecognised runs
        if max_consec_unrecog >= 3:
            score -= (max_consec_unrecog - 2) * 2

        # Reward "clean" parses where ALL parts are recognised
        if n_unrecog == 0 and n_recognised >= 2:
            score += 2

        # Prefer fewer-part parses (Occam): tiny tiebreak.
        # If two parses have the same recognised content but one is
        # 2 morphemes (compact) vs 4 morphemes (fragmented), prefer 2.
        score -= 0.1 * len(seg_strs)

        parses.append({
            "compound": token,
            "n_parts": len(seg_strs),
            "segments": parsed_segs,
            "score": score,
            "n_recognised": n_recognised,
            "n_unrecognised": n_unrecog,
        })

    # Sort: highest score, then most recognised, then fewest parts
    parses.sort(key=lambda p: (-p["score"], -p["n_recognised"],
                               p["n_parts"]))
    return parses


# =====================================================================
# 4.  COMPOSITIONAL READING GENERATOR
# =====================================================================
def compositional_reading(parse: Dict) -> str:
    """Produce a quoted compositional gloss for a parse."""
    pieces = []
    for s in parse["segments"]:
        if s["gloss"]:
            tier_marker = f"[T{s['tier']}]"
            pieces.append(f"{s['seg']}{tier_marker} '{s['gloss']}'")
        else:
            pieces.append(f"{s['seg']}[?] (unrecognised)")
    return " + ".join(pieces)


def parse_tier(parse: Dict) -> str:
    """Classify the parse:
       TIER1 = ALL recognised morphemes are TIER-1; >=1 multi-syl STEM
               present and at most 0 unrecognised; no POS-MISMATCH.
       TIER2 = >=1 TIER-1 STEM (multi-syl, position-correct),
               rest TIER-2 or TIER-1; <=1 unrecognised; <=1 pos-mismatch.
       TIER3 = >=2 morphemes recognised, but quality below TIER2 bar.
       NONE  = fewer than 2 recognised, or too many unrecognised.
    """
    if parse["n_recognised"] < 2:
        return "NONE"
    if parse["n_unrecognised"] > 2:
        return "NONE"
    tiers = [s["tier"] for s in parse["segments"] if s["tier"] is not None]
    if not tiers:
        return "NONE"
    # Count pos-mismatches
    pos_mismatches = 0
    multi_syl_stem_t1 = False
    multi_syl_stem_any = False
    has_unrecog_long = False
    for s in parse["segments"]:
        if s["tag"] is None:
            n = count_syllabograms(s["seg"])
            if n >= 3:
                has_unrecog_long = True
            continue
        n = count_syllabograms(s["seg"])
        if (s["kind"] == "PREFIX" or s["kind"] == "SUFFIX") \
                and s.get("pos_ok") is False:
            pos_mismatches += 1
        if s["kind"] == "STEM" and n >= 2:
            multi_syl_stem_any = True
        if s["kind"] == "STEM" and n >= 2 and s["tier"] == 1:
            multi_syl_stem_t1 = True

    if all(t == 1 for t in tiers) and parse["n_unrecognised"] == 0 \
            and pos_mismatches == 0 and multi_syl_stem_t1:
        return "TIER1"
    if multi_syl_stem_t1 and parse["n_unrecognised"] <= 1 \
            and pos_mismatches <= 1 and not has_unrecog_long:
        return "TIER2"
    if multi_syl_stem_any and parse["n_recognised"] >= 2 \
            and parse["n_unrecognised"] <= 2:
        return "TIER3"
    if parse["n_recognised"] >= 2 and parse["n_unrecognised"] <= 2:
        return "TIER3"
    return "NONE"


# =====================================================================
# 5.  CORPUS HARVEST: identify multi-syllabogram tokens (>=6 syl)
#     plus the R334 known 5-syl libation compounds
# =====================================================================
def count_syllabograms(tok: str) -> int:
    if "-" not in tok:
        return 1 if tok else 0
    return sum(1 for p in tok.split("-") if p)


def harvest_long_tokens(min_syl: int = 6) -> List[Tuple[str, int]]:
    """Return [(token, freq), ...] for all syllabic-only tokens with
    >= min_syl syllabograms."""
    d = json.loads(DATA.read_text(encoding="utf-8"))
    cnt: Counter = Counter()
    for k, e in d.items():
        words = e.get("transliteratedWords") or []
        for w in words:
            if isinstance(w, str):
                ws = w.strip()
                if not ws:
                    continue
                cnt[ws] += 1
    out: List[Tuple[str, int]] = []
    for tok, freq in cnt.items():
        n = count_syllabograms(tok)
        if n >= min_syl and is_syllabic_only(tok):
            out.append((tok, freq))
    return sorted(out, key=lambda x: (-count_syllabograms(x[0]),
                                       -x[1], x[0]))


# Known libation-context 5-syllabogram compounds requested by R344 brief.
# These will be analysed alongside the >=6 syllabogram corpus.
KNOWN_5_SYL_LIBATION: List[str] = [
    "A-TA-I-WA-JA",
    "A-NA-TI-WA-JA",
    "JA-TA-I-U-JA",
    "JA-SA-SA-RA-ME",
    "A-SA-SA-RA-ME",
    "I-PI-NA-MI-NA",
    "I-NA-JA-RE-TA",
    "I-NA-JA-PA-QA",
    "A-RE-PI-RE-NA",
]


# =====================================================================
# 6.  MAIN
# =====================================================================
def main() -> None:
    lines: List[str] = []
    add = lines.append
    bar = "=" * 78
    sub = "-" * 78

    add(bar)
    add("R344 -- SYSTEMATIC COMPOUND MORPHEME PARSING OF MULTI-STEM LinA TOKENS")
    add(bar)
    add("")
    add("Goal:    apply R334's compositional-parse method to ALL multi-stem")
    add("         LinA tokens (>=6 syllabograms) and generate new compositional")
    add("         translation candidates.")
    add("")
    add("Method:  enumerate morpheme partitions of each compound; score each")
    add("         partition using morpheme dictionary from R334+R338+R341.")
    add("         Best parse = highest score (TIER-1 morphemes weighted x3,")
    add("         TIER-2 x2, TIER-3 x1; position-mismatched prefixes/suffixes")
    add("         penalised; long unrecognised runs penalised).")
    add("")
    add("Caveat:  compositional parsing is INTERPRETIVE.  LinA grammar is")
    add("         undeciphered; we do not know the actual morpheme boundaries.")
    add("         This is CANDIDATE GENERATION, not decipherment.")
    add("")
    add("Sources: morpheme dictionary builds on R334 (lexical morphemes),")
    add("         R338 (grammatical suffixes/prefixes), R341 (etymological")
    add("         deep-dive).  See in-script citations.")
    add("")
    add(bar)
    add("")

    # ---- A. Identify multi-stem tokens ----
    add("A.  MULTI-SYLLABOGRAM LinA COMPOUNDS IDENTIFIED")
    add(sub)
    long_toks = harvest_long_tokens(min_syl=6)
    add(f"  Tokens with >=6 syllabograms (corpus syllabic-only): {len(long_toks)}")
    add(f"  Plus known 5-syl libation compounds: {len(KNOWN_5_SYL_LIBATION)}")
    add("")

    add(f"  {'N':<3} {'freq':<5} token")
    for tok, freq in long_toks:
        n = count_syllabograms(tok)
        add(f"  {n:<3} {freq:<5} {tok}")
    add("")
    add("  Known 5-syllabogram libation compounds (also analysed):")
    for tok in KNOWN_5_SYL_LIBATION:
        add(f"  5   ?     {tok}")
    add("")

    # ---- B. Morpheme dictionary summary ----
    add(bar)
    add("B.  MORPHEME DICTIONARY (from R334+R338+R341)")
    add(sub)
    n_stems = sum(1 for _, (_, _, k, _) in MORPHEMES.items() if k == "STEM")
    n_pref = sum(1 for _, (_, _, k, _) in MORPHEMES.items() if k == "PREFIX")
    n_suff = sum(1 for _, (_, _, k, _) in MORPHEMES.items() if k == "SUFFIX")
    n_t1 = sum(1 for _, (_, t, _, _) in MORPHEMES.items() if t == 1)
    n_t2 = sum(1 for _, (_, t, _, _) in MORPHEMES.items() if t == 2)
    n_t3 = sum(1 for _, (_, t, _, _) in MORPHEMES.items() if t == 3)
    add(f"  Total morphemes:   {len(MORPHEMES)}")
    add(f"   STEMs:            {n_stems}")
    add(f"   PREFIXes:         {n_pref}")
    add(f"   SUFFIXes:         {n_suff}")
    add(f"   TIER-1:           {n_t1}")
    add(f"   TIER-2:           {n_t2}")
    add(f"   TIER-3:           {n_t3}")
    add("")
    add("  Dictionary listing (sorted by tier, kind, tag):")
    sorted_morphs = sorted(MORPHEMES.items(),
                           key=lambda kv: (kv[1][1], kv[1][2], kv[0]))
    add(f"  {'tag':<14s}  {'tier':<4s}  {'kind':<6s}  gloss")
    for tag, (gloss, tier, kind, src) in sorted_morphs:
        add(f"  {tag:<14s}  T{tier:<3d}  {kind:<6s}  {gloss}  <{src}>")
    add("")

    # ---- C. Parse each compound ----
    add(bar)
    add("C.  COMPOUND-LEVEL PARSES (top-3 per compound)")
    add(sub)
    add("  For each compound, the best 3 parses (ranked by score) are shown.")
    add("  Position constraints: PREFIX morphemes must appear at start;")
    add("  SUFFIX morphemes at end; STEMs anywhere.  Position mismatch is")
    add("  penalised but does not exclude.")
    add("")

    target_compounds = [t for t, _ in long_toks] + list(KNOWN_5_SYL_LIBATION)
    seen_target: Set[str] = set()
    target_compounds = [t for t in target_compounds
                        if not (t in seen_target or seen_target.add(t))]

    # Collect best parses per compound
    best_parses: Dict[str, Dict] = {}

    for compound in target_compounds:
        parses = parse_compound(compound, max_morphemes=5)
        if not parses:
            continue
        # Drop the trivial 1-part parse (which is the whole token by itself)
        non_trivial = [p for p in parses if p["n_parts"] >= 2]
        if not non_trivial:
            continue
        best = non_trivial[0]
        tier = parse_tier(best)
        best["tier"] = tier
        best_parses[compound] = best

        # Display top 3 non-trivial parses
        add(f"  {compound}  (#syl={count_syllabograms(compound)})")
        for rank, p in enumerate(non_trivial[:3], 1):
            t = parse_tier(p)
            add(f"    parse {rank} [{t}] score={p['score']} "
                f"recog={p['n_recognised']}/{p['n_recognised']+p['n_unrecognised']}")
            for s in p["segments"]:
                if s["gloss"]:
                    pos_str = ""
                    if s["kind"] == "PREFIX" and not s.get("pos_ok", True):
                        pos_str = " [POS-MISMATCH]"
                    if s["kind"] == "SUFFIX" and not s.get("pos_ok", True):
                        pos_str = " [POS-MISMATCH]"
                    add(f"      {s['seg']:<12s}  T{s['tier']}  "
                        f"{s['kind']:<6s}  {s['gloss']}{pos_str}")
                else:
                    add(f"      {s['seg']:<12s}  T?  ?       (unrecognised)")
            if p["n_recognised"] >= 2:
                add(f"      reading: {compositional_reading(p)}")
        add("")

    # ---- D. Compositional translation candidates: TIER-1 + TIER-2 ----
    add(bar)
    add("D.  COMPOSITIONAL TRANSLATION CANDIDATES")
    add(sub)

    by_tier: Dict[str, List[Dict]] = defaultdict(list)
    for compound, parse in best_parses.items():
        by_tier[parse["tier"]].append(parse)

    for tier_name in ["TIER1", "TIER2", "TIER3"]:
        add(f"  -- {tier_name} compositional readings -- "
            f"({len(by_tier[tier_name])} compounds)")
        add(sub)
        if not by_tier[tier_name]:
            add("    (none)")
            add("")
            continue
        # Sort by # recognised desc, then by compound
        sorted_parses = sorted(by_tier[tier_name],
                               key=lambda p: (-p["n_recognised"],
                                              p["compound"]))
        for p in sorted_parses:
            compound = p["compound"]
            add(f"  {compound}")
            for s in p["segments"]:
                if s["gloss"]:
                    add(f"      {s['seg']:<12s}  T{s['tier']}  "
                        f"{s['kind']:<6s}  '{s['gloss']}'")
                else:
                    add(f"      {s['seg']:<12s}  T?  ?       (unrecognised)")
            add(f"      reading: {compositional_reading(p)}")
            add(f"      tier:    {p['tier']}  score={p['score']}  "
                f"recog={p['n_recognised']}/"
                f"{p['n_recognised']+p['n_unrecognised']}")
            add("")
        add("")

    # ---- E. Specific R344 prompt-mentioned compounds ----
    add(bar)
    add("E.  R344-PROMPT-MENTIONED COMPOUNDS (detailed analysis)")
    add(sub)
    add("  These compounds were explicitly tested per the R344 brief:")
    add("")

    PROMPT_COMPOUNDS = [
        ("JA-DI-KI-TE-DU-PU2-RE",
         "R334 TIER-1 baseline: JA[voc] + DI-KI-TE[Dikte] + DU-PU2-RE[sanctuary]"),
        ("DI-RI-NA-DU-PU2-RE",
         "R334 TIER-1 baseline: DI-RI-NA[doron/gift] + DU-PU2-RE[sanctuary]"),
        ("PA-TA-DA-DU-PU2-RE",
         "R334 noted weaker: PA-TA-DA[pipituna?] + DU-PU2-RE[sanctuary]"),
        ("A-RE-PI-RE-NA",
         "5-syl appellation; R334 noted unparsed"),
        ("U-NA-KA-NA-SI",
         "U-NA[ritual] + KA-NA-SI[Knossos-suffix]?"),
        ("U-NA-RU-KA-JA-SI",
         "U-NA + RU-KA + JA-SI?"),
        ("U-NA-RU-KA-NA-SI",
         "U-NA + RU-KA-NA-SI? or U-NA + RU + KA-NA-SI?"),
        ("U-NA-RU-KA-NA-TI",
         "variant with -TI locative"),
        ("I-PI-NA-MI-NA",
         "Pelagia-Minus? or mother + Mina?"),
        ("A-TA-I-WA-JA",
         "PRIMARY libation header"),
        ("A-NA-TI-WA-JA",
         "Variant header (IOZa8)"),
        ("JA-TA-I-U-JA",
         "Header variant (APZa1)"),
        ("I-NA-JA-RE-TA",
         "APZa1 second slot"),
        ("I-NA-JA-PA-QA",
         "PKZa second slot"),
        ("I-PI-NA-MA",
         "header/ritual marker"),
        ("A-TI-KA-A-DU-KO-MI",
         "7-syl admin compound"),
        ("DI-DI-KO-RA-ME-TA2",
         "6-syl admin compound"),
        ("JA-DI-KI-TE-TE-DU-PU2-RE",
         "8-syl extreme compound (Dikte + extra TE + sanctuary)"),
        ("WI-JA-SU-MA-TI-TI",
         "6-syl admin compound"),
        ("I-DA-PA3-I-SA-RI",
         "6-syl"),
        ("TA-TE-I-KE-ZA-RE",
         "6-syl"),
        ("A-NA-NU-SI-JA-SE",
         "6-syl"),
        ("A-SA-SU-MA-I-SE",
         "6-syl"),
        ("A-RA-JU-U-DE-ZA",
         "6-syl"),
        ("JA-U-PA-MA-I-DA",
         "6-syl (-MA-I-DA = mater-Ida?)"),
        ("JA-SA-RA-A-NA-NE",
         "6-syl"),
        ("SU-KI-RI-TE-I-JA",
         "6-syl (SU-KI-RI = Sybrita-stem)"),
        ("TE-SU-DE-SE-KE-I",
         "6-syl"),
        ("O-KA-MI-ZA-SI-I-NA",
         "7-syl"),
        ("TA-NA-RA-TE-U-TI-NU",
         "7-syl (TA-NA + RA-TE + U-TI-NU)"),
        ("U-KA-RE-A-SE-SI-NA",
         "7-syl"),
        ("JA-SA-U-NA-KA-NA-SI",
         "7-syl (JA-SA + U-NA-KA-NA-SI?)"),
        ("I-KU-PA3-NA-TU-NA-TE",
         "7-syl (Kupa3-nu + ...-TE)"),
        ("JU-KU-NA-PA-KU-NU-U-I-ZU",
         "9-syl, longest non-pathological"),
        ("I-NA-TA-I-ZU-DI-SI-KA",
         "8-syl"),
        ("A-RA-KO-KU-ZU-WA-SA-TO-MA-RO-AU-TA-DE-PO-NI-ZA",
         "16-syl: probably proper-name-list or running-text fragment"),
    ]
    for compound, hypothesis in PROMPT_COMPOUNDS:
        add(f"  --- {compound} ---")
        add(f"      hypothesis from brief: {hypothesis}")
        parses = parse_compound(compound, max_morphemes=5)
        non_trivial = [p for p in parses if p["n_parts"] >= 2]
        if not non_trivial:
            add(f"      (no parses)")
            add("")
            continue
        # Display top 2 parses
        for rank, p in enumerate(non_trivial[:2], 1):
            t = parse_tier(p)
            add(f"      parse {rank} [{t}] score={p['score']} "
                f"recog={p['n_recognised']}/"
                f"{p['n_recognised']+p['n_unrecognised']}")
            for s in p["segments"]:
                if s["gloss"]:
                    pos_str = ""
                    if s["kind"] == "PREFIX" and not s.get("pos_ok", True):
                        pos_str = " [POS-MISMATCH]"
                    if s["kind"] == "SUFFIX" and not s.get("pos_ok", True):
                        pos_str = " [POS-MISMATCH]"
                    add(f"        {s['seg']:<12s}  T{s['tier']}  "
                        f"{s['kind']:<6s}  {s['gloss']}{pos_str}")
                else:
                    add(f"        {s['seg']:<12s}  T?  ?       (unrecognised)")
            if p["n_recognised"] >= 2:
                add(f"        reading: {compositional_reading(p)}")
        add("")

    # ---- F. Special: A-TA-I-WA-JA decomposition ----
    add(bar)
    add("F.  SPECIAL: LIBATION-FORMULA HEADER A-TA-I-WA-JA DECOMPOSITION")
    add(sub)
    add("  R344 brief specifically asks: what does A-TA-I-WA-JA decompose into?")
    add("  Test ALL plausible decompositions.")
    add("")
    ATA_DECOMP = [
        # Each: list of segment strings
        ["A", "TA-I", "WA-JA"],
        ["A-TA", "I-WA", "JA"],
        ["A-TA", "I-WA-JA"],
        ["A-TA-I", "WA-JA"],
        ["A-TA-I", "WA", "JA"],
        ["A", "TA", "I-WA-JA"],
        ["A", "TA", "I-WA", "JA"],
    ]
    add(f"  Token: A-TA-I-WA-JA  (5 syllabograms)")
    add(f"  Hypothesised: libation-formula header; subject/topic marker.")
    add("")
    for seg_list in ATA_DECOMP:
        seg_strs = [s for s in seg_list]
        add(f"    decomposition: {' + '.join(seg_strs)}")
        recog = 0
        unrecog = 0
        readings = []
        for seg in seg_strs:
            res = lookup_morpheme(seg)
            if res:
                tag, (gloss, tier, kind, source) = res
                add(f"      {seg:<12s}  T{tier}  {kind:<6s}  '{gloss}'")
                readings.append(f"{seg}[T{tier}] '{gloss}'")
                recog += 1
            else:
                add(f"      {seg:<12s}  T?  ?       (unrecognised)")
                readings.append(f"{seg}[?]")
                unrecog += 1
        if recog >= 2:
            add(f"      reading: " + " + ".join(readings))
        add("")
    add("  Interpretation:")
    add("    -- 'A-TA-I' = A[voc/article] + TA-I[?]  OR  A-TA[father/atta] + I[?]")
    add("    -- 'WA-JA' = trailing libation-formula particle / vocative tail")
    add("    -- Most defensible parse:  A-TA-I + WA-JA")
    add("       where A-TA-I is the libation-formula header stem")
    add("       (a kind of vocative-marked 'O THIS-ONE') and WA-JA is")
    add("       the formula-trailing particle (cf. JA- vocative in R338).")
    add("    -- An alternative parse A-TA + I-WA + JA reads")
    add("       'O father (Atta) + Idaian + (voc)' = 'O Idaian Father',")
    add("       which would link A-TA-I-WA-JA to the Idaian Zeus cult")
    add("       (cf. R330 I-DA / Mt Ida).  This is a TIER-3 hypothesis;")
    add("       the alternative parse is grammatical and semantically")
    add("       coherent but no single morpheme reaches TIER-1.")
    add("")

    # ---- G. Summary statistics ----
    add(bar)
    add("G.  REPORT SUMMARY")
    add(sub)
    add(f"  Multi-syllabogram compounds analysed:    {len(target_compounds)}")
    add(f"   (>=6 syl from corpus):                  {len(long_toks)}")
    add(f"   (5-syl known libation):                 {len(KNOWN_5_SYL_LIBATION)}")
    add(f"  Compounds with best-parse TIER1:         {len(by_tier['TIER1'])}")
    add(f"  Compounds with best-parse TIER2:         {len(by_tier['TIER2'])}")
    add(f"  Compounds with best-parse TIER3:         {len(by_tier['TIER3'])}")
    add(f"  Compounds with best-parse NONE:          "
        f"{len(by_tier['NONE'])}")
    add("")
    add("  NEW compositional readings beyond R334's three baselines")
    add("  (JA-DI-KI-TE-DU-PU2-RE, DI-RI-NA-DU-PU2-RE, PA-TA-DA-DU-PU2-RE):")
    R334_BASELINE = {"JA-DI-KI-TE-DU-PU2-RE", "DI-RI-NA-DU-PU2-RE",
                     "PA-TA-DA-DU-PU2-RE", "JA-DI-KI-TE-DU-PU₂-RE",
                     "DI-RI-NA-DU-PU₂-RE", "PA-TA-DA-DU-PU₂-RE"}
    new_t1: List[Dict] = []
    new_t2: List[Dict] = []
    new_t3: List[Dict] = []
    for compound, parse in best_parses.items():
        if compound in R334_BASELINE:
            continue
        if parse["tier"] == "TIER1":
            new_t1.append(parse)
        elif parse["tier"] == "TIER2":
            new_t2.append(parse)
        elif parse["tier"] == "TIER3":
            new_t3.append(parse)
    add(f"   NEW TIER-1 readings: {len(new_t1)}")
    for p in new_t1:
        add(f"     {p['compound']}: {compositional_reading(p)}")
    add(f"   NEW TIER-2 readings: {len(new_t2)}")
    for p in new_t2:
        add(f"     {p['compound']}: {compositional_reading(p)}")
    add(f"   NEW TIER-3 readings: {len(new_t3)}")
    for p in new_t3[:10]:
        add(f"     {p['compound']}: {compositional_reading(p)}")
    if len(new_t3) > 10:
        add(f"     ... and {len(new_t3) - 10} more TIER-3 readings")
    add("")

    # ---- H. Honest caveats ----
    add(bar)
    add("H.  HONEST CAVEATS")
    add(sub)
    add("  1. Compositional parsing is INTERPRETIVE.  LinA has no attested")
    add("     word-division markers.  Morpheme boundaries are HYPOTHESISED.")
    add("  2. A compound can have MULTIPLE VALID parses.  We report the")
    add("     highest-scoring parse but other parses may be equally")
    add("     defensible (or all parses may be wrong).")
    add("  3. The morpheme dictionary is built on R334+R338+R341 CANDIDATE")
    add("     morpheme identifications.  These are themselves hypotheses;")
    add("     a TIER-1 compositional reading inherits the TIER-1 hypothesis")
    add("     status of its component morphemes, NOT certainty.")
    add("  4. Long compounds (e.g. the 16-syl A-RA-KO-KU-ZU-...) may be:")
    add("       (a) running text without word-separators,")
    add("       (b) multi-name lists,")
    add("       (c) accidentally-concatenated tokens in transliteration.")
    add("     R344 attempts a parse for completeness; it does NOT claim")
    add("     these tokens are single lexemes.")
    add("  5. The position-mismatch penalty is heuristic.  LinA word")
    add("     order is unknown; an alleged 'prefix' could appear internally")
    add("     in a true LinA compound.")
    add("  6. Scoring weights (T1*3, T2*2, T3*1, clean parse +2) are")
    add("     ad-hoc.  Different weightings would re-rank parses.  The")
    add("     R344 ranking is not authoritative.")
    add("  7. LinA remains undeciphered.  These are CANDIDATE compositional")
    add("     readings, decipherment HYPOTHESES not established translations.")
    add("")

    add(bar)
    add("END OF R344 REPORT")
    add(bar)

    text = "\n".join(lines) + "\n"
    OUT_PATH.write_text(text, encoding="utf-8")
    print(f"WROTE {OUT_PATH}")
    print(f"  bytes: {OUT_PATH.stat().st_size}")
    print(f"  lines: {len(lines)}")
    print(f"  multi-stem tokens (>=6 syl): {len(long_toks)}")
    print(f"  TIER1 readings (excl R334 baseline): {len(new_t1)}")
    print(f"  TIER2 readings (excl R334 baseline): {len(new_t2)}")
    print(f"  TIER3 readings (excl R334 baseline): {len(new_t3)}")


if __name__ == "__main__":
    main()
