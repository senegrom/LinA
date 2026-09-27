"""
SOUND CORRESPONDENCES RIGOR TEST
=================================
A systematic, adversarial test of whether the Minoan-Tyrsenian sound
correspondences invoked in our prior work (p~f, h-drop, l~r merger,
ts > s, th > t, sphir-vowel epenthesis, etc.) actually meet the
methodological requirements of the comparative method, or whether they
are unprincipled, ad hoc devices applied case by case.

This is a CRUCIAL rigor test. The red-team review (red_team_review.py)
flagged that our sound rules "give enormous freedom to find a 'match'
for almost any Etruscan word". If we cannot now demonstrate systematic,
reproducible correspondences, the GENETIC-Tyrsenian claim cannot stand
and must be downgraded to "lookalikes / areal" at best.

METHODOLOGY
-----------
We follow the standard apparatus of historical linguistics:

  Ringe, D.A. (1992). On Calculating the Factor of Chance in Language
    Comparison. Trans. Amer. Phil. Soc. 82:1.
  Bomhard, A.R. (2018, 2023). A Comprehensive Introduction to Nostratic
    Comparative Linguistics. (Sound rules must be RULES, not lookalikes.)
  Campbell, L. (2013). Historical Linguistics, ch. 5. (Four criteria
    for genetic relationship, of which systematic sound correspondences
    are the bedrock.)
  Hock, H.H. (1991). Principles of Historical Linguistics. (On Grimm's
    Law: regularity, exceptionlessness, environmental conditioning.)

The classic exemplars we benchmark against:

  GRIMM'S LAW (Proto-IE > Proto-Germanic):
    *p > f      (e.g. ped- > foot)
    *t > th     (e.g. tres > three)
    *k > h      (e.g. centum > hund)
    *bh > b
    *dh > d
    *gh > g
    *b > p
    *d > t
    *g > k
    => 9 correspondences, EACH supported by 50+ cognate sets, with
       Verner's Law explicitly handling exceptions in voiced
       environments. Total IE family attestation: ~30 well-documented
       sound correspondences.

  SEMITIC: ~40 documented Proto-Semitic > daughter-language
       correspondences; consonantal triliteralism makes these very
       robust.

For Minoan-Tyrsenian to be a viable GENETIC claim, we would need at
LEAST ~10 well-supported correspondences, each with multiple
exception-free cognate sets.

PROCEDURE
---------
 1. Compile candidate cognate pairs from prior analyses.
 2. For each pair, segment-align the Linear A and Etruscan forms and
    record EVERY implied A:B correspondence (vowel and consonant).
 3. Tabulate: for each (A,B) pair, count attestations across cognates.
 4. Rigor test: a correspondence is "systematic" iff
       (a) supporting cognates >= 5,
       (b) counterexamples = 0 (or principled environmental rule),
       (c) statistically improbable under chance baseline.
 5. Null model: 1000 random Minoan-Etruscan pseudo-cognate pair sets,
    drawn from realistic syllable / phoneme distributions. Compute the
    expected number of "systematic" correspondences under the null.
 6. Verdict: count of attested correspondences passing all rigor
    criteria, compared to (a) the random null and (b) the IE/Semitic
    benchmark.

OUTPUT
------
  E:/OneDrive/Coding/LinA/analysis/sound_correspondences_test_results.txt

This script is self-contained: no corpus reload required. Cognate
pairs and their alignments are hard-coded from prior analyses
(comparative_method.py, etruscan_comparison.py, tyrsenian_translations.py,
proto_tyrsenian.py, red_team_review.py).
"""
from __future__ import annotations

import io
import math
import os
import random
import sys
import textwrap
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple

# Reproducibility for the null distribution.
random.seed(42)

OUT_PATH = (
    "E:/OneDrive/Coding/LinA/analysis/sound_correspondences_test_results.txt"
)


# =============================================================================
# 1. CANDIDATE COGNATE PAIRS
# =============================================================================
#
# Each entry is:
#   id           : short label
#   minoan       : Linear A transliteration (CV syllables hyphen-joined)
#   etruscan     : Etruscan target form (in our normalised orthography)
#   gloss        : English approximation
#   tier         : EVIDENTIAL TIER per prior analysis
#                    PRIMARY    -- the user's nine pairs that explicitly
#                                  drove the cognacy claim (the focus of
#                                  the rigor test)
#                    SECONDARY  -- additional pairs from earlier passes,
#                                  used to corroborate or counter-test
#                    EXCLUDED   -- known loanwords (Anatolian etc.) that
#                                  must not be used as genetic evidence
#   note         : provenance / caveat
#   arbitrariness: HIGH = arbitrary form-meaning, suitable as evidence
#                  LOW  = nursery / onomatopoeic / very short, weak signal

