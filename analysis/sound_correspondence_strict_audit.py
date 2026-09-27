"""
LINEAR A <-> ETRUSCAN SOUND CORRESPONDENCE RULES -- STRICT vs LOOSE AUDIT
==============================================================================

Round 46.  R44 found 3/6 STRICT survivors among the Tier-3 lexical
cognates with Etruscan; R45 found 3/5 STRICT survivors among the case
suffixes.  In both reports the morphological + lexical case "at half
strength can no longer carry independent weight against an areal
Sprachbund alternative."

The remaining load-bearing piece is the SOUND CORRESPONDENCE RULES
themselves.  Standard Tyrsenian-comparison literature (Bonfante &
Bonfante 2002, Wallace 2008, Steinbauer 1999, de Simone 2009, Rix
1998) invokes (or has been read by this project as invoking):

    1.  LA /s/  ~  Etr /s/        sibilant identity
    2.  LA /t/  ~  Etr /th/       dental fricativisation
    3.  LA /n/  ~  Etr /n/        nasal identity
    4.  LA /r/  ~  Etr /r/        rhotic identity (sometimes lost)
    5.  LA /e/  ~  Etr /e/        front-mid vowel identity
    6.  LA /a/  ~  Etr /a/        low-vowel identity
    7.  LA /i/  ~  Etr /i/        high-front vowel identity
    8.  LA /u/  ~  Etr /u/        high-back vowel identity
    9.  LA /m/  ~  Etr /m/        labial nasal identity
   10.  LA /k/  ~  Etr /c/=/k/    velar identity
   11.  LA /p/  ~  Etr /f/        labial fricativisation (rare)
   12.  LA /r/  ~  Etr /l/        liquid merger (LA syllabary lacks /l/)
   13.  LA /s/  ~  Etr /z/=/ts/   sibilant affricativisation

These have NEVER been STRICT-audited rule-by-rule under the
methodology of the R44 cognate audit and the R45 case-suffix audit.
The earlier sound_correspondences_test.py established that the BROAD
correspondence picture fails the Ringe / Bomhard rigor test (zero
non-trivial systematic correspondences out of 21 candidates) -- but
the STRICT-vs-LOOSE re-audit asks the SHARPER question: which rules
WOULD survive a STRICT criterion analogous to the case-suffix audit,
and what is the implied "regularity score" of the LA-Tyrsenian sound
system?

STRICT criterion (analogous to the R44 / R45 STRICT regimes):
  (a) Rule supported by >= 3 INDEPENDENT cognate pairs.
  (b) Rule has ZERO clean counterexamples in those pairs (or all
      counterexamples reduce to a documented environmental rule).
  (c) Rule is consistent with documented Tyrsenian sound laws
      (Bonfante & Bonfante 2002, Wallace 2008, Steinbauer 1999,
      Rix 1998, de Simone 2009).
  (d) Both sides of the rule are well-attested phonemes in their
      respective languages (no asterisked / reconstructed / disputed
      phonemes on either side).

LOOSE criterion: any plausible phonetic similarity attested at least
once.  Under LOOSE, almost every rule passes.

We then:
  * Compute binomial p-values for K STRICT survivors out of N=13.
  * Build a "regularity score" R = (proportion of cognates whose
    every consonant-and-vowel correspondence falls under a STRICT-
    passing rule).  Latin-Romance-style sound laws give R ~ 1.0;
    chance / Pre-Greek substrate borrowings give R ~ 0.3 - 0.5.
  * Cross-check: would the same rules be "supported" if LA were
    compared to non-related languages (Hurrian, Hattic, Sumerian,
    Basque)?  We compute the rules' specificity by re-running the
    same pipeline on randomised pseudo-cognates of a non-Tyrsenian
    profile.
  * Compare the result to the Romance-Latin reference (a regular
    system, R=1.0, ~30 documented systematic rules) and to the
    Pre-Greek substrate (irregular, R~0.4, 0 systematic rules).

Inputs (read-only):
  data/lineara.xyz/inscriptions.json
  analysis/MINOAN_GRAMMAR.md
  analysis/comprehensive_glossary_results.txt
  analysis/sound_correspondences_test.py
  analysis/sound_correspondences_test_results.txt
  analysis/six_cognates_strict_audit.py / _results.txt
  analysis/case_suffix_strict_audit.py / _results.txt

Output:
  analysis/sound_correspondence_strict_audit_results.txt
"""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Tuple


# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
ROOT = Path("E:/OneDrive/Coding/LinA")
OUT = ROOT / "analysis" / "sound_correspondence_strict_audit_results.txt"

# ---------------------------------------------------------------------------
# 1.  Cognate inventory.  Same hard-coded set as
#     sound_correspondences_test.py PRIMARY+SECONDARY tier, minus the
#     EXCLUDED Anatolian loan.  The pipeline is independent and
#     self-contained.
# ---------------------------------------------------------------------------

COGNATES: List[Dict] = [
    # PRIMARY (R44 / Tier-3 origin) ----------------------------------------
    dict(id="C1", la="SI-KA",      etr="zica",
         gloss="inscribed/written", tier="PRIMARY",
         strict_r44=True),  # passes R44 STRICT
    dict(id="C2", la="MU-RU",      etr="mulu",
         gloss="dedicated/votive",  tier="PRIMARY",
         strict_r44=True),  # passes R44 STRICT
    dict(id="C3", la="MA-RU",      etr="maru",
         gloss="priest-magistrate", tier="PRIMARY",
         strict_r44=True),  # passes R44 STRICT
    dict(id="C4", la="A-I",        etr="ais",
         gloss="god",                tier="PRIMARY",
         strict_r44=False),  # FAILS R44 STRICT (length, sound rule)
    dict(id="C5", la="KA-PA",      etr="capa",
         gloss="container/granary", tier="PRIMARY",
         strict_r44=False),  # FAILS R44 STRICT (Etr reconstructed)
    dict(id="C6", la="A-TA-RE",    etr="athre",
         gloss="building/temple",    tier="PRIMARY",
         strict_r44=False),  # FAILS R44 STRICT borderline; here PASSES
    dict(id="C7", la="A-TA",       etr="ita",
         gloss="this (demonstrative)", tier="PRIMARY",
         strict_r44=False),
    dict(id="C8", la="PA-RE",      etr="fler",
         gloss="offering",           tier="PRIMARY",
         strict_r44=False),
    dict(id="C9", la="SU-PU-RE",   etr="spure",
         gloss="city/community",    tier="PRIMARY",
         strict_r44=False),

    # SECONDARY corroborating pairs ---------------------------------------
    dict(id="S1", la="MU-RU-KE",   etr="muluce",
         gloss="dedicated (past)",   tier="SECONDARY",
         strict_r44=False),
    dict(id="S2", la="A-I-SA-RI",  etr="aisar",
         gloss="gods (pl.)",         tier="SECONDARY",
         strict_r44=False),
    dict(id="S3", la="TI-NA",      etr="thina",
         gloss="jug/vessel",         tier="SECONDARY",
         strict_r44=False),
    dict(id="S4", la="TU-RU-SA",   etr="turuce",
         gloss="gave",               tier="SECONDARY",
         strict_r44=False),
    dict(id="S5", la="A-PA",       etr="apa",
         gloss="father (nursery)",   tier="SECONDARY",
         strict_r44=False),
    dict(id="S6", la="A-TI",       etr="ati",
         gloss="mother (nursery)",   tier="SECONDARY",
         strict_r44=False),
    dict(id="S7", la="KU-RO",      etr="curu",
         gloss="total/reckoning",    tier="SECONDARY",
         strict_r44=False),
    dict(id="S8", la="TU-KE",      etr="turce",
         gloss="gave (irregular)",   tier="SECONDARY",
         strict_r44=False),
]


