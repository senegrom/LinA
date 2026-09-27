#!/usr/bin/env python3
"""
R317 -- SOUND-CORRESPONDENCE COGNATE TEST (PHILOLOGICAL DISCIPLINE)
==================================================================

Question
========
Skeleton matching (R273 / R263 / R251) is a coarse phonotactic
heuristic. It tests whether the consonant skeletons of LinA tokens
and Anatolian-area lexemes overlap; it does NOT check whether the
proposed cognates exhibit REGULAR sound-correspondences across the
inventory.

A more rigorous philological test is INTERNAL CONSISTENCY of sound
correspondences. If LinA "KU" is proposed cognate with Anatolian
"k(u)" in some pairs but with "g" or "h" in others, the cognate set
is inconsistent and provides no philological credibility -- the
"matches" are skeleton chance-floor at best.

Specifically (the working hypothesis):
  - LinA "k"      -> Hittite/Luwic "k"           (no merger expected)
  - LinA "p"      -> Hittite/Luwic "p"           (no merger expected)
  - LinA "r"      -> Luwic "r"                   (Luwic preserves)
  - LinA "s"      -> Hittite/Luwic "s"
  - LinA "t"      -> Hittite/Luwic "t"
  - LinA "n"      -> Hittite/Luwic "n"
  - LinA "m"      -> Hittite/Luwic "m"
  - LinA "j"      -> Hittite/Luwic "y/i" or "0"
  - LinA "w"      -> Hittite/Luwic "w" or "0"
  - LinA vowels are usually rendered as the Anatolian vowel literally

Test
====
For each proposed LinA-Anatolian cognate pair from R251/R263/R277/
R282, align the LinA syllabogram letters to the Anatolian phonemes
and tabulate the implied correspondence. Then ask: for each LinA
letter (KA, KU, KI, etc.) that appears in MULTIPLE proposed
cognates, are the proposed Anatolian phonemes CONSISTENT?

Method
======
1. Build a fixed candidate-cognate inventory of ~25 LinA-Anatolian
   pairs from the R251/R263 STRONG matches.
2. For each pair, perform a simple positional alignment:
   strip LinA syllable hyphens, get the syllable letters; for the
   Anatolian token, extract the phonemic skeleton (preserving the
   stop/sibilant/nasal/liquid consonants and the vowels).
3. For each LinA syllabogram letter (treated as the consonant-onset
   of the syllable, e.g. "KU" -> "k"), record the Anatolian phoneme
   it appears to correspond to.
4. For each LinA letter, compute the distribution of correspondences
   across the inventory. If a letter shows a single dominant phoneme
   (>= 70% of occurrences), it is INTERNALLY CONSISTENT.
5. Tally consistency rate (% of LinA letters that are single-valued)
   and identify the most/least consistent letters.

Honest framing
==============
- This is a relatively WEAK philological test. Real philology
  requires reconstructing proto-forms and demonstrating regular
  derivation chains.
- The candidate-cognate set is SMALL (~25 pairs). With small N,
  "internal consistency" can arise by chance.
- LinA is undeciphered; the phonetic value of each syllabogram is
  inferred from LinB readings, but this is itself a hypothesis.
- The test is REVELATORY rather than confirmatory: if the proposed
  cognates show different Anatolian correspondences for the same
  LinA letter, that is positive evidence AGAINST genuine cognacy.
- A "PASS" of consistency does NOT prove cognacy -- it only
  removes one obvious disqualifier.

Stdlib only, Python 3.14.

Output
======
E:/OneDrive/Coding/LinA/analysis/r317_sound_correspondence_cognacy_results.txt
"""
from __future__ import annotations

import math
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

# -----------------------------------------------------------------
# 0.  PATHS
# -----------------------------------------------------------------
ROOT = Path("E:/OneDrive/Coding/LinA")
OUT_PATH = ROOT / "analysis" / "r317_sound_correspondence_cognacy_results.txt"