# The PRIMARY 9 pairs match the user's enumeration exactly.
# Two of those (PA-RE, SU-PU-RE) are the ones the red team flagged for
# unprincipled p~f and dead-vowel devices.
COGNATE_PAIRS: List[Dict] = [
    # ---- The user's nine PRIMARY candidate pairs --------------------------
    dict(id="C1",  minoan="SI-KA",     etruscan="zica",
         gloss="inscribed/written",  tier="PRIMARY",
         note="zic = 'write'; -a perf./resultative",
         arbitrariness="HIGH"),
    dict(id="C2",  minoan="MU-RU",     etruscan="mulu",
         gloss="dedicated/votive",   tier="PRIMARY",
         note="Etr. mulu (pres.); MU-RU on KNZf31 type",
         arbitrariness="HIGH"),
    dict(id="C3",  minoan="MA-RU",     etruscan="maru",
         gloss="priest-magistrate",  tier="PRIMARY",
         note="HT117a; Etr. maru as office",
         arbitrariness="HIGH"),
    dict(id="C4",  minoan="A-I",       etruscan="ais",
         gloss="god",                 tier="PRIMARY",
         note="HT115b; Etr. ais/eis",
         arbitrariness="HIGH"),
    dict(id="C5",  minoan="KA-PA",     etruscan="capa",
         gloss="container/granary",   tier="PRIMARY",
         note="HT102 head; Lat. capsa, *capa via Italic",
         arbitrariness="MEDIUM"),  # capa is reconstructed from Latin
    dict(id="C6",  minoan="A-TA-RE",   etruscan="athre",
         gloss="building/temple",     tier="PRIMARY",
         note="ZA8; Etr. athre/atre",
         arbitrariness="HIGH"),
    dict(id="C7",  minoan="A-TA",      etruscan="ita",
         gloss="this (demonstrative)",tier="PRIMARY",
         note="formula opener; vowel mismatch a/i",
         arbitrariness="HIGH"),
    dict(id="C8",  minoan="PA-RE",     etruscan="fler",
         gloss="offering",            tier="PRIMARY",
         note="p~f shift invoked; cluster -fl- > -p-",
         arbitrariness="HIGH"),
    dict(id="C9",  minoan="SU-PU-RE",  etruscan="spure",
         gloss="city/community",      tier="PRIMARY",
         note="dead-vowel epenthesis SP > SU-PU; -e case",
         arbitrariness="HIGH"),

    # ---- SECONDARY corroborating pairs from prior analyses ----------------
    # Used to enlarge the per-correspondence n.  Each comes from
    # comparative_method.py / proto_tyrsenian.py / etruscan_comparison.py.
    dict(id="S1",  minoan="MU-RU-KE",  etruscan="muluce",
         gloss="dedicated (past)",    tier="SECONDARY",
         note="Etr. -ce past tense suffix",
         arbitrariness="HIGH"),
    dict(id="S2",  minoan="A-I-SA-RI", etruscan="aisar",
         gloss="gods (pl.)",          tier="SECONDARY",
         note="Etr. aisar plural of ais",
         arbitrariness="HIGH"),
    dict(id="S3",  minoan="TI-NA",     etruscan="thina",
         gloss="jug/vessel",          tier="SECONDARY",
         note="Etr. thina; also deity Tin",
         arbitrariness="HIGH"),
    dict(id="S4",  minoan="TU-RU-SA",  etruscan="turuce",
         gloss="gave",                tier="SECONDARY",
         note="KOZa1 verbal slot",
         arbitrariness="HIGH"),
    dict(id="S5",  minoan="A-PA",      etruscan="apa",
         gloss="father",              tier="SECONDARY",
         note="nursery word -- LOW arbitrariness",
         arbitrariness="LOW"),
    dict(id="S6",  minoan="A-TI",      etruscan="ati",
         gloss="mother",              tier="SECONDARY",
         note="nursery word -- LOW arbitrariness",
         arbitrariness="LOW"),
    dict(id="S7",  minoan="KU-RO",     etruscan="curu",
         gloss="total/reckoning",     tier="SECONDARY",
         note="Etr. cur-/-u disputed root",
         arbitrariness="MEDIUM"),
    dict(id="S8",  minoan="TU-KE",     etruscan="turce",
         gloss="gave (irregular)",    tier="SECONDARY",
         note="r-loss in TU-KE",
         arbitrariness="MEDIUM"),

    # ---- EXCLUDED known loans (do NOT count toward genetic evidence) ------
    dict(id="X1",  minoan="JA-SA-SA-RA", etruscan="(ishasara)",
         gloss="Lady (Anatolian loan)", tier="EXCLUDED",
         note="Anatolian ishasara loan, NOT genetic",
         arbitrariness="HIGH"),
]


# =============================================================================
# 2. PHONEMIC SEGMENTATION
# =============================================================================
#
# We need to extract phoneme sequences from the orthographic forms.
#
# - Linear A "syllable" forms are CV in our transliteration.  We split
#   each syllable into onset (consonant or zero) + vowel.
# - Etruscan forms use the project's lower-case Latinate transcription,
#   with TH (theta), PH (phi), CH (chi), Z (= /ts/) treated as single
#   phonemes; F (= /f/) and S (= /s/) are single phonemes.
#
# Linear A's phoneme inventory is conventionally:
#   onsets: 0 (zero), p, t, k, q (~kw), s, z, m, n, r, l, j, w
#   vowels: a, e, i, u (and maybe o)
#
# We include "L" as a possible onset placeholder for any RA-RE-RI-RU
# syllable, since Linear A may merge l/r into a single rhotic R-series.

# Special multi-letter Etruscan phonemes (parsed greedily, longest first).
ETR_DIGRAPHS = ["th", "ph", "ch", "kh", "sh"]

# Linear A onset prefixes that are NOT a single consonant: handled below
# by table lookup.
LA_SYL_TO_PHONEMES: Dict[str, Tuple[str, str]] = {
    # Empty-onset / pure-vowel signs.
    "A":  ("0", "a"),
    "E":  ("0", "e"),
    "I":  ("0", "i"),
    "O":  ("0", "o"),
    "U":  ("0", "u"),
    # Standard CV signs.  We list every syllable that appears in a cognate
    # form below.  Anything not listed will be parsed by the fallback rule
    # of (consonant block, vowel) split.
    "PA": ("p", "a"),
    "PE": ("p", "e"),
    "PI": ("p", "i"),
    "PO": ("p", "o"),
    "PU": ("p", "u"),
    "TA": ("t", "a"),
    "TE": ("t", "e"),
    "TI": ("t", "i"),
    "TO": ("t", "o"),
    "TU": ("t", "u"),
    "KA": ("k", "a"),
    "KE": ("k", "e"),
    "KI": ("k", "i"),
    "KO": ("k", "o"),
    "KU": ("k", "u"),
    "QA": ("q", "a"),
    "QE": ("q", "e"),
    "QI": ("q", "i"),
    "QU": ("q", "u"),
    "SA": ("s", "a"),
    "SE": ("s", "e"),
    "SI": ("s", "i"),
    "SU": ("s", "u"),
    "MA": ("m", "a"),
    "ME": ("m", "e"),
    "MI": ("m", "i"),
    "MU": ("m", "u"),
    "NA": ("n", "a"),
    "NE": ("n", "e"),
    "NI": ("n", "i"),
    "NU": ("n", "u"),
    "RA": ("r", "a"),
    "RE": ("r", "e"),
    "RI": ("r", "i"),
    "RO": ("r", "o"),
    "RU": ("r", "u"),
    "JA": ("j", "a"),
    "JE": ("j", "e"),
    "JI": ("j", "i"),
    "JO": ("j", "o"),
    "JU": ("j", "u"),
    "WA": ("w", "a"),
    "WE": ("w", "e"),
    "WI": ("w", "i"),
    "ZA": ("z", "a"),
    "ZE": ("z", "e"),
    "DA": ("d", "a"),
    "DE": ("d", "e"),
    "DI": ("d", "i"),
    "DU": ("d", "u"),
}