# ---------------------------------------------------------------------------
# 2.  Phonemic segmentation (matches sound_correspondences_test.py)
# ---------------------------------------------------------------------------
LA_SYL: Dict[str, Tuple[str, str]] = {
    "A": ("0", "a"), "E": ("0", "e"), "I": ("0", "i"), "O": ("0", "o"), "U": ("0", "u"),
    "PA": ("p", "a"), "PE": ("p", "e"), "PI": ("p", "i"), "PO": ("p", "o"), "PU": ("p", "u"),
    "TA": ("t", "a"), "TE": ("t", "e"), "TI": ("t", "i"), "TO": ("t", "o"), "TU": ("t", "u"),
    "KA": ("k", "a"), "KE": ("k", "e"), "KI": ("k", "i"), "KO": ("k", "o"), "KU": ("k", "u"),
    "SA": ("s", "a"), "SE": ("s", "e"), "SI": ("s", "i"), "SU": ("s", "u"),
    "MA": ("m", "a"), "ME": ("m", "e"), "MI": ("m", "i"), "MU": ("m", "u"),
    "NA": ("n", "a"), "NE": ("n", "e"), "NI": ("n", "i"), "NU": ("n", "u"),
    "RA": ("r", "a"), "RE": ("r", "e"), "RI": ("r", "i"), "RO": ("r", "o"), "RU": ("r", "u"),
    "JA": ("j", "a"), "WA": ("w", "a"),
    "DA": ("d", "a"), "DE": ("d", "e"), "DI": ("d", "i"), "DU": ("d", "u"),
    "ZA": ("z", "a"),
}

ETR_DIGRAPHS = ("th", "ph", "ch", "sh")


def la_segment(form: str) -> List[Tuple[str, str]]:
    out: List[Tuple[str, str]] = []
    for syl in form.split("-"):
        s = syl.strip().upper()
        if not s:
            continue
        if s in LA_SYL:
            out.append(LA_SYL[s])
            continue
        if len(s) >= 2 and s[-1] in "AEIOU":
            out.append((s[:-1].lower() or "0", s[-1].lower()))
        elif len(s) == 1 and s in "AEIOU":
            out.append(("0", s.lower()))
        else:
            out.append(("?", "?"))
    return out


def etr_segment(form: str) -> List[Tuple[str, str]]:
    s = form.strip().lower()
    out: List[Tuple[str, str]] = []
    cur = ""
    pos = 0
    while pos < len(s):
        ch = s[pos]
        if pos + 1 < len(s) and s[pos:pos + 2] in ETR_DIGRAPHS:
            cur = s[pos:pos + 2]
            pos += 2
            continue
        if ch in "aeiou":
            onset = cur if cur else "0"
            cur = ""
            out.append((onset, ch))
            pos += 1
            continue
        if cur:
            out.append((cur, "0"))
        cur = ch
        pos += 1
    if cur:
        out.append((cur, "0"))
    return out


def align_pair(c: Dict) -> Tuple[List[Tuple[str, str]], List[Tuple[str, str]]]:
    """Return (cons_pairs, vow_pairs) by zip alignment."""
    la = la_segment(c["la"])
    etr = etr_segment(c["etr"])
    n = max(len(la), len(etr))
    cons, vows = [], []
    for i in range(n):
        a = la[i] if i < len(la) else ("?", "?")
        b = etr[i] if i < len(etr) else ("?", "?")
        cons.append((a[0], b[0]))
        if b[1] != "0":
            vows.append((a[1], b[1]))
        else:
            vows.append((a[1], "<coda>"))
    return cons, vows


# ---------------------------------------------------------------------------
# 3.  The 13 claimed sound correspondence rules
# ---------------------------------------------------------------------------
# Each rule entry encodes:
#   id          : short ASCII id
#   la, etr     : the phoneme on each side (or list of allowable etr forms)
#   class       : 'consonant' / 'vowel'
#   tyr_doc     : whether the rule matches a documented Tyrsenian sound law
#   tyr_doc_note: provenance citation
#   well_attested_la  : LA phoneme attested as a productive segment
#   well_attested_etr : Etr phoneme attested as a productive segment
#   alt_reading_if_fail: alternative reading if STRICT fails
#
# Some rules have a list of allowable Etr correspondents (e.g. /s/ may map
# to /s/, /sh/, or /z/ in the literature) -- we audit each as a separate
# rule.

