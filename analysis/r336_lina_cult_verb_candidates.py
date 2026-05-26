#!/usr/bin/env python3
"""
R336 -- LinA CULT-VERB / RITUAL-ACTION TOKEN CANDIDATES
=========================================================

Goal
----
R331 found 0/9 TIER-1 candidates for CULT_VERB tokens against the
Greek pantheon + Pre-Greek + Anatolian + LBA-koine theonym pools.
R336 tries a NEW angle: an LBA religious-koine VERBAL ROOT pool
(libation/invocation/purification verbs from Hittite, Hurrian, Luwian,
Mycenaean LinB, and Greek cult vocabulary).

Method (R273 SYMMETRIC matcher, min_skel_len=3)
-----------------------------------------------
For each LinA CULT_VERB token (R331 base 9 + extended probe set):
  1. Score skeleton match vs ~80-token LBA-cult-verb inventory.
  2. Apply R317 per-syllabogram philological discipline.
  3. Classify Tier 1 / 2 / 3.

Honest framing
--------------
Verbal roots are short (3-4 consonants) and very prone to chance matches.
R317 philology will be strict.  Many LinA cult-verbs are likely substrate-
internal with no IE/Hattic/Hurrian cognate.  R336 should remain skeptical.

Stdlib only, Python 3.14.

Output:
  E:/OneDrive/Coding/LinA/analysis/r336_lina_cult_verb_candidates_results.txt

Sources cited
-------------
  Kloek08  = Kloekhorst, A. 2008. Etymological Dictionary of the Hittite
             Inherited Lexicon. Brill.
  Mel93    = Melchert, H.C. 1993. Cuneiform Luvian Lexicon.
  Mel03    = Melchert, H.C. 2003. The Luwians.
  Weg07    = Wegner, I. 2007. Hurritisch: Eine Einfuehrung.
  Trem00   = Tremouille, M.-C. 2000. La religion des Hurrites.
  Mayer80  = Mayer, W. 1980. Hurritisch-Hittische Religiose Lexikographie.
  Bryce05  = Bryce, T. 2005. The Kingdom of the Hittites.
  Soy04    = Soysal, O. 2004. Hattischer Wortschatz.
  DMic     = Aura Jorro, F. 1985-93. Diccionario Micenico.
  VC73     = Ventris-Chadwick 1973. Documents in Mycenaean Greek.
  Beek10   = Beekes, R.S.P. 2010. Etymological Dictionary of Greek.
  Beek14   = Beekes, R.S.P. 2014. Pre-Greek: Phonology, Morphology.
  LIV2     = Rix et al. 2001. Lexikon der idg. Verben (2nd ed.).
  Burk85   = Burkert, W. 1985. Greek Religion. Harvard.
  R273     = r273_stricter_floor_retest.py
  R290     = r290_lba_religious_koine.py
  R317     = r317_sound_correspondence_cognacy.py
  R328     = r328_translation_candidate_scan.py
  R331     = r331_lina_theonym_deep_candidates.py
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple


# =====================================================================
# 0. PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
OUT_PATH = ROOT / "analysis" / "r336_lina_cult_verb_candidates_results.txt"


# =====================================================================
# 1. R273 SYMMETRIC SKELETON MATCHER (verbatim, min_len=3)
# =====================================================================
VOWELS = set("aeiouAEIOU")
SEMIVOWELS = set("jwyhJWYH")


def skeleton(s: str) -> str:
    """Consonant skeleton, mirroring R273/R331 conventions."""
    s = s.lower()
    s = "".join(c for c in s if not ('0' <= c <= '9'))
    s = "".join(c for c in s if not ('₀' <= c <= '₉'))
    s = s.replace("-", "").replace("*", "").replace("+", "")
    s = (s.replace("ch", "k")
           .replace("th", "t")
           .replace("ph", "p")
           .replace("rh", "r")
           .replace("sh", "s")
           .replace("kh", "k"))
    out: List[str] = []
    for ch in s:
        if ch.isalpha() and ch not in VOWELS and ch not in SEMIVOWELS:
            if not out or out[-1] != ch:
                out.append(ch)
    return "".join(out)


def classify_match(skel_a: str, skel_b: str, min_len: int = 3) -> str:
    """R273 symmetric matcher.  Returns kind tag."""
    if not skel_a or not skel_b:
        return "NONE"
    if skel_a == skel_b:
        if len(skel_a) >= min_len and len(skel_b) >= min_len:
            return "DIRECT"
        return "DIRECT-LO"
    if skel_a in skel_b:
        if len(skel_a) >= min_len and len(skel_b) >= min_len:
            return "INFIX"
        return "DRIFT-LO"
    if skel_b in skel_a:
        if len(skel_a) >= min_len and len(skel_b) >= min_len:
            return "INFIX-REV"
        return "DRIFT-LO"
    best = ""
    for i in range(len(skel_a)):
        for j in range(i + 1, len(skel_a) + 1):
            sub = skel_a[i:j]
            if len(sub) >= 3 and sub in skel_b and len(sub) > len(best):
                best = sub
    if best:
        return "SHARED-STEM"
    for i in range(len(skel_a) - 1):
        sub = skel_a[i:i + 2]
        if sub in skel_b:
            return "DRIFT"
    return "NONE"


STRONG_KINDS = {"DIRECT", "INFIX", "INFIX-REV"}
WEAK_KINDS = {"SHARED-STEM", "DRIFT", "DIRECT-LO", "DRIFT-LO"}


def priority(kind: str) -> int:
    return {"DIRECT": 7, "INFIX": 6, "INFIX-REV": 5,
            "SHARED-STEM": 4, "DRIFT": 3,
            "DIRECT-LO": 2, "DRIFT-LO": 1,
            "NONE": 0}[kind]


# =====================================================================
# 2. LinA CULT-VERB TOKEN INVENTORY
#    (R331 base 9 + extended probe set including KI-RA-JA, SE-RE-MO,
#    PI-RU-WA, JA-DI-WA, A-DI-WA per R336 prompt; SE-RE-MO is dual-role
#    -- already TIER-2 as Sharruma theonym in R331 but R336 prompt
#    revisits it as cult-verb candidate too.)
# =====================================================================
LINA_CULT_VERBS: List[Tuple[str, str]] = [
    # ---- R331 base 9 ----
    ("DA-WA",       "recurring verbal stem (libation register)"),
    ("DU-WA-TO",    "verbal slot (KNZa10)"),
    ("DI-DI-KA-SE", "Zakros verbal form (ZAZb3)"),
    ("RI-QE-TI",    "Poros verbal stem"),
    ("WI-TE-JA-MU", "Platanos verbal slot"),
    ("U-QE-TI",     "Platanos verbal slot"),
    ("PI-TE-RI",    "Palaikastro verbal slot"),
    ("A-KO-A-NE",   "Palaikastro slot"),
    ("JA-PA-QA",    "Palaikastro slot"),
    # ---- R336 prompt extras ----
    ("KI-RA-JA",    "candidate cult-verb stem (prompt R336)"),
    ("SE-RE-MO",    "Sharruma per R290; also probed here as ritual-action"),
    ("PI-RU-WA",    "Anatolian Pirwa? or 'fire-name'? probed here"),
    ("JA-DI-WA",    "candidate vowing-verb? Hittite addiya?"),
    ("A-DI-WA",     "variant of JA-DI-WA; vowing-verb?"),
]

CULT_VERB_COUNT = len(LINA_CULT_VERBS)


# =====================================================================
# 3. LBA CULT-VERB INVENTORY (target ~80 tokens)
#    Verbal roots from Hittite/Anatolian-IE, Hurrian/non-IE,
#    Luwian, LBA religious-koine, and Greek (cult vocabulary).
#    Format: (form, gloss, semantic_class, source)
# =====================================================================
LBA_CULT_VERBS: List[Tuple[str, str, str, str]] = [
    # ---- Hittite / Anatolian-IE libation & cultic verbs (Kloekhorst 2008) ----
    ("sipa-",       "Hittite sipa(nt)- 'to libate, pour offering'",
     "LIBATE",   "Kloek08"),
    ("sipant-",     "Hittite sipant- finite stem 'libates'",
     "LIBATE",   "Kloek08"),
    ("ispant-",     "Hittite ispant- variant 'libate'",
     "LIBATE",   "Kloek08"),
    ("sipanti",     "Hittite sipanti 'he libates'",
     "LIBATE",   "Kloek08"),
    ("sipanzakan",  "Hittite sipanzakan 'libation-vessel'",
     "RITUAL",   "Kloek08"),
    ("halziya-",    "Hittite halziya- 'to call, invoke, shout'",
     "INVOKE",   "Kloek08"),
    ("halzai-",     "Hittite halzai- 'to call, invoke'",
     "INVOKE",   "Kloek08"),
    ("hamank-",     "Hittite hamank- 'to bind (vow), pledge'",
     "VOW",      "Kloek08"),
    ("hamink-",     "Hittite hamink- variant 'bind, vow'",
     "VOW",      "Kloek08"),
    ("pahs-",       "Hittite pahs- 'to protect, guard'",
     "PROTECT",  "Kloek08"),
    ("pahsa-",      "Hittite pahsa- 'protect'",
     "PROTECT",  "Kloek08"),
    ("arnu-",       "Hittite arnu- 'to bring, fetch (an offering)'",
     "BRING",    "Kloek08"),
    ("arnuwa-",     "Hittite arnuwa- 'cause to come, bring'",
     "BRING",    "Kloek08"),
    ("tarna-",      "Hittite tarna- 'to let, allow, release'",
     "RELEASE",  "Kloek08"),
    ("pai-",        "Hittite pai- 'to give (as offering)'",
     "GIVE",     "Kloek08"),
    ("pe-",         "Hittite pe- 'to bring, give'",
     "GIVE",     "Kloek08"),
    ("da-",         "Hittite da- 'to take, declare'",
     "TAKE",     "Kloek08"),
    ("dai-",        "Hittite dai- 'to put, place, establish'",
     "PLACE",    "Kloek08"),
    ("pasku-",      "Hittite pasku- 'to sit on, dwell'",
     "DWELL",    "Kloek08"),
    ("nepis-",      "Hittite nepis- 'heaven, sky' (cultic)",
     "RITUAL",   "Kloek08"),
    ("sahar-",      "Hittite sahar- 'pollute, defile'",
     "DEFILE",   "Kloek08"),
    ("sahri-",      "Hittite sahri- 'impure'",
     "DEFILE",   "Kloek08"),
    ("parkui-",     "Hittite parkui- 'to be pure, clean'",
     "PURIFY",   "Kloek08"),
    ("parku-",      "Hittite parku- 'high; cleanse, raise'",
     "PURIFY",   "Kloek08"),
    ("suppi-",      "Hittite suppi- 'sacred, ritually pure'",
     "PURIFY",   "Kloek08"),
    ("warpu-",      "Hittite warp- 'to bathe, ritually wash'",
     "PURIFY",   "Kloek08"),
    ("warpa-",      "Hittite warpa- 'ablution'",
     "PURIFY",   "Kloek08"),
    ("eshhar-",     "Hittite eshhar 'blood' (sacrificial)",
     "RITUAL",   "Kloek08"),
    ("aniya-",      "Hittite aniya- 'to perform, do (ritual)'",
     "PERFORM",  "Kloek08"),
    ("iya-",        "Hittite iya- 'to do, make, perform'",
     "PERFORM",  "Kloek08"),
    ("walh-",       "Hittite walh- 'to strike, smite (cultic)'",
     "RITUAL",   "Kloek08"),
    ("zinna-",      "Hittite zinna- 'to finish, complete (rite)'",
     "RITUAL",   "Kloek08"),
    ("hugadi-",     "Hittite hukadi- (hekur-) 'rock-sanctuary'",
     "RITUAL",   "Bryce05"),
    ("malta-",      "Hittite malta(i)- 'to recite, vow'",
     "VOW",      "Kloek08"),
    ("maltessar",   "Hittite maltessar 'recitation, vow'",
     "VOW",      "Kloek08"),
    ("ses-",        "Hittite ses- 'to lie, sleep (incubate)'",
     "RITUAL",   "Kloek08"),
    ("eku-",        "Hittite eku- 'to drink'",
     "DRINK",    "Kloek08"),
    ("aku-",        "Hittite aku- variant 'drink'",
     "DRINK",    "Kloek08"),

    # ---- Hurrian / non-IE cult verbs (Wegner 2007; Tremouille 2000) ----
    ("tap-",        "Hurrian tap- / dap- 'to libate, pour'",
     "LIBATE",   "Weg07"),
    ("dap-",        "Hurrian dap- variant 'libate'",
     "LIBATE",   "Weg07"),
    ("tapsh-",      "Hurrian taps- (libation derivative)",
     "LIBATE",   "Weg07"),
    ("tan-",        "Hurrian tan- 'to do, make, perform (ritual)'",
     "PERFORM",  "Weg07"),
    ("tani-",       "Hurrian tani- variant 'perform'",
     "PERFORM",  "Weg07"),
    ("un-",         "Hurrian un- 'to come (in invocation)'",
     "COME",     "Weg07"),
    ("una-",        "Hurrian una- 'invoke; cause to come'",
     "COME",     "Weg07"),
    ("kel-",        "Hurrian kel- 'be well, prosper, bless'",
     "PROSPER",  "Weg07"),
    ("keldi",       "Hurrian keldi 'well-being, blessing'",
     "PROSPER",  "Mayer80"),
    ("par-",        "Hurrian par- 'be pure, cleansed'",
     "PURIFY",   "Weg07"),
    ("itk-",        "Hurrian itk- 'be pure'",
     "PURIFY",   "Weg07"),
    ("itkalzi",     "Hurrian itkalzi (purification ritual)",
     "PURIFY",   "Mayer80"),
    ("pukk-",       "Hurrian pukk- 'rejoice'",
     "REJOICE",  "Weg07"),
    ("shed-",       "Hurrian shed- 'sit, dwell'",
     "DWELL",    "Weg07"),
    ("ambassi",     "Hurro-Hittite ambassi (atonement-ritual)",
     "ATONE",    "Mayer80"),
    ("ashtuhe",     "Hurrian astuhe (sorcery/ritual specialist)",
     "RITUAL",   "Trem00"),
    ("hubrushi",    "Hurrian hubrusi 'cult-burner'",
     "RITUAL",   "Trem00"),
    ("zazalo",      "Hurrian zazalo (offering-cake)",
     "OFFER",    "Trem00"),
    ("nakir-",      "Hurrian nakir- 'to release, abandon'",
     "RELEASE",  "Weg07"),
    ("zur-",        "Hurrian zur- 'kill, slaughter (ritual)'",
     "RITUAL",   "Weg07"),

    # ---- Luwian (Melchert 1993, 2003) ----
    ("massana-",    "Luwian massan(i)- 'be divine; deity'",
     "DIVINE",   "Mel93"),
    ("massanama-",  "Luwian massanama- 'made divine'",
     "DIVINE",   "Mel93"),
    ("mawassa-",    "Luwian mawassa- 'much, abundant'",
     "RITUAL",   "Mel93"),
    ("akwa-",       "Luwian akwa- 'to drink, libate'",
     "DRINK",    "Mel93"),
    ("aku-",        "Luwian aku- 'drink, libate'",
     "DRINK",    "Mel93"),
    ("piya-",       "Luwian piya- 'to give'",
     "GIVE",     "Mel93"),
    ("dapiya-",     "Luwian dapiya- 'all, complete'",
     "RITUAL",   "Mel93"),
    ("hiyari-",     "Luwian hiyari- 'to anoint'",
     "PURIFY",   "Mel93"),
    ("hwa-",        "Luwian hwa- 'to run, hasten'",
     "PERFORM",  "Mel93"),

    # ---- Hattic religious verbs (Soysal 2004) ----
    ("zilat-",      "Hattic zilat- 'to invoke (?)'",
     "INVOKE",   "Soy04"),
    ("kattah-",     "Hattic kattah (queen-goddess)",
     "DIVINE",   "Soy04"),
    ("waashap-",    "Hattic waashap- (ritual term)",
     "RITUAL",   "Soy04"),

    # ---- Mycenaean Greek (LinB, DMic + Ventris-Chadwick) ----
    ("teleyae",     "LinB te-le-ja-e 'complete, perfect (rite)'",
     "RITUAL",   "DMic"),
    ("telos",       "Greek telos 'rite, completion'",
     "RITUAL",   "Beek10"),
    ("teleo",       "Greek teleo 'complete a rite'",
     "RITUAL",   "Beek10"),
    ("pema",        "LinB pe-ma 'seed' (cultic agriculture)",
     "OFFER",    "DMic"),
    ("pakijana",    "LinB pa-ki-ja-na 'Sphagia(s)' (cult place/verb)",
     "RITUAL",   "DMic"),
    ("dosomo",      "LinB do-so-mo 'gift, offering'",
     "OFFER",    "DMic"),
    ("dose",        "LinB do-se 'gift'",
     "OFFER",    "DMic"),
    ("opora",       "LinB cultic offering term",
     "OFFER",    "DMic"),
    ("dida",        "LinB di-da- 'teach/initiate'",
     "TEACH",    "DMic"),
    ("didaskei",    "Greek didasko 'teach, initiate'",
     "TEACH",    "Beek10"),

    # ---- Greek cult verbs (later attested, possibly substrate-inherited) ----
    ("spendo",      "Greek spendo 'to libate' (PIE *spend-)",
     "LIBATE",   "Beek10/LIV2"),
    ("sponde",      "Greek sponde 'libation'",
     "LIBATE",   "Beek10"),
    ("klezo",       "Greek klezo 'to call, celebrate'",
     "INVOKE",   "Beek10"),
    ("kaleo",       "Greek kaleo 'to call, invoke'",
     "INVOKE",   "Beek10"),
    ("lutroo",      "Greek lutroo 'to redeem, ransom'",
     "REDEEM",   "Beek10"),
    ("luo",         "Greek luo 'to loose, release'",
     "RELEASE",  "Beek10"),
    ("hagnizo",     "Greek hagnizo 'to purify'",
     "PURIFY",   "Beek10"),
    ("hagios",      "Greek hagios 'holy, pure'",
     "PURIFY",   "Beek10"),
    ("katharizo",   "Greek katharizo 'to cleanse'",
     "PURIFY",   "Beek10"),
    ("euche",       "Greek euche 'prayer, vow'",
     "VOW",      "Beek10"),
    ("eukhomai",    "Greek eukhomai 'to pray, vow'",
     "VOW",      "Beek10"),
    ("aresko",      "Greek aresko 'propitiate'",
     "PROPIT",   "Beek10"),
    ("hilaskomai",  "Greek hilaskomai 'propitiate'",
     "PROPIT",   "Beek10"),
    ("thuo",        "Greek thuo 'to sacrifice'",
     "OFFER",    "Beek10"),
    ("thusia",      "Greek thusia 'sacrifice'",
     "OFFER",    "Beek10"),
    ("paian",       "Greek paian 'paean, cult-cry'",
     "INVOKE",   "Burk85"),
    ("paio",        "Greek paio 'to strike (ritually)'",
     "RITUAL",   "Beek10"),
    ("hosios",      "Greek hosios 'holy'",
     "PURIFY",   "Beek10"),
    ("agneuo",      "Greek agneuo 'to be pure'",
     "PURIFY",   "Beek10"),
    ("hierateuo",   "Greek hierateuo 'to serve as priest'",
     "RITUAL",   "Beek10"),
    ("loibe",       "Greek loibe 'libation'",
     "LIBATE",   "Beek10"),
    ("leibo",       "Greek leibo 'to pour libation'",
     "LIBATE",   "Beek10"),
    ("chere",       "Greek chere/chairo 'rejoice (greeting)'",
     "REJOICE",  "Beek10"),
    ("ainos",       "Greek ainos 'praise'",
     "INVOKE",   "Beek10"),
    ("ainos2",      "Greek aineo 'to praise, invoke'",
     "INVOKE",   "Beek10"),
    ("hymneo",      "Greek hymneo 'to sing (hymn)'",
     "INVOKE",   "Beek10"),
    ("orgia",       "Greek orgia 'secret rites'",
     "RITUAL",   "Beek10"),
    ("teletai",     "Greek teletai 'initiation rites'",
     "RITUAL",   "Beek10"),
    ("pemma",       "Greek pemma 'cake-offering'",
     "OFFER",    "Beek10"),
    ("apokathaireo","Greek apokathaireo 'cleanse fully'",
     "PURIFY",   "Beek10"),
]

LBA_VERB_COUNT = len(LBA_CULT_VERBS)


# =====================================================================
# 4. R317 PHILOLOGICAL DISCIPLINE (lifted from R328/R331)
# =====================================================================
R317_SYLLABOGRAM_CONSISTENT: Set[str] = {
    "JA", "RA", "ME", "WA", "KA", "KI", "TE", "DI", "A",
    "DE", "DU", "NU", "PI", "PU", "RU", "SI", "TI", "TO", "WI",
}
R317_SYLLABOGRAM_INCONSISTENT: Set[str] = {
    "NI", "MA", "NA", "KU", "SU", "TU", "PA", "I", "U",
    "RI", "SA", "DA", "TA", "RE",
}


def phil_consistency_status(lina_token: str) -> str:
    sylls = [re.sub(r"[0-9]+$", "", s).upper()
             for s in lina_token.split("-") if s]
    sylls = [s for s in sylls if s]
    cons = sum(1 for s in sylls if s in R317_SYLLABOGRAM_CONSISTENT)
    incons = sum(1 for s in sylls if s in R317_SYLLABOGRAM_INCONSISTENT)
    total = cons + incons
    if total == 0:
        return "UNKNOWN"
    if incons == 0:
        return "PASS"
    if cons == 0:
        return "FAIL"
    if cons >= 2 * incons:
        return "PASS"
    if incons >= 2 * cons:
        return "FAIL"
    return "PARTIAL"


# =====================================================================
# 5. SEMANTIC ROLE COMPATIBILITY
#    LinA role is CULT_VERB; target classes are ritual-action types.
#    All ritual/action classes are compatible with CULT_VERB.
# =====================================================================
CULT_VERB_COMPATIBLE_CLASSES: Set[str] = {
    "LIBATE", "INVOKE", "VOW", "PROTECT", "BRING", "RELEASE", "GIVE",
    "TAKE", "PLACE", "DWELL", "DEFILE", "PURIFY", "PERFORM", "DRINK",
    "REJOICE", "ATONE", "OFFER", "TEACH", "REDEEM", "PROPIT", "COME",
    "PROSPER", "DIVINE", "RITUAL",
}


def semantic_compatible(target_class: str) -> bool:
    return target_class in CULT_VERB_COMPATIBLE_CLASSES


# =====================================================================
# 6. TIER ASSIGNMENT
# =====================================================================
def tier(kind: str, phil_status: str, sem_match: bool,
         multi_source: bool) -> str:
    """TIER 1 = STRONG kind + R317 PASS + semantic match + multi-source.
       TIER 2 = STRONG kind + one criterion soft, OR SHARED-STEM + PASS + sem.
       TIER 3 = otherwise (skeleton-only or weak)."""
    if kind in STRONG_KINDS:
        if phil_status == "PASS" and sem_match and multi_source:
            return "TIER 1"
        if phil_status == "PASS" and sem_match:
            return "TIER 2"  # demoted: single-source
        if phil_status == "FAIL" and not sem_match:
            return "TIER 3"
        return "TIER 2"
    if kind == "SHARED-STEM" and phil_status == "PASS" and sem_match:
        return "TIER 2"
    return "TIER 3"


# =====================================================================
# 7. MATCHING
# =====================================================================
def all_strong_or_stem(
    lina_tok: str,
    inv: List[Tuple[str, str, str, str]],
    min_len: int = 3,
) -> List[Tuple[Tuple[str, str, str, str], str]]:
    keep = STRONG_KINDS | {"SHARED-STEM"}
    src_skel = skeleton(lina_tok)
    if not src_skel:
        return []
    out: List[Tuple[Tuple[str, str, str, str], str]] = []
    for entry in inv:
        tgt_skel = skeleton(entry[0])
        if not tgt_skel:
            continue
        k = classify_match(src_skel, tgt_skel, min_len)
        if k in keep:
            out.append((entry, k))
    out.sort(key=lambda x: -priority(x[1]))
    return out


def all_any(
    lina_tok: str,
    inv: List[Tuple[str, str, str, str]],
    min_len: int = 3,
) -> List[Tuple[Tuple[str, str, str, str], str]]:
    src_skel = skeleton(lina_tok)
    if not src_skel:
        return []
    out: List[Tuple[Tuple[str, str, str, str], str]] = []
    for entry in inv:
        tgt_skel = skeleton(entry[0])
        if not tgt_skel:
            continue
        k = classify_match(src_skel, tgt_skel, min_len)
        if k != "NONE":
            out.append((entry, k))
    out.sort(key=lambda x: -priority(x[1]))
    return out


def best_match(
    lina_tok: str,
    inv: List[Tuple[str, str, str, str]],
    min_len: int = 3,
) -> Tuple[Optional[Tuple[str, str, str, str]], str]:
    src_skel = skeleton(lina_tok)
    if not src_skel:
        return None, "NONE"
    best_kind = "NONE"
    best_entry: Optional[Tuple[str, str, str, str]] = None
    for entry in inv:
        tgt_skel = skeleton(entry[0])
        if not tgt_skel:
            continue
        k = classify_match(src_skel, tgt_skel, min_len)
        if priority(k) > priority(best_kind):
            best_kind = k
            best_entry = entry
            if best_kind == "DIRECT":
                break
    return best_entry, best_kind


# =====================================================================
# 8. PER-TOKEN ANALYSIS
# =====================================================================
def analyse_token(lina_tok: str, ctx: str) -> Dict:
    rec: Dict = {
        "lina":    lina_tok,
        "context": ctx,
        "skel":    skeleton(lina_tok),
        "phil":    phil_consistency_status(lina_tok),
    }
    strong = all_strong_or_stem(lina_tok, LBA_CULT_VERBS)
    any_m  = all_any(lina_tok, LBA_CULT_VERBS)
    be, bk = best_match(lina_tok, LBA_CULT_VERBS)
    rec["strong"] = strong
    rec["any"]    = any_m
    rec["best_entry"] = be
    rec["best_kind"]  = bk
    # multi-source: count distinct sources among STRONG-kind matches
    sources = set()
    for entry, k in strong:
        if k in STRONG_KINDS:
            sources.add(entry[3])
    rec["multi_source"] = len(sources) >= 2
    rec["distinct_strong_sources"] = sorted(sources)
    if be is None:
        rec["sem_match"] = False
        rec["tier"] = "TIER 3"
    else:
        rec["sem_match"] = semantic_compatible(be[2])
        rec["tier"] = tier(bk, rec["phil"], rec["sem_match"],
                           rec["multi_source"])
    return rec


# =====================================================================
# 9. REPORT
# =====================================================================
def build_report() -> str:
    lines: List[str] = []
    add = lines.append
    bar = "=" * 78
    sub = "-" * 78

    add(bar)
    add("R336 -- LinA CULT-VERB / RITUAL-ACTION CANDIDATES")
    add(bar)
    add("")
    add("Goal")
    add("----")
    add("R331 found 0/9 TIER-1 for LinA CULT_VERB tokens when tested against")
    add("a comparator pool dominated by THEONYMS.  R336 tests a fundamentally")
    add("different inventory: LBA religious-koine VERBAL ROOTS (Hittite,")
    add("Hurrian, Luwian, Mycenaean LinB, Greek cult-vocabulary).")
    add("")
    add("Inventories")
    add("-----------")
    add(f"  LinA cult-verb tokens (R331 base 9 + R336 probe extras 5): "
        f"{CULT_VERB_COUNT}")
    add(f"  LBA cult-verb pool (Hitt + Hurr + Luw + Hatt + LinB + Gk) : "
        f"{LBA_VERB_COUNT}")
    add("")
    add("Method (R273 SYMMETRIC matcher; R317 philology; multi-source bar)")
    add("-----------------------------------------------------------------")
    add("  Skeleton kinds: DIRECT > INFIX > INFIX-REV > SHARED-STEM > weak.")
    add("  TIER 1 = STRONG + R317 PASS + semantic match + multi-source")
    add("           (>=2 distinct sources independently support the stem).")
    add("  TIER 2 = STRONG + R317 PASS + sem match (single source)")
    add("           OR STRONG with one criterion soft")
    add("           OR SHARED-STEM + PASS + sem.")
    add("  TIER 3 = otherwise.")
    add("")
    add("Honest framing")
    add("--------------")
    add("  Verbal roots are short (skeletons of 2-4 consonants); chance-match")
    add("  rates for SHARED-STEM-or-weaker kinds are high.  R317 is strict")
    add("  for short tokens.  Many LinA cult-verbs may be substrate-internal")
    add("  with no cognate in any of the four pools surveyed here.")
    add("")

    # ---- Analyse all tokens ----
    recs = [analyse_token(t, c) for t, c in LINA_CULT_VERBS]

    # ---- Section 1: per-token best match table ----
    add(bar)
    add("1.  PER-TOKEN BEST MATCH (LinA cult-verb -> LBA cult-verb pool)")
    add(bar)
    add("")
    add(f"  {'LinA':<14s} {'skel':<6s} {'phil':<7s} {'kind':<11s} "
        f"{'target':<14s} {'cls':<8s} {'sem':<4s} {'multi':<6s} {'tier':<7s}")
    add("  " + "-" * 88)
    for rec in recs:
        tgt = rec["best_entry"][0] if rec["best_entry"] else "(none)"
        cls = rec["best_entry"][2] if rec["best_entry"] else "-"
        add(f"  {rec['lina']:<14s} {rec['skel']:<6s} {rec['phil']:<7s} "
            f"{rec['best_kind']:<11s} {tgt:<14s} {cls:<8s} "
            f"{str(rec['sem_match']):<4s} {str(rec['multi_source']):<6s} "
            f"{rec['tier']:<7s}")
    add("")

    # ---- Section 2: TIER 1 candidates ----
    add(bar)
    add("2.  TIER 1 CANDIDATES (STRONG + PASS + semantic + multi-source)")
    add(bar)
    add("")
    t1 = [r for r in recs if r["tier"] == "TIER 1"]
    if not t1:
        add("  (none)  -- R336 yields 0 TIER-1 cult-verb candidates")
    else:
        for rec in t1:
            be = rec["best_entry"]
            add(f"  {rec['lina']} -> {be[0]}")
            add(f"    gloss        : {be[1]}")
            add(f"    semantic cls : {be[2]}    source: {be[3]}")
            add(f"    skel         : {rec['skel']}  (target skel: "
                f"{skeleton(be[0])})  kind: {rec['best_kind']}")
            add(f"    R317 philol. : {rec['phil']}")
            add(f"    sem match    : {rec['sem_match']}")
            add(f"    multi-source : {rec['multi_source']}")
            add(f"    independent sources: "
                f"{', '.join(rec['distinct_strong_sources'])}")
            # show all STRONG matches
            all_strong = [(e, k) for e, k in rec["strong"]
                          if k in STRONG_KINDS]
            if len(all_strong) > 1:
                add("    Other STRONG matches:")
                for e, k in all_strong[1:6]:
                    add(f"      - {e[0]:<14s} {k:<11s} ({e[1]}; {e[3]})")
            add("")

    # ---- Section 3: TIER 2 candidates ----
    add(bar)
    add("3.  TIER 2 CANDIDATES (one criterion soft or single-source)")
    add(bar)
    add("")
    t2 = [r for r in recs if r["tier"] == "TIER 2"]
    if not t2:
        add("  (none)")
    else:
        for rec in t2:
            be = rec["best_entry"]
            why: List[str] = []
            if rec["phil"] != "PASS":
                why.append(f"phil={rec['phil']}")
            if not rec["sem_match"]:
                why.append("sem-mismatch")
            if rec["best_kind"] == "SHARED-STEM":
                why.append("SHARED-STEM only")
            if not rec["multi_source"]:
                why.append("single-source")
            add(f"  {rec['lina']} -> {be[0]}")
            add(f"    gloss        : {be[1]}")
            add(f"    semantic cls : {be[2]}    source: {be[3]}")
            add(f"    skel         : {rec['skel']}  (target skel: "
                f"{skeleton(be[0])})  kind: {rec['best_kind']}")
            add(f"    R317 philol. : {rec['phil']}    sem match: "
                f"{rec['sem_match']}")
            add(f"    why-TIER-2   : {', '.join(why) or 'borderline'}")
            # show top strong matches for context
            strong_all = [(e, k) for e, k in rec["strong"]
                          if k in STRONG_KINDS]
            if strong_all:
                add("    All STRONG matches:")
                for e, k in strong_all[:6]:
                    add(f"      - {e[0]:<14s} {k:<11s} ({e[1]}; {e[3]})")
            add("")

    # ---- Section 4: per-LinA-token detailed probe ----
    add(bar)
    add("4.  PER-LinA-TOKEN PROBE (top 5 LBA-cult-verb matches each)")
    add(bar)
    add("")
    for rec in recs:
        add(f"  [{rec['lina']}]")
        add(f"    skel={rec['skel']}  R317-philology={rec['phil']}  "
            f"tier={rec['tier']}")
        add(f"    LinA context: {rec['context']}")
        if rec["strong"]:
            add("    STRONG / SHARED-STEM matches:")
            for entry, k in rec["strong"][:5]:
                add(f"      - {entry[0]:<14s} {k:<11s} "
                    f"({entry[1]}; cls={entry[2]}; src={entry[3]})")
        else:
            add("    (no STRONG/SHARED-STEM matches in LBA cult-verb pool)")
        # weak / DRIFT-tier top picks (for honest context)
        weak = [(e, k) for e, k in rec["any"] if k in WEAK_KINDS]
        if weak:
            add("    Weak matches (DRIFT/-LO, top 3, chance-prone):")
            for entry, k in weak[:3]:
                add(f"      - {entry[0]:<14s} {k:<11s} "
                    f"({entry[1]}; cls={entry[2]}; src={entry[3]})")
        add("")

    # ---- Section 5: hypothesis-specific tests from R336 prompt ----
    add(bar)
    add("5.  HYPOTHESIS-SPECIFIC TESTS (from R336 prompt)")
    add(bar)
    add("")
    hypotheses = [
        ("DA-WA",       "tap-/dap- 'libate'?  skel d vs tp"),
        ("DI-DI-KA-SE", "didask- 'teach' (Greek)? or Anatolian verb?  skel dks"),
        ("RI-QE-TI",    "riq- 'call' stem? Anatolian rakata-?  skel rqt"),
        ("KI-RA-JA",    "kel- 'prosper'?  skel kr"),
        ("SE-RE-MO",    "serm-/Sharruma (R290 koine; theonym not cult-verb!)"),
        ("JA-PA-QA",    "pa-/iyappa- 'make'?  skel pq"),
        ("PI-RU-WA",    "pyr 'fire' + -wa? Anatolian Pirwa (stag/horse-god)"),
        ("JA-DI-WA",    "adi- 'vow'? Hittite addiya 'to do'?"),
        ("A-DI-WA",     "variant of JA-DI-WA; adi- 'vow'?"),
    ]
    for tok, hyp in hypotheses:
        rec = next((r for r in recs if r["lina"] == tok), None)
        if rec is None:
            add(f"  [{tok}] NOT in cult-verb token inventory")
            continue
        add(f"  [{tok}] hypothesis: {hyp}")
        add(f"    skel={rec['skel']}  phil={rec['phil']}  "
            f"tier={rec['tier']}")
        if rec["strong"]:
            top = rec["strong"][:3]
            for entry, k in top:
                add(f"      best: {entry[0]:<14s} {k:<11s} "
                    f"({entry[1]}; cls={entry[2]}; src={entry[3]})")
        else:
            weak = [(e, k) for e, k in rec["any"] if k in WEAK_KINDS]
            if weak:
                for entry, k in weak[:3]:
                    add(f"      only-weak: {entry[0]:<14s} {k:<11s} "
                        f"({entry[1]}; cls={entry[2]}; src={entry[3]})")
            else:
                add("      (no skeleton match in LBA cult-verb pool)")
        # Verdict per hypothesis
        if rec["tier"] == "TIER 1":
            verd = "SUPPORTED (TIER 1)"
        elif rec["tier"] == "TIER 2":
            verd = "PARTIAL (TIER 2)"
        else:
            verd = "NOT SUPPORTED at TIER 1/2"
        add(f"    verdict: {verd}")
        add("")

    # ---- Section 6: tier yield ----
    add(bar)
    add("6.  TIER YIELD")
    add(bar)
    add("")
    n1 = sum(1 for r in recs if r["tier"] == "TIER 1")
    n2 = sum(1 for r in recs if r["tier"] == "TIER 2")
    n3 = sum(1 for r in recs if r["tier"] == "TIER 3")
    total = len(recs)
    add(f"  TIER 1   : {n1}/{total}  ({100*n1/total:.1f}%)")
    add(f"  TIER 2   : {n2}/{total}  ({100*n2/total:.1f}%)")
    add(f"  TIER 3   : {n3}/{total}  ({100*n3/total:.1f}%)")
    add(f"  T1+T2 (defensible): {n1+n2}/{total}  "
        f"({100*(n1+n2)/total:.1f}%)")
    add("")
    add("Comparison vs R331")
    add("------------------")
    add("  R331 yield on the 9-token base set was 0/9 TIER-1.")
    base_set = {"DA-WA", "DU-WA-TO", "DI-DI-KA-SE", "RI-QE-TI",
                "WI-TE-JA-MU", "U-QE-TI", "PI-TE-RI", "A-KO-A-NE",
                "JA-PA-QA"}
    base_recs = [r for r in recs if r["lina"] in base_set]
    base_t1 = sum(1 for r in base_recs if r["tier"] == "TIER 1")
    base_t2 = sum(1 for r in base_recs if r["tier"] == "TIER 2")
    add(f"  R336 yield on the same 9-token base set: "
        f"TIER 1 = {base_t1}/9, TIER 2 = {base_t2}/9.")
    extra_set = {"KI-RA-JA", "SE-RE-MO", "PI-RU-WA", "JA-DI-WA", "A-DI-WA"}
    extra_recs = [r for r in recs if r["lina"] in extra_set]
    extra_t1 = sum(1 for r in extra_recs if r["tier"] == "TIER 1")
    extra_t2 = sum(1 for r in extra_recs if r["tier"] == "TIER 2")
    add(f"  R336 yield on the 5 extra probe tokens:  "
        f"TIER 1 = {extra_t1}/5, TIER 2 = {extra_t2}/5.")
    add("")

    # ---- Section 7: NEW TIER-1 candidates beyond R331 ----
    add(bar)
    add("7.  NEW TIER-1 CANDIDATES BEYOND R331")
    add(bar)
    add("")
    t1_new = [r for r in recs if r["tier"] == "TIER 1"]
    if not t1_new:
        add("  (no NEW TIER-1 cult-verb candidates)")
        add("")
        add("  R336 confirms R331: the LinA CULT_VERB domain remains 0/9")
        add("  TIER-1 even when tested against an LBA-cult-verb pool of")
        add(f"  {LBA_VERB_COUNT} verbal roots from Hittite, Hurrian, Luwian,")
        add("  LinB Mycenaean, and Greek cult vocabulary.  Short skeleton")
        add("  lengths (typically 2-3 consonants) make the multi-source bar")
        add("  essentially unreachable for cult-verb candidates without")
        add("  inadmissibly raising chance-rate.")
    else:
        for rec in t1_new:
            be = rec["best_entry"]
            add(f"  NEW TIER-1: {rec['lina']} -> {be[0]}  ({be[1]}; "
                f"cls={be[2]}; src={be[3]})")
            add(f"    skel match: {rec['best_kind']}  phil: {rec['phil']}  "
                f"multi-source: {rec['multi_source']}")
            add(f"    sources: {', '.join(rec['distinct_strong_sources'])}")
            add("")

    # ---- Section 8: caveats ----
    add(bar)
    add("8.  CAVEATS")
    add(bar)
    add("")
    add("  - Verbal roots in all surveyed traditions tend to be SHORT")
    add("    (2-4 consonants), so skeleton matches are easy to come by but")
    add("    say little about cognacy.  The 'multi-source' bar is intended")
    add("    to filter chance hits, but it cannot fully neutralise the")
    add("    base-rate problem.")
    add("  - LinA is UNDECIPHERED.  Even a TIER-1 skeleton + R317 + semantic")
    add("    + multi-source match is a CANDIDATE, not a decipherment.")
    add("  - The 'CULT_VERB' role assignment for these LinA tokens follows")
    add("    R257's syntactic analysis of the libation-formula slot, NOT")
    add("    independent semantic evidence.  Some of these tokens may not")
    add("    be verbal at all (e.g. SE-RE-MO is theonymic per R290).")
    add("  - LBA cult vocabulary is heavily clustered around a handful of")
    add("    consonants (p, t, k, n, r, m); chance pseudo-cognates are over-")
    add("    represented for tokens with these consonants.")
    add("  - Greek cult verbs (spendo, kaleo, etc.) post-date LinA by")
    add("    centuries; their use here assumes substrate inheritance, which")
    add("    is plausible but not proved.")
    add("  - SE-RE-MO is dual-role: R290 identifies it as theonymic")
    add("    (Sharruma), not cult-verb.  Its inclusion here is to allow")
    add("    head-to-head comparison only.")
    add("")
    add(bar)
    add("END OF R336")
    add(bar)
    return "\n".join(lines) + "\n"


# =====================================================================
# 10. MAIN
# =====================================================================
def main() -> None:
    report = build_report()
    OUT_PATH.write_text(report, encoding="utf-8")
    print(f"R336 results written to: {OUT_PATH}")
    recs = [analyse_token(t, c) for t, c in LINA_CULT_VERBS]
    t1 = [r for r in recs if r["tier"] == "TIER 1"]
    t2 = [r for r in recs if r["tier"] == "TIER 2"]
    print(f"TIER 1: {len(t1)}/{len(recs)}")
    for r in t1:
        be = r["best_entry"]
        print(f"  {r['lina']:<14s} -> {be[0]:<14s} "
              f"({r['best_kind']}, src={be[3]})")
    print(f"TIER 2: {len(t2)}/{len(recs)}")
    for r in t2:
        be = r["best_entry"]
        print(f"  {r['lina']:<14s} -> {be[0]:<14s} "
              f"({r['best_kind']}, src={be[3]})")


if __name__ == "__main__":
    main()