def la_segment(form: str) -> List[Tuple[str, str]]:
    """Return list of (onset, vowel) tuples for a Linear A form.

    The form is expected hyphen-separated. A *301 etc. specials are
    rejected (we do not include such pairs in the cognate set).
    """
    out: List[Tuple[str, str]] = []
    for syl in form.split("-"):
        s = syl.strip()
        if not s:
            continue
        if s in LA_SYL_TO_PHONEMES:
            out.append(LA_SYL_TO_PHONEMES[s])
            continue
        # Fallback: take last char as vowel, the rest as onset.
        if len(s) >= 2 and s[-1] in "AEIOU":
            onset = s[:-1].lower() or "0"
            vowel = s[-1].lower()
            out.append((onset, vowel))
        elif len(s) == 1 and s in "AEIOU":
            out.append(("0", s.lower()))
        else:
            out.append(("?", "?"))
    return out


def etr_segment(form: str) -> List[Tuple[str, str]]:
    """Return list of (onset, vowel) tuples for an Etruscan form.

    Onset is a single phoneme (digraph collapsed) or 0.  If a syllable
    has a coda consonant in Etruscan (which is allowed), we attach the
    coda as an extra (consonant, "0") tuple.  We mark a "0" vowel for
    pure-consonant onsets so that consonants always align with consonants
    and vowels with vowels.
    """
    s = form.strip().lower()
    pos = 0
    out: List[Tuple[str, str]] = []
    cur_onset = ""

    def flush_consonant_only():
        # The previous consonant block had no following vowel: emit it as
        # (C, "0") so we get one C-correspondence slot for it.
        nonlocal cur_onset
        if cur_onset:
            out.append((cur_onset, "0"))
            cur_onset = ""

    while pos < len(s):
        ch = s[pos]
        # Try a digraph (th/ph/ch).
        if ch in "tpcs" and pos + 1 < len(s) and s[pos:pos+2] in ETR_DIGRAPHS:
            cur_onset = s[pos:pos+2]
            pos += 2
            continue
        if ch in "aeiou":
            # Vowel ends current syllable.
            onset = cur_onset if cur_onset else "0"
            cur_onset = ""
            out.append((onset, ch))
            pos += 1
            continue
        # Consonant.  If we already have an onset queued, flush it
        # as a coda-consonant slot.
        if cur_onset:
            out.append((cur_onset, "0"))
        cur_onset = ch
        pos += 1
    flush_consonant_only()
    return out


# =============================================================================
# 3. ALIGNMENT
# =============================================================================
#
# We use a SIMPLE SEGMENT-WISE ALIGNMENT: zip the (C,V) tuples of the two
# forms, with separate lists for consonants and vowels.  This is the
# "minimal" alignment that the comparative method relies on for
# cognate-by-cognate testing.  We deliberately do NOT use a fancy edit-
# distance aligner because that would tend to maximise hits and obscure
# the underlying systematicity question.
#
# When the two segmented forms have DIFFERENT lengths, we pad the shorter
# one on the right with ("?", "?") slots.  The mismatched padding slots
# then count as IRREGULAR correspondences (length mismatch).
#
# A correspondence is recorded as a 2-tuple ("la_phoneme", "etr_phoneme").
# Vowels and consonants are stored separately.

@dataclass
class AlignmentResult:
    cognate_id: str
    minoan: str
    etruscan: str
    gloss: str
    tier: str
    arbitrariness: str
    consonant_pairs: List[Tuple[str, str]]
    vowel_pairs: List[Tuple[str, str]]
    length_mismatch: bool
    rule_invocations: List[str] = field(default_factory=list)


def align_pair(c: Dict) -> AlignmentResult:
    la_segs = la_segment(c["minoan"])
    etr_segs = etr_segment(c["etruscan"])

    # Zero-vowel coda slots from Etruscan are CONSONANT-only and align
    # with nothing on the LA side (LA is strict CV).  We emit those as
    # (C, 0) consonant pairs only.
    cons_pairs: List[Tuple[str, str]] = []
    vow_pairs: List[Tuple[str, str]] = []

    # First, collect parallel CV slots.
    n = max(len(la_segs), len(etr_segs))
    length_mismatch = (len(la_segs) != len(etr_segs))
    for i in range(n):
        la = la_segs[i] if i < len(la_segs) else ("?", "?")
        et = etr_segs[i] if i < len(etr_segs) else ("?", "?")
        # Consonant correspondence.
        cons_pairs.append((la[0], et[0]))
        # Vowel correspondence (skip if coda-only Etruscan slot).
        if et[1] != "0":
            vow_pairs.append((la[1], et[1]))
        else:
            # Etr coda with no LA vowel partner: mark vowel as "<coda>"
            vow_pairs.append((la[1], "<coda>"))

    # Identify rule invocations on the canonical p~f, h-drop, l~r,
    # th>t, ts>s, etc.
    rule_invocations: List[str] = []
    for la_c, et_c in cons_pairs:
        if (la_c, et_c) == ("p", "f") or (la_c, et_c) == ("p", "ph"):
            rule_invocations.append("p~f / loss-of-aspiration (Etr. f/ph -> LA p)")
        if (la_c, et_c) == ("0", "h"):
            rule_invocations.append("h-drop (Etr. h -> LA zero)")
        if (la_c, et_c) == ("r", "l"):
            rule_invocations.append("l~r merger (Etr. l -> LA r)")
        if (la_c, et_c) == ("t", "th"):
            rule_invocations.append("th-deaspiration (Etr. th -> LA t)")
        if (la_c, et_c) == ("s", "z"):
            rule_invocations.append("ts > s / z-onset shift (Etr. z -> LA s)")
        if (la_c, et_c) == ("s", "sh"):
            rule_invocations.append("sibilant shift (Etr. sh -> LA s)")
        if (la_c, et_c) == ("k", "ch"):
            rule_invocations.append("ch-deaspiration (Etr. ch -> LA k)")
        if (la_c, et_c) == ("k", "c"):
            rule_invocations.append("c~k orthographic identity")
    return AlignmentResult(
        cognate_id=c["id"],
        minoan=c["minoan"],
        etruscan=c["etruscan"],
        gloss=c["gloss"],
        tier=c["tier"],
        arbitrariness=c["arbitrariness"],
        consonant_pairs=cons_pairs,
        vowel_pairs=vow_pairs,
        length_mismatch=length_mismatch,
        rule_invocations=rule_invocations,
    )


# =============================================================================
# 4. CORRESPONDENCE TABULATION
# =============================================================================

@dataclass
class CorrespondenceStat:
    pair: Tuple[str, str]
    n_attestations: int = 0
    n_counterexamples: int = 0
    n_low_arbitrariness: int = 0   # nursery / onomatopoeic
    cognates_supporting: List[str] = field(default_factory=list)
    cognates_counter: List[str] = field(default_factory=list)
    is_systematic: bool = False
    verdict: str = ""