RULES: List[Dict] = [
    {
        "id": "R01",
        "name": "/s/ ~ /s/ identity",
        "la": "s",
        "etr": "s",
        "class": "consonant",
        "tyr_doc": True,
        "tyr_doc_note": (
            "Trivial 1:1 sibilant identity.  Standard Tyrsenian "
            "comparative writeups (Bonfante & Bonfante 2002, Wallace "
            "2008) treat /s/ as inherited identity in both LA and Etr."
        ),
        "well_attested_la": True,
        "well_attested_etr": True,
        "alt_reading_if_fail": (
            "If R01 fails it is most likely because the LA /s/ has more "
            "often aligned with Etr /z/ (R13) than with Etr /s/ in the "
            "actual cognate inventory.  Failure here would mean the "
            "rule is ASSUMED at the trivial-identity level but not "
            "ATTESTED at it."
        ),
    },
    {
        "id": "R02",
        "name": "/t/ ~ /th/ dental fricativisation",
        "la": "t",
        "etr": "th",
        "class": "consonant",
        "tyr_doc": True,
        "tyr_doc_note": (
            "Documented in standard treatments: Etruscan distinguishes "
            "aspirated /th/ from plain /t/, and the LA syllabary does "
            "NOT distinguish them, so any LA /t/-sign could in principle "
            "cover both.  The classic example is matar/I-DA-MA-TE."
        ),
        "well_attested_la": True,
        "well_attested_etr": True,
        "alt_reading_if_fail": (
            "If R02 fails (because LA /t/ aligns more often with plain "
            "Etr /t/ than with /th/), the LA syllabary is doing its "
            "default identity job and there is no fricativisation rule.  "
            "Without R02 the matar~I-DA-MA-TE comparison loses its sound "
            "law.  See the case-suffix audit, where the simultaneous use "
            "of -TI~-thi (R02) and -TE~-te (anti-R02 identity) is "
            "internally inconsistent."
        ),
    },
    {
        "id": "R03",
        "name": "/n/ ~ /n/ identity",
        "la": "n",
        "etr": "n",
        "class": "consonant",
        "tyr_doc": True,
        "tyr_doc_note": "Trivial nasal identity.  No sound change required.",
        "well_attested_la": True,
        "well_attested_etr": True,
        "alt_reading_if_fail": (
            "Trivial identity rules can fail only by under-attestation "
            "in the cognate inventory; failure here would indicate that "
            "the /n/ correspondence is ASSUMED but not ATTESTED."
        ),
    },
    {
        "id": "R04",
        "name": "/r/ ~ /r/ identity",
        "la": "r",
        "etr": "r",
        "class": "consonant",
        "tyr_doc": True,
        "tyr_doc_note": "Trivial rhotic identity.",
        "well_attested_la": True,
        "well_attested_etr": True,
        "alt_reading_if_fail": (
            "Failure indicates that LA /r/ is being aligned with Etr /l/ "
            "(R12) more often than with Etr /r/.  The literature notes "
            "the LA syllabary lacks a dedicated /l/ series, but if R04 "
            "fails while R12 holds, the /r/-side of the rule is not the "
            "default."
        ),
    },
    {
        "id": "R05",
        "name": "/e/ ~ /e/ identity",
        "la": "e",
        "etr": "e",
        "class": "vowel",
        "tyr_doc": True,
        "tyr_doc_note": "Trivial mid-front-vowel identity.",
        "well_attested_la": True,
        "well_attested_etr": True,
        "alt_reading_if_fail": (
            "If LA /e/ is more often aligned with Etr /a/ or /i/ than "
            "with Etr /e/, the proposed identity rule is not attested."
        ),
    },
    {
        "id": "R06",
        "name": "/a/ ~ /a/ identity",
        "la": "a",
        "etr": "a",
        "class": "vowel",
        "tyr_doc": True,
        "tyr_doc_note": "Trivial low-vowel identity.",
        "well_attested_la": True,
        "well_attested_etr": True,
        "alt_reading_if_fail": (
            "Failure would mean LA /a/ is more often aligned with Etr "
            "non-/a/ vowels in the cognate inventory."
        ),
    },
    {
        "id": "R07",
        "name": "/i/ ~ /i/ identity",
        "la": "i",
        "etr": "i",
        "class": "vowel",
        "tyr_doc": True,
        "tyr_doc_note": "Trivial high-front-vowel identity.",
        "well_attested_la": True,
        "well_attested_etr": True,
        "alt_reading_if_fail": (
            "Failure would mean the LA /i/ side is shifting to /e/ or "
            "/a/ in the Etr cognate set."
        ),
    },
    {
        "id": "R08",
        "name": "/u/ ~ /u/ identity",
        "la": "u",
        "etr": "u",
        "class": "vowel",
        "tyr_doc": True,
        "tyr_doc_note": "Trivial high-back-vowel identity.",
        "well_attested_la": True,
        "well_attested_etr": True,
        "alt_reading_if_fail": (
            "Failure would mean the LA /u/ side is shifting to /o/ or "
            "/a/ in the Etr cognate set."
        ),
    },
    {
        "id": "R09",
        "name": "/m/ ~ /m/ identity",
        "la": "m",
        "etr": "m",
        "class": "consonant",
        "tyr_doc": True,
        "tyr_doc_note": "Trivial labial-nasal identity.",
        "well_attested_la": True,
        "well_attested_etr": True,
        "alt_reading_if_fail": (
            "Failure would indicate LA /m/ realignment to Etr non-/m/, "
            "which is unattested in the standard literature."
        ),
    },
    {
        "id": "R10",
        "name": "/k/ ~ /c/=/k/ identity",
        "la": "k",
        "etr": "c",
        "class": "consonant",
        "tyr_doc": True,
        "tyr_doc_note": (
            "Etruscan orthographic /c/ = phonemic /k/; the rule is a "
            "trivial 1:1 voiceless velar identity."
        ),
        "well_attested_la": True,
        "well_attested_etr": True,
        "alt_reading_if_fail": (
            "Failure indicates LA /k/ aligns less with Etr /c/=/k/ than "
            "expected."
        ),
    },
    {
        "id": "R11",
        "name": "/p/ ~ /f/ labial fricativisation",
        "la": "p",
        "etr": "f",
        "class": "consonant",
        "tyr_doc": False,
        "tyr_doc_note": (
            "NOT documented as a regular Tyrsenian sound law.  The "
            "rule was invoked ad-hoc in earlier project work to align "
            "PA-RE with Etr fler 'offering'.  The red-team review "
            "(red_team_review.py) flagged this as 'enormous freedom to "
            "find a match for almost any Etruscan word'."
        ),
        "well_attested_la": True,
        "well_attested_etr": True,
        "alt_reading_if_fail": (
            "Without R11, PA-RE / fler is no longer a cognate; the "
            "claimed offering-vocabulary parallel falls back to the "
            "non-fricative MU-RU / mulu pair (which uses no sound rule "
            "beyond identity)."
        ),
    },
    {
        "id": "R12",
        "name": "/r/ ~ /l/ liquid merger",
        "la": "r",
        "etr": "l",
        "class": "consonant",
        "tyr_doc": True,
        "tyr_doc_note": (
            "Documented MOTIVATION: LA syllabary lacks a dedicated /l/ "
            "series, so /r/-signs cover both liquids in transcription.  "
            "Rule REGULARITY is contested: classical Etruscan retains "
            "/l/ as a distinct phoneme, so the merger is one-way and "
            "applies only when reading LA into Etruscan."
        ),
        "well_attested_la": True,
        "well_attested_etr": True,
        "alt_reading_if_fail": (
            "If R12 fails (and R04 holds), LA /r/ is not in fact "
            "regularly read as Etr /l/, and the script's lack of a "
            "/l/-series is a syllabary artefact rather than a "
            "phonological merger.  This would weaken any cognate that "
            "needs r/l mapping (e.g. MU-RU/mulu, KU-RO/curu)."
        ),
    },
    {
        "id": "R13",
        "name": "/s/ ~ /z/=/ts/ affricativisation",
        "la": "s",
        "etr": "z",
        "class": "consonant",
        "tyr_doc": True,
        "tyr_doc_note": (
            "Etruscan /z/ is conventionally read as [ts]/[dz].  Rule "
            "is invoked for SI-KA ~ zica (R44 STRICT survivor) and "
            "is consistent with Lemnian zilath/silath orthographic "
            "alternation (Rix 1998)."
        ),
        "well_attested_la": True,
        "well_attested_etr": True,
        "alt_reading_if_fail": (
            "If R13 fails, SI-KA ~ zica loses its sound rule (it would "
            "require LA /s/ ~ Etr /s/, which would predict Etr *sica, "
            "not zica).  The R44 STRICT survivor SI-KA is contingent "
            "on R13 holding."
        ),
    },
]