# -----------------------------------------------------------------
# 1.  PROPOSED LinA -> Anatolian COGNATE INVENTORY
# -----------------------------------------------------------------
# Each entry is:
#   (lina_token, anat_token, anat_language, semantic_class, source_round,
#    note)
#
# All pairs are drawn from R251 STRONG matches (Hittite/Luwian toponym
# substratum) and R263 STRONG head-to-head matches (Luwic theonyms
# and toponyms). Where a token has multiple proposed matches we keep
# the strongest / most-discussed.
#
# Languages: 'Luw' = cuneiform/hieroglyphic Luwian, 'Lyc' = Lycian,
# 'Car' = Carian, 'Hit' = Hittite, 'Hat' = Hattic.

COGNATES: List[Tuple[str, str, str, str, str, str]] = [
    # ---- TOPONYMS (R251/R263 STRONG) ----
    ("KU-NI-SU",       "Kaunos",      "Car/Lyc", "TOPONYM",   "R263",
     "Knossos candidate ~ Carian Kaunos (DIRECT skel)"),
    ("TU-RU-SA",       "Tarsa",       "Luw",     "TOPONYM",   "R263",
     "Cilician Tarsa (DIRECT skel)"),
    ("PA-I-TO",        "Hipatu",      "Luw",     "TOPONYM",   "R263",
     "Phaistos ~ Luwic theonym Hipatu (DIRECT)"),
    ("KU-PA-NU",       "Pina",        "Lyc",     "TOPONYM",   "R263",
     "LinA toponym ~ Lycian Pina(ra)"),
    ("I-DA",           "Ide",         "Luw",     "TOPONYM",   "R251",
     "Mt Ida; Ide/Idaian mountain (Bryce 2005)"),
    # ---- THEONYMS (R263 STRONG) ----
    ("JA-SA-SA-RA-ME", "Sarruma",     "Luw",     "THEONYM",   "R263",
     "Lady epithet ~ Sarruma (DIRECT skel)"),
    ("A-SA-SA-RA-ME",  "Sarruma",     "Luw",     "THEONYM",   "R263",
     "initial-vowel variant"),
    ("SA-SA-RA-ME",    "Sarruma",     "Luw",     "THEONYM",   "R263",
     "short-form variant"),
    ("DA-MA-TE",       "Demeter",     "Gk-sub",  "THEONYM",   "R317",
     "Damater (Greek; the substrate hypothesis form)"),
    ("I-DA-MA-TE",     "Demeter",     "Gk-sub",  "THEONYM",   "R317",
     "Idaian Mother (Greek substrate)"),
    # ---- DISPUTED THEONYM (R251/R250) ----
    ("A-PA-NI",        "Apaliunas",   "Luw",     "THEONYM",   "R251",
     "Apaliunas/Apulunas ~ Apollon (disputed)"),
    # ---- HEADER MATCHES (R263 STRONG; CULT_VERB role) ----
    ("A-TA-I-WA-JA",   "titai",       "Luw",     "CULT_VERB", "R263",
     "primary header ~ Luw titai 'consecrate'"),
    ("A-TA-I-DE-KA",   "titai",       "Luw",     "CULT_VERB", "R263",
     "header variant"),
    ("A-NA-TI-WA-JA",  "anta-",       "Luw",     "CULT_VERB", "R263",
     "header variant ~ Luw anta- 'call upon'"),
    ("JA-TA-I-U-JA",   "titai",       "Luw",     "CULT_VERB", "R263",
     "Apodoulou header"),
    # ---- DIVERGENT-MATCH GROUP (THEONYM where LinA same letters get
    # different Anat correspondences) ----
    ("JA-DI-KI-TE",    "Kataha",      "Hat",     "THEONYM",   "R263",
     "Diktean goddess ~ Hattic Kataha (INFIX-REV)"),
    ("JA-DI-KI-TU",    "Kataha",      "Hat",     "THEONYM",   "R263",
     "vocative/locative variant"),
    ("A-DI-KI-TE",     "Kataha",      "Hat",     "THEONYM",   "R263",
     "initial-vowel variant"),
    # ---- APPELL MATCHES (R263 STRONG) ----
    ("DU-PU2-RE",      "dupaduparsa", "Luw",     "APPELL",    "R263",
     "epithet ~ Luw dupaduparsa cult-dance"),
    ("PA3-NI-WI",      "Pina",        "Lyc",     "APPELL",    "R263",
     "epithet ~ Lycian Pina (DIRECT)"),
    ("RI-SU-MA",       "Wurushemu",   "Hat",     "APPELL",    "R263",
     "epithet ~ Hattic sun-goddess Wurushemu (DIRECT)"),
    ("DI-RI-NA",       "Hannahanna",  "Hat",     "APPELL",    "R263",
     "root ~ Hattic Hannahanna"),
    ("A-RE-PI-RE-NA",  "parna",       "Luw",     "APPELL",    "R263",
     "compound ~ Luwic parna 'house/temple'"),
    # ---- ADDITIONAL R251 hittite toponyms (for completeness) ----
    ("U-NA-KA-NA-SI",  "Kaunos",      "Car/Lyc", "THEONYM",   "R263",
     "Una-kanasi ~ Kaunos (INFIX-REV)"),
]