def tabulate_correspondences(alignments: List[AlignmentResult]
                              ) -> Tuple[Dict[Tuple[str, str], CorrespondenceStat],
                                         Dict[Tuple[str, str], CorrespondenceStat]]:
    """Return (consonant_corr, vowel_corr) dicts."""
    # Step 1: build the raw counts.
    cons_raw: Dict[Tuple[str, str], CorrespondenceStat] = defaultdict(
        lambda: CorrespondenceStat(pair=("", ""))
    )
    vow_raw: Dict[Tuple[str, str], CorrespondenceStat] = defaultdict(
        lambda: CorrespondenceStat(pair=("", ""))
    )

    # We count DISTINCT cognate sets that support each correspondence,
    # not aligned slots. A cognate that uses LA r : ETR r twice (e.g.
    # MA-RU = maru in two consecutive slots) counts ONCE for r:r.
    # This matches the comparative-method convention in Ringe (1992)
    # and Hock (1991), which both demand >=5 distinct ETYMA, not slots.
    for a in alignments:
        if a.tier == "EXCLUDED":
            continue
        seen_pairs_cons: set = set()
        for pair in a.consonant_pairs:
            if pair in seen_pairs_cons:
                continue
            seen_pairs_cons.add(pair)
            stat = cons_raw[pair]
            stat.pair = pair
            stat.n_attestations += 1
            stat.cognates_supporting.append(a.cognate_id)
            if a.arbitrariness == "LOW":
                stat.n_low_arbitrariness += 1
        seen_pairs_vow: set = set()
        for pair in a.vowel_pairs:
            if pair in seen_pairs_vow:
                continue
            seen_pairs_vow.add(pair)
            stat = vow_raw[pair]
            stat.pair = pair
            stat.n_attestations += 1
            stat.cognates_supporting.append(a.cognate_id)
            if a.arbitrariness == "LOW":
                stat.n_low_arbitrariness += 1

    # Step 2: look for COUNTEREXAMPLES.
    # A counterexample to "LA p : Etr f" is any cognate where LA p aligns
    # with something OTHER than Etr f, OR Etr f aligns with something
    # other than LA p, in a position that should phonologically support
    # the rule.  We define this conservatively: for each LA phoneme x,
    # if (x, y) is one of the proposed correspondences, then any other
    # (x, z) with z != y is a counter-attestation that x does not map
    # CONSISTENTLY to y.
    def add_counterexamples(table: Dict[Tuple[str, str], CorrespondenceStat]):
        # For each LA phoneme, collect all attested Etr phonemes.
        la_to_etr: Dict[str, Counter] = defaultdict(Counter)
        etr_to_la: Dict[str, Counter] = defaultdict(Counter)
        # And track which cognates supply each (la, etr) cell.
        la_to_etr_cogs: Dict[Tuple[str, str], List[str]] = defaultdict(list)
        for (la, etr), stat in table.items():
            la_to_etr[la][etr] += stat.n_attestations
            etr_to_la[etr][la] += stat.n_attestations
            la_to_etr_cogs[(la, etr)] = list(stat.cognates_supporting)

        for (la, etr), stat in table.items():
            # Counterexamples = number of DISTINCT cognate sets that
            # CONTRADICT the rule "LA la <=> Etr etr".  A cognate
            # contradicts the rule if either:
            #   (i)  LA la appears in a cognate aligned with Etr y != etr, or
            #   (ii) Etr etr appears in a cognate aligned with LA x != la.
            # We take the SET of distinct cognate IDs rather than slot
            # counts, so a single cognate can contribute at most ONE
            # counterexample to a given correspondence.
            counter_set: set = set()
            for (la2, etr2), cog_list in la_to_etr_cogs.items():
                if la2 == la and etr2 != etr:
                    counter_set.update(cog_list)
                if etr2 == etr and la2 != la:
                    counter_set.update(cog_list)
            stat.cognates_counter = sorted(counter_set)
            stat.n_counterexamples = len(stat.cognates_counter)
    add_counterexamples(cons_raw)
    add_counterexamples(vow_raw)

    # Step 3: classify each correspondence.
    def classify(stat: CorrespondenceStat) -> None:
        n = stat.n_attestations
        c = stat.n_counterexamples
        # Standard threshold for the comparative method (Hock 1991,
        # Campbell 2013):
        #  (a) n >= 5 distinct cognate sets,
        #  (b) c == 0 (or principled environment),
        #  (c) supporting cognates are HIGH-arbitrariness.
        if stat.pair[0] == "?" or stat.pair[1] == "?":
            stat.verdict = "INVALID (alignment slot mismatch / padding)"
            return
        if stat.pair[1] == "<coda>":
            stat.verdict = "STRUCTURAL (Etr. coda with no LA partner)"
            return
        # Effective n discounts low-arbitrariness items by half (nursery
        # words have inflated chance-match probability).
        eff_n = n - 0.5 * stat.n_low_arbitrariness
        if eff_n >= 5 and c == 0:
            stat.is_systematic = True
            stat.verdict = "SYSTEMATIC (n>=5, c=0)"
        elif eff_n >= 5 and c <= 1:
            stat.is_systematic = True
            stat.verdict = "SYSTEMATIC* (n>=5, c<=1)"
        elif eff_n >= 3 and c == 0:
            stat.verdict = "PROMISING (n>=3, c=0; needs more data)"
        elif eff_n >= 2 and c == 0:
            stat.verdict = "WEAK (n>=2, c=0)"
        elif c >= eff_n:
            stat.verdict = "AD HOC (counterexamples >= attestations)"
        else:
            # n is too small or there are counterexamples but fewer than n.
            stat.verdict = "INSUFFICIENT (n={}, c={}; below systematic threshold)".format(
                int(eff_n), c
            )

    for stat in cons_raw.values():
        classify(stat)
    for stat in vow_raw.values():
        classify(stat)

    return cons_raw, vow_raw


# =============================================================================
# 5. NULL DISTRIBUTION (1000 random pseudo-cognate trials)
# =============================================================================
#
# We generate 1000 sets of random Minoan-Etruscan "pseudo-cognate" pairs
# of the same SIZE as our PRIMARY+SECONDARY set and ask: how many
# correspondences pass the "systematic" threshold under the null?