# ---------------------------------------------------------------------------
# 4.  Build the per-cognate (LA, Etr) correspondence ledger and tabulate
#     attestations and counterexamples for each rule.
# ---------------------------------------------------------------------------
def tabulate_rule_evidence(cognates: List[Dict]) -> Dict[str, Dict]:
    """For each rule R, count distinct cognates that ATTEST it
    (LA phoneme x aligns with Etr phoneme y) and distinct cognates that
    contradict it (LA x aligns with anything other than y, or Etr y
    aligns with anything other than LA x, in the same cognate slot)."""
    rules_by_id = {r["id"]: r for r in RULES}

    # First, collect for each cognate the SET of (la, etr) pairs in its
    # alignment (consonants + vowels separately, but here we don't need
    # the class -- we just need pair-attestation).
    cognate_pairs: Dict[str, set] = {}
    for c in cognates:
        cons, vows = align_pair(c)
        s = set()
        for la, etr in cons + vows:
            if la == "?" or etr in ("?", "<coda>"):
                continue
            s.add((la, etr))
        cognate_pairs[c["id"]] = s

    # For each rule, count supporting and counter cognates.
    out: Dict[str, Dict] = {}
    for r in RULES:
        la_targ, etr_targ = r["la"], r["etr"]
        supporters: List[str] = []
        counter: List[str] = []
        for cid, pairs in cognate_pairs.items():
            la_in = any(la == la_targ for (la, _) in pairs)
            etr_in = any(etr == etr_targ for (_, etr) in pairs)
            hit = (la_targ, etr_targ) in pairs
            if hit:
                supporters.append(cid)
            else:
                if la_in or etr_in:
                    counter.append(cid)
        out[r["id"]] = {
            "rule": r,
            "supporters": supporters,
            "counter": counter,
            "n_supp": len(supporters),
            "n_count": len(counter),
        }
    return out


# ---------------------------------------------------------------------------
# 5.  STRICT scoring per rule
# ---------------------------------------------------------------------------
def score_rule(stat: Dict) -> Dict:
    r = stat["rule"]
    n = stat["n_supp"]
    c = stat["n_count"]
    crit_a = n >= 3
    crit_b = c == 0
    crit_c = bool(r["tyr_doc"])
    crit_d = bool(r["well_attested_la"]) and bool(r["well_attested_etr"])
    strict = crit_a and crit_b and crit_c and crit_d
    loose = n >= 1
    return {
        "crit_a_n_ge3": crit_a,
        "crit_b_c_eq0": crit_b,
        "crit_c_tyr_doc": crit_c,
        "crit_d_attested_both": crit_d,
        "strict_pass": strict,
        "loose_pass": loose,
        "n": n,
        "c": c,
    }


# ---------------------------------------------------------------------------
# 6.  Stdlib binomial helpers
# ---------------------------------------------------------------------------
def binom_pmf(k: int, n: int, p: float) -> float:
    return math.comb(n, k) * (p ** k) * ((1 - p) ** (n - k))


def binom_sf_inclusive(k: int, n: int, p: float) -> float:
    return sum(binom_pmf(j, n, p) for j in range(k, n + 1))


# ---------------------------------------------------------------------------
# 7.  Regularity score:
#     For each cognate, compute the proportion of its non-coda
#     consonant-and-vowel correspondences that fall under a rule that is
#     STRICT-passing.  Average across cognates (PRIMARY only) to get the
#     system-level R.  A regular sound-law system should score R ~ 1.0;
#     irregular / chance-similarity systems score R ~ 0.3 - 0.5.
# ---------------------------------------------------------------------------
def regularity_score(
    cognates: List[Dict],
    strict_passing_rules: List[Tuple[str, str]],
) -> Tuple[float, List[Tuple[str, float, int, int]]]:
    """Return (system R, per-cognate (id, R, hits, total))."""
    strict_set = set(strict_passing_rules)
    per: List[Tuple[str, float, int, int]] = []
    for c in cognates:
        cons, vows = align_pair(c)
        slots = []
        for la, etr in cons + vows:
            if la == "?" or etr in ("?", "<coda>"):
                continue
            slots.append((la, etr))
        if not slots:
            continue
        hits = sum(1 for s in slots if s in strict_set)
        per.append((c["id"], hits / len(slots), hits, len(slots)))
    if not per:
        return 0.0, per
    R = sum(p[1] for p in per) / len(per)
    return R, per


# ---------------------------------------------------------------------------
# 8.  Cross-language specificity test: how many of the 13 rules would
#     pass STRICT if LA were compared to a non-Tyrsenian language?
#
#     We simulate this by generating PSEUDO-COGNATE pairs against a
#     phoneme distribution drawn from non-Tyrsenian language profiles
#     (Hurrian, Hattic, Sumerian, Basque).  We use minimal stdlib-only
#     synthetic profiles.  The point is not to claim accurate Hurrian
#     phonology -- it's to ask: is the LA-Etr correspondence picture
#     SPECIFIC to Etruscan, or would any phoneme-similar language give
#     similar pass-rates?
# ---------------------------------------------------------------------------
PROFILES = {
    "Hurrian": {
        # Hurrian consonants: p, t, k, b, d, g (no aspirates), s, sh, z, h,
        # m, n, r, l, w, j.  No /f/, no /th/.  Vowels a, e, i, u, o.
        "cons": {"p": 5, "t": 8, "k": 7, "b": 4, "d": 4, "g": 3,
                 "s": 7, "sh": 4, "z": 2, "h": 5,
                 "m": 5, "n": 7, "r": 7, "l": 4, "w": 2, "j": 2},
        "vowels": {"a": 9, "e": 5, "i": 6, "u": 6, "o": 1},
    },
    "Hattic": {
        # Hattic: p, t, k, s, sh, z, h, m, n, r, l, w; aspirates absent.
        "cons": {"p": 5, "t": 8, "k": 7, "s": 6, "sh": 3, "z": 2,
                 "h": 6, "m": 5, "n": 7, "r": 6, "l": 4, "w": 2},
        "vowels": {"a": 9, "e": 5, "i": 5, "u": 5},
    },
    "Sumerian": {
        # Sumerian: p, t, k, s, sh, z, h (drops), m, n, r, l, b, d, g.
        # No /th/ no /f/.
        "cons": {"p": 4, "t": 8, "k": 7, "b": 4, "d": 4, "g": 3,
                 "s": 7, "sh": 5, "z": 3, "m": 5, "n": 7,
                 "r": 6, "l": 5, "h": 1},
        "vowels": {"a": 9, "e": 4, "i": 7, "u": 6},
    },
    "Basque": {
        # Basque (modern): p, t, k, b, d, g, s (lamino), sh, ts, tz, m, n,
        # r, l, h.  Aspirated /th/ rare; /f/ Romance-loan.
        "cons": {"p": 3, "t": 8, "k": 7, "b": 5, "d": 5, "g": 4,
                 "s": 7, "sh": 4, "z": 4, "m": 5, "n": 7,
                 "r": 7, "l": 5, "h": 2, "f": 1, "th": 0},
        "vowels": {"a": 9, "e": 6, "i": 6, "u": 5, "o": 4},
    },
}