# -----------------------------------------------------------------
# 2.  PHONEME EXTRACTION HELPERS
# -----------------------------------------------------------------
def lina_letters(token: str) -> List[str]:
    """
    Split a LinA token like 'KU-NI-SU' into syllabogram letters
    ['KU', 'NI', 'SU']. Strips subscripts (e.g. PA3 -> PA, PU2 -> PU).
    """
    out: List[str] = []
    for syl in token.split("-"):
        s = re.sub(r"[0-9]+$", "", syl)  # strip trailing digits
        s = re.sub(r"\*[0-9A-Z]+", "", s)
        if s:
            out.append(s.upper())
    return out


def syllabogram_consonant(syl: str) -> str:
    """
    Return the consonant ONSET of a LinA syllabogram.
      'KU' -> 'K'
      'A'  -> '' (vowel-only)
      'JA' -> 'J'
    """
    if not syl:
        return ""
    c0 = syl[0]
    if c0 in "AEIOU":
        return ""  # vowel-initial syllable
    return c0


def syllabogram_vowel(syl: str) -> str:
    """
    Return the vowel of a LinA syllabogram.
      'KU' -> 'U'
      'A'  -> 'A'
      'JA' -> 'A'
    """
    for c in syl:
        if c in "AEIOU":
            return c
    return ""


def anat_phonemes(token: str) -> str:
    """
    Reduce an Anatolian-area lexeme to its phoneme sequence (lower-case,
    preserves vowels and consonants but normalises digraphs).
    Examples:
      'Kaunos'      -> 'kaunos'
      'Sarruma'     -> 'sarruma'
      'Apaliunas'   -> 'apaliunas'
      'Tarsa'       -> 'tarsa'
      'titai'       -> 'titai'
      'Demeter'     -> 'demeter'
      'parna'       -> 'parna'
      'Pina'        -> 'pina'
      'dupaduparsa' -> 'dupaduparsa'
      'Wurushemu'   -> 'wurushemu'   (sh kept as digraph -> s)
      'Kataha'      -> 'kataha'      (h preserved)
      'Hannahanna'  -> 'hannahanna'
      'Hipatu'      -> 'hipatu'
      'titai'       -> 'titai'
      'anta-'       -> 'anta'         (strip hyphen)
      'Ide'         -> 'ide'
    """
    s = token.lower().strip().strip("-")
    s = s.replace("sh", "s")  # sh digraph -> s (Hittite/Hurrian convention)
    s = s.replace("kh", "k")
    s = s.replace("th", "t")
    s = s.replace("ph", "p")
    s = re.sub(r"[^a-z]", "", s)
    return s