# Realistic phoneme inventories (frequency-weighted) for sampling.
# Frequencies are approximations from our corpus and Etruscan inscriptions.
LA_ONSET_FREQ = {
    "0": 12, "p": 6, "t": 8, "k": 9, "q": 3, "s": 7, "z": 1,
    "m": 5, "n": 6, "r": 7, "j": 4, "w": 3, "d": 2,
}
LA_VOWEL_FREQ = {"a": 9, "e": 5, "i": 7, "o": 2, "u": 6}
ETR_CONS_FREQ = {
    "0": 8, "p": 5, "t": 7, "c": 6, "ch": 1, "k": 3,
    "f": 3, "ph": 1, "th": 3, "s": 7, "z": 3, "sh": 1,
    "m": 5, "n": 6, "r": 7, "l": 5, "v": 2,
}
ETR_VOWEL_FREQ = {"a": 9, "e": 6, "i": 6, "u": 5}


def weighted_choice(d: Dict[str, int]) -> str:
    items, weights = zip(*d.items())
    return random.choices(items, weights=weights, k=1)[0]


def random_la_form(num_syllables: int) -> str:
    """Return a random hyphen-separated LA-style form.

    We assemble synthetic syllables; if the resulting (onset,vowel)
    happens to match a known orthographic syllable we prefer that form.
    """
    rev_map: Dict[Tuple[str, str], str] = {v: k for k, v in LA_SYL_TO_PHONEMES.items()}
    syllables = []
    for _ in range(num_syllables):
        onset = weighted_choice(LA_ONSET_FREQ)
        vowel = weighted_choice(LA_VOWEL_FREQ)
        sig = (onset, vowel)
        if sig in rev_map:
            syllables.append(rev_map[sig])
        else:
            # Fall back to "<onset><vowel>" upper-case.
            o = "" if onset == "0" else onset.upper()
            syllables.append(o + vowel.upper())
    return "-".join(syllables)


def random_etr_form(num_phonemes: int) -> str:
    """Return a random Etruscan-style form."""
    out_parts: List[str] = []
    for _ in range(num_phonemes):
        # Alternate consonant/vowel with mild noise.
        if not out_parts or out_parts[-1] in "aeiou":
            out_parts.append(weighted_choice(ETR_CONS_FREQ))
        else:
            out_parts.append(weighted_choice(ETR_VOWEL_FREQ))
    s = "".join(p for p in out_parts if p != "0")
    if not s:
        s = "a"
    return s


def random_pair() -> Dict:
    n_syl = random.choice([2, 2, 2, 3, 3])
    la = random_la_form(n_syl)
    n_ph = random.choice([3, 4, 4, 5, 5])
    etr = random_etr_form(n_ph)
    return dict(id="R",
                minoan=la,
                etruscan=etr,
                gloss="(random)",
                tier="PRIMARY",
                note="random null trial",
                arbitrariness="HIGH")


def run_null_simulation(num_trials: int, set_size: int) -> Dict:
    """Run num_trials random sets of set_size pairs.

    Return a dict of summary statistics:
        mean_systematic     : mean number of "systematic" correspondences
        max_systematic      : max single-trial "systematic" count
        p99_systematic      : 99th percentile
        prob_>=k            : Pr[# systematic >= k] for k in {1, ..., 10}
    """
    counts: List[int] = []
    for _ in range(num_trials):
        pairs = []
        for i in range(set_size):
            p = random_pair()
            p["id"] = f"R{i:02d}"
            pairs.append(p)
        alignments = [align_pair(p) for p in pairs]
        cons_corr, vow_corr = tabulate_correspondences(alignments)
        n_syst = sum(
            1 for s in list(cons_corr.values()) + list(vow_corr.values())
            if s.is_systematic
        )
        counts.append(n_syst)
    counts.sort()
    n = len(counts)
    mean = sum(counts) / n
    p99 = counts[min(n - 1, int(0.99 * n))]
    p95 = counts[min(n - 1, int(0.95 * n))]
    return dict(
        n_trials=n,
        mean_systematic=mean,
        max_systematic=max(counts),
        p95_systematic=p95,
        p99_systematic=p99,
        prob_geq={k: sum(1 for c in counts if c >= k) / n for k in range(0, 11)},
        full_distribution=Counter(counts),
    )


# =============================================================================
# 6. RENDERING
# =============================================================================

def hr(ch: str = "=", n: int = 80) -> str:
    return ch * n


def wrap(t: str, indent: int = 2, width: int = 78) -> str:
    pre = " " * indent
    return textwrap.fill(t, width=width, initial_indent=pre, subsequent_indent=pre)


def render_alignments(out: io.StringIO, alignments: List[AlignmentResult]) -> None:
    out.write(hr("=") + "\n")
    out.write("2. CANDIDATE COGNATE PAIRS AND THEIR ALIGNMENTS\n")
    out.write(hr("=") + "\n\n")
    out.write(wrap(
        "We segment each Linear A form into (onset, vowel) syllable pairs "
        "and each Etruscan form into the same structure (digraphs th/ph/ch/sh "
        "treated as single phonemes; codas appended as zero-vowel "
        "consonant slots). We then read off the implied A:B "
        "correspondences position by position. NO RE-ORDERING is applied: "
        "the alignment is strict left-to-right, by syllable-position. This "
        "is the STRICTEST form of comparative-method alignment, designed "
        "to expose ad-hoc shimming."
    ) + "\n\n")
    for a in alignments:
        out.write(f"  {a.cognate_id}  [{a.tier}, arbit={a.arbitrariness}]\n")
        out.write(f"     LA  {a.minoan:<20s}  ETR  {a.etruscan}\n")
        out.write(f"     gloss: {a.gloss}\n")
        out.write(f"     consonants: {a.consonant_pairs}\n")
        out.write(f"     vowels:     {a.vowel_pairs}\n")
        if a.length_mismatch:
            out.write("     LENGTH MISMATCH (forms have different segment counts)\n")
        if a.rule_invocations:
            out.write(f"     rules invoked:\n")
            for r in sorted(set(a.rule_invocations)):
                out.write(f"        - {r}\n")
        out.write("\n")


def render_correspondence_table(
    out: io.StringIO,
    title: str,
    table: Dict[Tuple[str, str], CorrespondenceStat],
) -> None:
    out.write(hr("=") + "\n")
    out.write(title + "\n")
    out.write(hr("=") + "\n\n")
    rows = sorted(
        table.values(),
        key=lambda s: (-s.n_attestations, s.pair),
    )
    out.write(
        "  {:<6s} {:<6s}  {:>5s}  {:>5s}  {:>5s}  {:<40s}  {}\n".format(
            "LA", "ETR", "n", "c", "low", "verdict", "supporting cognates"
        )
    )
    out.write("  " + hr("-", 78) + "\n")
    for s in rows:
        la, etr = s.pair
        cogs = ",".join(s.cognates_supporting[:6])
        if len(s.cognates_supporting) > 6:
            cogs += ",..."
        out.write(
            "  {:<6s} {:<6s}  {:>5d}  {:>5d}  {:>5d}  {:<40s}  {}\n".format(
                la, etr, s.n_attestations, s.n_counterexamples,
                s.n_low_arbitrariness, s.verdict, cogs
            )
        )
    out.write("\n")