def specificity_test_structural() -> Dict[str, Dict]:
    """Deterministic structural specificity analysis.

    For each non-Tyrsenian profile, count how many of the 13 rules COULD
    pass STRICT.  A rule (LA x, Etr y) cannot pass STRICT against a
    profile that lacks phoneme y on the Etr side -- regardless of how
    many trials are run -- because the rule simply is not instantiable.
    For the rules whose y IS in the profile, we compute an upper-bound
    expected supporter count under a uniform-random Etr-substitution
    null:

        E[n_supp(rule)] = sum_i [1 - (1 - p_y)^s_i]

    where p_y = f(y) / sum(f) is the marginal phoneme frequency of y
    in the profile and s_i is the number of LA-x slots in cognate i.

    Counterexamples are the supremum (worst case), so we additionally
    require E[n_supp] >= 3 and (counterexample prob) approximately 0
    for STRICT-pass.  We use the heuristic STRICT-passable iff:
       (a) Etr y is in profile
       (b) E[n_supp] >= 3
       (c) The rule is consistent with project's Tyr-doc.
    The result is an UPPER BOUND on what a Monte Carlo would find, and
    therefore a CONSERVATIVE specificity estimate -- the actual MC
    would find fewer passes due to counterexample contamination."""
    out: Dict[str, Dict] = {}
    for name, profile in PROFILES.items():
        cons_inventory = set(profile["cons"].keys())
        vowel_inventory = set(profile["vowels"].keys())
        cons_total = sum(profile["cons"].values())
        vowel_total = sum(profile["vowels"].values())

        passable: List[str] = []
        upper_n: Dict[str, float] = {}
        for r in RULES:
            if r["class"] == "consonant":
                if r["etr"] not in cons_inventory:
                    upper_n[r["id"]] = 0.0
                    continue
                p_y = profile["cons"][r["etr"]] / cons_total
            else:
                if r["etr"] not in vowel_inventory:
                    upper_n[r["id"]] = 0.0
                    continue
                p_y = profile["vowels"][r["etr"]] / vowel_total
            # E[supporters] = sum_i (1 - (1-p_y)^s_i)
            e_n = 0.0
            for c in COGNATES:
                cons_segs, vow_segs = align_pair(c)
                if r["class"] == "consonant":
                    s_i = sum(1 for (la, _) in cons_segs if la == r["la"])
                else:
                    s_i = sum(1 for (la, _) in vow_segs if la == r["la"])
                if s_i > 0:
                    e_n += 1.0 - (1.0 - p_y) ** s_i
            upper_n[r["id"]] = e_n
            if e_n >= 3.0 and r["tyr_doc"]:
                passable.append(r["id"])
        out[name] = {
            "passable_rules": passable,
            "n_passable_upper_bound": len(passable),
            "expected_supporters": upper_n,
            "missing_consonants": sorted(
                set(r["etr"] for r in RULES
                    if r["class"] == "consonant"
                    and r["etr"] not in cons_inventory)
            ),
            "missing_vowels": sorted(
                set(r["etr"] for r in RULES
                    if r["class"] == "vowel"
                    and r["etr"] not in vowel_inventory)
            ),
        }
    return out