# -----------------------------------------------------------------
# 3.  ALIGNMENT: LinA SYLLABLE LETTERS -> Anatolian PHONEMES
# -----------------------------------------------------------------
# For each LinA token, we extract the syllabogram sequence, get each
# syllabogram's expected consonant + vowel, and we attempt a greedy
# positional alignment with the Anatolian phoneme string.
#
# We DO NOT force every LinA syllabogram to align with an Anatolian
# phoneme. We attempt a left-anchored greedy alignment, allowing some
# Anatolian phonemes to be "extra" (e.g. word-final -s of Greek
# nominative, or the n in Apaliunas/Apollo). The alignment is a best-
# effort approximation rather than a forced 1:1 mapping.
#
# Output per LinA syllabogram is a tuple:
#   (lina_syll, anat_onset_phoneme_or_"", anat_vowel_or_"")
# We collect these per-syllabogram correspondences across the entire
# inventory and then aggregate per syllabogram.

def align_pair(lina: str, anat: str) -> List[Tuple[str, str, str]]:
    """
    Best-effort positional alignment of LinA syllables to Anatolian
    phonemes. Returns a list of (lina_syll, anat_cons, anat_vowel)
    tuples, one per LinA syllable.

    Strategy:
      1. Get LinA syllable list.
      2. Get Anatolian phoneme string.
      3. Walk through the Anatolian string and pair each LinA syllable
         with one Anatolian C+V "syllable". Skip leading Anat consonants
         that don't match (rare), and skip excess Anat phonemes at the
         end (the inflectional tail).
    """
    syls = lina_letters(lina)
    phon = anat_phonemes(anat)

    out: List[Tuple[str, str, str]] = []
    i = 0  # pointer into phon
    for syl in syls:
        cons = syllabogram_consonant(syl).lower()  # e.g. 'k', 'r', ''
        vow = syllabogram_vowel(syl).lower()       # e.g. 'u', 'a'

        # Skip Anatolian phonemes that don't align with cons.
        # Try to find the next matching consonant first.
        if cons:
            # Look for cons within the next 3 phonemes (allow small skip)
            j = i
            found = -1
            # Direct match
            while j < min(i + 3, len(phon)):
                if phon[j] == cons:
                    found = j
                    break
                # Accept some near-matches under standard ANE
                # transliteration conventions:
                if cons == "k" and phon[j] in "kgq":
                    found = j; break
                if cons == "p" and phon[j] in "pb":
                    found = j; break
                if cons == "t" and phon[j] in "td":
                    found = j; break
                if cons == "s" and phon[j] in "sz":
                    found = j; break
                if cons == "r" and phon[j] in "rl":
                    found = j; break
                if cons == "n" and phon[j] in "n":
                    found = j; break
                if cons == "m" and phon[j] in "m":
                    found = j; break
                if cons == "w" and phon[j] in "wv":
                    found = j; break
                if cons == "j" and phon[j] in "yj":
                    found = j; break
                if cons == "q" and phon[j] in "kqg":
                    found = j; break
                if cons == "d" and phon[j] in "dt":
                    found = j; break
                j += 1
            if found == -1:
                # No match for this consonant; record absent and don't
                # advance phoneme pointer.
                out.append((syl, "", ""))
                continue
            else:
                anat_cons = phon[found]
                # Now look for vowel immediately after
                k = found + 1
                if k < len(phon) and phon[k] in "aeiou":
                    anat_vow = phon[k]
                    i = k + 1
                else:
                    anat_vow = ""
                    i = found + 1
                out.append((syl, anat_cons, anat_vow))
        else:
            # Vowel-only LinA syllable (A, E, I, O, U, JA-class*)
            # Try to find the next matching vowel
            j = i
            found = -1
            while j < min(i + 3, len(phon)):
                if phon[j] in "aeiou":
                    found = j
                    break
                j += 1
            if found == -1:
                out.append((syl, "", ""))
                continue
            else:
                anat_vow = phon[found]
                i = found + 1
                out.append((syl, "", anat_vow))
    return out