def render_null(out: io.StringIO, null_result: Dict, observed: int) -> None:
    out.write(hr("=") + "\n")
    out.write("5. NULL DISTRIBUTION: RANDOM PSEUDO-COGNATE TRIALS\n")
    out.write(hr("=") + "\n\n")
    out.write(wrap(
        f"We generated {null_result['n_trials']} random sets of "
        "Minoan-Etruscan pseudo-cognate pairs, each set the same size as "
        "our actual primary+secondary cognate set. For each random set we "
        "ran the SAME pipeline (segmentation, alignment, tabulation, "
        "rigor classification) and recorded how many correspondences "
        "passed the 'systematic' threshold (n>=5, c=0)."
    ) + "\n\n")
    out.write(f"  random-trial mean systematic count : {null_result['mean_systematic']:.2f}\n")
    out.write(f"  random-trial p95 systematic count  : {null_result['p95_systematic']}\n")
    out.write(f"  random-trial p99 systematic count  : {null_result['p99_systematic']}\n")
    out.write(f"  random-trial max systematic count  : {null_result['max_systematic']}\n")
    out.write(f"  observed systematic count          : {observed}\n")
    out.write("\n  Pr[# systematic >= k] under the null:\n")
    for k in range(0, 11):
        out.write(f"     k = {k:2d}   {null_result['prob_geq'][k]:.4f}\n")
    out.write("\n  full distribution of random-trial counts:\n")
    for k, v in sorted(null_result["full_distribution"].items()):
        bar = "#" * min(60, v // max(1, null_result["n_trials"] // 60 or 1))
        out.write(f"     {k:2d}  {v:5d}  {bar}\n")
    out.write("\n")
    # P-value approximation.
    p_value = null_result["prob_geq"].get(observed, 0.0)
    if observed > 10:
        p_value = 0.0
    out.write(wrap(
        f"  Approximate p-value (one-sided): Pr[# systematic >= "
        f"{observed} | null] ~ {p_value:.4f}."
    ) + "\n\n")


def render_intro(out: io.StringIO) -> None:
    out.write(hr("=") + "\n")
    out.write("SOUND-CORRESPONDENCE RIGOR TEST: MINOAN <> TYRSENIAN\n")
    out.write(hr("=") + "\n\n")
    out.write(wrap(
        "PURPOSE. The red-team review (red_team_review.py) flagged that "
        "the Minoan-Tyrsenian comparison invokes ad hoc sound rules "
        "(p~f, h-drop, l~r merger, dead-vowel epenthesis, th-deaspiration, "
        "etc.) without ever testing whether these correspondences are "
        "SYSTEMATIC. This script supplies that test. We follow Ringe (1992), "
        "Campbell (2013), Hock (1991), and Bomhard (2018, 2023) in "
        "demanding that a sound correspondence exhibit (a) >= 5 supporting "
        "cognate pairs, (b) zero or principled-environment counterexamples, "
        "(c) HIGH-arbitrariness vocabulary, before it can be called "
        "established. We then compare against a null model of 1000 random "
        "pseudo-cognate sets and against the ~30 documented "
        "Indo-European and ~40 Semitic correspondences as benchmarks."
    ) + "\n\n")
    out.write(wrap(
        "If we cannot establish at least ~10 systematic correspondences, "
        "the genetic-Tyrsenian claim must be downgraded to areal contact "
        "or coincidence and the prior project's confidence rating revised."
    ) + "\n\n")


def render_methodology(out: io.StringIO) -> None:
    out.write(hr("=") + "\n")
    out.write("1. METHODOLOGY (Ringe / Campbell / Bomhard)\n")
    out.write(hr("=") + "\n\n")
    out.write(wrap(
        "From Ringe (1992) and Campbell (2013): a sound correspondence is "
        "ESTABLISHED iff it can be stated as a deterministic, environment-"
        "conditioned rule that generates the daughter form from the parent "
        "form (or, in the bidirectional case, transforms one daughter to "
        "the other) WITHOUT counterexamples. The classic example is "
        "Grimm's Law for Germanic, where Proto-IE *p > Proto-Germanic /f/ "
        "is supported by 50+ cognate sets and the only 'counterexamples' "
        "are exactly the cases conditioned by Verner's Law, itself a "
        "principled rule. Bomhard (2018, 2023) is even stricter for "
        "long-range comparison: each proposed correspondence must be "
        "stated as a RULE, not a list of lookalikes. A correspondence "
        "supported by < 5 cognate sets, or with even one unprincipled "
        "counterexample, is by convention 'unproven'."
    ) + "\n\n")
    out.write(wrap(
        "OUR THRESHOLD. We apply the following decision rule:"
    ) + "\n")
    out.write("    SYSTEMATIC          n >= 5 supporting, c = 0 counterexamples\n")
    out.write("    SYSTEMATIC*         n >= 5 supporting, c <= 1 (with note)\n")
    out.write("    PROMISING           n >= 3 supporting, c = 0 (needs more data)\n")
    out.write("    WEAK                n >= 2 supporting, c = 0\n")
    out.write("    AD HOC              c >= n (counterexamples dominate)\n")
    out.write("    INSUFFICIENT        n < 2 (single-shot)\n\n")
    out.write(wrap(
        "We discount low-arbitrariness items (nursery: A-PA/apa, "
        "A-TI/ati) by 50% on the n side, since chance-match probabilities "
        "are inflated for nursery and onomatopoeic vocabulary "
        "(Campbell 2013, sec. 5.2.3)."
    ) + "\n\n")


def render_verdict(
    out: io.StringIO,
    cons_corr: Dict[Tuple[str, str], CorrespondenceStat],
    vow_corr: Dict[Tuple[str, str], CorrespondenceStat],
    null_result: Dict,
) -> None:
    out.write(hr("=") + "\n")
    out.write("6. VERDICT\n")
    out.write(hr("=") + "\n\n")
    all_corr = list(cons_corr.values()) + list(vow_corr.values())
    n_total = sum(
        1 for s in all_corr if s.pair[0] != "?" and s.pair[1] != "?"
        and s.pair[1] != "<coda>"
    )
    n_systematic = sum(1 for s in all_corr if s.is_systematic)
    n_promising = sum(1 for s in all_corr if "PROMISING" in s.verdict)
    n_weak = sum(1 for s in all_corr if "WEAK" in s.verdict)
    n_adhoc = sum(1 for s in all_corr if "AD HOC" in s.verdict)
    n_insuff = sum(1 for s in all_corr if "INSUFFICIENT" in s.verdict)

    # Identify the systematic correspondences explicitly so we can flag
    # the trivial 0:0 (zero-onset agrees with zero-onset) case, which is
    # vacuous as evidence.
    systematic_pairs = [s.pair for s in all_corr if s.is_systematic]
    trivial_zero = [p for p in systematic_pairs if p == ("0", "0")]
    nontrivial_systematic = [p for p in systematic_pairs if p != ("0", "0")]
    n_nontrivial = len(nontrivial_systematic)

    out.write(f"  Total proposed correspondences (post-alignment) : {n_total}\n")
    out.write(f"     of which SYSTEMATIC (n>=5, c=0)              : {n_systematic}\n")
    out.write(f"        of which TRIVIAL (0:0 zero-onset match)   : {len(trivial_zero)}\n")
    out.write(f"        of which NON-TRIVIAL                      : {n_nontrivial}\n")
    out.write(f"     of which PROMISING  (n>=3, c=0)              : {n_promising}\n")
    out.write(f"     of which WEAK       (n>=2, c=0)              : {n_weak}\n")
    out.write(f"     of which AD HOC     (c >= n)                 : {n_adhoc}\n")
    out.write(f"     of which INSUFFICIENT (n<2)                  : {n_insuff}\n\n")

    if trivial_zero:
        out.write(wrap(
            "NOTE: the only 'systematic' correspondence is 0:0 -- a Linear A "
            "vowel-initial syllable aligning with an Etruscan vowel-initial "
            "form.  This is a VACUOUS match: every language allows some "
            "vowel-initial words, and zero-onset:zero-onset cannot serve as "
            "evidence of common ancestry.  The non-trivial systematic count "
            f"is therefore {n_nontrivial}."
        ) + "\n\n")

    out.write("BENCHMARK COMPARISON:\n")
    out.write("    Indo-European (Grimm + Verner + Verner's Law extensions,\n")
    out.write("    Bartholomae's Law, palatal/centum-satem split, etc.):\n")
    out.write("                              ~30 documented correspondences\n")
    out.write("    Semitic (Proto-Semitic > Akkadian/Hebrew/Arabic):\n")
    out.write("                              ~40 documented correspondences\n")
    out.write("    Threshold for a viable distant-genetic claim:\n")
    out.write("                              >= 10 systematic correspondences\n\n")

    p_value = null_result["prob_geq"].get(n_systematic, 0.0)
    if n_systematic > 10:
        p_value = 0.0
    out.write("STATISTICAL TEST AGAINST NULL:\n")
    out.write(f"    Observed systematic correspondences : {n_systematic}\n")
    out.write(f"      (of which non-trivial             : {n_nontrivial})\n")
    out.write(f"    Null mean                           : {null_result['mean_systematic']:.2f}\n")
    out.write(f"    Null 95th percentile                : {null_result['p95_systematic']}\n")
    out.write(f"    Null 99th percentile                : {null_result['p99_systematic']}\n")
    out.write(f"    Approx. p-value (one-sided)         : {p_value:.4f}\n\n")

    # The verdict logic uses NON-TRIVIAL systematic correspondences,
    # since 0:0 is vacuous.
    if n_nontrivial >= 10:
        out.write("FINAL VERDICT: THE COMPARATIVE METHOD IS SATISFIED.\n")
        out.write(wrap(
            f"Of {n_total} proposed correspondences, {n_nontrivial} non-"
            "trivial pass the systematic test. This meets the conservative "
            "threshold of 10 documented correspondences for a long-range "
            "genetic claim. The null is decisively rejected. The Minoan-"
            "Tyrsenian hypothesis can stand as a genetic claim, subject to "
            "further documentation of the lexicon."
        ) + "\n\n")
    elif n_nontrivial >= 5:
        out.write("FINAL VERDICT: PARTIAL EVIDENCE; INSUFFICIENT FOR GENETIC CLAIM.\n")
        out.write(wrap(
            f"Of {n_total} proposed correspondences, {n_nontrivial} non-"
            "trivial pass the systematic test. This is below the conservative "
            "threshold of 10 (IE-comparable) and well below the Semitic "
            "baseline of ~40, but it is materially above the random-null "
            f"mean of {null_result['mean_systematic']:.2f}. The hypothesis "
            "is not sustainable as GENETIC descent on the present evidence; "
            "it is consistent with deep areal contact, a typological "
            "lookalike, or a substrate relationship."
        ) + "\n\n")
    elif n_nontrivial >= 1:
        out.write("FINAL VERDICT: INSUFFICIENT SUPPORT FOR GENETIC CLAIM.\n")
        out.write(wrap(
            f"Of {n_total} proposed correspondences, only {n_nontrivial} "
            "non-trivial pass the systematic test. This is far below the "
            "10-correspondence threshold for a long-range genetic claim. "
            "The claimed sound correspondences are NOT systematic. The "
            "Tyrsenian hypothesis must be downgraded to areal-contact or "
            "coincidence on the present evidence. Specific rules invoked "
            "in earlier analyses (p~f, h-drop, l~r merger, dead-vowel "
            "epenthesis) do NOT meet the comparative method's burden of "
            "proof."
        ) + "\n\n")
    else:
        out.write("FINAL VERDICT: ZERO NON-TRIVIAL SYSTEMATIC CORRESPONDENCES.\n")
        out.write(wrap(
            "No proposed non-trivial correspondence passes the systematic "
            "test. The 0:0 (zero-onset) 'match' is vacuous.  The Minoan-"
            "Tyrsenian genetic claim CANNOT be sustained on the present "
            "sound-correspondence evidence.  Per Ringe (1992), Campbell "
            "(2013), Bomhard (2018, 2023), the proposed family relationship "
            "is unproven and the working hypothesis must be downgraded "
            "from 'genetic Tyrsenian' to one of: (i) areal/Sprachbund "
            "contact, (ii) Pre-Greek substrate of unknown affiliation, or "
            "(iii) chance lookalikes inflated by a generous sound-rule "
            "system. The eight specific sound rules invoked in prior "
            "analyses (p~f, p~ph, h-drop, l~r merger, th>t deaspiration, "
            "ts>s, ch>k, sh>s) all FAIL the rigor test in this audit: "
            "either they have insufficient attestation (n<2), or they "
            "have more counterexamples than supporting cases."
        ) + "\n\n")

    # Spell out which specific correspondences (if any) survive.
    out.write("CORRESPONDENCES THAT PASS THE RIGOR TEST:\n")
    if not nontrivial_systematic:
        out.write("    NONE (apart from the trivial 0:0 zero-onset match).\n")
    else:
        for p in nontrivial_systematic:
            out.write(f"    LA {p[0]} : ETR {p[1]}\n")
    out.write("\n")

    out.write("CORRESPONDENCES THAT DO NOT PASS:\n")
    failures = [s for s in all_corr if not s.is_systematic
                and s.pair[1] != "<coda>" and s.pair[0] != "?"
                and s.pair[1] != "?"]
    for s in sorted(failures, key=lambda x: -x.n_attestations)[:20]:
        out.write(f"    LA {s.pair[0]} : ETR {s.pair[1]}   "
                  f"n={s.n_attestations}, c={s.n_counterexamples}, "
                  f"verdict={s.verdict}\n")
    out.write("\n")


def render_per_correspondence_audit(
    out: io.StringIO,
    cons_corr: Dict[Tuple[str, str], CorrespondenceStat],
    vow_corr: Dict[Tuple[str, str], CorrespondenceStat],
    alignments: List[AlignmentResult],
) -> None:
    out.write(hr("=") + "\n")
    out.write("7. SPECIFIC RULES INVOKED IN PRIOR ANALYSES: AUDIT\n")
    out.write(hr("=") + "\n\n")
    rules_to_check = [
        ("p~f shift",         ("p", "f")),
        ("p~ph shift",        ("p", "ph")),
        ("h-drop",            ("0", "h")),
        ("l>r merger",        ("r", "l")),
        ("th>t deaspiration", ("t", "th")),
        ("ts>s / z-onset",    ("s", "z")),
        ("k~c",               ("k", "c")),
        ("ch>k deaspiration", ("k", "ch")),
        ("sh>s sibilant",     ("s", "sh")),
    ]
    for label, key in rules_to_check:
        s = cons_corr.get(key)
        out.write(f"  RULE: {label}  (LA {key[0]} : ETR {key[1]})\n")
        if s is None or s.n_attestations == 0:
            out.write("       not attested in any cognate -- the rule was "
                      "asserted but never instantiated.\n\n")
            continue
        out.write(
            f"       n_attestations = {s.n_attestations}, "
            f"n_counterexamples = {s.n_counterexamples}, "
            f"verdict = {s.verdict}\n"
        )
        out.write(f"       supporting: {s.cognates_supporting}\n")
        if s.cognates_counter:
            out.write(f"       counter:    {s.cognates_counter}\n")
        out.write("\n")


# =============================================================================
# 7. MAIN
# =============================================================================

def main() -> int:
    out = io.StringIO()

    # Header.
    render_intro(out)
    render_methodology(out)

    # Stage 1+2: alignments.
    primary_secondary = [
        c for c in COGNATE_PAIRS if c["tier"] in ("PRIMARY", "SECONDARY")
    ]
    primary_only = [c for c in COGNATE_PAIRS if c["tier"] == "PRIMARY"]
    excluded = [c for c in COGNATE_PAIRS if c["tier"] == "EXCLUDED"]

    alignments = [align_pair(c) for c in primary_secondary]
    render_alignments(out, alignments)

    # Stage 3+4: tabulate, classify.
    cons_corr, vow_corr = tabulate_correspondences(alignments)

    out.write(hr("=") + "\n")
    out.write("3. CORRESPONDENCE TABULATION\n")
    out.write(hr("=") + "\n\n")
    out.write(wrap(
        "We aggregate every (LA-phoneme, ETR-phoneme) pair that ever "
        "appears in any cognate alignment, then count attestations and "
        "counterexamples.  A correspondence has a counterexample whenever "
        "the LA phoneme aligns with a DIFFERENT Etruscan phoneme in some "
        "other cognate, OR vice versa.  This is the FCQ (Frequency-Counter "
        "Quotient) test in its simplest form."
    ) + "\n\n")
    render_correspondence_table(
        out,
        "3a. CONSONANT CORRESPONDENCES",
        cons_corr,
    )
    render_correspondence_table(
        out,
        "3b. VOWEL CORRESPONDENCES",
        vow_corr,
    )

    # Stage 5: null distribution.
    NULL_TRIALS = 1000
    out.write(hr("=") + "\n")
    out.write("4. PRIMARY-ONLY ALIGNMENT TABLE (USER'S NINE PAIRS)\n")
    out.write(hr("=") + "\n\n")
    out.write(wrap(
        "Below is the SAME table restricted to the user's PRIMARY 9 "
        "candidate pairs (the ones that explicitly motivated the "
        "Tyrsenian-cognate claim).  We test these in isolation since the "
        "secondary pairs were partly chosen to corroborate them and might "
        "introduce circularity."
    ) + "\n\n")
    primary_alignments = [align_pair(c) for c in primary_only]
    cons_corr_primary, vow_corr_primary = tabulate_correspondences(primary_alignments)
    render_correspondence_table(
        out,
        "4a. PRIMARY-ONLY CONSONANT CORRESPONDENCES",
        cons_corr_primary,
    )
    render_correspondence_table(
        out,
        "4b. PRIMARY-ONLY VOWEL CORRESPONDENCES",
        vow_corr_primary,
    )

    null_result = run_null_simulation(
        num_trials=NULL_TRIALS,
        set_size=len(primary_secondary),
    )
    n_systematic = sum(
        1 for s in list(cons_corr.values()) + list(vow_corr.values())
        if s.is_systematic
    )
    render_null(out, null_result, n_systematic)

    # Stage 6+7: verdict and rule-by-rule audit.
    render_per_correspondence_audit(out, cons_corr, vow_corr, alignments)
    render_verdict(out, cons_corr, vow_corr, null_result)

    # Excluded loans note.
    out.write(hr("=") + "\n")
    out.write("8. EXCLUDED LOANS\n")
    out.write(hr("=") + "\n\n")
    out.write(wrap(
        "The following items were EXCLUDED from the genetic-evidence "
        "table because they are known or strongly suspected loans, not "
        "shared inheritance:"
    ) + "\n\n")
    for c in excluded:
        out.write(f"     {c['minoan']:<22s} = {c['etruscan']:<22s}  "
                  f"({c['gloss']})\n")
        out.write(f"        note: {c['note']}\n")
    out.write("\n")

    # Footer summary that the reader can grep.
    out.write(hr("=") + "\n")
    out.write("END OF REPORT\n")
    out.write(hr("=") + "\n")

    # Write to file and stdout.
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write(out.getvalue())
    sys.stdout.write(out.getvalue())
    return 0


if __name__ == "__main__":
    sys.exit(main())