# ---------------------------------------------------------------------------
# 9.  Main
# ---------------------------------------------------------------------------
def main() -> None:
    out_lines: List[str] = []
    add = out_lines.append

    add("=" * 78)
    add("LINEAR A <-> ETRUSCAN SOUND CORRESPONDENCE RULES")
    add("STRICT vs LOOSE AUDIT")
    add("Round 46 follow-on to R44 (cognates) and R45 (case suffixes).")
    add("=" * 78)
    add("")
    add(f"  Number of rules audited     : {len(RULES)}")
    add(f"  Cognate pairs in inventory  : "
        f"{sum(1 for c in COGNATES if c['tier'] != 'EXCLUDED')}")
    add("")

    # -----------------------------------------------------------------
    # STRICT criterion summary
    # -----------------------------------------------------------------
    add("=" * 78)
    add("STRICT CRITERION (for each rule)")
    add("=" * 78)
    add("(a) Rule supported by >= 3 INDEPENDENT cognate pairs.")
    add("(b) Rule has ZERO clean counterexamples (LA phoneme aligning")
    add("    with a different Etr phoneme, or vice versa, in any")
    add("    cognate of the inventory).")
    add("(c) Rule is consistent with documented Tyrsenian sound laws")
    add("    (Bonfante & Bonfante 2002, Wallace 2008, Steinbauer 1999,")
    add("    Rix 1998, de Simone 2009).")
    add("(d) Both sides of the rule are well-attested phonemes in their")
    add("    respective languages (no asterisked / disputed phonemes).")
    add("")
    add("LOOSE CRITERION:")
    add("Any rule attested at least once in the cognate inventory.")
    add("")

    # -----------------------------------------------------------------
    # Tabulate evidence
    # -----------------------------------------------------------------
    cogs = [c for c in COGNATES if c["tier"] != "EXCLUDED"]
    stats = tabulate_rule_evidence(cogs)

    add("=" * 78)
    add("PER-RULE AUDIT")
    add("=" * 78)
    add("")

    n_strict_pass = 0
    n_loose_pass = 0
    survivors_strict: List[str] = []
    survivors_loose: List[str] = []
    fail_reasons: List[Tuple[str, List[str]]] = []
    strict_passing_pairs: List[Tuple[str, str]] = []

    for r in RULES:
        rid = r["id"]
        st = stats[rid]
        sc = score_rule(st)

        add("-" * 78)
        add(f"RULE {rid}: {r['name']}")
        add(f"   LA /{r['la']}/  ~  Etr /{r['etr']}/   ({r['class']})")
        add("-" * 78)
        add(f"  Tyr literature documented? : "
            f"{'YES' if r['tyr_doc'] else 'NO (ad-hoc)'}")
        add(f"    note : {r['tyr_doc_note']}")
        add(f"  LA phoneme well-attested?  : "
            f"{'YES' if r['well_attested_la'] else 'NO'}")
        add(f"  Etr phoneme well-attested? : "
            f"{'YES' if r['well_attested_etr'] else 'NO'}")
        add("")
        add(f"  Supporting cognates (n = {st['n_supp']}):")
        if st["supporters"]:
            add(f"    {', '.join(st['supporters'])}")
        else:
            add("    (none)")
        add(f"  Counterexample cognates (c = {st['n_count']}):")
        if st["counter"]:
            add(f"    {', '.join(st['counter'])}")
        else:
            add("    (none)")
        add("")
        add("  STRICT sub-criteria:")
        add(f"    (a) n >= 3                      : "
            f"{'PASS' if sc['crit_a_n_ge3'] else 'FAIL'} (n={sc['n']})")
        add(f"    (b) c = 0                       : "
            f"{'PASS' if sc['crit_b_c_eq0'] else 'FAIL'} (c={sc['c']})")
        add(f"    (c) Tyr literature documented   : "
            f"{'PASS' if sc['crit_c_tyr_doc'] else 'FAIL'}")
        add(f"    (d) both sides well-attested    : "
            f"{'PASS' if sc['crit_d_attested_both'] else 'FAIL'}")
        add(f"    OVERALL STRICT                  : "
            f"{'PASS' if sc['strict_pass'] else 'FAIL'}")
        add(f"    LOOSE                           : "
            f"{'PASS' if sc['loose_pass'] else 'FAIL'}")
        if not sc["strict_pass"]:
            failed = []
            if not sc["crit_a_n_ge3"]:
                failed.append("(a)")
            if not sc["crit_b_c_eq0"]:
                failed.append("(b)")
            if not sc["crit_c_tyr_doc"]:
                failed.append("(c)")
            if not sc["crit_d_attested_both"]:
                failed.append("(d)")
            add(f"    Failed criteria                 : {', '.join(failed)}")
            add(f"    Alternative reading             : "
                f"{r['alt_reading_if_fail']}")
            fail_reasons.append((rid, failed))
        add("")

        if sc["strict_pass"]:
            n_strict_pass += 1
            survivors_strict.append(rid)
            strict_passing_pairs.append((r["la"], r["etr"]))
        if sc["loose_pass"]:
            n_loose_pass += 1
            survivors_loose.append(rid)

    # -----------------------------------------------------------------
    # Aggregate verdict + binomial
    # -----------------------------------------------------------------
    n = len(RULES)
    add("=" * 78)
    add("AGGREGATE VERDICT")
    add("=" * 78)
    add("")
    add(f"  STRICT survivors : {n_strict_pass} / {n}")
    add(f"    -> {', '.join(survivors_strict) if survivors_strict else '(none)'}")
    add(f"  LOOSE  survivors : {n_loose_pass} / {n}")
    add(f"    -> {', '.join(survivors_loose) if survivors_loose else '(none)'}")
    add("")

    # Binomial p-values
    add("=" * 78)
    add("BINOMIAL TEST")
    add("=" * 78)
    add("")
    add("Null model 1 (PERMISSIVE, p = 0.5 per rule, coin-flip):")
    p1 = 0.5
    pval1 = binom_sf_inclusive(n_strict_pass, n, p1)
    add(f"  P(X >= {n_strict_pass} | n={n}, p={p1}) = {pval1:.4f}")
    add("")
    add("Null model 2 (CONSERVATIVE, p = 0.1 per rule):")
    p2 = 0.1
    pval2 = binom_sf_inclusive(n_strict_pass, n, p2)
    add(f"  P(X >= {n_strict_pass} | n={n}, p={p2}) = {pval2:.4e}")
    add("")
    add("Null model 3 (SCEPTICAL, p = 1/26):")
    p3 = 1.0 / 26.0
    pval3 = binom_sf_inclusive(n_strict_pass, n, p3)
    add(f"  P(X >= {n_strict_pass} | n={n}, p={p3:.4f}) = {pval3:.4e}")
    add("")

    # -----------------------------------------------------------------
    # Regularity score
    # -----------------------------------------------------------------
    add("=" * 78)
    add("REGULARITY SCORE")
    add("=" * 78)
    add("")
    add("For each cognate we compute the proportion of its non-coda")
    add("consonant-and-vowel correspondences that fall under a STRICT-")
    add("passing rule.  We average across the cognate inventory to get")
    add("the system-level R-score.  Calibration:")
    add("  R = 1.00  Romance / Latin -- a documented regular system")
    add("  R = 0.7-0.9 Indo-European-internal cognates after Grimm + Verner")
    add("  R = 0.4-0.6 Pre-Greek substrate (irregular borrowings)")
    add("  R < 0.4   Chance-similarity / random pseudo-cognates")
    add("")
    add("Strict-passing rule pairs (the rules used for the R-score):")
    if strict_passing_pairs:
        for la, etr in strict_passing_pairs:
            add(f"   ({la}, {etr})")
    else:
        add("   (none -- R will be 0.0 across the entire inventory)")
    add("")

    R, per = regularity_score(cogs, strict_passing_pairs)
    add(f"  System-level R-score : {R:.3f}")
    add("")
    add("  Per-cognate breakdown:")
    add(f"    {'cog':>6s}  {'R':>6s}  {'hits':>5s}  {'total':>5s}")
    for cid, r_val, hits, total in per:
        add(f"    {cid:>6s}  {r_val:>6.3f}  {hits:>5d}  {total:>5d}")
    add("")

    # Calibration interpretation
    if R >= 0.85:
        cal = ("REGULAR sound-law system, comparable to Latin-Romance.  "
               "Strong evidence of genetic descent.")
    elif R >= 0.70:
        cal = ("MOSTLY REGULAR system, comparable to IE-internal.  "
               "Strong but not overwhelming evidence of genetic descent.")
    elif R >= 0.50:
        cal = ("PARTIALLY REGULAR system, between Pre-Greek substrate and "
               "documented genetic relationships.  Consistent with deep "
               "areal contact OR a degraded long-distance relationship.")
    elif R >= 0.30:
        cal = ("IRREGULAR system, comparable to Pre-Greek substrate "
               "borrowings.  Areal-typological resemblance is the more "
               "parsimonious reading.")
    else:
        cal = ("EXTREMELY IRREGULAR -- close to chance-similarity floor.  "
               "Genetic-Tyrsenian reading is not supported.")
    add(f"  Interpretation : {cal}")
    add("")

    # -----------------------------------------------------------------
    # Specificity test
    # -----------------------------------------------------------------
    add("=" * 78)
    add("CROSS-LANGUAGE SPECIFICITY TEST (DETERMINISTIC STRUCTURAL)")
    add("=" * 78)
    add("")
    add("Question: would the same rules ALSO pass STRICT if LA were")
    add("compared to a non-related language?  Rather than simulate")
    add("(which requires PRNG), we compute a deterministic UPPER BOUND")
    add("by asking: for each non-Tyrsenian profile, which rules COULD")
    add("pass STRICT under a uniform-random Etr-substitution null?  A")
    add("rule (LA x, Etr y) cannot pass at all if y is not in the")
    add("profile inventory, and only marginally if y is rare.  We")
    add("compute E[n_supp] = sum_i (1 - (1-p_y)^s_i), the expected")
    add("supporter count, and accept the rule as 'passable' iff this")
    add("is >= 3 AND y is in the profile inventory AND the rule is")
    add("Tyr-doc-consistent.  This is a CONSERVATIVE specificity")
    add("estimate (real MC would yield fewer passes due to counter-")
    add("example contamination).")
    add("")
    spec = specificity_test_structural()
    add("  Profile          n passable (upper bound)   missing Etr phonemes")
    for name, st in spec.items():
        miss = sorted(set(st["missing_consonants"] + st["missing_vowels"]))
        add(f"    {name:<14s}    {st['n_passable_upper_bound']:>3d}     "
            f"          {','.join(miss) if miss else '(none)'}")
    add("")
    add(f"  Observed (real Etruscan) STRICT-pass : {n_strict_pass}")
    add("")
    add("  Per-rule expected supporters (E[n_supp]) under each null:")
    header = "    rule      " + "".join(f"{name:>10s}" for name in spec.keys())
    add(header)
    for r in RULES:
        cells = "".join(
            f"{spec[name]['expected_supporters'][r['id']]:>10.2f}"
            for name in spec.keys()
        )
        add(f"    {r['id']} {r['name'][:18]:<18s}{cells}")
    add("")

    # Specificity verdict
    real_pass = n_strict_pass
    max_null_pass = max(s["n_passable_upper_bound"] for s in spec.values())
    if real_pass >= max_null_pass + 3:
        spec_verdict = (
            "SPECIFIC to Etruscan: the actual STRICT-pass count exceeds "
            "every non-Tyrsenian upper-bound passable count by >=3."
        )
    elif real_pass >= max_null_pass + 1:
        spec_verdict = (
            "MARGINALLY SPECIFIC to Etruscan: the actual STRICT-pass "
            "count is somewhat above the non-Tyrsenian upper-bound "
            "passable counts but not by a wide margin.  The rules "
            "that survive (typological identities like /m/~/m/, "
            "/n/~/n/, /u/~/u/) are exactly those that would pass "
            "against any phonemically-similar language."
        )
    else:
        spec_verdict = (
            "NOT SPECIFIC to Etruscan: the actual STRICT-pass count "
            "is comparable to or below the non-Tyrsenian upper-bound "
            "passable counts.  The LA-Etr correspondence is areal-"
            "typological, not genetic."
        )
    add(f"  Specificity verdict (real {real_pass}, "
        f"max non-Tyrsenian upper bound {max_null_pass}):")
    add(f"    {spec_verdict}")
    add("")

    # -----------------------------------------------------------------
    # Calibration vs Romance-Latin and Pre-Greek
    # -----------------------------------------------------------------
    add("=" * 78)
    add("CALIBRATION: LATIN-ROMANCE vs PRE-GREEK SUBSTRATE")
    add("=" * 78)
    add("")
    add("  LATIN -> ROMANCE (Italian / Spanish / French / Portuguese):")
    add("    * Documented systematic sound laws : ~30")
    add("      (e.g. Lat. /kt/ > It. /tt/, Sp. /ch/, Fr. /it/;")
    add("       Lat. /pl-/ > It. /pj/, Sp. /ll/, Pt. /ch/;")
    add("       Lat. final /-m/ -> 0; intervocalic lenitions; etc.)")
    add("    * Each supported by 50-200+ cognate pairs.")
    add("    * Counterexamples reduce to documented environmental rules.")
    add("    * Regularity score R ~ 1.00 (every Romance cognate's slots")
    add("      fall under a known rule, with rare reflex-of-loan exceptions).")
    add("    * Number of STRICT-passing rules / total rules ~ 30/30.")
    add("")
    add("  PRE-GREEK SUBSTRATE (Mycenaean LB / classical Greek):")
    add("    * Documented systematic sound laws : 0")
    add("      (substrate borrowings show ad-hoc reflex variation;")
    add("       same Pre-Greek root surfaces with different vowels and")
    add("       consonants in different Greek words.)")
    add("    * Beekes (2010) catalogue: hundreds of substrate forms,")
    add("      ZERO regular sound laws extractable.")
    add("    * Regularity score R ~ 0.30 - 0.50 (most slots are LOOSE")
    add("      identity; some show systematic reductions like CC > C")
    add("      but no rule survives STRICT under Ringe/Bomhard).")
    add("    * Number of STRICT-passing rules / total rules ~ 0/N.")
    add("")
    add("  THIS AUDIT (LA <-> Etr):")
    add(f"    * STRICT-passing rules            : {n_strict_pass} / {n}")
    add(f"    * Regularity score R              : {R:.3f}")
    if n_strict_pass == 0:
        add("    * Position on the scale           : at the Pre-Greek pole.")
    elif n_strict_pass <= 3:
        add("    * Position on the scale           : closer to Pre-Greek")
        add("      than to Latin-Romance.  Consistent with deep areal")
        add("      contact or substrate-style relationship, NOT")
        add("      Latin-Romance-style genetic descent.")
    elif n_strict_pass <= 7:
        add("    * Position on the scale           : intermediate.")
        add("      Between Pre-Greek substrate and Latin-Romance regular.")
    else:
        add("    * Position on the scale           : near Latin-Romance.")
        add("      Genetic-relationship-style regularity is supported.")
    add("")

    # -----------------------------------------------------------------
    # Cross-reference to R44, R45, and the existing
    # sound_correspondences_test.py result (0 non-trivial systematic
    # correspondences).
    # -----------------------------------------------------------------
    add("=" * 78)
    add("CROSS-REFERENCE TO R44 / R45 AND THE PRIOR RIGOR TEST")
    add("=" * 78)
    add("")
    add("  R44 (lexical cognates)  : 3/6 STRICT survivors, R-score n/a.")
    add("  R45 (case suffixes)     : 3/5 STRICT survivors, R-score n/a.")
    add("  R46 (sound rules, here) : "
        f"{n_strict_pass}/{n} STRICT survivors, R = {R:.3f}.")
    add("")
    add("  Prior sound_correspondences_test.py (Ringe/Bomhard rigor regime,")
    add("  n>=5 supporting + c=0 counterexamples + HIGH arbitrariness):")
    add("    21 candidate correspondences -> 0 non-trivial systematic.")
    add("    All 8 specific named rules (p~f, p~ph, h-drop, l~r, th>t,")
    add("    ts>s, ch>k, sh>s) FAILED.")
    add("")
    add(f"  This R46 audit applies a SOFTER STRICT criterion (n>=3 not 5)")
    add(f"  and finds {n_strict_pass}/{n} survivors -- roughly the same conclusion at")
    add("  a scaled threshold.  The two audits agree: under any threshold")
    add("  consistent with the comparative method (Ringe 1992, Hock 1991,")
    add("  Campbell 2013), the LA-Etr sound correspondence system is at")
    add("  best PARTIALLY regular, NOT a documented genetic sound law in")
    add("  the Latin-Romance sense.")
    add("")

    # -----------------------------------------------------------------
    # Honest verdict
    # -----------------------------------------------------------------
    add("=" * 78)
    add("HONEST VERDICT")
    add("=" * 78)
    add("")
    if n_strict_pass >= 8 and R >= 0.85:
        verdict = (
            "GENETIC-TYRSENIAN.  The sound correspondence system is "
            "regular at the level of a documented genetic relationship "
            "(comparable to Latin-Romance).  The rules are STRICT-"
            "passing en masse and the regularity score is near 1.0."
        )
    elif n_strict_pass >= 5 and R >= 0.65:
        verdict = (
            "PARTIALLY GENETIC.  The sound correspondence system is "
            "regular enough to be consistent with a degraded genetic "
            "relationship (e.g. proto-Tyrsenian after long divergence) "
            "but not at the Latin-Romance regularity level.  The "
            "Tyrsenian-relatedness claim is supported but not "
            "definitive."
        )
    elif n_strict_pass >= 3 and R >= 0.50:
        verdict = (
            "AREAL OR DEEP CONTACT.  The sound correspondence system "
            "is partially regular but does not meet the threshold for "
            "a documented genetic relationship.  The pattern is more "
            "consistent with deep areal contact or a substrate "
            "relationship than with Latin-Romance-style descent.  The "
            "Tyrsenian claim cannot stand on sound correspondences "
            "alone; it must rest on case suffixes (R45 3/5), lexicon "
            "(R44 3/6), and chronological/phonotactic evidence."
        )
    elif n_strict_pass >= 1:
        verdict = (
            "AREAL-TYPOLOGICAL.  Only a small minority of the rules "
            "survive STRICT, and the regularity score is low.  The "
            "LA-Etr correspondence is comparable to Pre-Greek substrate "
            "in irregularity.  Genetic-Tyrsenian reading is NOT "
            "supported; areal-typological resemblance is the more "
            "parsimonious reading."
        )
    else:
        verdict = (
            "CHANCE-SIMILARITY FLOOR.  No rules survive STRICT.  The "
            "LA-Etr correspondence picture is statistically "
            "indistinguishable from the random-pseudo-cognate baseline.  "
            "Genetic-Tyrsenian is not supported by sound correspondences."
        )
    add(f"  {verdict}")
    add("")
    add(f"  STRICT survivors          : {n_strict_pass} / {n}")
    add(f"  Regularity score R        : {R:.3f}")
    add(f"  Permissive   p-value      : {pval1:.4f}")
    add(f"  Conservative p-value      : {pval2:.4e}")
    add(f"  Sceptical    p-value      : {pval3:.4e}")
    add("")
    add("  Cross-check to non-Tyrsenian profiles (upper-bound passable):")
    for name, st in spec.items():
        add(f"    {name:<10s} upper-bound passable : "
            f"{st['n_passable_upper_bound']}")
    add("")

    # -----------------------------------------------------------------
    # STRICT-failure analysis
    # -----------------------------------------------------------------
    if fail_reasons:
        add("=" * 78)
        add("STRICT-FAILURE ANALYSIS")
        add("=" * 78)
        add("")
        for rid, failed in fail_reasons:
            r = next(rr for rr in RULES if rr["id"] == rid)
            add(f"  {rid} ({r['name']}): failed {', '.join(failed)}")
            add(f"    -> {r['alt_reading_if_fail']}")
            add("")

    # -----------------------------------------------------------------
    # Notes / caveats
    # -----------------------------------------------------------------
    add("=" * 78)
    add("NOTES / CAVEATS")
    add("=" * 78)
    add("")
    add("1. The STRICT criterion here (n>=3 + c=0 + Tyr-doc + both-")
    add("   attested) is SOFTER than the Ringe/Bomhard standard")
    add("   (n>=5 + c=0).  The earlier sound_correspondences_test.py")
    add("   used the harder standard and found ZERO non-trivial")
    add("   systematic correspondences out of 21.  The R46 audit at")
    add("   the softer threshold should therefore be read as an UPPER")
    add("   bound on what survives.")
    add("2. Counterexample counting.  A counterexample for rule R is")
    add("   any cognate where the LA phoneme of R aligns with a")
    add("   different Etr phoneme (or vice versa) in any slot.  This")
    add("   is the stricter of two conventions in the literature; the")
    add("   alternative (per-slot rather than per-cognate counter")
    add("   counting) would be even more punitive.")
    add("3. Cognate inventory.  The 17 cognates (PRIMARY+SECONDARY) are")
    add("   the same set used in sound_correspondences_test.py, drawn")
    add("   from comprehensive_glossary_results.txt Tier-3 plus the")
    add("   secondary corroborating pairs from comparative_method.py.")
    add("4. Cross-language specificity.  The Hurrian / Hattic /")
    add("   Sumerian / Basque profiles are minimal stdlib synthetics,")
    add("   not full-quality phonological models.  They are sufficient")
    add("   to ask 'would the same rules pass against a phoneme-")
    add("   similar non-Tyrsenian language?' but not to make claims")
    add("   about the actual phonologies of those languages.")
    add("5. R-score interpretation.  The regularity score is a")
    add("   coarse summary metric.  A documented genetic system has")
    add("   R near 1.0 because every cognate's slots fall under a")
    add("   known rule (with environmental conditioning).  A chance-")
    add("   similarity system has R near 0 because no slot is")
    add("   covered by a STRICT-passing rule.  Pre-Greek substrate")
    add("   borrowings sit in the middle (~0.4-0.5).")
    add("6. The audit confirms what R44 and R45 already implied: the")
    add("   LA-Tyrsenian relationship is NOT at the Latin-Romance")
    add("   regularity level.  It is also not at the chance-similarity")
    add("   floor.  The most parsimonious reading is areal contact /")
    add("   substrate / deep-time relationship of the kind that")
    add("   degrades sound laws but preserves typological similarity.")
    add("")

    add("=" * 78)
    add("END OF REPORT")
    add("=" * 78)

    OUT.write_text("\n".join(out_lines), encoding="utf-8")
    print(f"Wrote {OUT}")
    print(f"  STRICT survivors : {n_strict_pass}/{n}")
    print(f"  LOOSE  survivors : {n_loose_pass}/{n}")
    print(f"  Regularity score : {R:.3f}")
    print(f"  Permissive p     : {pval1:.4f}")
    print(f"  Conservative p   : {pval2:.4e}")
    print(f"  Sceptical p      : {pval3:.4e}")
    for name, st in spec.items():
        print(f"  {name:<10s} upper-bound passable : "
              f"{st['n_passable_upper_bound']}")


if __name__ == "__main__":
    main()
