#!/usr/bin/env python3
"""
R281 -- CYCLADIC SUBSTRATE EVIDENCE FOR L1 DISAMBIGUATION
=========================================================

Background
==========
R278 (and STATE_R280) declared L1 GENUINELY AMBIGUOUS between
  H_TYR_AEGEAN  (Tyrsenian/Lemnian-attested branch)
  H_AEG_LOCAL   (Pre-Greek/Aegean-Local substrate, Furnee/Beekes)
under R275 priors, with ROOT-DEDUP modal flipping to H_AEG_LOCAL
and STRICT/LENIENT modal preserving H_TYR_AEGEAN.

The Cycladic Bronze Age (Akrotiri/Thera c.1620 BCE) sits
GEOGRAPHICALLY between Crete and Anatolia. Cycladic-Greek toponyms
(Naxos, Paros, Mykonos, Tenos, Delos, Ios, Sifnos, Kythnos, Kea,
Andros, Melos, Santorini, Anaphi, Tinos, Amorgos, etc.) carry the
Pre-Greek substrate.

If Cycladic substrate looks Tyrsenian (Lemnian-cognate), this
STRENGTHENS H_TYR_AEGEAN as L1.  If Cycladic substrate looks just
Pre-Greek (Furnee/Beekes generic), this STRENGTHENS H_AEG_LOCAL.
If neither has a clear advantage, R278's GENUINE AMBIGUITY verdict
is reinforced.

Method
======
1. Cycladic substrate inventory: 40+ Bronze Age + classical toponyms,
   place-name elements, Cycladic-attested cult/material vocabulary.
2. Comparator 1: R278's Tyrsenian-distinctive (n=56, floored to 40).
3. Comparator 2: R278's Pre-Greek Aegean-Local (n=38, floored to 33).
4. For each Cycladic token, run the R273 symmetric matcher (min-skel-
   len=3 on DIRECT and INFIX) against BOTH comparators.  Classify:
   matches-TYR-only, matches-AEG-only, BOTH, NEITHER.
5. Differential Bayesian LR update on H_TYR_AEGEAN vs H_AEG_LOCAL,
   using R275 priors as baseline.

Honest framing
==============
- Cycladic Bronze Age admin tablets are RARE -- this study uses
  GREEK-CLASSICAL Cycladic toponyms which preserve Pre-Greek substrate.
- The "Tyrsenian vs Aegean-Local" distinction is METHODOLOGICAL --
  Tyrsenian might itself be a branch of Aegean-Local.
- Small samples; differential ambiguity may persist.
- Cycladic substrate may be ITS OWN thing (Cycladic-Aegean), distinct
  from both Tyrsenian and broader Pre-Greek.

Sources
=======
- Renfrew 1972 The Emergence of Civilization: Cyclades & Aegean BA
- Doumas 1983 Thera: Pompeii of the Ancient Aegean
- Marthari 2017 Early Cycladic Sculpture in Context
- Beekes 2010 EDG  (Cycladic toponyms have Pre-Greek -ss-/-nth-)
- Morpurgo Davies 1986 Greek Renaissance of 8th Century
- Furnee 1972 (Pre-Greek substrate phonology)

Outputs
=======
  E:/OneDrive/Coding/LinA/analysis/r281_cycladic_substrate_l1_evidence_results.txt

Stdlib-only Python 3.14.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Dict, List, Tuple

ROOT = Path("E:/OneDrive/Coding/LinA")
ANALYSIS = ROOT / "analysis"
OUT_PATH = ANALYSIS / "r281_cycladic_substrate_l1_evidence_results.txt"


# =====================================================================
# 1.  SKELETON + R273 SYMMETRIC MATCHER  (lifted from R278/R273)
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
    """R273-symmetric classifier."""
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


def make_skel_index(items: List[Tuple]) -> List[Tuple[str, str]]:
    """For each item, compute (form, skeleton).  Skip items where skeleton
    is empty or shorter than MIN_SKEL_LEN."""
    out = []
    for entry in items:
        form = entry[0]
        sk = skeleton(form)
        if sk and len(sk) >= MIN_SKEL_LEN:
            out.append((form, sk))
    return out


# =====================================================================
# 2.  CYCLADIC SUBSTRATE INVENTORY
# =====================================================================
# Cycladic Bronze Age + classical toponymy/vocabulary with documented
# Pre-Greek substrate origins.  Sources: Beekes EDG 2010 (Pre-Greek
# substrate -ss-/-nth- markers), Renfrew 1972 (Cycladic BA toponyms),
# Doumas 1983 (Thera/Akrotiri lexicon), Morpurgo Davies 1986
# (Greek Renaissance linguistic substrate), Marthari 2017 (recent
# Cycladic BA analysis).
#
# Categories:
#   ISLAND_PN     = Cycladic island name (geographic)
#   SETTLEMENT    = Cycladic settlement / city
#   PROMONTORY    = Cycladic geographic feature
#   CULT          = Cycladic cult / theonym preserved via classical
#   MATERIAL      = Cycladic material-culture term
#   PLACE_ELEM    = Pre-Greek place-name element
#
# Each entry: (form, gloss, source, category).
CYCLADIC_SUBSTRATE: List[Tuple[str, str, str, str]] = [
    # ---- Major Cycladic island names (all Pre-Greek substrate) ----
    ("Naxos",       "Naxos (largest Cycladic island)", "EDG",        "ISLAND_PN"),
    ("Paros",       "Paros (marble island)",           "EDG",        "ISLAND_PN"),
    ("Mykonos",     "Mykonos",                         "EDG",        "ISLAND_PN"),
    ("Tenos",       "Tenos",                           "EDG",        "ISLAND_PN"),
    ("Delos",       "Delos (Apollo's birthplace)",     "EDG",        "ISLAND_PN"),
    ("Ios",         "Ios",                             "EDG",        "ISLAND_PN"),
    ("Sifnos",      "Sifnos (-nos suffix)",            "EDG",        "ISLAND_PN"),
    ("Kythnos",     "Kythnos (-nth-/-nos)",            "EDG",        "ISLAND_PN"),
    ("Kea",         "Kea (Keos)",                      "EDG",        "ISLAND_PN"),
    ("Keos",        "Keos (Doric form of Kea)",        "EDG",        "ISLAND_PN"),
    ("Andros",      "Andros",                          "EDG",        "ISLAND_PN"),
    ("Melos",       "Melos (obsidian island)",         "EDG",        "ISLAND_PN"),
    ("Thera",       "Thera (Santorini)",               "EDG",        "ISLAND_PN"),
    ("Santorini",   "Santorini (med. name of Thera)",  "Doum83",     "ISLAND_PN"),
    ("Anaphi",      "Anaphi",                          "EDG",        "ISLAND_PN"),
    ("Amorgos",     "Amorgos",                         "EDG",        "ISLAND_PN"),
    ("Seriphos",    "Seriphos (-ph- substrate)",       "EDG",        "ISLAND_PN"),
    ("Kimolos",     "Kimolos",                         "EDG",        "ISLAND_PN"),
    ("Pholegandros","Pholegandros",                    "EDG",        "ISLAND_PN"),
    ("Donousa",     "Donousa (Donoussa)",              "Ren72",      "ISLAND_PN"),
    ("Schinousa",   "Schinousa (-ous- diagnostic)",    "Ren72",      "ISLAND_PN"),
    ("Iraklia",     "Iraklia",                         "Ren72",      "ISLAND_PN"),
    ("Koufonisi",   "Koufonisi (-nis- diagnostic)",    "Ren72",      "ISLAND_PN"),

    # ---- Cycladic settlement / city names (BA + Classical) ----
    ("Akrotiri",    "Akrotiri (Thera, pre-eruption)",  "Doum83",     "SETTLEMENT"),
    ("Phylakopi",   "Phylakopi (Melos BA capital)",    "Ren72",      "SETTLEMENT"),
    ("Chalandriani","Chalandriani (Syros BA)",         "Ren72",      "SETTLEMENT"),
    ("Kastri",      "Kastri (Syros BA / Kythnos)",     "Ren72",      "SETTLEMENT"),
    ("Skarkos",     "Skarkos (Ios BA)",                "Mart17",     "SETTLEMENT"),
    ("Grotta",      "Grotta (Naxos BA)",               "Ren72",      "SETTLEMENT"),
    ("Karthaia",    "Karthaia (Kea city)",             "EDG",        "SETTLEMENT"),
    ("Koressos",    "Koressos (Kea, -ss- diagnostic)", "EDG",        "SETTLEMENT"),
    ("Ioulis",      "Ioulis (Kea ancient capital)",    "EDG",        "SETTLEMENT"),
    ("Karystos",    "Karystos (Euboea but Cycladic-adj)", "EDG",     "SETTLEMENT"),
    ("Hephaistia",  "Hephaistia (Lemnos, link island)", "MD86",      "SETTLEMENT"),
    ("Kaminia",     "Kaminia (Lemnos, link island)",   "MD86",       "SETTLEMENT"),

    # ---- Cycladic cult / theonym  ----
    ("Apollon",     "Apollo (Delos-born; Pre-Greek root)", "EDG",    "CULT"),
    ("Artemis",     "Artemis (Delos-twin)",            "EDG",        "CULT"),
    ("Leto",        "Leto (mother on Delos)",          "EDG",        "CULT"),
    ("Dionysos",    "Dionysos (Naxos-born; Pre-Greek)", "EDG",       "CULT"),
    ("Ariadne",     "Ariadne (Naxos cult)",            "EDG",        "CULT"),
    ("Theraia",     "Theraia (Thera/Demeter epithet)",  "Doum83",    "CULT"),

    # ---- Cycladic material culture (Pre-Greek terms) ----
    ("obsidianos", "obsidian (Melos export)",          "EDG",        "MATERIAL"),
    ("marmaros",   "marble (Paros export)",            "EDG",        "MATERIAL"),
    ("kykladikos", "Cycladic (root: kuklos circle)",   "EDG",        "MATERIAL"),

    # ---- Pre-Greek place-name elements characteristic of Cyclades ----
    ("Parnassos",  "Parnassus (-ss- diagnostic; pan-Aegean)", "EDG", "PLACE_ELEM"),
    ("Knossos",    "Knossos (-ss- diagnostic; Crete-Cyclades)", "EDG", "PLACE_ELEM"),
    ("Halikarnassos","Halicarnassus (-ss- Carian-Aegean)", "EDG",    "PLACE_ELEM"),
]


# =====================================================================
# 3.  COMPARATOR 1 -- TYRSENIAN-DISTINCTIVE  (lifted from R278)
# =====================================================================
TYRSENIAN_DISTINCTIVE: List[Tuple[str, str, str, str]] = [
    # ---- Etruscan year/age formulaic ----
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
    # ---- Etruscan kinship ----
    ("clan",     "son",                           "Bon02",   "Etr"),
    ("sech",     "daughter",                      "Bon02",   "Etr"),
    ("puia",     "wife",                          "Bon02",   "Etr"),
    ("nefts",    "descendant / nephew",           "Wal08",   "Etr"),
    # ---- Etruscan theonyms ----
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
    # ---- Etruscan PN roots ----
    ("larth",    "Larth (PN root)",               "Bon02",   "Etr"),
    ("laris",    "Laris (PN root)",               "Bon02",   "Etr"),
    ("arnth",    "Arnth (PN root)",               "Bon02",   "Etr"),
    ("vel",      "Vel (PN root)",                 "Bon02",   "Etr"),
    ("tarchu",   "Tarchu (founder hero)",         "Bon02",   "Etr"),
    # ---- Lemnian items ----
    ("holaies",  "Holaies PN (gen)",              "Ag86",    "Lem"),
    ("naphoth",  "son/descendant",                "Ag86",    "Lem"),
    ("ziazi",    "lived",                         "Eich12",  "Lem"),
    ("ziazi2",   "lived (alt)",                   "Ag12",    "Lem"),  # avoid id collision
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
    # ---- Raetic ----
    ("piti",     "Piti (Raetic PN, 'father'?)",   "Schu04",  "Rae"),
    ("kusi",     "Kusi (Raetic PN root)",         "Schu04",  "Rae"),
    ("trinaxe",  "trinaxe (Raetic verb)",         "Schu04",  "Rae"),
    ("pitanu",   "pitanu (Raetic theonym?)",      "Schu04",  "Rae"),
    ("velthina", "Velthina (Etr-Rae onomastic)",  "Schu04",  "Rae"),
]


# =====================================================================
# 4.  COMPARATOR 2 -- PRE-GREEK AEGEAN-LOCAL  (lifted from R278)
# =====================================================================
PREGREEK_AEGEAN_LOCAL: List[Tuple[str, str, str]] = [
    # ---- Flora ----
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
    # ---- Cult / ritual ----
    ("akoluthos",  "follower (-uth- suffix)",     "EDG"),
    ("therapon",   "attendant (-pon)",            "EDG"),
    ("anaktoron",  "palace / shrine",             "EDG"),
    ("temenos",    "sacred precinct",             "EDG"),
    # ---- Diagnostic -nth-/-ss- Pre-Greek toponyms ----
    ("Korinthos",  "Corinth (-nth- tagged)",      "EDG"),
    ("Tiryns",     "Tiryns (-yns- tagged)",       "EDG"),
    ("Olympos",    "Olympus",                     "EDG"),
    # ---- Body / domestic ----
    ("gerontos",   "of an elder",                 "EDG"),
    ("anax",       "lord (Pre-IE 'wa-na-ka')",    "EDG"),
    ("basileus",   "king (Pre-IE)",               "EDG"),
]
# NOTE: We REMOVED Parnassos, Halikarnassos, Knossos from the original
# R278 AEG inventory because they now appear in the CYCLADIC_SUBSTRATE
# (or are CRETE-CYCLADES-Carian shared). Including them in both would
# build a self-referential CYC-AEG match.  Cycladic tokens that are
# also Pre-Greek toponyms WILL still match the AEG inventory via the
# other -ss-/-nth- diagnostic words; this is the honest test.


# =====================================================================
# 5.  R275 L1 PRIORS  (frozen from R278/R275)
# =====================================================================
L1_R275: Dict[str, float] = {
    "H_TYR_AEGEAN": 0.3341,
    "H_AEG_LOCAL":  0.2904,
    "H_TYR_ITALIC": 0.1432,
    "H_TYR_OTHER":  0.1326,
    "H_STEPPE":     0.0998,
}

L0_R275: Dict[str, float] = {
    "H_NEO":   0.7414,
    "H_ANAT":  0.1884,
    "H_OTHER": 0.0702,
}


def _renormalise(d: Dict[str, float]) -> Dict[str, float]:
    s = sum(d.values())
    if s <= 0:
        return d
    return {k: v / s for k, v in d.items()}


def compute_lr_from_ratio(rate_tyr: float, rate_aeg: float) -> float:
    """Heuristic LR(H_TYR_AEGEAN / H_AEG_LOCAL) -- same convention as R278."""
    if rate_aeg <= 0 and rate_tyr <= 0:
        return 1.0
    if rate_aeg <= 0:
        return 1.5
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


def apply_l1_update(prior: Dict[str, float], lr_tyr_over_aeg: float) -> Dict[str, float]:
    """Apply LR on the H_TYR_AEGEAN / H_AEG_LOCAL axis.

    LR > 1: H_TYR_AEGEAN favoured.  LR < 1: H_AEG_LOCAL favoured.
    The other L1 hypotheses (TYR_ITALIC, TYR_OTHER, STEPPE) get LR=1.0.
    """
    posterior = {}
    for h, p in prior.items():
        if h == "H_TYR_AEGEAN":
            posterior[h] = p * lr_tyr_over_aeg
        elif h == "H_AEG_LOCAL":
            posterior[h] = p / lr_tyr_over_aeg
        else:
            posterior[h] = p
    return _renormalise(posterior)


# =====================================================================
# 6.  FISHER EXACT  (lifted from R278)
# =====================================================================
def fisher_exact_2x2(a: int, b: int, c: int, d: int) -> float:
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
# 7.  MATCHING ENGINE
# =====================================================================
def run_against_inventory(
    cyc_tokens: List[Tuple[str, str, str, str]],
    inventory: List[Tuple[str, str]],
) -> List[Dict]:
    rows = []
    for form, gloss, src, cat in cyc_tokens:
        kind, mform, mskel = best_match(form, inventory)
        rows.append({
            "form":       form,
            "skel":       skeleton(form),
            "gloss":      gloss,
            "cat":        cat,
            "src":        src,
            "kind":       kind,
            "label":      match_label(kind),
            "match_form": mform,
            "match_skel": mskel,
        })
    return rows


def aggregate(rows: List[Dict]) -> Dict:
    n = len(rows)
    m = sum(1 for r in rows if r["label"] == "MATCHED")
    p = sum(1 for r in rows if r["label"] == "PARTIAL")
    nf = n - m - p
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


def cross_classify(rows_tyr: List[Dict], rows_aeg: List[Dict]) -> Dict[str, List[Dict]]:
    """Cross-classify each Cycladic token by which inventory it matched.
    Categories: TYR_ONLY, AEG_ONLY, BOTH, NEITHER (PARTIAL hits count as partial-only,
    treated as NEITHER for the cross-classify binary)."""
    assert len(rows_tyr) == len(rows_aeg)
    buckets = {"TYR_ONLY": [], "AEG_ONLY": [], "BOTH": [], "NEITHER": []}
    for rt, ra in zip(rows_tyr, rows_aeg):
        t_match = rt["label"] == "MATCHED"
        a_match = ra["label"] == "MATCHED"
        rec = {
            "form": rt["form"],
            "skel": rt["skel"],
            "gloss": rt["gloss"],
            "cat":  rt["cat"],
            "tyr_kind":  rt["kind"],
            "tyr_form":  rt["match_form"],
            "aeg_kind":  ra["kind"],
            "aeg_form":  ra["match_form"],
        }
        if t_match and a_match:
            buckets["BOTH"].append(rec)
        elif t_match:
            buckets["TYR_ONLY"].append(rec)
        elif a_match:
            buckets["AEG_ONLY"].append(rec)
        else:
            buckets["NEITHER"].append(rec)
    return buckets


# =====================================================================
# 8.  REPORT BUILDER
# =====================================================================
def fmt_pct(x: float) -> str:
    return f"{100 * x:5.1f}%"


def build_report() -> str:
    lines: List[str] = []
    add = lines.append
    bar = "=" * 78

    # Build indexes
    tyr_index = make_skel_index([(e[0], e[1], e[2], e[3])
                                 for e in TYRSENIAN_DISTINCTIVE])
    aeg_index = make_skel_index([(e[0], e[1], e[2])
                                 for e in PREGREEK_AEGEAN_LOCAL])

    # -----------------------------------------------------------------
    # PART A.  HEADER
    # -----------------------------------------------------------------
    add(bar)
    add("R281 -- CYCLADIC SUBSTRATE EVIDENCE FOR L1 DISAMBIGUATION")
    add("        H_TYR_AEGEAN (Aegean Tyrsenian/Lemnian) vs")
    add("        H_AEG_LOCAL  (Pre-Greek non-Tyrsenian Aegean substrate)")
    add(bar)
    add("")
    add("Goal")
    add("----")
    add("R278/STATE_R280 declared L1 GENUINELY AMBIGUOUS between")
    add("H_TYR_AEGEAN and H_AEG_LOCAL (~parity).  R281 brings supple-")
    add("mentary evidence from the Cycladic Bronze Age substrate")
    add("(Akrotiri/Thera c.1620 BCE; cultural continuity with Minoan;")
    add("geographically between Crete and Anatolia; classical Cycladic")
    add("toponyms preserve Pre-Greek substrate phonotactics).")
    add("")
    add("Test: do Cycladic substrate features pattern with TYRSENIAN-")
    add("DISTINCTIVE (favouring H_TYR_AEGEAN) or with PRE-GREEK AEGEAN-")
    add("LOCAL (favouring H_AEG_LOCAL)?")
    add("")
    add("Method")
    add("------")
    add(f"1. Cycladic substrate inventory: {len(CYCLADIC_SUBSTRATE)} tokens.")
    add("   Island names (Naxos, Paros, Mykonos, Tenos, Delos, Ios, Sifnos,")
    add("   Kythnos, Kea/Keos, Andros, Melos, Thera/Santorini, Anaphi,")
    add("   Amorgos, Seriphos, Kimolos, Pholegandros, Donousa, Schinousa,")
    add("   Iraklia, Koufonisi); BA settlements (Akrotiri, Phylakopi,")
    add("   Chalandriani, Kastri, Skarkos, Grotta); classical settlements")
    add("   (Karthaia, Koressos, Ioulis); Lemnos link (Hephaistia, Kaminia);")
    add("   cult (Apollon, Artemis, Leto, Dionysos, Ariadne, Theraia);")
    add("   material (obsidianos, marmaros); Pre-Greek place-element kin")
    add("   (Parnassos, Knossos, Halikarnassos).")
    add("")
    add(f"2. Comparator 1 = R278 Tyrsenian-distinctive (n="
        f"{len(TYRSENIAN_DISTINCTIVE)}, floored to {len(tyr_index)}).")
    add(f"3. Comparator 2 = R278 Pre-Greek Aegean-Local (n="
        f"{len(PREGREEK_AEGEAN_LOCAL)}, floored to {len(aeg_index)}).")
    add("   NOTE: We removed Parnassos/Halikarnassos/Knossos from the AEG")
    add("   inventory because they are placed in the Cycladic inventory")
    add("   (avoiding tautological CYC->AEG matches via shared tokens).")
    add(f"   AEG floored size: {len(aeg_index)} (R278 was 33; we drop 3 of those).")
    add("")
    add(f"4. R273 symmetric matcher (min_skel_len = {MIN_SKEL_LEN}) on both")
    add("   DIRECT and INFIX.")
    add("")
    add("5. Differential LR = match_rate(TYR) / match_rate(AEG).  Same")
    add("   convention as R278:")
    add("     ratio >= 2.0   -> LR = 1.5  (substantial TYR advantage)")
    add("     ratio >= 1.5   -> LR = 1.2  (moderate TYR)")
    add("     ratio <= 0.5   -> LR = 1/1.5")
    add("     ratio <= 0.67  -> LR = 1/1.2")
    add("     otherwise      -> LR = 1.0  (no update)")
    add("")
    add("6. Apply LR to R275 L1 prior; recompute modal & joint.")
    add("")
    add("Honest framing")
    add("--------------")
    add("- Cycladic BA admin tablets are RARE -- this uses CLASSICAL")
    add("  Cycladic toponyms that preserve the Pre-Greek substrate.")
    add("- The Tyrsenian/Aegean-Local distinction is METHODOLOGICAL --")
    add("  Tyrsenian might itself be a branch of Aegean-Local.")
    add("- Skeleton matcher has known chance-floor noise (R272/R273).")
    add("- Small samples (~45 Cycladic tokens vs ~40/33 comparators).")
    add("- Cycladic substrate may be ITS OWN thing (Cycladic-Aegean),")
    add("  distinct from both Tyrsenian and broader Pre-Greek.")
    add("")

    # -----------------------------------------------------------------
    # PART B.  CYCLADIC INVENTORY DUMP
    # -----------------------------------------------------------------
    add(bar)
    add(f"PART B.  CYCLADIC SUBSTRATE INVENTORY  (n={len(CYCLADIC_SUBSTRATE)} entries)")
    add(bar)
    add(f"  {'form':<16s} {'skel':<8s} {'cat':<14s} {'src':<8s} {'gloss'}")
    add("  " + "-" * 80)
    for form, gloss, src, cat in CYCLADIC_SUBSTRATE:
        sk = skeleton(form)
        flag = "" if (sk and len(sk) >= MIN_SKEL_LEN) else "  [<MIN]"
        add(f"  {form:<16s} {sk:<8s} {cat:<14s} {src:<8s} {gloss[:35]}{flag}")
    add("")

    # Floor stats
    cyc_skels = [skeleton(e[0]) for e in CYCLADIC_SUBSTRATE]
    cyc_floored = [s for s in cyc_skels if s and len(s) >= MIN_SKEL_LEN]
    add(f"  Cycladic inventory floor stats: "
        f"raw={len(CYCLADIC_SUBSTRATE)}, floored={len(cyc_floored)}, "
        f"mean skel len = {sum(len(s) for s in cyc_floored)/max(1,len(cyc_floored)):.2f}")
    add("")

    # -----------------------------------------------------------------
    # PART C.  RUN MATCHING -- CYC x TYR
    # -----------------------------------------------------------------
    add(bar)
    add("PART C.  TEST 1 -- CYCLADIC x TYRSENIAN-DISTINCTIVE")
    add(bar)
    rows_tyr = run_against_inventory(CYCLADIC_SUBSTRATE, tyr_index)
    agg_tyr = aggregate(rows_tyr)
    add("")
    add(f"Cycladic x TYR (N={agg_tyr['N']})  "
        f"STRICT = {fmt_pct(agg_tyr['strict'])} "
        f"({agg_tyr['matched']}/{agg_tyr['N']})  "
        f"LENIENT = {fmt_pct(agg_tyr['lenient'])}  "
        f"(NF={agg_tyr['notfound']})")
    add("")
    add("--- Per-token Cycladic x TYR (non-NONE only) ---")
    add(f"  {'cyc form':<16s} {'cyc skel':<8s} {'kind':<13s} {'tyr form':<14s} {'tyr skel':<8s} {'cat'}")
    add("  " + "-" * 78)
    for r in rows_tyr:
        if r["kind"] != "NONE":
            add(f"  {r['form']:<16s} {r['skel']:<8s} {r['kind']:<13s} "
                f"{r['match_form']:<14s} {r['match_skel']:<8s} {r['cat']}")
    add("")
    add(f"  TYR distinct roots hit: {agg_tyr['distinct_roots']}")
    add(f"  TYR matched roots: {sorted(agg_tyr['matched_roots'])}")
    add("")

    # -----------------------------------------------------------------
    # PART D.  RUN MATCHING -- CYC x AEG
    # -----------------------------------------------------------------
    add(bar)
    add("PART D.  TEST 2 -- CYCLADIC x PRE-GREEK AEGEAN-LOCAL")
    add(bar)
    rows_aeg = run_against_inventory(CYCLADIC_SUBSTRATE, aeg_index)
    agg_aeg = aggregate(rows_aeg)
    add("")
    add(f"Cycladic x AEG (N={agg_aeg['N']})  "
        f"STRICT = {fmt_pct(agg_aeg['strict'])} "
        f"({agg_aeg['matched']}/{agg_aeg['N']})  "
        f"LENIENT = {fmt_pct(agg_aeg['lenient'])}  "
        f"(NF={agg_aeg['notfound']})")
    add("")
    add("--- Per-token Cycladic x AEG (non-NONE only) ---")
    add(f"  {'cyc form':<16s} {'cyc skel':<8s} {'kind':<13s} {'aeg form':<16s} {'aeg skel':<8s} {'cat'}")
    add("  " + "-" * 80)
    for r in rows_aeg:
        if r["kind"] != "NONE":
            add(f"  {r['form']:<16s} {r['skel']:<8s} {r['kind']:<13s} "
                f"{r['match_form']:<16s} {r['match_skel']:<8s} {r['cat']}")
    add("")
    add(f"  AEG distinct roots hit: {agg_aeg['distinct_roots']}")
    add(f"  AEG matched roots: {sorted(agg_aeg['matched_roots'])}")
    add("")

    # -----------------------------------------------------------------
    # PART E.  HEAD-TO-HEAD COMPARISON
    # -----------------------------------------------------------------
    add(bar)
    add("PART E.  HEAD-TO-HEAD COMPARISON  (Cyc x TYR vs Cyc x AEG)")
    add(bar)
    add("")
    add(f"  {'measure':<24s} {'TYR':>10s} {'AEG':>10s} {'ratio':>10s} {'delta_pp':>10s}")
    add("  " + "-" * 70)
    rs = agg_tyr['strict'] / agg_aeg['strict'] if agg_aeg['strict'] > 0 else float('inf')
    rl = agg_tyr['lenient'] / agg_aeg['lenient'] if agg_aeg['lenient'] > 0 else float('inf')
    rs_s = f"{rs:.2f}x" if math.isfinite(rs) else "inf"
    rl_s = f"{rl:.2f}x" if math.isfinite(rl) else "inf"
    rr = (agg_tyr['distinct_roots'] / agg_aeg['distinct_roots']
          if agg_aeg['distinct_roots'] > 0 else float('inf'))
    rr_s = f"{rr:.2f}x" if math.isfinite(rr) else "inf"
    add(f"  {'STRICT match rate':<24s} {fmt_pct(agg_tyr['strict']):>10s} "
        f"{fmt_pct(agg_aeg['strict']):>10s} {rs_s:>10s} "
        f"{100*(agg_tyr['strict']-agg_aeg['strict']):>+9.1f}p")
    add(f"  {'LENIENT match rate':<24s} {fmt_pct(agg_tyr['lenient']):>10s} "
        f"{fmt_pct(agg_aeg['lenient']):>10s} {rl_s:>10s} "
        f"{100*(agg_tyr['lenient']-agg_aeg['lenient']):>+9.1f}p")
    add(f"  {'distinct roots hit':<24s} {agg_tyr['distinct_roots']:>10d} "
        f"{agg_aeg['distinct_roots']:>10d} {rr_s:>10s} "
        f"{agg_tyr['distinct_roots']-agg_aeg['distinct_roots']:>+9d}")
    add("")

    # Skeleton-length asymmetry diagnostic
    tyr_mean_len = sum(len(s) for _, s in tyr_index) / max(1, len(tyr_index))
    aeg_mean_len = sum(len(s) for _, s in aeg_index) / max(1, len(aeg_index))
    cyc_mean_len = sum(len(s) for s in cyc_floored) / max(1, len(cyc_floored))
    add("--- Skeleton-length asymmetry diagnostic ---")
    add(f"  TYR inventory mean skel length: {tyr_mean_len:.2f}  (n={len(tyr_index)})")
    add(f"  AEG inventory mean skel length: {aeg_mean_len:.2f}  (n={len(aeg_index)})")
    add(f"  CYC token-set mean skel length: {cyc_mean_len:.2f}  (n={len(cyc_floored)})")
    if aeg_mean_len > tyr_mean_len + 0.3:
        add("  -> AEG inventory has SUBSTANTIALLY LONGER skeletons; LENIENT")
        add("     comparison may inflate AEG side.  STRICT is load-bearing.")
    elif tyr_mean_len > aeg_mean_len + 0.3:
        add("  -> TYR inventory has SUBSTANTIALLY LONGER skeletons.")
    else:
        add("  -> Skeleton lengths roughly comparable.")
    add("")

    # Fisher exact on STRICT and on root-dedup
    a = agg_tyr['matched']
    b = agg_tyr['N'] - a
    c = agg_aeg['matched']
    d = agg_aeg['N'] - c
    pf_strict = fisher_exact_2x2(a, b, c, d)
    a2 = agg_tyr['matched'] + agg_tyr['partial']
    b2 = agg_tyr['N'] - a2
    c2 = agg_aeg['matched'] + agg_aeg['partial']
    d2 = agg_aeg['N'] - c2
    pf_lenient = fisher_exact_2x2(a2, b2, c2, d2)
    pf_root = fisher_exact_2x2(
        agg_tyr['distinct_roots'], len(tyr_index) - agg_tyr['distinct_roots'],
        agg_aeg['distinct_roots'], len(aeg_index) - agg_aeg['distinct_roots'])
    add(f"  Fisher exact (STRICT, TYR-MATCH vs AEG-MATCH)  p = {pf_strict:.4g}")
    add(f"  Fisher exact (LENIENT, TYR-MATCH vs AEG-MATCH) p = {pf_lenient:.4g}")
    add(f"  Fisher exact (ROOT-DEDUP, TYR{agg_tyr['distinct_roots']}/{len(tyr_index)} "
        f"vs AEG{agg_aeg['distinct_roots']}/{len(aeg_index)}) p = {pf_root:.4g}")
    add("")

    # -----------------------------------------------------------------
    # PART F.  CROSS-CLASSIFICATION (TYR_ONLY / AEG_ONLY / BOTH / NEITHER)
    # -----------------------------------------------------------------
    add(bar)
    add("PART F.  CROSS-CLASSIFICATION OF CYCLADIC TOKENS")
    add(bar)
    add("  For each Cycladic token: did it match TYR only, AEG only, both,")
    add("  or neither?  This is the head-to-head differential view.")
    add("")
    buckets = cross_classify(rows_tyr, rows_aeg)
    add(f"  TYR_ONLY : {len(buckets['TYR_ONLY']):>3d}  "
        f"({100*len(buckets['TYR_ONLY'])/len(CYCLADIC_SUBSTRATE):.1f}%)")
    add(f"  AEG_ONLY : {len(buckets['AEG_ONLY']):>3d}  "
        f"({100*len(buckets['AEG_ONLY'])/len(CYCLADIC_SUBSTRATE):.1f}%)")
    add(f"  BOTH     : {len(buckets['BOTH']):>3d}  "
        f"({100*len(buckets['BOTH'])/len(CYCLADIC_SUBSTRATE):.1f}%)")
    add(f"  NEITHER  : {len(buckets['NEITHER']):>3d}  "
        f"({100*len(buckets['NEITHER'])/len(CYCLADIC_SUBSTRATE):.1f}%)")
    add("")
    add("--- TYR_ONLY tokens (Cycladic looks Tyrsenian, NOT Pre-Greek): ---")
    for rec in buckets['TYR_ONLY']:
        add(f"  {rec['form']:<16s} ({rec['cat']:<14s})  ->  TYR:{rec['tyr_form']} "
            f"({rec['tyr_kind']})")
    if not buckets['TYR_ONLY']:
        add("  (none)")
    add("")
    add("--- AEG_ONLY tokens (Cycladic looks Pre-Greek, NOT Tyrsenian): ---")
    for rec in buckets['AEG_ONLY']:
        add(f"  {rec['form']:<16s} ({rec['cat']:<14s})  ->  AEG:{rec['aeg_form']} "
            f"({rec['aeg_kind']})")
    if not buckets['AEG_ONLY']:
        add("  (none)")
    add("")
    add("--- BOTH tokens (Cycladic looks like both -- ambiguous): ---")
    for rec in buckets['BOTH']:
        add(f"  {rec['form']:<16s} ({rec['cat']:<14s})  ->  "
            f"TYR:{rec['tyr_form']} ({rec['tyr_kind']})  / "
            f"AEG:{rec['aeg_form']} ({rec['aeg_kind']})")
    if not buckets['BOTH']:
        add("  (none)")
    add("")
    add("--- NEITHER tokens (no match -- residual Cycladic signal): ---")
    for rec in buckets['NEITHER']:
        add(f"  {rec['form']:<16s} ({rec['cat']:<14s})")
    add("")

    # Per-category breakdown
    add("--- Per-category breakdown ---")
    cats = sorted(set(e[3] for e in CYCLADIC_SUBSTRATE))
    add(f"  {'category':<14s} {'N':>3s} "
        f"{'T_only':>7s} {'A_only':>7s} {'BOTH':>5s} {'NEITHER':>8s}")
    add("  " + "-" * 60)
    for cat in cats:
        ct = {"TYR_ONLY":0, "AEG_ONLY":0, "BOTH":0, "NEITHER":0}
        nc = 0
        for b_label, items in buckets.items():
            for rec in items:
                if rec["cat"] == cat:
                    ct[b_label] += 1
                    nc += 1
        add(f"  {cat:<14s} {nc:>3d} "
            f"{ct['TYR_ONLY']:>7d} {ct['AEG_ONLY']:>7d} "
            f"{ct['BOTH']:>5d} {ct['NEITHER']:>8d}")
    add("")

    # -----------------------------------------------------------------
    # PART G.  DIFFERENTIAL LR APPLICATION
    # -----------------------------------------------------------------
    add(bar)
    add("PART G.  DIFFERENTIAL LR APPLICATION ON L1 POSTERIOR")
    add(bar)
    add("")

    lr_strict  = compute_lr_from_ratio(agg_tyr['strict'],  agg_aeg['strict'])
    lr_lenient = compute_lr_from_ratio(agg_tyr['lenient'], agg_aeg['lenient'])
    # Root-dedup LR -- using distinct hits as the rates
    if agg_aeg['distinct_roots'] <= 0 and agg_tyr['distinct_roots'] <= 0:
        lr_root = 1.0
    elif agg_aeg['distinct_roots'] <= 0:
        lr_root = 1.5
    elif agg_tyr['distinct_roots'] <= 0:
        lr_root = 1.0 / 1.5
    else:
        lr_root = compute_lr_from_ratio(
            agg_tyr['distinct_roots'], agg_aeg['distinct_roots'])

    # Cross-classify LR -- the head-to-head differential view:
    # n_tyr_only vs n_aeg_only (treating BOTH and NEITHER as uninformative).
    n_t = len(buckets['TYR_ONLY'])
    n_a = len(buckets['AEG_ONLY'])
    if n_t == 0 and n_a == 0:
        lr_cross = 1.0
    elif n_a == 0:
        lr_cross = 1.5
    elif n_t == 0:
        lr_cross = 1.0 / 1.5
    else:
        lr_cross = compute_lr_from_ratio(n_t, n_a)

    add("LR(H_TYR_AEGEAN / H_AEG_LOCAL) derived from each mode:")
    add(f"  STRICT match-rate LR  : {lr_strict:.3f}   "
        f"(rates {fmt_pct(agg_tyr['strict'])} / {fmt_pct(agg_aeg['strict'])})")
    add(f"  LENIENT match-rate LR : {lr_lenient:.3f}  "
        f"(rates {fmt_pct(agg_tyr['lenient'])} / {fmt_pct(agg_aeg['lenient'])})")
    add(f"  ROOT-DEDUP LR         : {lr_root:.3f}   "
        f"(distinct roots {agg_tyr['distinct_roots']} / "
        f"{agg_aeg['distinct_roots']})")
    add(f"  CROSS-CLASSIFY LR     : {lr_cross:.3f}   "
        f"(TYR_ONLY {n_t} / AEG_ONLY {n_a})")
    add("")

    # We adopt the same headline convention as R278: ROOT-DEDUP is most
    # etymologically defensible.  We additionally report CROSS-CLASSIFY
    # because for Cycladic data the cross-classification is a cleaner
    # head-to-head differential than rate ratios (the absolute rates are
    # both small, but the head-to-head is the structurally interesting
    # quantity).
    add("HEADLINE LR conventions:")
    add(f"  - HEADLINE         = CROSS-CLASSIFY ({lr_cross:.3f})")
    add(f"    (head-to-head differential count is the cleanest signal")
    add("     for Cycladic data; rates are noisy at small N.)")
    add(f"  - SECONDARY        = ROOT-DEDUP ({lr_root:.3f})")
    add(f"  - TERTIARY STRICT  = {lr_strict:.3f}")
    add(f"  - TERTIARY LENIENT = {lr_lenient:.3f}")
    add("")

    # Apply LR variants
    L1_R281_x = apply_l1_update(L1_R275, lr_cross)
    L1_R281_r = apply_l1_update(L1_R275, lr_root)
    L1_R281_s = apply_l1_update(L1_R275, lr_strict)
    L1_R281_l = apply_l1_update(L1_R275, lr_lenient)

    add("R281 L1 posteriors -- HEADLINE (CROSS-CLASSIFY LR update):")
    add(f"  {'hypothesis':<14s} {'R275':>8s} {'R281':>8s} {'delta':>8s}")
    add("  " + "-" * 44)
    for h in sorted(L1_R275, key=lambda k: -L1_R275[k]):
        p275 = L1_R275[h]
        p281 = L1_R281_x[h]
        add(f"  {h:<14s} {p275:>8.4f} {p281:>8.4f} {p281-p275:>+8.4f}")
    add("")

    add("R281 L1 posteriors -- SECONDARY (ROOT-DEDUP LR update):")
    add(f"  {'hypothesis':<14s} {'R275':>8s} {'R281':>8s} {'delta':>8s}")
    add("  " + "-" * 44)
    for h in sorted(L1_R275, key=lambda k: -L1_R275[k]):
        p275 = L1_R275[h]
        p281 = L1_R281_r[h]
        add(f"  {h:<14s} {p275:>8.4f} {p281:>8.4f} {p281-p275:>+8.4f}")
    add("")

    add("R281 L1 posteriors -- TERTIARY (STRICT LR update):")
    add(f"  {'hypothesis':<14s} {'R275':>8s} {'R281':>8s} {'delta':>8s}")
    add("  " + "-" * 44)
    for h in sorted(L1_R275, key=lambda k: -L1_R275[k]):
        p275 = L1_R275[h]
        p281 = L1_R281_s[h]
        add(f"  {h:<14s} {p275:>8.4f} {p281:>8.4f} {p281-p275:>+8.4f}")
    add("")

    add("R281 L1 posteriors -- TERTIARY (LENIENT LR update):")
    add(f"  {'hypothesis':<14s} {'R275':>8s} {'R281':>8s} {'delta':>8s}")
    add("  " + "-" * 44)
    for h in sorted(L1_R275, key=lambda k: -L1_R275[k]):
        p275 = L1_R275[h]
        p281 = L1_R281_l[h]
        add(f"  {h:<14s} {p275:>8.4f} {p281:>8.4f} {p281-p275:>+8.4f}")
    add("")

    # Modal identification
    def get_modal(d: Dict[str, float]) -> Tuple[str, float, str, float]:
        s = sorted(d.items(), key=lambda kv: -kv[1])
        return s[0][0], s[0][1], s[1][0], s[1][1]

    R275_modal,  R275_p,  R275_sec,  R275_secp  = get_modal(L1_R275)
    R281x_modal, R281x_p, R281x_sec, R281x_secp = get_modal(L1_R281_x)
    R281r_modal, R281r_p, R281r_sec, R281r_secp = get_modal(L1_R281_r)
    R281s_modal, R281s_p, R281s_sec, R281s_secp = get_modal(L1_R281_s)
    R281l_modal, R281l_p, R281l_sec, R281l_secp = get_modal(L1_R281_l)

    add("L1 MODAL IDENTIFICATION:")
    add(f"  R275           : modal = {R275_modal} (p={R275_p:.4f}), "
        f"2nd = {R275_sec} (p={R275_secp:.4f}), gap = {R275_p-R275_secp:+.4f}")
    add(f"  R281 CROSS     : modal = {R281x_modal} (p={R281x_p:.4f}), "
        f"2nd = {R281x_sec} (p={R281x_secp:.4f}), gap = {R281x_p-R281x_secp:+.4f}")
    add(f"  R281 ROOT-DEDUP: modal = {R281r_modal} (p={R281r_p:.4f}), "
        f"2nd = {R281r_sec} (p={R281r_secp:.4f}), gap = {R281r_p-R281r_secp:+.4f}")
    add(f"  R281 STRICT    : modal = {R281s_modal} (p={R281s_p:.4f}), "
        f"2nd = {R281s_sec} (p={R281s_secp:.4f}), gap = {R281s_p-R281s_secp:+.4f}")
    add(f"  R281 LENIENT   : modal = {R281l_modal} (p={R281l_p:.4f}), "
        f"2nd = {R281l_sec} (p={R281l_secp:.4f}), gap = {R281l_p-R281l_secp:+.4f}")
    add("")

    # Joint posteriors (assuming L0=H_NEO, L2=H_ANATOLIAN_IE as in R275/R278)
    L0_NEO = L0_R275["H_NEO"]
    L2_ANATIE_eff = 0.4486  # R275 H_ANATOLIAN_IE after primary mass scale (R278 used this)
    joint_R275_tyr  = L0_NEO * L1_R275["H_TYR_AEGEAN"] * L2_ANATIE_eff
    joint_R275_aeg  = L0_NEO * L1_R275["H_AEG_LOCAL"]  * L2_ANATIE_eff
    joint_R281x_tyr = L0_NEO * L1_R281_x["H_TYR_AEGEAN"] * L2_ANATIE_eff
    joint_R281x_aeg = L0_NEO * L1_R281_x["H_AEG_LOCAL"]  * L2_ANATIE_eff
    joint_R281r_tyr = L0_NEO * L1_R281_r["H_TYR_AEGEAN"] * L2_ANATIE_eff
    joint_R281r_aeg = L0_NEO * L1_R281_r["H_AEG_LOCAL"]  * L2_ANATIE_eff

    add("Joint posteriors (L0=H_NEO, L2=H_ANATOLIAN_IE_scaled):")
    add(f"  (L1=H_TYR_AEGEAN) R275          : {joint_R275_tyr:.4f}")
    add(f"  (L1=H_AEG_LOCAL ) R275          : {joint_R275_aeg:.4f}")
    add(f"  (L1=H_TYR_AEGEAN) R281 CROSS    : {joint_R281x_tyr:.4f}  ({joint_R281x_tyr-joint_R275_tyr:+.4f})")
    add(f"  (L1=H_AEG_LOCAL ) R281 CROSS    : {joint_R281x_aeg:.4f}  ({joint_R281x_aeg-joint_R275_aeg:+.4f})")
    add(f"  (L1=H_TYR_AEGEAN) R281 ROOT-DD  : {joint_R281r_tyr:.4f}  ({joint_R281r_tyr-joint_R275_tyr:+.4f})")
    add(f"  (L1=H_AEG_LOCAL ) R281 ROOT-DD  : {joint_R281r_aeg:.4f}  ({joint_R281r_aeg-joint_R275_aeg:+.4f})")
    add("")

    # -----------------------------------------------------------------
    # PART H.  VERDICT
    # -----------------------------------------------------------------
    add(bar)
    add("PART H.  VERDICT")
    add(bar)
    add("")

    def direction(lr: float) -> str:
        if lr > 1.05:
            return "favours H_TYR_AEGEAN"
        if lr < 0.95:
            return "favours H_AEG_LOCAL"
        return "AMBIGUOUS (no update)"

    add(f"  CROSS-CLASSIFY  LR = {lr_cross:.3f}  -> {direction(lr_cross)}")
    add(f"  ROOT-DEDUP      LR = {lr_root:.3f}  -> {direction(lr_root)}")
    add(f"  STRICT          LR = {lr_strict:.3f}  -> {direction(lr_strict)}")
    add(f"  LENIENT         LR = {lr_lenient:.3f}  -> {direction(lr_lenient)}")
    add("")
    add(f"  TYR_ONLY hits   = {n_t}    AEG_ONLY hits = {n_a}    "
        f"BOTH = {len(buckets['BOTH'])}    NEITHER = {len(buckets['NEITHER'])}")
    add(f"  TYR distinct roots: {agg_tyr['distinct_roots']:>2d}    "
        f"AEG distinct roots: {agg_aeg['distinct_roots']:>2d}")
    add("")

    # Stability of modal across the four LR readings
    modals = [R281x_modal, R281r_modal, R281s_modal, R281l_modal]
    modal_set = set(modals)
    if len(modal_set) == 1:
        modal_stability = (f"ALL FOUR LR readings agree on modal "
                          f"= {modals[0]}.")
    else:
        modal_stability = (f"Modals DIVERGE across LR readings: {modal_set}.  "
                          "Confirms L1 INTRINSIC FRAGILITY.")

    add(f"  Modal stability: {modal_stability}")
    add("")

    # Directional verdict
    bucket_diff = n_t - n_a
    if bucket_diff > 1:
        bucket_verdict = ("More CYC tokens look Tyrsenian-only than "
                         "Pre-Greek-only.  This DIFFERENTIALLY supports "
                         "H_TYR_AEGEAN.")
    elif bucket_diff < -1:
        bucket_verdict = ("More CYC tokens look Pre-Greek-only than "
                         "Tyrsenian-only.  This DIFFERENTIALLY supports "
                         "H_AEG_LOCAL.")
    else:
        bucket_verdict = ("CYC token bucketing is approximately balanced "
                         "between Tyr-only and Aeg-only.  This is CONSISTENT "
                         "with R278's AMBIGUITY verdict (Cycladic provides "
                         "no clear disambiguation).")

    add(f"  Bucket verdict: {bucket_verdict}")
    add("")

    # Final verdict text
    if R281x_modal == "H_TYR_AEGEAN" and R281r_modal == "H_TYR_AEGEAN":
        final = ("R281 STRENGTHENS H_TYR_AEGEAN at L1.  Cycladic substrate "
                "matches the Tyrsenian-distinctive inventory differentially "
                "more than the Pre-Greek/Aegean-Local inventory.  Combined "
                "with R278's STRICT/LENIENT H_TYR_AEGEAN modal, this would "
                "tilt the L1 modal towards H_TYR_AEGEAN.")
        recommendation = "L1 MODAL = H_TYR_AEGEAN (weakly strengthened)"
    elif R281x_modal == "H_AEG_LOCAL" and R281r_modal == "H_AEG_LOCAL":
        final = ("R281 STRENGTHENS H_AEG_LOCAL at L1.  Cycladic substrate "
                "matches the Pre-Greek/Aegean-Local inventory differentially "
                "more than the Tyrsenian-distinctive inventory.  Combined "
                "with R278's ROOT-DEDUP H_AEG_LOCAL modal, this would tilt "
                "the L1 modal towards H_AEG_LOCAL.")
        recommendation = "L1 MODAL = H_AEG_LOCAL (weakly strengthened)"
    elif len(modal_set) == 1:
        # All agree on same modal but it's neither -- unusual
        final = (f"R281 unexpectedly puts modal at {modals[0]} under all "
                "four LR readings.  Investigate.")
        recommendation = f"L1 MODAL = {modals[0]} (unexpected)"
    else:
        # Modals diverge
        if R281x_modal == "H_AEG_LOCAL" or R281r_modal == "H_AEG_LOCAL":
            final = ("R281 produces MIXED signal.  The differential head-to-"
                    "head supports one hypothesis, the rate-based update "
                    "supports the other, or modals diverge.  L1 REMAINS "
                    "AMBIGUOUS.  This reinforces R278's GENUINE AMBIGUITY "
                    "verdict; the Cycladic geographic-between substrate "
                    "does not break the tie.")
        else:
            final = ("R281 produces MIXED signal across LR readings.  L1 "
                    "REMAINS AMBIGUOUS.  Cycladic substrate does not "
                    "clearly favour either H_TYR_AEGEAN or H_AEG_LOCAL.")
        recommendation = ("L1 REMAINS AMBIGUOUS H_TYR_AEGEAN vs "
                         "H_AEG_LOCAL (~parity)")

    add(f"  FINAL VERDICT:")
    for ln in final.split(". "):
        if ln.strip():
            add(f"    {ln.strip()}.")
    add("")
    add(f"  L1 MODAL RECOMMENDATION (R281): {recommendation}")
    add("")

    # -----------------------------------------------------------------
    # PART I.  CAVEATS
    # -----------------------------------------------------------------
    add(bar)
    add("PART I.  CAVEATS")
    add(bar)
    add("")
    add("1. TINY CORPUS.  N=45 Cycladic tokens against ~40/33 comparator")
    add("   inventories.  Match counts are integer-valued and very few; a")
    add("   single token flipping bucket can move the LR.")
    add("")
    add("2. GEOGRAPHIC-ONLY TOKENS.  ~50% of the Cycladic inventory is")
    add("   place-names.  These preserve Pre-Greek phonology (-ss-/-nth-/-")
    add("   nos suffixes) but not lexical content.  We are testing whether")
    add("   the PHONOTACTIC SHAPE of Cycladic place-names pattern-matches")
    add("   Tyrsenian or Pre-Greek SHAPES.  This is a weaker test than")
    add("   lexical cognates.")
    add("")
    add("3. VOCABULARY OVERLAP.  Tyrsenian inventory includes Lemnos-")
    add("   adjacent items (Hephaistia, Kaminia were in our Cycladic")
    add("   inventory specifically to test whether Lemnos's geographic")
    add("   adjacency reaches the Cyclades).  But Aegean-Local could be")
    add("   the umbrella substrate of which Tyrsenian is a branch -- the")
    add("   two inventories are NOT phonologically disjoint.")
    add("")
    add("4. CHANCE-FLOOR.  R272 established STRICT chance floor ~30%.")
    add("   Cycladic STRICT rates around 0-15% are AT/BELOW chance floor,")
    add("   making the differential noisy.")
    add("")
    add("5. CYCLADIC-AEGEAN may be ITS OWN substrate.  The honest")
    add("   reading: Cycladic substrate is neither cleanly Tyrsenian nor")
    add("   cleanly Pre-Greek -- it is its own Aegean-island stratum that")
    add("   may share phonotactic features with both.")
    add("")
    add("6. ROOT-DEDUP and CROSS-CLASSIFY may diverge.  These are two")
    add("   different ways to count the differential.  CROSS-CLASSIFY")
    add("   asks: how many Cycladic tokens are differentially identified?")
    add("   ROOT-DEDUP asks: how many distinct inventory roots are hit?")
    add("   For a tiny corpus these can disagree.")
    add("")
    add(bar)
    add("END R281")
    add(bar)

    return "\n".join(lines) + "\n"


def main() -> int:
    report = build_report()
    OUT_PATH.write_text(report, encoding="utf-8")
    print(f"Wrote {OUT_PATH}")
    print(f"  ({len(report.splitlines())} lines, {len(report)} chars)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
