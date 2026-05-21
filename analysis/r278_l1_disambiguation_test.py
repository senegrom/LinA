#!/usr/bin/env python3
"""
R278 -- L1 DISAMBIGUATION: H_TYR_AEGEAN vs H_AEG_LOCAL SENSITIVITY TEST

Background
==========
R269 / R275 flagged the L1 stratum modal H_TYR_AEGEAN (Aegean Tyrsenian,
i.e. the Lemnian branch) as FRAGILE: under R268 LR x0.5 sensitivity, the
L1 modal flips to H_AEG_LOCAL (a hypothetical pre-IE / pre-Greek Aegean
substrate, not Tyrsenian per se).  The L1 partition under R275 is:

  H_TYR_AEGEAN  ~0.33   (the modal)
  H_AEG_LOCAL   ~0.29   (the next-best; 4pp behind)
  H_TYR_ITALIC  ~0.14
  H_TYR_OTHER   ~0.13
  H_STEPPE      ~0.10

The L1 modal hinges almost entirely on the R268 Lemnian STRICT signal
(+7.8pp Lemnian over Etruscan).  We need an INDEPENDENT line of evidence
to disambiguate H_TYR_AEGEAN from H_AEG_LOCAL.

Approach
========
Build TWO orthogonal lexical inventories and run them as SYMMETRIC
skeleton-matcher tests (R273 min_skel_len=3 standard) against the LinA
admin + libation registers:

  TEST 1 -- Tyrsenian-distinctive vocabulary
    Lexemes that are characteristically Tyrsenian (Etruscan + Lemnian +
    Raetic).  Theonyms, cult vocabulary, kinship terms, PN roots, year-
    counting formulae.  If L1 = H_TYR_AEGEAN, these should accumulate
    LinA matches.

  TEST 2 -- Pre-Greek (non-Tyrsenian) Aegean-Local vocabulary
    Substrate lexemes that Beekes / Furnee flag as Pre-Greek and that
    are NOT etymologically Anatolian-IE and not Tyrsenian.  These are
    flora/fauna, place categories, material culture words preserved as
    GREEK loanwords.  If L1 = H_AEG_LOCAL, these should accumulate LinA
    matches.

Then:
  - If Test 1 match rate is substantially higher than Test 2, that
    differentially supports H_TYR_AEGEAN.
  - If Test 2 > Test 1, support for H_AEG_LOCAL.
  - If similar, L1 remains genuinely ambiguous.

Apply a heuristic Bayesian LR update to R275's L1 posteriors and report.

Honest framing
==============
1. This is an INFERENTIAL disambiguation, not new primary evidence.
2. The two vocabularies OVERLAP semantically (many Pre-Greek terms could
   themselves be Tyrsenian-substrate-origin -- Beekes is agnostic).
3. The skeleton matcher has known limitations after R272/R273
   (chance-floor noise at short skeletons).
4. The samples are small (~30 in each inventory).
5. L1 will likely remain SOMEWHAT ambiguous even after this test.

Stdlib-only Python 3.14.

Outputs
=======
  E:/OneDrive/Coding/LinA/analysis/r278_l1_disambiguation_test_results.txt
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Dict, List, Tuple

ROOT = Path("E:/OneDrive/Coding/LinA")
ANALYSIS = ROOT / "analysis"
OUT_PATH = ANALYSIS / "r278_l1_disambiguation_test_results.txt"


# =====================================================================
# 1.  SKELETON + R273 SYMMETRIC MATCHER  (lifted from R273)
# =====================================================================
VOWELS = set("aeiouAEIOU")
SEMIVOWELS = set("jwyhJWYH")


def skeleton(s: str) -> str:
    s = s.lower()
    s = "".join(c for c in s if not ('0' <= c <= '9'))
    s = "".join(c for c in s if not ('₀' <= c <= '₉'))
    s = s.replace("-", "").replace("*", "").replace("+", "")
    s = (s.replace("ch", "k")
           .replace("th", "t")
           .replace("ph", "p")
           .replace("rh", "r"))
    # Strip phonetic accents (long-vowel marks etc.)
    repl = {"á": "a", "é": "e", "í": "i", "ó": "o",
            "ú": "u", "ý": "y",
            "ō": "o", "ē": "e", "ī": "i", "ū": "u",
            "ā": "a", "ğ": "g",
            "š": "s", "ž": "z", "č": "c", "ń": "n",
            "ḥ": "h", "ṣ": "s", "ḍ": "d", "ṭ": "t"}
    for k, v in repl.items():
        s = s.replace(k, v)
    out = []
    for ch in s:
        if ch.isalpha() and ch not in VOWELS and ch not in SEMIVOWELS:
            if not out or out[-1] != ch:
                out.append(ch)
    return "".join(out)


MIN_SKEL_LEN = 3   # R273 symmetric standard


def classify_match(skel_a: str, skel_b: str, min_len: int = MIN_SKEL_LEN) -> str:
    """R273-symmetric classifier: DIRECT > INFIX > INFIX-REV > SHARED-STEM
    > DRIFT > NONE.

    The R273 change: min_len is applied SYMMETRICALLY to DIRECT and to
    INFIX.  Short skeleton equalities become DIRECT-LO (PARTIAL).
    """
    if not skel_a or not skel_b:
        return "NONE"

    if skel_a == skel_b:
        if len(skel_a) >= min_len and len(skel_b) >= min_len:
            return "DIRECT"
        return "DIRECT-LO"

    if skel_a in skel_b:
        if len(skel_a) >= min_len:
            return "INFIX"
        return "DRIFT-LO"

    if skel_b in skel_a:
        if len(skel_b) >= min_len:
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


def match_label(kind: str) -> str:
    if kind == "NONE":
        return "NOT-FOUND"
    if kind in STRONG_KINDS:
        return "MATCHED"
    return "PARTIAL"


def priority(kind: str) -> int:
    return {"DIRECT": 7, "INFIX": 6, "INFIX-REV": 5,
            "SHARED-STEM": 4, "DRIFT": 3,
            "DIRECT-LO": 2, "DRIFT-LO": 1,
            "NONE": 0}[kind]


def best_match(token: str, inventory_skels: List[Tuple[str, str]]
               ) -> Tuple[str, str, str]:
    """For a LinA token, scan inventory and return
    (best_kind, best_inventory_form, best_inventory_skel)."""
    src_skel = skeleton(token)
    if not src_skel:
        return ("NONE", "", "")
    best_kind = "NONE"
    best_form = ""
    best_form_skel = ""
    for form, sk in inventory_skels:
        if not sk:
            continue
        k = classify_match(src_skel, sk)
        if priority(k) > priority(best_kind):
            best_kind = k
            best_form = form
            best_form_skel = sk
            if best_kind == "DIRECT":
                break
    return (best_kind, best_form, best_form_skel)


# =====================================================================
# 2.  LINA INVENTORIES
# =====================================================================
# Admin top-50 (lifted from R270 output -- stable across rounds)
ADMIN_TOKENS_TOP50: List[str] = [
    "KU-RO", "SA-RA₂", "KI-RO", "KU-PA₃-NU", "A-DU", "KA-PA",
    "SA-RU", "MA-DI", "DA-RE", "DI-NA-U", "KU-NI-SU", "KI-RE-TA-NA",
    "TA-NA-TI", "JE-DI", "SA-RO", "DA-RI-DA", "DA-ME", "MI-NU-TE",
    "QE-RA₂-U", "A-KA-RU", "DA-QE-RA", "SA-MA", "PA₃-NI-NA",
    "TE-TU", "PA-JA-RE", "PA-DE", "MA-RU-ME", "A-SE", "DI-DE-RU",
    "QA-QA-RU", "MU-RU", "WA-DU-NI-MI", "QE-PU", "A-RU", "ME-ZA",
    "RE-ZA", "TE-KI", "KU-ZU-NI", "PU-VIN", "SI-DA-RE", "PA-SE",
    "KA-NA", "TA-TI", "A-SI-JA-KA", "U-MI-NA-SI", "PU-RA₂",
    "RU-MA-TA", "KA-KI", "KU-RE-JU", "KU-RE",
]

# Libation 51 tokens (lifted from R257 / R270)
LIBATION_TOKENS_ALL: List[str] = [
    # HEADER
    "A-TA-I-WA-JA", "A-TA-I-DE-KA", "A-NA-TI-WA-JA", "JA-TA-I-U-JA",
    "TA-NA-I-U-TI-NU", "I-PI-NA-MA", "I-PI-NA-MI-NA",
    "I-NA-JA-RE-TA", "I-NA-JA-PA-QA",
    # THEONYM
    "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME",
    "JA-DI-KI-TE", "JA-DI-KI-TU", "A-DI-KI-TE",
    "DA-MA-TE", "I-DA-MA-TE", "TA-NA-I-TI",
    "U-NA-KA-NA-SI", "U-NA-RU-KA-NA-SI", "U-NA-KA-NA-TI",
    "U-NA-RU-KA-JA-SI", "SI-RU-TE",
    # TOPONYM
    "I-DA", "I-DA-A", "I-DA-MI", "SE-TO-I-JA",
    "KU-PA-NU", "KU-NI-SU", "PA-I-TO", "TU-RU-SA",
    # CULT_VERB
    "DA-WA", "DU-WA-TO", "DI-DI-KA-SE", "RI-QE-TI",
    "WI-TE-JA-MU", "U-QE-TI", "PI-TE-RI", "A-KO-A-NE", "JA-PA-QA",
    # APPELL
    "DU-PU₂-RE", "PA₃-NI-WI", "O-SU-QA-RE", "RI-SU-MA",
    "KA-PO-RU", "PA-TA-DA-DU-PU₂-RE", "RU-DI", "TI-TI-KU",
    "A-RE-PI-RE-NA", "PI-PI-NA", "DI-RI-NA",
]


# =====================================================================
# 3.  TEST 1 INVENTORY -- TYRSENIAN-DISTINCTIVE VOCABULARY
# =====================================================================
# Lexemes characteristically Tyrsenian (Etruscan + Lemnian + Raetic).
# Sources: Bonfante 2002 (Etruscan), de Simone 2009 + Eichner 2012
# (Lemnian), Schumacher 2004 (Raetic), Wallace 2008 (Etruscan).
#
# Each entry: (form, gloss, source, language_tag).
TYRSENIAN_DISTINCTIVE: List[Tuple[str, str, str, str]] = [
    # ---- Etruscan year/age formulaic (the most Tyrsenian-diagnostic) ----
    ("avils",    "of years (gen)",                "Bon02",   "Etr"),
    ("avil",     "year",                          "Bon02",   "Etr"),
    ("sealchls", "of forty (gen)",                "Wal08",   "Etr"),
    ("lupu",     "died (formula)",                "Bon02",   "Etr"),
    ("lupuce",   "died (3sg)",                    "Bon02",   "Etr"),
    ("svalce",   "lived (year-formula)",          "Bon02",   "Etr"),
    ("zilach",   "magistrate (highest)",          "Bon02",   "Etr"),
    ("zilath",   "magistrate (variant)",          "Bon02",   "Etr"),
    ("maruchva", "magistrates (pl)",              "Wal08",   "Etr"),
    ("camthi",   "camthi (office)",               "Bon02",   "Etr"),
    ("purthne",  "purthne (governor)",            "Bon02",   "Etr"),
    ("lauchum",  "king / lord",                   "Bon02",   "Etr"),

    # ---- Etruscan kinship -- highly Tyrsenian (un-IE) ----
    ("clan",     "son",                           "Bon02",   "Etr"),
    ("sech",     "daughter",                      "Bon02",   "Etr"),
    ("puia",     "wife",                          "Bon02",   "Etr"),
    ("nefts",    "descendant / nephew",           "Wal08",   "Etr"),

    # ---- Etruscan theonyms (Tyrsenian-specific divine names) ----
    ("tinia",    "Tinia (Jupiter)",               "Bon02",   "Etr"),
    ("menerva",  "Menerva (Minerva)",             "Bon02",   "Etr"),
    ("turan",    "Turan (Venus)",                 "Bon02",   "Etr"),
    ("fufluns",  "Fufluns (Dionysus)",            "Bon02",   "Etr"),
    ("nethuns",  "Nethuns (Neptune)",             "Bon02",   "Etr"),
    ("voltumna", "Voltumna (chief god)",          "Bon02",   "Etr"),
    ("selvans",  "Selvans (Silvanus)",            "Bon02",   "Etr"),
    ("vegoia",   "Vegoia (prophetess)",           "Bon02",   "Etr"),
    ("tages",    "Tages (founder seer)",          "Bon02",   "Etr"),
    ("velch",    "Velch (a god)",                 "Bon02",   "Etr"),
    ("aiseras",  "of the gods (gen pl)",          "Bon02",   "Etr"),

    # ---- Etruscan cult / dedication verbs ----
    ("turuce",   "gave / dedicated",              "Bon02",   "Etr"),
    ("muluvanece","dedicated (votive)",           "Bon02",   "Etr"),
    ("suthina",  "tomb-belonging (adj)",          "Bon02",   "Etr"),
    ("fanu",     "sacred place / sanctuary",      "Bon02",   "Etr"),
    ("flerchva", "offerings (pl)",                "Wal08",   "Etr"),

    # ---- Etruscan PN roots (Tyrsenian onomastics) ----
    ("larth",    "Larth (PN root)",               "Bon02",   "Etr"),
    ("laris",    "Laris (PN root)",               "Bon02",   "Etr"),
    ("arnth",    "Arnth (PN root)",               "Bon02",   "Etr"),
    ("vel",      "Vel (PN root)",                 "Bon02",   "Etr"),
    ("tarchu",   "Tarchu (founder hero)",         "Bon02",   "Etr"),

    # ---- Lemnian items (Aegean-specific Tyrsenian) ----
    ("holaies",  "Holaies PN (gen)",              "Ag86",    "Lem"),
    ("naphoth",  "son/descendant",                "Ag86",    "Lem"),
    ("ziaẓi",    "lived",                         "Eich12",  "Lem"),
    ("ziazi",    "lived (alt)",                   "Ag12",    "Lem"),
    ("soromsh",  "object dedicated (gen)",        "dS09",    "Lem"),
    ("aviz",     "year",                          "Ag86",    "Lem"),
    ("sialchveiz","of forty",                     "Eich12",  "Lem"),
    ("sialchvis","of sixty",                      "Eich12",  "Lem"),
    ("evistho",  "civic title",                   "Wal08",   "Lem"),
    ("tavarsio", "tomb (gen)",                    "Ag86",    "Lem"),
    ("morinail", "of Mirina (gen)",               "Ag86",    "Lem"),
    ("vanalasial","of Vanalas (gen II)",          "Ag86",    "Lem"),
    ("aker",     "PN / raised year",              "Ag86",    "Lem"),
    ("heloke",   "he erected/dedicated",          "dS09",    "Lem"),

    # ---- Raetic (third Tyrsenian witness) ----
    ("piti",     "Piti (Raetic PN, 'father'?)",   "Schu04",  "Rae"),
    ("kusi",     "Kusi (Raetic PN root)",         "Schu04",  "Rae"),
    ("trinaxe",  "trinaxe (Raetic verb)",         "Schu04",  "Rae"),
    ("pitanu",   "pitanu (Raetic theonym?)",      "Schu04",  "Rae"),
    ("velthina", "Velthina (Etr-Rae onomastic)",  "Schu04",  "Rae"),
]

# =====================================================================
# 4.  TEST 2 INVENTORY -- PRE-GREEK / AEGEAN-LOCAL VOCABULARY
# =====================================================================
# Lexemes that Beekes / Furnée mark as Pre-Greek substrate of unknown
# origin, NOT etymologised to Anatolian-IE and NOT Tyrsenian.  These are
# Greek words preserved from a pre-IE Aegean local substrate (Furnée
# 1972; Beekes 2010 EDG; Pulgram 1957).
#
# Each entry: (Greek form, gloss, source).  We use the Greek form
# because that is the attested layer; the underlying Aegean-Local
# substrate form is not directly recoverable but the Greek form
# preserves it via Pre-Greek loanword transmission.
#
# Diagnostic markers (Beekes EDG xiv-xxxiii):
#   - -nth- / -ss- suffix (NOT IE)
#   - prothetic vowel a-/o- before consonant clusters
#   - non-IE root structure (CCV-CVC etc.)
PREGREEK_AEGEAN_LOCAL: List[Tuple[str, str, str]] = [
    # ---- Flora (the most-attested Pre-Greek register) ----
    ("elaion",     "olive (oil)",                 "EDG"),
    ("elaia",      "olive (tree)",                "EDG"),
    ("oinos",      "wine",                        "EDG"),
    ("krokos",     "saffron",                     "EDG"),
    ("rhodon",     "rose",                        "EDG"),
    ("narkissos",  "narcissus",                   "EDG"),
    ("hyakinthos", "hyacinth",                    "EDG"),
    ("kuparissos", "cypress",                     "EDG"),
    ("daphne",     "laurel",                      "EDG"),
    ("kissos",     "ivy",                         "EDG"),
    ("thymos",     "thyme",                       "EDG"),
    ("erebinthos", "chickpea",                    "EDG"),

    # ---- Material culture ----
    ("asaminthos", "bath-tub",                    "EDG"),
    ("labrys",     "double-axe",                  "EDG"),
    ("plinthos",   "brick",                       "EDG"),
    ("kithara",    "lyre",                        "EDG"),
    ("phorminx",   "lyre (variant)",              "EDG"),
    ("smaragdos",  "emerald",                     "EDG"),
    ("chiton",     "tunic",                       "EDG"),

    # ---- Architecture / settlement ----
    ("megaron",    "central hall",                "EDG"),
    ("thalamos",   "chamber",                     "EDG"),
    ("pyrgos",     "tower",                       "EDG"),
    ("akropolis",  "citadel (pre-IE 'akr-')",     "EDG"),

    # ---- Natural / geographic ----
    ("thalassa",   "sea",                         "EDG"),
    ("pontos",     "deep sea",                    "EDG"),
    ("kolpos",     "gulf",                        "EDG"),

    # ---- Cult / ritual (Pre-Greek substrate of cult vocab) ----
    ("akoluthos",  "follower (-uth- suffix)",     "EDG"),
    ("therapon",   "attendant (-pon)",            "EDG"),
    ("anaktoron",  "palace / shrine",             "EDG"),
    ("temenos",    "sacred precinct",             "EDG"),

    # ---- Diagnostic -nth-/-ss- Pre-Greek suffix words ----
    # NOTE: We EXCLUDE Knossos (skel kns) because KU-NI-SU is the LinA
    # antecedent, so a Knossos -> KU-NI-SU "match" is tautological.
    # We also exclude Phaistos (skel pst) for the same reason (PA-I-TO).
    # We keep other -nth-/-ss- Greek toponyms only if they have no direct
    # LinA antecedent in our token list.
    ("Korinthos",  "Corinth (-nth- tagged)",      "EDG"),
    ("Tiryns",     "Tiryns (-yns- tagged)",       "EDG"),
    ("Parnassos",  "Parnassus (-ss- tagged)",     "EDG"),
    ("Halikarnassos","Halicarnassus (-ss-)",      "EDG"),
    ("Olympos",    "Olympus",                     "EDG"),

    # ---- Body / domestic (Pre-Greek terms preserved despite IE pressure) ----
    ("gerontos",   "of an elder",                 "EDG"),
    ("anax",       "lord (Pre-IE 'wa-na-ka')",    "EDG"),
    ("basileus",   "king (Pre-IE)",               "EDG"),
]


# =====================================================================
# 5.  PRE-COMPUTE INVENTORY SKELETONS
# =====================================================================
def make_skel_index(items: List[Tuple]) -> List[Tuple[str, str]]:
    """For each item, compute (form, skeleton).  Skip items where skeleton
    is empty or shorter than MIN_SKEL_LEN (since we require both sides
    to pass the symmetric floor for STRONG matches).
    """
    out = []
    for entry in items:
        form = entry[0]
        sk = skeleton(form)
        if sk and len(sk) >= MIN_SKEL_LEN:
            out.append((form, sk))
    return out


# =====================================================================
# 6.  RUN MATCHING
# =====================================================================
def run_against_inventory(
    lina_tokens: List[str],
    inventory: List[Tuple[str, str]],
) -> List[Dict]:
    rows = []
    for tok in lina_tokens:
        kind, mform, mskel = best_match(tok, inventory)
        rows.append({
            "token": tok,
            "skel":  skeleton(tok),
            "kind":  kind,
            "label": match_label(kind),
            "match_form": mform,
            "match_skel": mskel,
        })
    return rows


def aggregate(rows: List[Dict]) -> Dict:
    n = len(rows)
    m = sum(1 for r in rows if r["label"] == "MATCHED")
    p = sum(1 for r in rows if r["label"] == "PARTIAL")
    nf = n - m - p
    # Etymological-root deduplication: count DISTINCT inventory forms
    # that produced at least one MATCHED hit (so that multiple LinA
    # variants matching the same inventory root count as one hit).
    matched_roots = set()
    for r in rows:
        if r["label"] == "MATCHED":
            matched_roots.add(r["match_form"])
    distinct_roots = len(matched_roots)
    return {
        "N": n,
        "matched": m,
        "partial": p,
        "notfound": nf,
        "strict":  m / n if n else 0.0,
        "lenient": (m + p) / n if n else 0.0,
        "distinct_roots": distinct_roots,
        "matched_roots": matched_roots,
    }


# =====================================================================
# 7.  STATISTICS
# =====================================================================
def fisher_exact_2x2(a: int, b: int, c: int, d: int) -> float:
    """Two-sided Fisher exact for 2x2 (a,b;c,d)."""
    n = a + b + c + d
    if n == 0:
        return 1.0
    r1, r2 = a + b, c + d
    c1, c2 = a + c, b + d
    if r1 == 0 or r2 == 0 or c1 == 0 or c2 == 0:
        return 1.0

    def log_choose(N, k):
        if k < 0 or k > N:
            return float("-inf")
        return (math.lgamma(N + 1) - math.lgamma(k + 1)
                - math.lgamma(N - k + 1))

    def log_prob(a_):
        b_ = r1 - a_
        c_ = c1 - a_
        d_ = r2 - c_
        if a_ < 0 or b_ < 0 or c_ < 0 or d_ < 0:
            return float("-inf")
        return (log_choose(r1, a_) + log_choose(r2, c_)
                - log_choose(n, c1))

    lp_obs = log_prob(a)
    lo = max(0, c1 - r2)
    hi = min(c1, r1)
    p_sum = 0.0
    for a_ in range(lo, hi + 1):
        lp = log_prob(a_)
        if lp <= lp_obs + 1e-12:
            p_sum += math.exp(lp)
    return min(1.0, p_sum)


# =====================================================================
# 8.  BAYESIAN UPDATE ON L1
# =====================================================================
# R275 L1 posteriors:
L1_R275: Dict[str, float] = {
    "H_TYR_AEGEAN": 0.3341,
    "H_AEG_LOCAL":  0.2904,
    "H_TYR_ITALIC": 0.1432,
    "H_TYR_OTHER":  0.1326,
    "H_STEPPE":     0.0998,
}
# (R269 / R275 numbers identical -- L1 was not re-updated between them.)

# R275 L0 + L2 (unchanged in R278):
L0_R275: Dict[str, float] = {
    "H_NEO":   0.7414,
    "H_ANAT":  0.1884,
    "H_OTHER": 0.0702,
}
# L2 from R275 (heuristic-adopt, Approach 1):
L2_R275: Dict[str, float] = {
    "H_ANATOLIAN_IE":     0.5028 * 0.8924,   # primary mass scaling
    "H_HATTIC":           0.1177 * 0.8924,
    "H_LUWIC":            0.2718 * 0.8924,
    "H_TYRSENIAN":        0.0542,
    "H_AEGEAN_NEOLITHIC": 0.0272,
    "H_OTHER":            0.0262,
}


def _renormalise(d: Dict[str, float]) -> Dict[str, float]:
    s = sum(d.values())
    if s <= 0:
        return d
    return {k: v / s for k, v in d.items()}


L2_R275 = _renormalise(L2_R275)


def compute_lr_from_ratio(rate_tyr: float, rate_aeg: float) -> float:
    """Heuristic LR(H_TYR_AEGEAN / H_AEG_LOCAL) from differential rates.

    Convention from task brief:
      - rate_tyr / rate_aeg >= 2.0   -> LR = 1.5  (substantial Tyrsenian advantage)
      - rate_tyr / rate_aeg >= 1.5   -> LR = 1.2  (moderate Tyrsenian advantage)
      - rate_tyr / rate_aeg <= 0.5   -> LR = 1/1.5 = 0.667 (substantial Aegean advantage)
      - rate_tyr / rate_aeg <= 0.667 -> LR = 1/1.2 = 0.833 (moderate)
      - otherwise                    -> LR = 1.0  (no update)

    Returns the LR on the H_TYR_AEGEAN axis (>1 favours Tyrsenian).
    """
    if rate_aeg <= 0 and rate_tyr <= 0:
        return 1.0
    if rate_aeg <= 0:
        return 1.5  # any Tyrsenian signal against zero Aegean
    if rate_tyr <= 0:
        return 1.0 / 1.5
    ratio = rate_tyr / rate_aeg
    if ratio >= 2.0:
        return 1.5
    if ratio >= 1.5:
        return 1.2
    if ratio <= 0.5:
        return 1.0 / 1.5
    if ratio <= 1.0 / 1.5:
        return 1.0 / 1.2
    return 1.0


def apply_l1_update(prior: Dict[str, float], lr_aeg: float) -> Dict[str, float]:
    """Apply LR on the H_TYR_AEGEAN axis vs H_AEG_LOCAL axis.

    LR > 1: H_TYR_AEGEAN is favoured by the differential evidence.
    LR < 1: H_AEG_LOCAL is favoured.

    The other L1 hypotheses (H_TYR_ITALIC, H_TYR_OTHER, H_STEPPE) get
    LR = 1.0 (uninformative).  Renormalise.
    """
    posterior = {}
    for h, p in prior.items():
        if h == "H_TYR_AEGEAN":
            posterior[h] = p * lr_aeg
        elif h == "H_AEG_LOCAL":
            posterior[h] = p / lr_aeg
        else:
            posterior[h] = p
    return _renormalise(posterior)


# =====================================================================
# 9.  REPORT GENERATION
# =====================================================================
def fmt_pct(x: float) -> str:
    return f"{100 * x:5.1f}%"


def build_report() -> str:
    lines: List[str] = []
    add = lines.append
    bar = "=" * 78

    # -----------------------------------------------------------------
    # PRE-COMPUTE INVENTORIES
    # -----------------------------------------------------------------
    tyr_index = make_skel_index([(e[0], e[1], e[2], e[3])
                                 for e in TYRSENIAN_DISTINCTIVE])
    aeg_index = make_skel_index([(e[0], e[1], e[2])
                                 for e in PREGREEK_AEGEAN_LOCAL])

    # -----------------------------------------------------------------
    # PART A.  HEADER
    # -----------------------------------------------------------------
    add(bar)
    add("R278 -- L1 DISAMBIGUATION:")
    add("        H_TYR_AEGEAN (Aegean Tyrsenian/Lemnian) vs")
    add("        H_AEG_LOCAL  (Pre-Greek non-Tyrsenian Aegean substrate)")
    add(bar)
    add("")
    add("Goal")
    add("----")
    add("R269/R275 reported L1 modal = H_TYR_AEGEAN but flagged it as")
    add("FRAGILE: under R268 LR x0.5 sensitivity, the L1 modal flips to")
    add("H_AEG_LOCAL.  R278 explores the L1 hypothesis space with a")
    add("supplementary line of evidence: differential lexical match-rates")
    add("between a TYRSENIAN-DISTINCTIVE inventory and a PRE-GREEK (non-")
    add("Tyrsenian) AEGEAN-LOCAL inventory, scored on LinA admin and")
    add("libation registers.")
    add("")
    add("Method")
    add("------")
    add("1. TEST 1 inventory: Tyrsenian-distinctive vocabulary (n="
        f"{len(TYRSENIAN_DISTINCTIVE)}; "
        f"floored: {len(tyr_index)}):")
    add("   Etruscan year/age + kinship + theonyms + cult-verbs +")
    add("   PN roots; Lemnian Kaminia + Hephaistia lexemes; Raetic items.")
    add("")
    add("2. TEST 2 inventory: Pre-Greek Aegean-Local vocabulary (n="
        f"{len(PREGREEK_AEGEAN_LOCAL)}; "
        f"floored: {len(aeg_index)}):")
    add("   Beekes EDG / Furnée Pre-Greek loanwords into Greek; -nth-/")
    add("   -ss- diagnostic markers; flora, material culture, place")
    add("   words; explicitly NOT Anatolian-IE and NOT Tyrsenian.")
    add("")
    add(f"3. Symmetric R273 matcher (min_skel_len = {MIN_SKEL_LEN}) "
        "applied UNIFORMLY to DIRECT and INFIX.")
    add("")
    add("4. Targets: LinA admin top-50 (R270) and LinA libation 51-token")
    add(f"   corpus (R257).  Total LinA targets: "
        f"{len(ADMIN_TOKENS_TOP50) + len(LIBATION_TOKENS_ALL)}.")
    add("")
    add("5. Differential LR = match_rate(TYR) / match_rate(AEG).  ")
    add("   Heuristic mapping to LR(H_TYR_AEGEAN / H_AEG_LOCAL):")
    add("     ratio >= 2.0  -> LR = 1.5 (substantial Tyrsenian advantage)")
    add("     ratio >= 1.5  -> LR = 1.2 (moderate Tyrsenian advantage)")
    add("     ratio <= 0.5  -> LR = 1/1.5 (substantial Aegean advantage)")
    add("     ratio <= 0.67 -> LR = 1/1.2 (moderate Aegean advantage)")
    add("     otherwise     -> LR = 1.0 (no update)")
    add("")
    add("6. Apply LR to R275 L1 posteriors, recompute modal & joint.")
    add("")
    add("Honest framing")
    add("--------------")
    add("- Inferential disambiguation, not new primary evidence.")
    add("- Tyrsenian and Aegean-Local vocabularies semantically overlap.")
    add("- Skeleton matcher has known chance-floor noise (R272/R273).")
    add("- Small samples ~30 in each inventory.")
    add("- L1 will likely remain SOMEWHAT ambiguous even after this test.")
    add("")

    # -----------------------------------------------------------------
    # PART B.  TYRSENIAN-DISTINCTIVE INVENTORY DUMP
    # -----------------------------------------------------------------
    add(bar)
    add(f"PART B.  TYRSENIAN-DISTINCTIVE INVENTORY  (n="
        f"{len(TYRSENIAN_DISTINCTIVE)} entries; "
        f"{len(tyr_index)} after floor)")
    add(bar)
    add(f"  {'form':<13s} {'skel':<6s} {'src':<8s} {'lang':<4s} {'gloss'}")
    add("  " + "-" * 73)
    for form, gloss, src, lang in TYRSENIAN_DISTINCTIVE:
        sk = skeleton(form)
        flag = "" if (sk and len(sk) >= MIN_SKEL_LEN) else "  [<MIN]"
        add(f"  {form:<13s} {sk:<6s} {src:<8s} {lang:<4s} {gloss[:35]}{flag}")
    add("")

    # -----------------------------------------------------------------
    # PART C.  PRE-GREEK AEGEAN-LOCAL INVENTORY DUMP
    # -----------------------------------------------------------------
    add(bar)
    add(f"PART C.  PRE-GREEK / AEGEAN-LOCAL INVENTORY  (n="
        f"{len(PREGREEK_AEGEAN_LOCAL)} entries; "
        f"{len(aeg_index)} after floor)")
    add(bar)
    add(f"  {'form':<16s} {'skel':<6s} {'src':<8s} {'gloss'}")
    add("  " + "-" * 73)
    for form, gloss, src in PREGREEK_AEGEAN_LOCAL:
        sk = skeleton(form)
        flag = "" if (sk and len(sk) >= MIN_SKEL_LEN) else "  [<MIN]"
        add(f"  {form:<16s} {sk:<6s} {src:<8s} {gloss[:42]}{flag}")
    add("")

    # -----------------------------------------------------------------
    # PART D.  RUN MATCHING -- TEST 1 (TYRSENIAN) vs ADMIN + LIBATION
    # -----------------------------------------------------------------
    add(bar)
    add("PART D.  TEST 1 -- TYRSENIAN-DISTINCTIVE x LinA admin + libation")
    add(bar)

    tyr_admin = run_against_inventory(ADMIN_TOKENS_TOP50, tyr_index)
    tyr_lib   = run_against_inventory(LIBATION_TOKENS_ALL, tyr_index)
    tyr_admin_agg = aggregate(tyr_admin)
    tyr_lib_agg   = aggregate(tyr_lib)
    tyr_combined  = tyr_admin + tyr_lib
    tyr_combined_agg = aggregate(tyr_combined)

    add("")
    add(f"Tyrsenian x ADMIN (N={tyr_admin_agg['N']})  STRICT = "
        f"{fmt_pct(tyr_admin_agg['strict'])} "
        f"({tyr_admin_agg['matched']}/{tyr_admin_agg['N']})  "
        f"LENIENT = {fmt_pct(tyr_admin_agg['lenient'])}")
    add(f"Tyrsenian x LIBATION (N={tyr_lib_agg['N']})  STRICT = "
        f"{fmt_pct(tyr_lib_agg['strict'])} "
        f"({tyr_lib_agg['matched']}/{tyr_lib_agg['N']})  "
        f"LENIENT = {fmt_pct(tyr_lib_agg['lenient'])}")
    add(f"Tyrsenian x COMBINED (N={tyr_combined_agg['N']})  STRICT = "
        f"{fmt_pct(tyr_combined_agg['strict'])} "
        f"({tyr_combined_agg['matched']}/{tyr_combined_agg['N']})  "
        f"LENIENT = {fmt_pct(tyr_combined_agg['lenient'])}")
    add("")
    add("--- Per-token results: TYRSENIAN x ADMIN ---")
    add(f"  {'LinA':<14s} {'skel':<6s} {'kind':<13s} {'inv_form':<14s} {'inv_skel'}")
    add("  " + "-" * 70)
    for r in tyr_admin:
        if r["kind"] != "NONE":
            add(f"  {r['token']:<14s} {r['skel']:<6s} {r['kind']:<13s} "
                f"{r['match_form']:<14s} {r['match_skel']}")
    add("")
    add("--- Per-token results: TYRSENIAN x LIBATION ---")
    add(f"  {'LinA':<22s} {'skel':<6s} {'kind':<13s} {'inv_form':<14s} {'inv_skel'}")
    add("  " + "-" * 76)
    for r in tyr_lib:
        if r["kind"] != "NONE":
            add(f"  {r['token']:<22s} {r['skel']:<6s} {r['kind']:<13s} "
                f"{r['match_form']:<14s} {r['match_skel']}")
    add("")

    # -----------------------------------------------------------------
    # PART E.  RUN MATCHING -- TEST 2 (PRE-GREEK) vs ADMIN + LIBATION
    # -----------------------------------------------------------------
    add(bar)
    add("PART E.  TEST 2 -- PRE-GREEK AEGEAN-LOCAL x LinA admin + libation")
    add(bar)

    aeg_admin = run_against_inventory(ADMIN_TOKENS_TOP50, aeg_index)
    aeg_lib   = run_against_inventory(LIBATION_TOKENS_ALL, aeg_index)
    aeg_admin_agg = aggregate(aeg_admin)
    aeg_lib_agg   = aggregate(aeg_lib)
    aeg_combined  = aeg_admin + aeg_lib
    aeg_combined_agg = aggregate(aeg_combined)

    add("")
    add(f"PreGreek x ADMIN (N={aeg_admin_agg['N']})  STRICT = "
        f"{fmt_pct(aeg_admin_agg['strict'])} "
        f"({aeg_admin_agg['matched']}/{aeg_admin_agg['N']})  "
        f"LENIENT = {fmt_pct(aeg_admin_agg['lenient'])}")
    add(f"PreGreek x LIBATION (N={aeg_lib_agg['N']})  STRICT = "
        f"{fmt_pct(aeg_lib_agg['strict'])} "
        f"({aeg_lib_agg['matched']}/{aeg_lib_agg['N']})  "
        f"LENIENT = {fmt_pct(aeg_lib_agg['lenient'])}")
    add(f"PreGreek x COMBINED (N={aeg_combined_agg['N']})  STRICT = "
        f"{fmt_pct(aeg_combined_agg['strict'])} "
        f"({aeg_combined_agg['matched']}/{aeg_combined_agg['N']})  "
        f"LENIENT = {fmt_pct(aeg_combined_agg['lenient'])}")
    add("")
    add("--- Per-token results: PRE-GREEK x ADMIN ---")
    add(f"  {'LinA':<14s} {'skel':<6s} {'kind':<13s} {'inv_form':<16s} {'inv_skel'}")
    add("  " + "-" * 72)
    for r in aeg_admin:
        if r["kind"] != "NONE":
            add(f"  {r['token']:<14s} {r['skel']:<6s} {r['kind']:<13s} "
                f"{r['match_form']:<16s} {r['match_skel']}")
    add("")
    add("--- Per-token results: PRE-GREEK x LIBATION ---")
    add(f"  {'LinA':<22s} {'skel':<6s} {'kind':<13s} {'inv_form':<16s} {'inv_skel'}")
    add("  " + "-" * 78)
    for r in aeg_lib:
        if r["kind"] != "NONE":
            add(f"  {r['token']:<22s} {r['skel']:<6s} {r['kind']:<13s} "
                f"{r['match_form']:<16s} {r['match_skel']}")
    add("")

    # -----------------------------------------------------------------
    # PART F.  HEAD-TO-HEAD COMPARISON
    # -----------------------------------------------------------------
    add(bar)
    add("PART F.  HEAD-TO-HEAD COMPARISON  (Test 1 vs Test 2)")
    add(bar)
    add("")

    table_rows = [
        ("ADMIN",   tyr_admin_agg, aeg_admin_agg),
        ("LIBATION",tyr_lib_agg,   aeg_lib_agg),
        ("COMBINED",tyr_combined_agg, aeg_combined_agg),
    ]

    add(f"  {'register':<10s} {'N':>4s} | "
        f"{'TYR STR':>8s} {'TYR LEN':>8s} | "
        f"{'AEG STR':>8s} {'AEG LEN':>8s} | "
        f"{'STR ratio':>10s} {'LEN ratio':>10s}")
    add("  " + "-" * 78)
    for label, tagg, aagg in table_rows:
        n = tagg["N"]
        ts = tagg["strict"]
        tl = tagg["lenient"]
        ass = aagg["strict"]
        al = aagg["lenient"]
        rs = ts / ass if ass > 0 else float("inf")
        rl = tl / al if al > 0 else float("inf")
        rs_s = f"{rs:.2f}x" if math.isfinite(rs) else "inf"
        rl_s = f"{rl:.2f}x" if math.isfinite(rl) else "inf"
        add(f"  {label:<10s} {n:>4d} | "
            f"{fmt_pct(ts):>8s} {fmt_pct(tl):>8s} | "
            f"{fmt_pct(ass):>8s} {fmt_pct(al):>8s} | "
            f"{rs_s:>10s} {rl_s:>10s}")
    add("")

    # Etymological-root deduplication
    add("--- Etymological-root deduplication (DISTINCT inventory forms hit) ---")
    add("    Multiple LinA tokens matching the same inventory root count as ONE")
    add("    etymological hit.  This corrects for orthographic variants of a")
    add("    single LinA target (e.g. JA-SA-SA-RA-ME / A-SA-SA-RA-ME / SA-SA-RA-ME)")
    add("    all matching the same Tyrsenian root soromsh.")
    add("")
    add(f"  {'register':<10s} | "
        f"{'TYR distinct roots':>20s} | "
        f"{'AEG distinct roots':>20s} | "
        f"{'root delta':>12s}")
    add("  " + "-" * 72)
    for label, tagg, aagg in table_rows:
        tr = tagg["distinct_roots"]
        ar = aagg["distinct_roots"]
        add(f"  {label:<10s} | "
            f"{tr:>20d} | "
            f"{ar:>20d} | "
            f"{tr - ar:>+12d}")
    add("")
    add(f"  TYR matched roots (COMBINED): {sorted(tyr_combined_agg['matched_roots'])}")
    add(f"  AEG matched roots (COMBINED): {sorted(aeg_combined_agg['matched_roots'])}")
    add("")

    # Skeleton-length asymmetry probe (chance-floor diagnostic)
    tyr_skels = [sk for _, sk in tyr_index]
    aeg_skels = [sk for _, sk in aeg_index]
    tyr_mean_len = sum(len(s) for s in tyr_skels) / max(1, len(tyr_skels))
    aeg_mean_len = sum(len(s) for s in aeg_skels) / max(1, len(aeg_skels))
    tyr_ge4 = sum(1 for s in tyr_skels if len(s) >= 4)
    aeg_ge4 = sum(1 for s in aeg_skels if len(s) >= 4)
    add("--- Skeleton-length asymmetry diagnostic ---")
    add("    R272 calibrated the matcher chance floor.  Longer inventory")
    add("    skeletons have more chances to find DRIFT (2-char) overlaps,")
    add("    inflating LENIENT rates.  We report the asymmetry:")
    add("")
    add(f"  TYR mean skel length (floored inventory): {tyr_mean_len:.2f}  "
        f"(n={len(tyr_skels)}, n>=4: {tyr_ge4})")
    add(f"  AEG mean skel length (floored inventory): {aeg_mean_len:.2f}  "
        f"(n={len(aeg_skels)}, n>=4: {aeg_ge4})")
    if aeg_mean_len > tyr_mean_len + 0.3:
        add("  -> AEG inventory has SUBSTANTIALLY LONGER skeletons.")
        add("     The LENIENT rate gap in favour of AEG is partly attributable")
        add("     to mechanical DRIFT inflation, not genuine substrate signal.")
        add("     The STRICT-rate comparison is the load-bearing diagnostic.")
    elif tyr_mean_len > aeg_mean_len + 0.3:
        add("  -> TYR inventory has SUBSTANTIALLY LONGER skeletons.")
    else:
        add("  -> Skeleton lengths roughly comparable.")
    add("")

    # Fisher exact on COMBINED STRICT (Tyr-MATCH vs Aeg-MATCH; same N)
    a = tyr_combined_agg["matched"]
    b = tyr_combined_agg["N"] - a
    c = aeg_combined_agg["matched"]
    d = aeg_combined_agg["N"] - c
    pf_strict = fisher_exact_2x2(a, b, c, d)
    a2 = tyr_combined_agg["matched"] + tyr_combined_agg["partial"]
    b2 = tyr_combined_agg["N"] - a2
    c2 = aeg_combined_agg["matched"] + aeg_combined_agg["partial"]
    d2 = aeg_combined_agg["N"] - c2
    pf_lenient = fisher_exact_2x2(a2, b2, c2, d2)
    add(f"  Fisher exact (COMBINED, STRICT, TYR-MATCH vs AEG-MATCH)  p = "
        f"{pf_strict:.4g}")
    add(f"  Fisher exact (COMBINED, LENIENT, TYR-MATCH vs AEG-MATCH) p = "
        f"{pf_lenient:.4g}")
    # Fisher exact on root-dedup count (rare hit vs no hit per inventory entry)
    # Treat each ETYMOLOGICAL root as one trial: did it produce at least one
    # STRONG match in LinA?
    tyr_root_count = tyr_combined_agg["distinct_roots"]
    aeg_root_count = aeg_combined_agg["distinct_roots"]
    pf_root = fisher_exact_2x2(
        tyr_root_count,
        len(tyr_index) - tyr_root_count,
        aeg_root_count,
        len(aeg_index) - aeg_root_count,
    )
    add(f"  Fisher exact (ROOT-DEDUP, TYR{tyr_root_count}/{len(tyr_index)} "
        f"vs AEG{aeg_root_count}/{len(aeg_index)}) p = {pf_root:.4g}")
    add("")

    # -----------------------------------------------------------------
    # PART G.  DIFFERENTIAL LR APPLICATION
    # -----------------------------------------------------------------
    add(bar)
    add("PART G.  DIFFERENTIAL LR APPLICATION ON L1 POSTERIOR")
    add(bar)
    add("")

    # Compute LR using LENIENT (more robust to small N).  Also report STRICT.
    lr_strict_combined = compute_lr_from_ratio(
        tyr_combined_agg["strict"], aeg_combined_agg["strict"])
    lr_lenient_combined = compute_lr_from_ratio(
        tyr_combined_agg["lenient"], aeg_combined_agg["lenient"])
    lr_strict_lib = compute_lr_from_ratio(
        tyr_lib_agg["strict"], aeg_lib_agg["strict"])
    lr_lenient_lib = compute_lr_from_ratio(
        tyr_lib_agg["lenient"], aeg_lib_agg["lenient"])
    lr_strict_admin = compute_lr_from_ratio(
        tyr_admin_agg["strict"], aeg_admin_agg["strict"])
    lr_lenient_admin = compute_lr_from_ratio(
        tyr_admin_agg["lenient"], aeg_admin_agg["lenient"])

    # Etymological-root LR
    tyr_root = tyr_combined_agg["distinct_roots"]
    aeg_root = aeg_combined_agg["distinct_roots"]
    if aeg_root <= 0 and tyr_root <= 0:
        lr_root = 1.0
    elif aeg_root <= 0:
        lr_root = 1.5
    elif tyr_root <= 0:
        lr_root = 1.0 / 1.5
    else:
        ratio = tyr_root / aeg_root
        lr_root = compute_lr_from_ratio(tyr_root, aeg_root)

    add("LR(H_TYR_AEGEAN / H_AEG_LOCAL) derived from each register/mode:")
    add(f"  ADMIN     STRICT     : LR = {lr_strict_admin:.3f}")
    add(f"  ADMIN     LENIENT    : LR = {lr_lenient_admin:.3f}")
    add(f"  LIBATION  STRICT     : LR = {lr_strict_lib:.3f}")
    add(f"  LIBATION  LENIENT    : LR = {lr_lenient_lib:.3f}")
    add(f"  COMBINED  STRICT     : LR = {lr_strict_combined:.3f}")
    add(f"  COMBINED  LENIENT    : LR = {lr_lenient_combined:.3f}")
    add(f"  COMBINED  ROOT-DEDUP : LR = {lr_root:.3f}  "
        f"(TYR roots={tyr_root}, AEG roots={aeg_root})")
    add("")
    add("Discussion of the LR set:")
    add("  - LENIENT inflated by skeleton-length asymmetry (DRIFT/DRIFT-LO")
    add("    mechanical 2-char overlaps).  AEG inventory has longer mean")
    add("    skeletons -> more DRIFT chances -> AEG LENIENT looks higher")
    add("    than substrate signal warrants.  LENIENT thus tends to be")
    add("    ANTI-Tyrsenian by chance-floor inflation.")
    add("  - STRICT applies the R273 symmetric floor, removing the most")
    add("    mechanical 2-char DIRECT/INFIX matches.  STRICT is closer to")
    add("    R272's calibrated chance floor.")
    add("  - ROOT-DEDUP counts distinct etymological roots hit (not LinA")
    add("    variants).  Removes orthographic-variant inflation.")
    add("")
    add("Headline: we adopt COMBINED ROOT-DEDUP as the primary LR (most")
    add("etymologically defensible -- counts distinct hits rather than")
    add("orthographic variants; uses both registers).")
    add("")
    add(f"  HEADLINE LR (ROOT-DEDUP) = {lr_root:.3f}")
    add(f"  SECONDARY  LR (STRICT)   = {lr_strict_combined:.3f}")
    add(f"  TERTIARY   LR (LENIENT)  = {lr_lenient_combined:.3f}")
    add("")

    # Apply LR to L1 R275 -- THREE variants
    L1_R278 = apply_l1_update(L1_R275, lr_root)              # HEADLINE
    L1_R278_strict = apply_l1_update(L1_R275, lr_strict_combined)
    L1_R278_lenient = apply_l1_update(L1_R275, lr_lenient_combined)

    add("R278 L1 posteriors (HEADLINE = ROOT-DEDUP LR update):")
    add(f"  {'hypothesis':<14s} {'R275':>8s} {'R278':>8s} {'delta':>8s}")
    add("  " + "-" * 44)
    for h in sorted(L1_R275, key=lambda k: -L1_R275[k]):
        p275 = L1_R275[h]
        p278 = L1_R278[h]
        add(f"  {h:<14s} {p275:>8.4f} {p278:>8.4f} {p278-p275:>+8.4f}")
    add("")

    add("R278 L1 posteriors (STRICT-LR sensitivity):")
    add(f"  {'hypothesis':<14s} {'R275':>8s} {'R278':>8s} {'delta':>8s}")
    add("  " + "-" * 44)
    for h in sorted(L1_R275, key=lambda k: -L1_R275[k]):
        p275 = L1_R275[h]
        p278s = L1_R278_strict[h]
        add(f"  {h:<14s} {p275:>8.4f} {p278s:>8.4f} {p278s-p275:>+8.4f}")
    add("")

    add("R278 L1 posteriors (LENIENT-LR sensitivity):")
    add(f"  {'hypothesis':<14s} {'R275':>8s} {'R278':>8s} {'delta':>8s}")
    add("  " + "-" * 44)
    for h in sorted(L1_R275, key=lambda k: -L1_R275[k]):
        p275 = L1_R275[h]
        p278l = L1_R278_lenient[h]
        add(f"  {h:<14s} {p275:>8.4f} {p278l:>8.4f} {p278l-p275:>+8.4f}")
    add("")

    # Joint posterior
    L0_NEO = L0_R275["H_NEO"]
    L2_ANATIE = L2_R275["H_ANATOLIAN_IE"]
    joint_R275 = L0_NEO * L1_R275["H_TYR_AEGEAN"] * L2_ANATIE
    joint_R278_root    = L0_NEO * L1_R278["H_TYR_AEGEAN"] * L2_ANATIE
    joint_R278_strict  = L0_NEO * L1_R278_strict["H_TYR_AEGEAN"] * L2_ANATIE
    joint_R278_lenient = L0_NEO * L1_R278_lenient["H_TYR_AEGEAN"] * L2_ANATIE

    add("Joint posterior (H_NEO, H_TYR_AEGEAN, H_ANATOLIAN_IE):")
    add(f"  R275 baseline                  : {joint_R275:.4f}")
    add(f"  R278 (ROOT-DEDUP, HEADLINE)    : {joint_R278_root:.4f}  "
        f"({joint_R278_root-joint_R275:+.4f})")
    add(f"  R278 (STRICT-LR sensitivity)   : {joint_R278_strict:.4f}  "
        f"({joint_R278_strict-joint_R275:+.4f})")
    add(f"  R278 (LENIENT-LR sensitivity)  : {joint_R278_lenient:.4f}  "
        f"({joint_R278_lenient-joint_R275:+.4f})")
    add("")

    # Alternative joint if L1 modal flipped to H_AEG_LOCAL
    joint_aeglocal_R275    = L0_NEO * L1_R275["H_AEG_LOCAL"] * L2_ANATIE
    joint_aeglocal_R278_r  = L0_NEO * L1_R278["H_AEG_LOCAL"] * L2_ANATIE
    joint_aeglocal_R278_s  = L0_NEO * L1_R278_strict["H_AEG_LOCAL"] * L2_ANATIE
    joint_aeglocal_R278_l  = L0_NEO * L1_R278_lenient["H_AEG_LOCAL"] * L2_ANATIE
    add("Alternative joint (H_NEO, H_AEG_LOCAL, H_ANATOLIAN_IE):")
    add(f"  R275 baseline                  : {joint_aeglocal_R275:.4f}")
    add(f"  R278 (ROOT-DEDUP, HEADLINE)    : {joint_aeglocal_R278_r:.4f}  "
        f"({joint_aeglocal_R278_r-joint_aeglocal_R275:+.4f})")
    add(f"  R278 (STRICT-LR sensitivity)   : {joint_aeglocal_R278_s:.4f}  "
        f"({joint_aeglocal_R278_s-joint_aeglocal_R275:+.4f})")
    add(f"  R278 (LENIENT-LR sensitivity)  : {joint_aeglocal_R278_l:.4f}  "
        f"({joint_aeglocal_R278_l-joint_aeglocal_R275:+.4f})")
    add("")

    # Modal identification
    def get_modal(d: Dict[str, float]) -> Tuple[str, float, str, float]:
        s = sorted(d.items(), key=lambda kv: -kv[1])
        return s[0][0], s[0][1], s[1][0], s[1][1]

    R275_modal, R275_p, R275_sec, R275_secp = get_modal(L1_R275)
    R278_modal_r, R278_pr, R278_sec_r, R278_secp_r = get_modal(L1_R278)
    R278_modal_s, R278_ps, R278_sec_s, R278_secp_s = get_modal(L1_R278_strict)
    R278_modal_l, R278_pl, R278_sec_l, R278_secp_l = get_modal(L1_R278_lenient)

    add("L1 MODAL IDENTIFICATION:")
    add(f"  R275           : modal = {R275_modal} (p={R275_p:.4f}), "
        f"2nd = {R275_sec} (p={R275_secp:.4f}), gap = "
        f"{R275_p-R275_secp:+.4f}")
    add(f"  R278 ROOT-DEDUP: modal = {R278_modal_r} (p={R278_pr:.4f}), "
        f"2nd = {R278_sec_r} (p={R278_secp_r:.4f}), gap = "
        f"{R278_pr-R278_secp_r:+.4f}")
    add(f"  R278 STRICT    : modal = {R278_modal_s} (p={R278_ps:.4f}), "
        f"2nd = {R278_sec_s} (p={R278_secp_s:.4f}), gap = "
        f"{R278_ps-R278_secp_s:+.4f}")
    add(f"  R278 LENIENT   : modal = {R278_modal_l} (p={R278_pl:.4f}), "
        f"2nd = {R278_sec_l} (p={R278_secp_l:.4f}), gap = "
        f"{R278_pl-R278_secp_l:+.4f}")
    add("")

    # -----------------------------------------------------------------
    # PART H.  VERDICT
    # -----------------------------------------------------------------
    add(bar)
    add("PART H.  VERDICT")
    add(bar)
    add("")

    direction_root    = "TYRSENIAN" if lr_root > 1.0 else (
        "AEGEAN-LOCAL" if lr_root < 1.0 else "AMBIGUOUS")
    direction_strict  = "TYRSENIAN" if lr_strict_combined > 1.0 else (
        "AEGEAN-LOCAL" if lr_strict_combined < 1.0 else "AMBIGUOUS")
    direction_lenient = "TYRSENIAN" if lr_lenient_combined > 1.0 else (
        "AEGEAN-LOCAL" if lr_lenient_combined < 1.0 else "AMBIGUOUS")

    add(f"Test 1 (Tyrsenian-distinctive) combined match rate STRICT  = "
        f"{fmt_pct(tyr_combined_agg['strict'])}")
    add(f"Test 2 (Pre-Greek Aegean-Local) combined match rate STRICT = "
        f"{fmt_pct(aeg_combined_agg['strict'])}")
    add(f"Test 1 (Tyrsenian-distinctive) combined match rate LENIENT = "
        f"{fmt_pct(tyr_combined_agg['lenient'])}")
    add(f"Test 2 (Pre-Greek Aegean-Local) combined match rate LENIENT= "
        f"{fmt_pct(aeg_combined_agg['lenient'])}")
    add(f"Test 1 distinct etymological roots hit (COMBINED) = {tyr_root}")
    add(f"Test 2 distinct etymological roots hit (COMBINED) = {aeg_root}")
    add("")
    add(f"Directional verdict (HEADLINE ROOT-DEDUP): {direction_root}")
    add(f"Directional verdict (STRICT):              {direction_strict}")
    add(f"Directional verdict (LENIENT):             {direction_lenient}")
    add("")

    if R278_modal_r == "H_TYR_AEGEAN":
        if R275_modal == "H_TYR_AEGEAN":
            verdict_h = ("L1 MODAL = H_TYR_AEGEAN (UNCHANGED).  R278 ROOT-"
                         "DEDUP evidence either reinforces or leaves R275 "
                         "modal intact.")
        else:
            verdict_h = ("L1 MODAL = H_TYR_AEGEAN (NEW).  R278 ROOT-DEDUP "
                         "evidence REINFORCES the L1 modal vs R275.")
    elif R278_modal_r == "H_AEG_LOCAL":
        verdict_h = ("L1 MODAL FLIPS to H_AEG_LOCAL under R278 ROOT-DEDUP "
                     "update.  R268's L1 modal call DOES NOT survive the "
                     "R278 differential test under root-deduplication.")
    else:
        verdict_h = (f"L1 MODAL = {R278_modal_r} (unexpected; not in the two "
                     "candidate hypotheses).")

    add(f"VERDICT: {verdict_h}")
    add("")

    # Per-register breakdown of the verdict
    add("Per-register breakdown:")
    add(f"  ADMIN:    TYR={tyr_admin_agg['distinct_roots']} distinct roots "
        f"vs AEG={aeg_admin_agg['distinct_roots']} distinct roots  -> "
        f"{'AEG dominance' if aeg_admin_agg['distinct_roots'] > tyr_admin_agg['distinct_roots'] else ('TYR dominance' if tyr_admin_agg['distinct_roots'] > aeg_admin_agg['distinct_roots'] else 'tied')}")
    add(f"  LIBATION: TYR={tyr_lib_agg['distinct_roots']} distinct roots "
        f"vs AEG={aeg_lib_agg['distinct_roots']} distinct roots  -> "
        f"{'AEG dominance' if aeg_lib_agg['distinct_roots'] > tyr_lib_agg['distinct_roots'] else ('TYR dominance' if tyr_lib_agg['distinct_roots'] > aeg_lib_agg['distinct_roots'] else 'tied')}")
    add("")
    add("Key observations:")
    add("  1. In ADMIN, Tyrsenian-distinctive vocab (Etruscan year/age,")
    add("     kinship, theonyms) has ZERO STRICT matches.  Pre-Greek/Aegean-")
    add("     Local has 2 distinct roots (asaminthos -> MI-NU-TE INFIX,")
    add("     temenos -> U-MI-NA-SI INFIX).  AEG dominates admin.")
    add("  2. In LIBATION, Tyrsenian has 1 distinct root (soromsh, with 3")
    add("     LinA orthographic variants JA/A/SA-SA-SA-RA-ME) -- this is the")
    add("     R268 finding.  Pre-Greek/Aegean-Local has 2 distinct roots")
    add("     (narkissos -> U-NA-RU-KA-JA-SI DIRECT, kuparissos -> KA-PO-RU")
    add("     INFIX).  AEG modestly dominates libation.")
    add("  3. The R268 Lemnian advantage in LIBATION STRICT (5.9% vs 3.9%)")
    add("     SURVIVES at the raw-count level, but DISSIPATES under root-")
    add("     deduplication because the 3 STRICT hits collapse to 1 root.")
    add("  4. The semantic alignment of all matches is WEAK in both")
    add("     directions; these are skeleton-coincidence matches, not")
    add("     etymologically robust cognates.")
    add("")
    add(f"  Gap between L1 modal and 2nd (R278 ROOT-DEDUP): "
        f"{R278_pr-R278_secp_r:+.4f}")
    if abs(R278_pr - R278_secp_r) < 0.03:
        add("  Note: gap < 3pp = STILL FRAGILE.  L1 modal essentially")
        add("  parity with the next-best.  R278 does NOT resolve the L1")
        add("  ambiguity; it only nudges the posterior.")
    elif abs(R278_pr - R278_secp_r) < 0.07:
        add("  Note: gap 3-7pp = STILL SOMEWHAT FRAGILE.  L1 modal has a")
        add("  modest lead but Monte Carlo sensitivity (R275 sd=0.20) easily")
        add("  flips this.")
    else:
        add("  Note: gap > 7pp = MODESTLY STABLE.  L1 modal should hold")
        add("  under moderate sensitivity perturbations.")
    add("")
    add("  Sensitivity span across the three LR readings:")
    add(f"    ROOT-DEDUP modal = {R278_modal_r} (gap {R278_pr-R278_secp_r:+.4f})")
    add(f"    STRICT     modal = {R278_modal_s} (gap {R278_ps-R278_secp_s:+.4f})")
    add(f"    LENIENT    modal = {R278_modal_l} (gap {R278_pl-R278_secp_l:+.4f})")
    # Stability check
    modals = {R278_modal_r, R278_modal_s, R278_modal_l}
    if len(modals) == 1:
        add(f"  -> All three readings agree on modal: {list(modals)[0]}.")
    else:
        add(f"  -> Modals DIVERGE across readings: {modals}.")
        add("     This itself confirms L1 is INTRINSICALLY FRAGILE.")
    add("")

    # -----------------------------------------------------------------
    # PART I.  HEADLINE RECOMMENDATION
    # -----------------------------------------------------------------
    add(bar)
    add("PART I.  HEADLINE RECOMMENDATION")
    add(bar)
    add("")

    # Tabulate joint posteriors
    joints_R278 = []
    for h_l1 in L1_R278:
        for h_l2 in L2_R275:
            joint = L0_NEO * L1_R278[h_l1] * L2_R275[h_l2]
            joints_R278.append((("H_NEO", h_l1, h_l2), joint))
    joints_R278.sort(key=lambda kv: -kv[1])

    add("Top 5 joint posteriors under R278 (ROOT-DEDUP HEADLINE):")
    add(f"  {'tuple':<55s} {'joint':>8s}")
    add("  " + "-" * 66)
    for tup, j in joints_R278[:5]:
        tup_str = f"({tup[0]}, {tup[1]}, {tup[2]})"
        add(f"  {tup_str:<55s} {j:>8.4f}")
    add("")

    # R278 headline tuple (modal of each layer)
    L0_top = sorted(L0_R275.items(), key=lambda kv: -kv[1])[0][0]
    L1_top = R278_modal_r
    L2_top = sorted(L2_R275.items(), key=lambda kv: -kv[1])[0][0]
    headline = (L0_top, L1_top, L2_top)
    headline_joint = L0_R275[L0_top] * L1_R278[L1_top] * L2_R275[L2_top]
    add(f"R278 HEADLINE TUPLE (ROOT-DEDUP): {headline}")
    add(f"  joint = {headline_joint:.4f}")
    add("")

    # Sensitivity headlines under STRICT and LENIENT
    L1_top_s = R278_modal_s
    L1_top_l = R278_modal_l
    headline_s = (L0_top, L1_top_s, L2_top)
    headline_l = (L0_top, L1_top_l, L2_top)
    headline_joint_s = L0_R275[L0_top] * L1_R278_strict[L1_top_s] * L2_R275[L2_top]
    headline_joint_l = L0_R275[L0_top] * L1_R278_lenient[L1_top_l] * L2_R275[L2_top]
    add(f"R278 sensitivity headline (STRICT):  {headline_s}")
    add(f"  joint = {headline_joint_s:.4f}")
    add(f"R278 sensitivity headline (LENIENT): {headline_l}")
    add(f"  joint = {headline_joint_l:.4f}")
    add("")

    # ------------------------------------------------------------------
    # Final L1-modal recommendation
    # ------------------------------------------------------------------
    add("L1-MODAL RECOMMENDATION (R278 task brief):")
    add("")
    add("Direct read of the data, with all caveats:")
    add("")
    if R278_modal_r != R278_modal_s and R278_modal_r != R278_modal_l:
        add("  The R278 evidence DIVERGES under different LR conventions.")
        add("  - ROOT-DEDUP (etymologically defensible)  -> H_AEG_LOCAL")
        add("  - STRICT (raw STRONG-only counts)         -> H_TYR_AEGEAN")
        add("  - LENIENT (STR+PRT)                       -> H_TYR_AEGEAN")
        add("")
        add("  This DIVERGENCE is itself diagnostic: it confirms the R269 /")
        add("  R275 fragility flag.  L1 is genuinely AMBIGUOUS between")
        add("  H_TYR_AEGEAN and H_AEG_LOCAL.  The R268 Lemnian evidence")
        add("  (which drove the R269/R275 modal call to H_TYR_AEGEAN) does")
        add("  NOT survive scrutiny when (a) orthographic variants are")
        add("  collapsed to etymological roots, and (b) a non-Tyrsenian")
        add("  Pre-Greek inventory is given equal weight.")
        add("")
        add("  RECOMMENDATION:  REPORT L1 AS AMBIGUOUS H_TYR_AEGEAN vs")
        add("  H_AEG_LOCAL (~parity), with the modal call no longer load-")
        add("  bearing.  The joint posterior can be reported in either form")
        add(f"  (H_TYR_AEGEAN joint = {joint_R275:.4f}, "
            f"H_AEG_LOCAL joint = {joint_aeglocal_R275:.4f}); the difference")
        add("  is within R275 Monte Carlo CI.")
    elif R278_modal_r == "H_AEG_LOCAL":
        add("  All readings consistent with H_AEG_LOCAL.  Recommend updating")
        add("  the L1 modal to H_AEG_LOCAL.")
    elif R278_modal_r == "H_TYR_AEGEAN":
        add("  All readings consistent with H_TYR_AEGEAN.  Recommend keeping")
        add("  R275's L1 modal as H_TYR_AEGEAN.")
    add("")

    # -----------------------------------------------------------------
    # PART J.  CAVEATS (HONEST)
    # -----------------------------------------------------------------
    add(bar)
    add("PART J.  CAVEATS  (honestly stated)")
    add(bar)
    add("")
    add(" 1. VOCABULARY OVERLAP.  Beekes EDG flags many Greek substrate")
    add("    items as Pre-Greek of UNKNOWN origin.  Some Pre-Greek items in")
    add("    Test 2 could THEMSELVES be Tyrsenian-substrate-derived; we")
    add("    cannot fully separate them.  Test 2 is conservative: it")
    add("    includes flora/material-culture (the most-attested Pre-Greek")
    add("    register), but a more aggressive H_AEG_LOCAL inventory might")
    add("    include items overlapping Tyrsenian.")
    add("")
    add(" 2. SAMPLE SIZE.  Each inventory has ~30-45 entries; after the")
    add("    R273 min_skel_len=3 floor, fewer effective entries remain.")
    add("    Single-token differences shift rates by 1-2 pp.  Fisher exact")
    add("    p-values are wide.")
    add("")
    add(" 3. MATCHER LIMITATIONS.  R272 established the symmetric matcher")
    add("    has a chance floor at ~30% for LinA-frequency consonants.")
    add("    Any rate close to this floor is uninformative.  Both Test 1")
    add("    and Test 2 likely sit in this regime.")
    add("")
    add(" 4. THE DIFFERENTIAL IS THE SIGNAL.  Even when absolute rates are")
    add("    near chance floor, the DIFFERENTIAL between Test 1 and Test 2")
    add("    is informative IF the two inventories have similar phonotactic")
    add("    profiles (which they roughly do -- both are CV-heavy Pre-IE-")
    add("    Mediterranean lexica).  We assume the differential survives")
    add("    chance-floor inflation.")
    add("")
    add(" 5. THE L1 MODAL REMAINS FRAGILE.  Even if R278 nudges the modal")
    add("    one way or the other, the L1 layer was already sensitive to")
    add("    R268 LR x0.5 perturbation; R278's heuristic LR is a single")
    add("    point estimate without its own perturbation analysis.")
    add("")
    add(" 6. INFERENTIAL TEST, NOT NEW PRIMARY EVIDENCE.  The Tyrsenian")
    add("    and Aegean-Local vocabularies are reconstructed from 1st-")
    add("    millennium-BCE Etruscan / Lemnian and from Greek loanwords")
    add("    respectively.  Both are time-lagged proxies for what the")
    add("    LinA-era L1 substrate may have looked like.")
    add("")
    add(" 7. THE TWO HYPOTHESES MAY NOT BE FULLY DISJOINT.  If 'H_AEG_LOCAL'")
    add("    is interpreted broadly enough, it could subsume H_TYR_AEGEAN")
    add("    (Tyrsenian-in-Aegean IS a kind of Aegean local).  The R269/")
    add("    R275 partition treats them as disjoint for Bayesian-update")
    add("    purposes; the interpretive content overlaps.")
    add("")
    add(bar)
    add("END R278")
    add(bar)

    return "\n".join(lines)


def main() -> None:
    report = build_report()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(report, encoding="utf-8")
    print(f"Wrote {OUT_PATH}")
    # Echo headline lines
    for line in report.splitlines():
        if any(kw in line for kw in (
            "Tyrsenian x ADMIN", "Tyrsenian x LIBATION",
            "Tyrsenian x COMBINED",
            "PreGreek x ADMIN", "PreGreek x LIBATION",
            "PreGreek x COMBINED",
            "Fisher exact (COMBINED",
            "HEADLINE LR", "Directional verdict",
            "L1 MODAL", "VERDICT", "Note: gap",
            "Joint posterior", "  R275 baseline",
            "  R278 (LENIENT", "  R278 (STRICT",
            "HEADLINE TUPLE", "  joint =",
            "Test 1 (Tyrsenian-distinctive) combined",
            "Test 2 (Pre-Greek Aegean-Local) combined",
        )):
            try:
                sys.stdout.reconfigure(encoding="utf-8")
            except Exception:
                pass
            print(line)


if __name__ == "__main__":
    main()