# -----------------------------------------------------------------
# 4.  CONSISTENCY METRICS
# -----------------------------------------------------------------
def build_correspondence_table(
    pairs: List[Tuple[str, str, str, str, str, str]]
) -> Dict[str, Counter]:
    """
    For each LinA syllabogram, build a Counter of observed Anatolian
    correspondences (consonant+vowel as a 2-char string, e.g. 'ka',
    'tu', or '_a' if no consonant was matched, or '__' if neither).
    """
    table: Dict[str, Counter] = defaultdict(Counter)
    for lina, anat, lang, sem, src, note in pairs:
        align = align_pair(lina, anat)
        for syl, c, v in align:
            corr = (c or "_") + (v or "_")
            table[syl][corr] += 1
    return table


def per_letter_consistency(table: Dict[str, Counter]) -> Dict[str, dict]:
    """
    For each LinA syllabogram with >= 2 occurrences, compute:
      - total_occurrences
      - n_distinct_correspondences
      - dominant_correspondence
      - dominant_share (count / total)
      - consistent (True if dominant_share >= 0.70)
    """
    out: Dict[str, dict] = {}
    for syl, ctr in table.items():
        total = sum(ctr.values())
        if total < 2:
            # Too few to test consistency
            dom, dom_count = ctr.most_common(1)[0] if ctr else ("__", 0)
            out[syl] = {
                "total": total,
                "n_distinct": len(ctr),
                "dominant": dom,
                "dominant_share": (dom_count / total) if total else 0.0,
                "consistent": None,  # not testable
                "histogram": dict(ctr),
            }
            continue
        dom, dom_count = ctr.most_common(1)[0]
        share = dom_count / total
        out[syl] = {
            "total": total,
            "n_distinct": len(ctr),
            "dominant": dom,
            "dominant_share": share,
            "consistent": share >= 0.70,
            "histogram": dict(ctr),
        }
    return out


def per_consonant_consistency(
    pairs: List[Tuple[str, str, str, str, str, str]]
) -> Dict[str, Counter]:
    """
    Reduce per-syllable correspondences to per-CONSONANT-class
    correspondences. For each LinA initial consonant (k, t, p, s, r, n,
    m, w, j, d, q), tally the observed Anatolian onset.
    """
    table: Dict[str, Counter] = defaultdict(Counter)
    for lina, anat, lang, sem, src, note in pairs:
        align = align_pair(lina, anat)
        for syl, c, v in align:
            cons = syllabogram_consonant(syl).lower()
            if not cons:
                continue
            target = c or "_"
            table[cons][target] += 1
    return table


# -----------------------------------------------------------------
# 5.  REPORTING
# -----------------------------------------------------------------
def emit(lines: List[str], s: str = "") -> None:
    lines.append(s)


def hr(lines: List[str], c: str = "=", n: int = 78) -> None:
    emit(lines, c * n)


def format_histogram(h: Dict[str, int], total: int) -> str:
    items = sorted(h.items(), key=lambda kv: -kv[1])
    parts = []
    for key, cnt in items:
        share = cnt / total if total else 0.0
        parts.append(f"{key}:{cnt}({share*100:.0f}%)")
    return "  ".join(parts)


def main() -> None:
    lines: List[str] = []

    hr(lines)
    emit(lines, "R317 -- SOUND-CORRESPONDENCE COGNATE TEST (PHILOLOGICAL DISCIPLINE)")
    hr(lines)
    emit(lines)
    emit(lines, "Test whether proposed LinA -> Anatolian cognate pairs (from R251 /")
    emit(lines, "R263 / R277 / R282 STRONG matches) exhibit INTERNAL CONSISTENCY in")
    emit(lines, "their implied sound-correspondences. Skeleton matching alone is a")
    emit(lines, "coarse phonotactic heuristic; sound-correspondence consistency is")
    emit(lines, "a stricter philological discipline.")
    emit(lines)
    emit(lines, f"Cognate-pair inventory : {len(COGNATES)} pairs.")
    emit(lines, "Source rounds          : R251, R263, R277, R282 (LinA <-> Anatolian).")
    emit(lines, "Methods                : positional alignment + per-syllabogram")
    emit(lines, "                          correspondence tally + consistency rate.")
    emit(lines)

    # ---- Per-cognate alignment table ----
    hr(lines)
    emit(lines, "1.  PER-COGNATE ALIGNMENT TABLE")
    hr(lines)
    emit(lines)
    emit(lines, "Each row: LinA syllable -> Anatolian (cons + vowel). '_' = no align.")
    emit(lines)

    for lina, anat, lang, sem, src, note in COGNATES:
        align = align_pair(lina, anat)
        emit(lines, f"  {lina:<20} ~ {anat:<14} [{lang:<7}] {sem:<10} ({src})")
        emit(lines, f"      {note}")
        emit(lines, f"      LinA phon : {anat_phonemes(anat)}")
        pair_str = "  ".join(
            f"{syl}->{(c or '_')}{(v or '_')}" for syl, c, v in align
        )
        emit(lines, f"      Align     : {pair_str}")
        emit(lines)

    # ---- Per-syllable correspondence histogram ----
    table = build_correspondence_table(COGNATES)
    consistency = per_letter_consistency(table)

    hr(lines)
    emit(lines, "2.  PER-LinA-SYLLABLE CORRESPONDENCE HISTOGRAM")
    hr(lines)
    emit(lines)
    emit(lines, f"  {'LinA':<6} {'N':<4} {'#Dist':<6} {'Dominant':<10} {'Share':<7} {'Cons?':<6} Histogram")
    emit(lines, "  " + "-" * 90)
    for syl in sorted(consistency.keys()):
        info = consistency[syl]
        cons_str = ("yes" if info["consistent"] is True
                    else "no" if info["consistent"] is False
                    else "n/a")
        share_str = f"{info['dominant_share']*100:.0f}%"
        hist_str = format_histogram(info["histogram"], info["total"])
        emit(
            lines,
            f"  {syl:<6} {info['total']:<4} {info['n_distinct']:<6} "
            f"{info['dominant']:<10} {share_str:<7} {cons_str:<6} {hist_str}"
        )
    emit(lines)

    # ---- Per-consonant-class consistency (collapses KU/KA/KI/etc. to K) ----
    cons_table = per_consonant_consistency(COGNATES)
    hr(lines)
    emit(lines, "3.  PER-CONSONANT-CLASS CORRESPONDENCE")
    hr(lines)
    emit(lines)
    emit(lines, "Collapses syllabogram KU/KA/KI/KE/KO -> consonant 'k', etc.")
    emit(lines, "This is the SAME test, asking: when LinA writes a syllable with")
    emit(lines, "initial 'k', does the proposed Anatolian cognate show 'k' there?")
    emit(lines)
    emit(lines, f"  {'LinA':<5} {'N':<4} {'#Dist':<6} {'Dominant':<5} {'Share':<7} {'Cons?':<6} Histogram")
    emit(lines, "  " + "-" * 90)

    cons_consistency: Dict[str, dict] = {}
    for cons in sorted(cons_table.keys()):
        ctr = cons_table[cons]
        total = sum(ctr.values())
        if total == 0:
            continue
        dom, dom_count = ctr.most_common(1)[0]
        share = dom_count / total
        is_consistent = share >= 0.70 if total >= 2 else None
        cons_consistency[cons] = {
            "total": total,
            "n_distinct": len(ctr),
            "dominant": dom,
            "share": share,
            "consistent": is_consistent,
        }
        cons_str = ("yes" if is_consistent is True
                    else "no" if is_consistent is False
                    else "n/a")
        share_str = f"{share*100:.0f}%"
        hist_str = format_histogram(dict(ctr), total)
        emit(
            lines,
            f"  {cons:<5} {total:<4} {len(ctr):<6} {dom:<5} "
            f"{share_str:<7} {cons_str:<6} {hist_str}"
        )
    emit(lines)

    # ---- Overall consistency rate ----
    hr(lines)
    emit(lines, "4.  OVERALL CONSISTENCY METRICS")
    hr(lines)
    emit(lines)

    testable_syls = [s for s, info in consistency.items()
                     if info["consistent"] is not None]
    consistent_syls = [s for s in testable_syls
                       if consistency[s]["consistent"]]
    syl_rate = (len(consistent_syls) / len(testable_syls)
                if testable_syls else 0.0)

    testable_cons = [c for c, info in cons_consistency.items()
                     if info["consistent"] is not None]
    consistent_cons = [c for c in testable_cons
                       if cons_consistency[c]["consistent"]]
    cons_rate = (len(consistent_cons) / len(testable_cons)
                 if testable_cons else 0.0)

    emit(lines, f"  Testable syllabograms  (>= 2 occurrences) : {len(testable_syls)}")
    emit(lines, f"  Consistent syllabograms (>=70% dominant)  : {len(consistent_syls)}")
    emit(lines, f"  Per-syllabogram consistency rate          : {syl_rate*100:.1f}%")
    emit(lines)
    emit(lines, f"  Testable consonant classes (>= 2 occ)     : {len(testable_cons)}")
    emit(lines, f"  Consistent consonant classes (>=70%)      : {len(consistent_cons)}")
    emit(lines, f"  Per-consonant-class consistency rate      : {cons_rate*100:.1f}%")
    emit(lines)

    # ---- Most consistent / inconsistent ----
    hr(lines)
    emit(lines, "5.  MOST-CONSISTENT / MOST-INCONSISTENT CORRESPONDENCES")
    hr(lines)
    emit(lines)
    emit(lines, "Most consistent (single-valued correspondence across >= 2 cognates):")
    for syl in sorted(testable_syls,
                      key=lambda s: -consistency[s]["dominant_share"]):
        info = consistency[syl]
        if info["consistent"]:
            emit(
                lines,
                f"    {syl:<6} -> {info['dominant']:<6}  "
                f"({info['total']} occ, {info['dominant_share']*100:.0f}%)"
            )
    emit(lines)
    emit(lines, "Inconsistent (multi-valued correspondences, dominant < 70%):")
    inconsistent = [s for s in testable_syls
                    if not consistency[s]["consistent"]]
    if inconsistent:
        for syl in sorted(inconsistent,
                          key=lambda s: consistency[s]["dominant_share"]):
            info = consistency[syl]
            emit(
                lines,
                f"    {syl:<6} -> dominant {info['dominant']} "
                f"({info['dominant_share']*100:.0f}%) but also: "
                f"{format_histogram(info['histogram'], info['total'])}"
            )
    else:
        emit(lines, "    (none)")
    emit(lines)

    # ---- Per-consonant breakdown ----
    emit(lines, "Per-consonant-class inconsistencies:")
    inconsistent_cons = [c for c in testable_cons
                         if not cons_consistency[c]["consistent"]]
    if inconsistent_cons:
        for cons in sorted(inconsistent_cons,
                           key=lambda c: cons_consistency[c]["share"]):
            info = cons_consistency[cons]
            ctr = cons_table[cons]
            emit(
                lines,
                f"    LinA '{cons}' -> dominant '{info['dominant']}' "
                f"({info['share']*100:.0f}%) but also: "
                f"{format_histogram(dict(ctr), info['total'])}"
            )
    else:
        emit(lines, "    (none)")
    emit(lines)

    # ---- Verdict ----
    hr(lines)
    emit(lines, "6.  VERDICT")
    hr(lines)
    emit(lines)

    syl_pass = syl_rate >= 0.70
    cons_pass = cons_rate >= 0.70

    emit(lines, f"  Per-syllabogram consistency rate : {syl_rate*100:.1f}%")
    emit(lines, f"  Per-consonant   consistency rate : {cons_rate*100:.1f}%")
    emit(lines)

    if syl_pass and cons_pass:
        verdict = "PASS"
        gloss = (
            "The proposed LinA -> Anatolian cognate set shows internal\n"
            "  consistency in its implied sound-correspondences. This\n"
            "  REMOVES one disqualifier (the cognate set is at least not\n"
            "  obviously refuted by scattered correspondences) but does NOT\n"
            "  prove genuine cognacy -- only that the proposed pairs are\n"
            "  consistent with a single sound-system mapping."
        )
    elif cons_pass and not syl_pass:
        verdict = "MIXED -- consonant level OK, syllable level inconsistent"
        gloss = (
            "The cognate set is consistent when reduced to consonant\n"
            "  classes (LinA 'k' -> Anatolian 'k', etc.) but inconsistent at\n"
            "  the finer syllabogram level (KU may map to different vowels\n"
            "  across cognates). This is what one would expect under\n"
            "  consonant-skeleton-matching CHANCE-FLOOR -- because the\n"
            "  skeleton matcher only cares about consonants. The cognate set\n"
            "  has WEAK philological credibility."
        )
    elif syl_pass and not cons_pass:
        verdict = "MIXED -- syllable level OK, consonant level inconsistent"
        gloss = (
            "Unusual outcome: syllabograms align but consonant classes do\n"
            "  not. This usually points to alignment artifacts."
        )
    else:
        verdict = "FAIL"
        gloss = (
            "The proposed cognate set fails internal consistency at both\n"
            "  the syllabogram and consonant-class levels. The pairs are\n"
            "  PHILOLOGICALLY INCONSISTENT: the SAME LinA letter is paired\n"
            "  with DIFFERENT Anatolian phonemes in different cognates.\n"
            "  This is strong evidence that the proposed cognate set is\n"
            "  skeleton-chance-floor and not genuine philological cognacy."
        )

    emit(lines, f"  VERDICT: {verdict}")
    emit(lines)
    for ln in gloss.splitlines():
        emit(lines, "  " + ln)
    emit(lines)

    # ---- Caveats ----
    hr(lines)
    emit(lines, "7.  CAVEATS")
    hr(lines)
    emit(lines)
    emit(lines, "  (a) Small N. The cognate set is ~25 pairs; many tokens are")
    emit(lines, "      variants of the same root (JA-SA-SA-RA-ME / A-SA-SA-RA-ME /")
    emit(lines, "      SA-SA-RA-ME), inflating consistency through trivial repetition.")
    emit(lines, "  (b) LinA is undeciphered. The phonetic value of each syllabogram")
    emit(lines, "      is inferred from LinB readings (LinB-LinA sign overlap is")
    emit(lines, "      partial; ~70 signs are shared). For unshared signs the LinA")
    emit(lines, "      reading is hypothesis only.")
    emit(lines, "  (c) Scholarly disagreement. Even for shared signs, scholars")
    emit(lines, "      disagree on the precise phonetic value (e.g. *56, *305-class).")
    emit(lines, "  (d) The cognate set is ITSELF the hypothesis. R251/R263/R277/R282")
    emit(lines, "      proposed these pairs; this round tests their internal")
    emit(lines, "      consistency but does NOT independently propose new cognates.")
    emit(lines, "  (e) Internal consistency does NOT prove cognacy. Two unrelated")
    emit(lines, "      languages can show the same phonotactic profile by chance,")
    emit(lines, "      especially over a small inventory.")
    emit(lines, "  (f) Alignment is left-anchored greedy; some matches may be missed")
    emit(lines, "      under more sophisticated alignment.")
    emit(lines)

    # ---- Write file ----
    OUT_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {OUT_PATH}")
    print(f"  syl consistency = {syl_rate*100:.1f}%")
    print(f"  cons consistency = {cons_rate*100:.1f}%")
    print(f"  verdict = {verdict}")


if __name__ == "__main__":
    main()
