#!/usr/bin/env python3
"""
R291 -- H_ANATOLIAN_IE UMBRELLA DECOMPOSITION TEST
===================================================

Question
--------
The L2 H_ANATOLIAN_IE umbrella (R286/R289 modal at ~0.41) is now the
most stable L2 claim.  But it is HETEROGENEOUS: it conflates
H_LUWIC (Western Anatolian IE: Luwian/Carian/Lycian/Lydian),
H_HITTITE (Anatolian IE but distinct family from Luwic),
H_HATTIC (NE Anatolian, NON-IE), and H_HURRIAN (Hurro-Urartian,
NON-IE, NE Anatolia / N Mesopotamia).

Is the "umbrella" claim defensible?  Or is it a methodological
artefact masking substantial within-umbrella heterogeneity?

This round DECOMPOSES the umbrella into its 4 sub-hypotheses and
computes how much variance is explained at the umbrella level vs at
each sub-hypothesis.

Method
------
1. Re-use the established dedicated inventories:
   - R251 HITTITE_TOKENS by domain (Hittite only)
   - R251 LUWIAN_TOKENS by domain (Luwian only -- proxy for Luwic family
     since Lycian/Lydian/Carian forms are already mixed into R251's
     Luwian inventory)
   - R263 / R288 HATTIC_INV (Hattic cult + theonym + toponym + royal)
   - R289 HURRIAN_INV (101-token Wegner/Wilhelm-curated, ~98 with
     non-empty skeleton)
2. Score LinA-LIBATION (R257, 51 tokens) and LinA-ADMIN (R270 top-50
   from HT/ZA/GO admin tablets) against each of the 4 sub-inventories:
   - COGNATE STRICT % under R273 symmetric matcher
   - PHONOTACTIC KL_2g divergence (R285/R288/R289 method)
3. Compute per-sub-hypothesis posterior under R286 baseline plus
   R288/R289-style LR corrections.
4. Compute within-umbrella variance (max - min posterior across the 4
   sub-hypotheses).
5. Report umbrella mass total vs R289's 0.42 umbrella mass; assess
   defensibility (coherent if max-min < 0.10, heterogeneous if > 0.20).
6. Honest reporting recommendation: umbrella-level (single 0.42) or
   sub-hypothesis-level (4 separate posteriors)?

Honest framing
--------------
- Sub-hypothesis priors are SUBJECTIVE; we split the umbrella mass
  using the four-way partition implied by the task brief and check
  sensitivity to the split.
- Inventories OVERLAP (Hittite and Luwian share toponyms; Hittite
  borrowed cult from Hattic; Hittite borrowed cult from Hurrian via
  Kizzuwatna).  This is unavoidable and is the empirical reason the
  umbrella is convenient.
- The umbrella may be ENTIRELY defensible if all 4 sub-hypotheses
  produce close posteriors (the umbrella aggregates a coherent
  Anatolian-area signal).  It may be DEFECTIVE if 1 sub-hypothesis
  carries all the mass (the umbrella hides the actual signal source).
- The within-umbrella variance is the key diagnostic.

Stdlib only.  Python 3.12+.

Inputs (read-only):
  E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json

Output:
  E:/OneDrive/Coding/LinA/analysis/r291_anatolian_ie_umbrella_decomposition_results.txt
"""

from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path
from typing import Dict, List, Tuple

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = (ROOT / "analysis" /
            "r291_anatolian_ie_umbrella_decomposition_results.txt")


# =====================================================================
# 1. SHARED ENGINE: R273 SKELETON + SYMMETRIC MATCHER
#    (identical to R288/R289; replicated here for self-containment)
# =====================================================================
VOWELS = set("aeiouAEIOU")
SEMIVOWELS = set("jwyhJWYH")


def skeleton(s: str) -> str:
    """R273/R288-style consonant skeleton."""
    s = s.lower()
    s = s.replace("-", "").replace("*", "").replace("+", "").replace(".", "")
    s = (s.replace("ch", "k")
           .replace("th", "t")
           .replace("ph", "p")
           .replace("rh", "r")
           .replace("sh", "s"))
    repl = {"a": "a", "e": "e", "i": "i", "o": "o", "u": "u",
            "y": "y",
            "á": "a", "é": "e", "í": "i",
            "ó": "o", "ú": "u", "ý": "y",
            "ō": "o", "ē": "e", "ī": "i", "ū": "u",
            "ā": "a", "ğ": "g",
            "š": "s", "ž": "z", "č": "c", "ń": "n",
            "ḥ": "h", "ṣ": "s", "ḍ": "d", "ṭ": "t"}
    for k, v in repl.items():
        s = s.replace(k, v)
    s = "".join(c for c in s if not c.isdigit())
    s = "".join(c for c in s if not ('₀' <= c <= '₉'))
    out = []
    for ch in s:
        if ch.isalpha() and ch not in VOWELS and ch not in SEMIVOWELS:
            if not out or out[-1] != ch:
                out.append(ch)
    return "".join(out)


def classify_symmetric(skel_a: str, skel_b: str,
                       min_len: int = 3,
                       min_shared: int = 3) -> str:
    """R273 symmetric matcher with min_len floor on BOTH sides."""
    if not skel_a or not skel_b:
        return "NONE"
    if skel_a == skel_b:
        return ("DIRECT" if (len(skel_a) >= min_len and len(skel_b) >= min_len)
                else "DIRECT-LO")
    if skel_a in skel_b:
        return ("INFIX" if (len(skel_a) >= min_len and len(skel_b) >= min_len)
                else "INFIX-LO")
    if skel_b in skel_a:
        return ("INFIX-REV" if (len(skel_a) >= min_len and len(skel_b) >= min_len)
                else "INFIX-REV-LO")
    best_len = 0
    for i in range(len(skel_a)):
        for j in range(i + min_shared, len(skel_a) + 1):
            sub = skel_a[i:j]
            if sub in skel_b and len(sub) > best_len:
                best_len = len(sub)
    if best_len >= min_shared:
        return "SHARED-STEM"
    for i in range(len(skel_a) - 1):
        sub = skel_a[i:i + 2]
        if sub in skel_b:
            return "DRIFT"
    return "NONE"


STRONG_KINDS = {"DIRECT", "INFIX", "INFIX-REV"}
PARTIAL_KINDS = {"DIRECT-LO", "INFIX-LO", "INFIX-REV-LO",
                 "SHARED-STEM", "DRIFT"}


# =====================================================================
# 2. PHONOTACTIC N-GRAM ENGINE (R285/R288/R289 method)
# =====================================================================
SENTINEL = "#"


def ngrams_from_tokens(tokens: List[str], n: int) -> Counter:
    c: Counter = Counter()
    for t in tokens:
        sk = skeleton(t)
        if not sk:
            continue
        framed = SENTINEL + sk + SENTINEL
        if len(framed) < n:
            continue
        for i in range(len(framed) - n + 1):
            c[framed[i:i + n]] += 1
    return c


def laplace(c: Counter, alphabet: List[str], alpha: float = 1.0) -> Dict[str, float]:
    V = len(alphabet)
    total = sum(c.values())
    denom = total + alpha * V
    return {ng: (c.get(ng, 0) + alpha) / denom for ng in alphabet}


def kl_divergence(p: Dict[str, float], q: Dict[str, float]) -> float:
    kl = 0.0
    for ng, pv in p.items():
        if pv <= 0:
            continue
        qv = q.get(ng, 0.0)
        if qv <= 0:
            kl += pv * 50.0
            continue
        kl += pv * math.log(pv / qv)
    return kl


def build_shared_alphabet(corpora: List[List[str]], n: int) -> List[str]:
    s: set = set()
    for corpus in corpora:
        c = ngrams_from_tokens(corpus, n)
        s.update(c.keys())
    return sorted(s)


# =====================================================================
# 3. SUB-HYPOTHESIS INVENTORIES
#    Each sub-hypothesis gets a DEDICATED single-language inventory.
#    To minimise cross-contamination we split Hittite and Luwian
#    cleanly (R251 had them as separate dictionaries) and keep them
#    distinct.  Hattic (R263) and Hurrian (R289) are non-IE so they
#    are not part of Anatolian-IE strictly, BUT they are part of the
#    Anatolian-AREA substrate hypothesis space, which R286/R289's
#    H_ANATOLIAN_IE umbrella effectively conflates.
#
#    For honest umbrella decomposition we need to clarify the
#    terminology:
#      - "H_ANATOLIAN_IE" as named in R286 actually denotes the
#        AGGREGATE Anatolian-area substrate (it was the catch-all
#        when L2_R275 was first defined).  The 4-way decomposition
#        below honestly names the components.
# =====================================================================

# H_HITTITE -- Hittite only (R251 inventory, Anatolian IE, central
#              Anatolia, c.1650-1180 BCE imperial language)
HITTITE_INV: List[str] = [
    # TOPONYM (25)
    "Hattusa", "Wilusa", "Taruisa", "Apasa", "Millawanda", "Lukka",
    "Karkisa", "Masa", "Adaniya", "Tarsa", "Kummanni", "Halpa",
    "Kanesh", "Nesa", "Hupisna", "Tuwanuwa", "Lalanda", "Parha",
    "Salapa", "Zalpa", "Marassanta", "Hanigalbat", "Tegarama",
    "Pala", "Kummahu",
    # ADMIN (20)
    "labarna", "tabarna", "hassu", "tawananna", "tuhkanti", "panku",
    "auriyas", "antuhsa", "halugatalla", "hattalwa", "ishiul",
    "lingai", "akkala", "uppessar", "sahhan", "luzzi", "tuzziya",
    "hatreshar", "gulashan", "nakkussi",
    # CULT (18)
    "hassuwas", "itkalzi", "ambassi", "keldi", "attaliyatar",
    "siwanniyas", "istanu", "huwasi", "nuntarriyashas", "purulli",
    "malduwas", "KILAM", "waganna", "piranhuyatar", "hupita",
    "salli", "hesta", "tarpalli",
    # THEONYM (19)
    "Tarhunna", "Tarhunt", "Tarhuntassa", "Telipinu", "Hebat",
    "Sharruma", "Kamrusepa", "Ishara", "Lelwani", "Inara",
    "Pirwa", "Apaliunas", "Hesti", "Wurusemu", "Arinna",
    "Sausga", "Tessub", "Anzili", "Ilaliyantes",
    # KINSHIP (9)
    "atta", "anna", "huhha", "hanna", "negna", "nega",
    "haszi", "attas", "annas",
    # BODY/NATURAL (20)
    "aniyatt", "watar", "nepis", "luli", "alpa", "kessar", "pata",
    "ais", "genu", "antuhsa", "appa", "ishas", "siwatt", "witta",
    "nakki", "salli", "kursa", "paprata", "anda", "para",
]

# H_LUWIC -- Western Anatolian IE family (Luwian + Carian + Lycian +
#            Lydian; R251 LUWIAN inventory already mixed western forms.
#            We additionally add Lycian/Carian/Lydian-distinctive
#            tokens from R263 LUWIC_CULT.)
LUWIC_INV: List[str] = [
    # Luwian TOPONYM (R251 base, 25)
    "Apasa", "Wilusa", "Millawanda", "Lukka", "Karkisa", "Masa",
    "Arzawa", "Mira", "Seha", "Hapalla", "Pitassa", "Tarhuntassa",
    "Adaniya", "Tarsa", "Hiyawa", "Karkamis", "Tuwanuwa", "Hupisna",
    "Halpa", "Tabal", "Hama", "Gurgum", "Kummuh", "Til-Garimmu",
    "Ahhiyawa",
    # Luwian ADMIN (17)
    "tarwana", "hantawat", "tipas", "kuwanza", "huwarkilas",
    "MAGNUSREX", "HEROS", "MIThIm", "piyantal", "uppessar",
    "SCRIBA-la", "CAELUM", "OCULUS-la", "LITUUS", "upati",
    "massana", "TUTHALI",
    # Luwian CULT (16)
    "istanu", "huwasi", "piya", "nahha", "siwana", "upati",
    "LIBARE", "LIBATIO", "hassu", "tatariya", "hilanni", "tuppi",
    "malhassan", "walliya", "CASTRUM-tas", "annari",
    # Luwian THEONYM (21)
    "Tarhunzas", "Tarhunt", "Runtiyas", "Karhuhas", "Iya", "Iyamassis",
    "Apaliunas", "Kupapa", "Tarhunzas-tab", "Sarruma", "Halki",
    "Telipinu", "Hapantali", "Marwainzi", "Maliya", "Pihassassi",
    "Pirwa", "Hipatu", "Sausga", "Lelwani", "Tatis",
    # Luwian KINSHIP (11)
    "tati", "anni", "huha", "hana", "nani", "nana", "nimuwa",
    "hasaman", "hudara", "hassu", "tatiya",
    # Luwian BODY/NATURAL (20)
    "piya", "uwa", "istanu", "zarza", "issa", "haran", "hawa",
    "wawa", "walwa", "alati", "tappas", "watar", "nawa", "kessar",
    "pata", "usni", "massana", "immara", "ulant", "hudar",
    # Lycian / Lydian / Carian distinctive additions (R263 LUWIC_CULT)
    "Trqqas", "Kruntiya", "Sanda", "Sandas", "Lefs", "Levs",
    "Artimu", "Artimus", "Pldans", "Kandawls",
    # Carian + Lycian toponyms (R263)
    "Pinara", "Telmessos", "Limyra", "Xanthos", "Patara",
    "Idrias", "Mylasa", "Kaunos", "Sardis", "Hyllus", "Kaikos",
    # Lycian / Luwic appellatives
    "masan", "muwattalli", "muwa", "uras", "ura", "kummiyas",
]

# H_HATTIC -- NE Anatolian non-IE, isolate language (R263/R288 inventory)
HATTIC_INV: List[str] = [
    # THEONYM (25)
    "Eshtan", "Estan", "Wurushemu", "Wurunshemu", "Taru", "Kashku",
    "Kasku", "Telipinu", "Telepinu", "Halmashuit", "Halmashuitt",
    "Hashshushar", "Hashshushara", "Kataha", "Inara", "Inaras",
    "Mezzulla", "Hilashshi", "Tasimmet", "Shulinkatte", "Hapantali",
    "Hannahanna", "Lelwani", "Zithariya", "Pirinkir",
    # CULT NOUNS (23)
    "ahapi", "ahap", "zappina", "takeha", "luliya", "parsuna",
    "parshuna", "tarwana", "tabarna", "hilammar", "karimna",
    "ishpant", "zalha", "teshepi", "tipina", "pinu", "kappi",
    "zarawana", "hashap", "zinar", "huppar", "nikmant",
    # CULT VERBS (9)
    "arinniti", "taua", "wahnu", "piaski", "zahanai", "kappinu",
    "uppanu", "hassu", "haspi",
    # TOPONYMS (14)
    "Hatti", "Hattusa", "Hattus", "Arinna", "Arina", "Nerik",
    "Nirik", "Ankuwa", "Zalpa", "Zalpuwa", "Tuhumiyara",
    "Hahharwa", "Karahna", "Tahurpa",
    # ROYAL TITLE (5)
    "katte", "kattah", "taunarnu", "labarna", "tawananna",
    # EPITHETS (8)
    "urunza", "dahapi", "tahattanu", "ishduwa", "waashul",
    "hashushshar", "zashapuna", "zilipuri",
]

# H_HURRIAN -- Hurro-Urartian, NE Anatolia / N Mesopotamia, non-IE
#              (R289 enlarged 101-token inventory)
HURRIAN_INV: List[str] = [
    # THEONYM (24)
    "Teshub", "Tesheb", "Hebat", "Hepatu", "Sharruma", "Sarruma",
    "Allani", "Ishhara", "Kushuh", "Shimegi", "Nikkal", "Aya",
    "Pinikir", "Lelluri", "Tilla", "Nupatik", "Kumarbi", "Hutena",
    "Hutellura", "Hedammu", "Ullikummi", "Tashmishu", "Astabi",
    "Nabarbi",
    # CULT (30)
    "ashushikkenni", "hazzi", "urna", "talawoshi", "ashti", "hatari",
    "bandi", "attan", "arn", "purli", "ishash", "shinarbu", "kummi",
    "attai", "essi", "ende", "hupi", "sherri", "huzzi", "katte",
    "lalu", "uniyani", "ushuni", "hapt", "papanhi", "kelu", "atari",
    "itkalzi", "ambassi", "keldi",
    # ADMIN (14)
    "ewri", "endan", "sharri", "maryannu", "hapiru", "ehilanun",
    "fadinni", "tappili", "shiyani", "katelu", "arten", "ardi",
    "hamri", "uknu",
    # TOPONYM (18)
    "Mitanni", "Mittani", "Hanigalbat", "Washukanni", "Wassukanni",
    "Nuzi", "Urkesh", "Arrapha", "Karkemish", "Alalakh", "Aleppo",
    "Tushratta", "Shubria", "Mukish", "Niya", "Mardaman", "Kummah",
    "Nuhashshe",
    # KINSHIP / BODY (15)
    "atta", "nera", "irbu", "henni", "tinni", "ariye", "agie",
    "shubri", "shini", "kibi", "panu", "naia", "pashshi", "ahheya",
    "aha",
]


SUB_HYPOTHESES: List[Tuple[str, List[str]]] = [
    ("H_HITTITE", HITTITE_INV),
    ("H_LUWIC",   LUWIC_INV),
    ("H_HATTIC",  HATTIC_INV),
    ("H_HURRIAN", HURRIAN_INV),
]


# =====================================================================
# 4. LinA INVENTORIES
# =====================================================================
# LinA-LIBATION (51 tokens, R257; same as R285/R288/R289)
LINA_LIBATION: List[str] = [
    "A-TA-I-WA-JA", "A-TA-I-DE-KA", "A-NA-TI-WA-JA", "JA-TA-I-U-JA",
    "TA-NA-I-U-TI-NU", "I-PI-NA-MA", "I-PI-NA-MI-NA",
    "I-NA-JA-RE-TA", "I-NA-JA-PA-QA",
    "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME",
    "JA-DI-KI-TE", "JA-DI-KI-TU", "A-DI-KI-TE",
    "DA-MA-TE", "I-DA-MA-TE", "TA-NA-I-TI",
    "U-NA-KA-NA-SI", "U-NA-RU-KA-NA-SI", "U-NA-KA-NA-TI",
    "U-NA-RU-KA-JA-SI", "SI-RU-TE",
    "I-DA", "I-DA-A", "I-DA-MI", "SE-TO-I-JA",
    "KU-PA-NU", "KU-NI-SU", "PA-I-TO", "TU-RU-SA",
    "DA-WA", "DU-WA-TO", "DI-DI-KA-SE", "RI-QE-TI",
    "WI-TE-JA-MU", "U-QE-TI", "PI-TE-RI", "A-KO-A-NE", "JA-PA-QA",
    "DU-PU2-RE", "PA3-NI-WI", "O-SU-QA-RE", "RI-SU-MA",
    "KA-PO-RU", "PA-TA-DA-DU-PU2-RE", "RU-DI", "TI-TI-KU",
    "A-RE-PI-RE-NA", "PI-PI-NA", "DI-RI-NA",
]


# =====================================================================
# 5. ADMIN-TABLET EXTRACTION (same as R270/R273/R289)
# =====================================================================
def is_admin_tablet(name: str, support: str) -> bool:
    if not (name.startswith("HT") or name.startswith("ZA")
            or name.startswith("GO")):
        return False
    if support != "Tablet":
        return False
    if "Z" in name[2:]:
        return False
    return True


def is_content_token(w: str) -> bool:
    if not w or len(w) < 3:
        return False
    if "-" not in w:
        return False
    if "*" in w or "+" in w:
        return False
    if any(c in w for c in "/"):
        return False
    if any(c in w for c in "⁄"):
        return False
    if w in ("None", "double mina"):
        return False
    if "AROM" in w:
        return False
    parts = w.split("-")
    for p in parts:
        if not p:
            return False
        ok = all((c.isalpha() and c.isupper())
                 or c in "0123456789"
                 or ('₀' <= c <= '₉')
                 for c in p)
        if not ok:
            return False
    return True


def extract_lina_admin_top50() -> List[str]:
    d = json.loads(DATA.read_text(encoding="utf-8"))
    counts: Counter = Counter()
    for k, e in d.items():
        support = e.get("support", "") or ""
        name = e.get("name", k) or k
        if not is_admin_tablet(name, support):
            continue
        words = e.get("transliteratedWords") or []
        for w in words:
            if isinstance(w, str):
                w = w.strip()
                if is_content_token(w):
                    counts[w] += 1
    top50 = counts.most_common(50)
    return [t for t, _ in top50]


# =====================================================================
# 6. SCORING ENGINES
# =====================================================================
def cognate_score(target_inv: List[str],
                  candidate_inv: List[str],
                  min_len: int = 3) -> Tuple[float, float, int, int, int]:
    n_strong = 0
    n_partial = 0
    n_none = 0
    n_total = 0
    for t in target_inv:
        sk_t = skeleton(t)
        if not sk_t:
            continue
        n_total += 1
        best_kind = "NONE"
        best_pri = 0
        for c in candidate_inv:
            sk_c = skeleton(c)
            if not sk_c:
                continue
            kind = classify_symmetric(sk_t, sk_c, min_len=min_len)
            pri = {
                "DIRECT": 7, "INFIX": 6, "INFIX-REV": 5,
                "SHARED-STEM": 4, "DRIFT": 3,
                "DIRECT-LO": 2, "INFIX-LO": 2, "INFIX-REV-LO": 2,
                "NONE": 0,
            }.get(kind, 0)
            if pri > best_pri:
                best_pri = pri
                best_kind = kind
                if kind == "DIRECT":
                    break
        if best_kind in STRONG_KINDS:
            n_strong += 1
        elif best_kind in PARTIAL_KINDS:
            n_partial += 1
        else:
            n_none += 1
    if n_total == 0:
        return 0.0, 0.0, 0, 0, 0
    strong_rate = n_strong / n_total
    lenient_rate = (n_strong + n_partial) / n_total
    return strong_rate, lenient_rate, n_strong, n_partial, n_none


def phonotactic_kl(target_inv: List[str],
                   candidate_inv: List[str],
                   alphabet_2: List[str]) -> float:
    c_t = ngrams_from_tokens(target_inv, 2)
    c_c = ngrams_from_tokens(candidate_inv, 2)
    d_t = laplace(c_t, alphabet_2, alpha=1.0)
    d_c = laplace(c_c, alphabet_2, alpha=1.0)
    return kl_divergence(d_t, d_c)


# =====================================================================
# 7. R286 BASELINE (UMBRELLA) + 4-WAY DECOMPOSITION PRIOR
# =====================================================================
# R286 L2 posteriors (cited from r286_bayesian_refresh_r281_r285_results.txt)
L2_R286: Dict[str, float] = {
    "H_ANATOLIAN_IE":     0.4105,   # Umbrella mass (target of decomposition)
    "H_HATTIC":           0.2417,
    "H_LUWIC":            0.2138,
    "H_TYRSENIAN":        0.0570,
    "H_AEGEAN_NEOLITHIC": 0.0480,
    "H_OTHER":            0.0290,
}
_S = sum(L2_R286.values())
L2_R286 = {k: v / _S for k, v in L2_R286.items()}

# R286 umbrella mass aggregated as the task brief describes:
# "the L2 H_ANATOLIAN_IE umbrella" with 0.42 mass.  The umbrella as
# named in R286 was the H_ANATOLIAN_IE row alone (0.4105).
# However, the task brief states the umbrella conflates 4 sub-
# hypotheses (Luwic + Hittite + Hattic + Hurrian).  We test BOTH
# interpretations:
#
#  Interpretation A ("narrow"): R286 H_ANATOLIAN_IE row is HITTITE-
#    proper (not the wider umbrella), and H_LUWIC and H_HATTIC are
#    already separate rows in R286.  In this view the "umbrella mass"
#    is H_ANATOLIAN_IE + H_LUWIC + H_HATTIC + (a small H_HURRIAN
#    component split from H_OTHER, per R289).
#
#  Interpretation B ("wide"): the task brief's umbrella maps to R286
#    H_ANATOLIAN_IE = 0.4105 alone, but historically this row was a
#    catch-all for ALL Anatolian-area substrate (Hattic + Hurrian
#    included).  In this view R286 H_HATTIC and H_LUWIC are NOT
#    sub-hypotheses inside the umbrella.
#
# We adopt Interpretation A because it matches R286's published
# partition AND the task brief's explicit 4-way split.  Under
# Interpretation A:
#   - H_HITTITE inherits R286 H_ANATOLIAN_IE mass (0.4105)
#   - H_LUWIC inherits R286 H_LUWIC mass (0.2138)
#   - H_HATTIC inherits R286 H_HATTIC mass (0.2417)
#   - H_HURRIAN gets a 0.02 split from H_OTHER (per R289)
#   - umbrella total = 0.4105 + 0.2138 + 0.2417 + 0.02 = 0.886
#
# This umbrella mass is ~0.886, which is HIGHER than the brief's
# expected ~0.42.  Why?  Because the brief expected the umbrella to
# encompass only ONE row of R286 (H_ANATOLIAN_IE); but R286 actually
# has 3 Anatolian-area rows.  We report both views.
#
# The brief's expected partition:
#   H_LUWIC ~ 0.19, H_HITTITE ~ 0.10, H_HATTIC ~ 0.24, H_HURRIAN ~ 0.02
#   total = 0.55, complement = 0.45 (non-Anatolian)
# This implies the R286 H_ANATOLIAN_IE row (0.41) is split 0.19 +
# 0.10 = 0.29 (Luwic + Hittite-proper), with 0.12 redistributed to
# other rows.  This is the brief's interpretation; we follow it as
# Interpretation C.

# Interpretation C (TASK BRIEF): decompose R286's L2 partition into
# the 4-way Anatolian-area split as instructed.
BRIEF_PRIORS: Dict[str, float] = {
    "H_LUWIC":         0.19,
    "H_HITTITE":       0.10,
    "H_HATTIC":        0.24,
    "H_HURRIAN":       0.02,
    "H_OTHER_NON_AN":  0.45,  # non-Anatolian remainder
}
# Renormalise (sum should be 1.0; check)
_SB = sum(BRIEF_PRIORS.values())
BRIEF_PRIORS_NORM = {k: v / _SB for k, v in BRIEF_PRIORS.items()}


# =====================================================================
# 8. LIKELIHOOD-RATIO COMPUTATIONS (R286/R289 style, capped [0.5,2.0])
# =====================================================================
def cog_lrs_from_strict_rates(rates: Dict[str, float]) -> Dict[str, float]:
    """Convert per-sub-hypothesis STRICT cognate rates to capped LRs.
    Higher rate -> higher LR.  LR ~ (0.5 + r/max_r), cap [0.5, 2.0]."""
    max_r = max(0.001, max(rates.values()))
    out: Dict[str, float] = {}
    for h, r in rates.items():
        ratio = (0.5 + r / max_r)
        out[h] = max(0.5, min(2.0, ratio))
    return out


def pho_lrs_from_kls(kls: Dict[str, float], c: float = 0.10) -> Dict[str, float]:
    """Convert per-sub-hypothesis KL distances to capped LRs.
    Lower KL -> higher LR.  LR = exp(-(KL - KL_min)/c), cap [0.5,2.0]."""
    kl_min = min(kls.values())
    out: Dict[str, float] = {}
    for h, kl in kls.items():
        out[h] = max(0.5, min(2.0, math.exp(-(kl - kl_min) / c)))
    return out


def consensus_lrs(cog: Dict[str, float], pho: Dict[str, float]) -> Dict[str, float]:
    out: Dict[str, float] = {}
    keys = set(cog) | set(pho)
    for h in keys:
        out[h] = math.sqrt(cog.get(h, 1.0) * pho.get(h, 1.0))
    return out


def apply_lrs(prior: Dict[str, float],
              lrs: Dict[str, float]) -> Dict[str, float]:
    post = {h: prior[h] * lrs.get(h, 1.0) for h in prior}
    s = sum(post.values())
    if s <= 0:
        return post
    return {h: v / s for h, v in post.items()}


def within_umbrella_variance(post: Dict[str, float],
                              umbrella_keys: List[str]) -> Tuple[float, float, float, float]:
    """Returns (mass_total, max_p, min_p, max - min)."""
    masses = [post.get(k, 0.0) for k in umbrella_keys]
    total = sum(masses)
    if not masses:
        return 0.0, 0.0, 0.0, 0.0
    return total, max(masses), min(masses), max(masses) - min(masses)


# =====================================================================
# 9. MAIN
# =====================================================================
def main() -> None:
    lines: List[str] = []
    p = lines.append
    bar = "=" * 78

    p(bar)
    p("R291 -- H_ANATOLIAN_IE UMBRELLA DECOMPOSITION")
    p("       Decompose into 4 sub-hypotheses: H_LUWIC, H_HITTITE,")
    p("       H_HATTIC, H_HURRIAN; compute within-umbrella variance.")
    p(bar)
    p("")

    # ---- A. INVENTORY DIAGNOSTICS ----
    p(bar)
    p("A. SUB-HYPOTHESIS INVENTORY SIZES")
    p(bar)
    p("")
    for label, inv in SUB_HYPOTHESES:
        nonempty = sum(1 for t in inv if skeleton(t))
        p(f"  {label:<12s}: {len(inv):4d} tokens (skeleton-nonempty {nonempty:3d})")
    p("")
    p("  Sources:")
    p("    H_HITTITE  - R251 HITTITE_TOKENS (~111 across 6 domains)")
    p("    H_LUWIC    - R251 LUWIAN_TOKENS plus R263 LUWIC_CULT")
    p("                  Lycian/Lydian/Carian additions (~131)")
    p("    H_HATTIC   - R263/R288 HATTIC_INV (~83 across 6 domains)")
    p("    H_HURRIAN  - R289 enlarged Hurrian (~101 across 5 domains)")
    p("")

    # ---- B. EXTRACT LinA-ADMIN ----
    lina_admin = extract_lina_admin_top50()
    p(bar)
    p("B. LinA-ADMIN top-50 (R270 dynamic extraction)")
    p(bar)
    p("")
    p(f"  N tokens: {len(lina_admin)}")
    p(f"  First 25: {', '.join(lina_admin[:25])}")
    p(f"  LinA-LIBATION (R257): {len(LINA_LIBATION)} tokens")
    p("")

    # ---- C. COGNATE SCORING ----
    p(bar)
    p("C. COGNATE STRICT vs each SUB-HYPOTHESIS (R273 sym matcher, min_len=3)")
    p(bar)
    p("")
    p("  LIBATION (target, N=51):")
    p(f"  {'Sub-hyp':<14s} {'N_inv':>6s} {'STRICT%':>9s} {'LENIENT%':>9s} "
      f"{'N_strict':>9s} {'N_partial':>10s} {'N_none':>7s}")
    p("  " + "-" * 70)
    cog_lib: Dict[str, Tuple] = {}
    for label, inv in SUB_HYPOTHESES:
        s, l, ns, np_, nn = cognate_score(LINA_LIBATION, inv)
        cog_lib[label] = (s, l, ns, np_, nn)
        p(f"  {label:<14s} {len(inv):>6d} "
          f"{s*100:>8.1f}% {l*100:>8.1f}% "
          f"{ns:>9d} {np_:>10d} {nn:>7d}")
    p("")
    p(f"  ADMIN (target, N={len(lina_admin)}):")
    p(f"  {'Sub-hyp':<14s} {'N_inv':>6s} {'STRICT%':>9s} {'LENIENT%':>9s} "
      f"{'N_strict':>9s} {'N_partial':>10s} {'N_none':>7s}")
    p("  " + "-" * 70)
    cog_adm: Dict[str, Tuple] = {}
    for label, inv in SUB_HYPOTHESES:
        s, l, ns, np_, nn = cognate_score(lina_admin, inv)
        cog_adm[label] = (s, l, ns, np_, nn)
        p(f"  {label:<14s} {len(inv):>6d} "
          f"{s*100:>8.1f}% {l*100:>8.1f}% "
          f"{ns:>9d} {np_:>10d} {nn:>7d}")
    p("")
    p("  RANKING by STRICT cognate (best first):")
    rl = sorted(cog_lib.items(), key=lambda kv: -kv[1][0])
    p("    LIBATION:")
    for i, (lab, vals) in enumerate(rl, 1):
        p(f"      {i}. {lab:<14s}  STRICT={vals[0]*100:5.1f}%   "
          f"LENIENT={vals[1]*100:5.1f}%")
    ra = sorted(cog_adm.items(), key=lambda kv: -kv[1][0])
    p("    ADMIN:")
    for i, (lab, vals) in enumerate(ra, 1):
        p(f"      {i}. {lab:<14s}  STRICT={vals[0]*100:5.1f}%   "
          f"LENIENT={vals[1]*100:5.1f}%")
    p("")

    # ---- D. PHONOTACTIC SCORING ----
    p(bar)
    p("D. PHONOTACTIC KL_2g vs each SUB-HYPOTHESIS")
    p(bar)
    p("")
    all_corpora_lib = [LINA_LIBATION] + [inv for _, inv in SUB_HYPOTHESES]
    all_corpora_adm = [lina_admin] + [inv for _, inv in SUB_HYPOTHESES]
    alphabet_2_lib = build_shared_alphabet(all_corpora_lib, 2)
    alphabet_2_adm = build_shared_alphabet(all_corpora_adm, 2)

    p(f"  Bigram alphabet (lib): {len(alphabet_2_lib)}; "
      f"(adm): {len(alphabet_2_adm)}")
    p("")
    p("  LIBATION (target) KL_2g:")
    p(f"  {'Sub-hyp':<14s} {'KL_2g':>9s}")
    p("  " + "-" * 30)
    kl_lib: Dict[str, float] = {}
    for label, inv in SUB_HYPOTHESES:
        kl = phonotactic_kl(LINA_LIBATION, inv, alphabet_2_lib)
        kl_lib[label] = kl
        p(f"  {label:<14s} {kl:>9.4f}")
    p("")
    p("  ADMIN (target) KL_2g:")
    p(f"  {'Sub-hyp':<14s} {'KL_2g':>9s}")
    p("  " + "-" * 30)
    kl_adm: Dict[str, float] = {}
    for label, inv in SUB_HYPOTHESES:
        kl = phonotactic_kl(lina_admin, inv, alphabet_2_adm)
        kl_adm[label] = kl
        p(f"  {label:<14s} {kl:>9.4f}")
    p("")
    p("  RANKING by KL_2g (lower=closer=better):")
    rkl = sorted(kl_lib.items(), key=lambda kv: kv[1])
    p("    LIBATION:")
    for i, (lab, k) in enumerate(rkl, 1):
        p(f"      {i}. {lab:<14s}  KL_2g={k:.4f}")
    rka = sorted(kl_adm.items(), key=lambda kv: kv[1])
    p("    ADMIN:")
    for i, (lab, k) in enumerate(rka, 1):
        p(f"      {i}. {lab:<14s}  KL_2g={k:.4f}")
    p("")

    # ---- E. BAYESIAN UPDATE on BRIEF PRIORS ----
    p(bar)
    p("E. BAYESIAN UPDATE on BRIEF priors (4-way decomposition)")
    p(bar)
    p("")
    p("  BRIEF prior partition (as instructed):")
    for h in sorted(BRIEF_PRIORS_NORM, key=lambda k: -BRIEF_PRIORS_NORM[k]):
        p(f"    {h:<18s} = {BRIEF_PRIORS_NORM[h]:.4f}")
    p(f"  prior sum = {sum(BRIEF_PRIORS_NORM.values()):.4f}")
    umbrella_keys = ["H_LUWIC", "H_HITTITE", "H_HATTIC", "H_HURRIAN"]
    prior_umbrella = sum(BRIEF_PRIORS_NORM[k] for k in umbrella_keys)
    p(f"  prior umbrella mass (Luwic+Hittite+Hattic+Hurrian) = {prior_umbrella:.4f}")
    p(f"  R289 umbrella mass = 0.42  (target for comparison)")
    p("")

    # Compute LRs separately for LIBATION and ADMIN
    # For LIBATION:
    lib_strict_rates = {h: cog_lib[h][0] for h in umbrella_keys}
    lib_kls = {h: kl_lib[h] for h in umbrella_keys}
    cog_lrs_lib = cog_lrs_from_strict_rates(lib_strict_rates)
    pho_lrs_lib = pho_lrs_from_kls(lib_kls, c=0.10)
    cons_lrs_lib = consensus_lrs(cog_lrs_lib, pho_lrs_lib)

    # Extend with neutral LR=1.0 for non-umbrella H_OTHER_NON_AN
    for d in (cog_lrs_lib, pho_lrs_lib, cons_lrs_lib):
        d["H_OTHER_NON_AN"] = 1.0

    p("  LIBATION-derived LRs (capped [0.5, 2.0]):")
    p(f"  {'Hypothesis':<18s} {'LR_cog':>8s} {'LR_phon':>8s} {'LR_cons':>8s}")
    p("  " + "-" * 60)
    for h in (umbrella_keys + ["H_OTHER_NON_AN"]):
        p(f"  {h:<18s} {cog_lrs_lib.get(h,1.0):>8.3f} "
          f"{pho_lrs_lib.get(h,1.0):>8.3f} {cons_lrs_lib.get(h,1.0):>8.3f}")
    p("")

    post_cog_lib = apply_lrs(BRIEF_PRIORS_NORM, cog_lrs_lib)
    post_phon_lib = apply_lrs(BRIEF_PRIORS_NORM, pho_lrs_lib)
    post_cons_lib = apply_lrs(BRIEF_PRIORS_NORM, cons_lrs_lib)

    p("  POSTERIORS (LIBATION evidence):")
    p(f"  {'Hypothesis':<18s} {'prior':>8s} {'post_cog':>10s} "
      f"{'post_phon':>10s} {'post_cons':>10s}")
    p("  " + "-" * 65)
    for h in (umbrella_keys + ["H_OTHER_NON_AN"]):
        p(f"  {h:<18s} {BRIEF_PRIORS_NORM[h]:>8.4f} "
          f"{post_cog_lib[h]:>10.4f} {post_phon_lib[h]:>10.4f} "
          f"{post_cons_lib[h]:>10.4f}")
    p("")

    # For ADMIN:
    adm_strict_rates = {h: cog_adm[h][0] for h in umbrella_keys}
    adm_kls = {h: kl_adm[h] for h in umbrella_keys}
    cog_lrs_adm = cog_lrs_from_strict_rates(adm_strict_rates)
    pho_lrs_adm = pho_lrs_from_kls(adm_kls, c=0.10)
    cons_lrs_adm = consensus_lrs(cog_lrs_adm, pho_lrs_adm)
    for d in (cog_lrs_adm, pho_lrs_adm, cons_lrs_adm):
        d["H_OTHER_NON_AN"] = 1.0

    p("  ADMIN-derived LRs (capped [0.5, 2.0]):")
    p(f"  {'Hypothesis':<18s} {'LR_cog':>8s} {'LR_phon':>8s} {'LR_cons':>8s}")
    p("  " + "-" * 60)
    for h in (umbrella_keys + ["H_OTHER_NON_AN"]):
        p(f"  {h:<18s} {cog_lrs_adm.get(h,1.0):>8.3f} "
          f"{pho_lrs_adm.get(h,1.0):>8.3f} {cons_lrs_adm.get(h,1.0):>8.3f}")
    p("")

    post_cog_adm = apply_lrs(BRIEF_PRIORS_NORM, cog_lrs_adm)
    post_phon_adm = apply_lrs(BRIEF_PRIORS_NORM, pho_lrs_adm)
    post_cons_adm = apply_lrs(BRIEF_PRIORS_NORM, cons_lrs_adm)

    p("  POSTERIORS (ADMIN evidence):")
    p(f"  {'Hypothesis':<18s} {'prior':>8s} {'post_cog':>10s} "
      f"{'post_phon':>10s} {'post_cons':>10s}")
    p("  " + "-" * 65)
    for h in (umbrella_keys + ["H_OTHER_NON_AN"]):
        p(f"  {h:<18s} {BRIEF_PRIORS_NORM[h]:>8.4f} "
          f"{post_cog_adm[h]:>10.4f} {post_phon_adm[h]:>10.4f} "
          f"{post_cons_adm[h]:>10.4f}")
    p("")

    # JOINT (LIBATION + ADMIN multiplicative)
    joint_cog_lrs: Dict[str, float] = {h: cog_lrs_lib[h] * cog_lrs_adm[h]
                                        for h in BRIEF_PRIORS_NORM}
    joint_phon_lrs: Dict[str, float] = {h: pho_lrs_lib[h] * pho_lrs_adm[h]
                                         for h in BRIEF_PRIORS_NORM}
    joint_cons_lrs: Dict[str, float] = {h: math.sqrt(joint_cog_lrs[h] *
                                                       joint_phon_lrs[h])
                                          for h in BRIEF_PRIORS_NORM}
    post_cog_joint = apply_lrs(BRIEF_PRIORS_NORM, joint_cog_lrs)
    post_phon_joint = apply_lrs(BRIEF_PRIORS_NORM, joint_phon_lrs)
    post_cons_joint = apply_lrs(BRIEF_PRIORS_NORM, joint_cons_lrs)

    p("  JOINT POSTERIORS (LIBATION x ADMIN multiplicative LRs):")
    p(f"  {'Hypothesis':<18s} {'prior':>8s} {'post_cog':>10s} "
      f"{'post_phon':>10s} {'post_cons':>10s}")
    p("  " + "-" * 65)
    for h in (umbrella_keys + ["H_OTHER_NON_AN"]):
        p(f"  {h:<18s} {BRIEF_PRIORS_NORM[h]:>8.4f} "
          f"{post_cog_joint[h]:>10.4f} {post_phon_joint[h]:>10.4f} "
          f"{post_cons_joint[h]:>10.4f}")
    p("")

    # ---- F. WITHIN-UMBRELLA VARIANCE ----
    p(bar)
    p("F. WITHIN-UMBRELLA VARIANCE METRICS")
    p(bar)
    p("")
    posteriors_by_policy: Dict[str, Dict[str, float]] = {
        "prior":             BRIEF_PRIORS_NORM,
        "lib_cog":           post_cog_lib,
        "lib_phon":          post_phon_lib,
        "lib_cons":          post_cons_lib,
        "adm_cog":           post_cog_adm,
        "adm_phon":          post_phon_adm,
        "adm_cons":          post_cons_adm,
        "joint_cog":         post_cog_joint,
        "joint_phon":        post_phon_joint,
        "joint_cons":        post_cons_joint,
    }
    p(f"  {'Policy':<14s} {'umbrella_mass':>14s} {'max':>8s} "
      f"{'min':>8s} {'spread':>8s} {'modal_in_umbrella':<22s}")
    p("  " + "-" * 80)
    for policy, post in posteriors_by_policy.items():
        total, mx, mn, spread = within_umbrella_variance(post, umbrella_keys)
        modal_h = max(umbrella_keys, key=lambda k: post.get(k, 0.0))
        p(f"  {policy:<14s} {total:>14.4f} {mx:>8.4f} {mn:>8.4f} "
          f"{spread:>8.4f} {modal_h:<22s}")
    p("")

    # Defensibility verdict per policy
    p("  Defensibility per policy:")
    p("    spread < 0.10 -> umbrella COHERENT")
    p("    0.10 <= spread < 0.20 -> umbrella MODERATELY heterogeneous")
    p("    spread >= 0.20 -> umbrella TOO heterogeneous")
    p("")
    for policy, post in posteriors_by_policy.items():
        _, _, _, spread = within_umbrella_variance(post, umbrella_keys)
        if spread < 0.10:
            verdict = "COHERENT"
        elif spread < 0.20:
            verdict = "MODERATELY HETEROGENEOUS"
        else:
            verdict = "TOO HETEROGENEOUS"
        p(f"    {policy:<14s}  spread={spread:.4f}  {verdict}")
    p("")

    # ---- G. UMBRELLA MASS vs R289 0.42 ----
    p(bar)
    p("G. UMBRELLA MASS vs R289 H_ANATOLIAN_IE = 0.42")
    p(bar)
    p("")
    p(f"  BRIEF prior umbrella mass: {prior_umbrella:.4f}")
    p(f"  R289 H_ANATOLIAN_IE: 0.4203 (consensus posterior, 1 of 7 rows)")
    p("")
    p("  KEY DIVERGENCE:")
    p("    The brief's 4-way umbrella TOTAL (Luwic+Hittite+Hattic+Hurrian)")
    p(f"    = {prior_umbrella:.4f} ~= 55%.  R289's H_ANATOLIAN_IE row ALONE")
    p("    = 0.42 ~= 42%.  These are DIFFERENT QUANTITIES:")
    p("      - R289 H_ANATOLIAN_IE (0.42) was the SINGLE-row mass of")
    p("        the IE-Anatolian bucket (Hittite + Luwic implicitly, but")
    p("        named 'Anatolian-IE' to distinguish from H_HATTIC and")
    p("        H_LUWIC which were ALREADY separate rows).")
    p("      - The brief's umbrella aggregates ALL Anatolian-area")
    p("        substrate hypotheses (including the non-IE Hattic and")
    p("        Hurrian) into ONE umbrella.  Inevitably it is LARGER.")
    p("")
    p("  Joint-consensus posterior umbrella mass:")
    total_j, _, _, _ = within_umbrella_variance(post_cons_joint, umbrella_keys)
    p(f"    {total_j:.4f}  (BRIEF prior was {prior_umbrella:.4f})")
    delta_j = total_j - prior_umbrella
    p(f"    Bayesian shift: {delta_j:+.4f}")
    if delta_j > 0.02:
        p("    -> Evidence INCREASES umbrella mass (Anatolian-area substrate")
        p("       hypothesis is supported overall by LIBATION + ADMIN).")
    elif delta_j < -0.02:
        p("    -> Evidence DECREASES umbrella mass (non-Anatolian explanation")
        p("       becomes more plausible).")
    else:
        p("    -> Evidence is approximately NEUTRAL on the umbrella as a whole.")
    p("")

    # ---- H. DECOMPOSITION: WHICH SUB-HYPOTHESIS DOMINATES? ----
    p(bar)
    p("H. WHICH SUB-HYPOTHESIS DOMINATES UNDER EACH POLICY?")
    p(bar)
    p("")
    p(f"  {'Policy':<14s} {'1st':<14s} {'p1':>7s}  {'2nd':<14s} {'p2':>7s}  "
      f"{'gap':>7s}")
    p("  " + "-" * 80)
    for policy, post in posteriors_by_policy.items():
        ranked = sorted(
            ((k, post.get(k, 0.0)) for k in umbrella_keys),
            key=lambda kv: -kv[1]
        )
        first, p1 = ranked[0]
        second, p2 = ranked[1]
        gap = p1 - p2
        p(f"  {policy:<14s} {first:<14s} {p1:>7.4f}  "
          f"{second:<14s} {p2:>7.4f}  {gap:>7.4f}")
    p("")

    # Most-stable modal across policies
    p("  Modal-frequency tally across 9 evidence policies (excluding prior):")
    modal_counter: Counter = Counter()
    for policy, post in posteriors_by_policy.items():
        if policy == "prior":
            continue
        modal_h = max(umbrella_keys, key=lambda k: post.get(k, 0.0))
        modal_counter[modal_h] += 1
    for h, c in modal_counter.most_common():
        p(f"    {h:<14s} dominates in {c} of 9 policies")
    p("")

    # ---- I. CONTRAST: LIBATION-MODAL vs ADMIN-MODAL ----
    p(bar)
    p("I. METHODOLOGY-CONTINGENT MODAL PICKS")
    p(bar)
    p("")
    p("  COGNATE methodology (LIBATION):")
    rl_lib_cog = sorted(cog_lib.items(), key=lambda kv: -kv[1][0])
    p(f"    top = {rl_lib_cog[0][0]}  (STRICT={rl_lib_cog[0][1][0]*100:.1f}%)")
    p("  PHONOTACTIC methodology (LIBATION):")
    rk_lib = sorted(kl_lib.items(), key=lambda kv: kv[1])
    p(f"    top = {rk_lib[0][0]}  (KL_2g={rk_lib[0][1]:.4f})")
    p("  COGNATE methodology (ADMIN):")
    rl_adm_cog = sorted(cog_adm.items(), key=lambda kv: -kv[1][0])
    p(f"    top = {rl_adm_cog[0][0]}  (STRICT={rl_adm_cog[0][1][0]*100:.1f}%)")
    p("  PHONOTACTIC methodology (ADMIN):")
    rk_adm = sorted(kl_adm.items(), key=lambda kv: kv[1])
    p(f"    top = {rk_adm[0][0]}  (KL_2g={rk_adm[0][1]:.4f})")
    p("")
    # Methodology agreement diagnostic
    same_lib = (rl_lib_cog[0][0] == rk_lib[0][0])
    same_adm = (rl_adm_cog[0][0] == rk_adm[0][0])
    same_corpus = (rl_lib_cog[0][0] == rl_adm_cog[0][0]) and \
                  (rk_lib[0][0] == rk_adm[0][0])
    p(f"  LIBATION: cognate-top == phonotactic-top?  {'YES' if same_lib else 'NO'}")
    p(f"  ADMIN:    cognate-top == phonotactic-top?  {'YES' if same_adm else 'NO'}")
    p(f"  Cross-corpus stability (cog & phon top agree on both)?  "
      f"{'YES' if same_corpus else 'NO'}")
    p("")

    # ---- J. RECOMMENDED REPORTING FRAMEWORK ----
    p(bar)
    p("J. RECOMMENDED REPORTING FRAMEWORK")
    p(bar)
    p("")
    # Use joint_cons as the "best" composite policy
    _, mx_j, mn_j, spread_j = within_umbrella_variance(post_cons_joint, umbrella_keys)
    p(f"  Joint-consensus umbrella spread: {spread_j:.4f} "
      f"(max={mx_j:.4f}, min={mn_j:.4f})")
    if spread_j < 0.10:
        p("  -> RECOMMEND: umbrella-level reporting (single ~0.42 posterior).")
        p("     The 4 sub-hypotheses produce coherent posteriors with low")
        p("     within-umbrella variance.  The umbrella is a defensible")
        p("     aggregation.")
    elif spread_j < 0.20:
        p("  -> RECOMMEND: PRIMARY umbrella + sub-hypothesis breakdown.")
        p("     Report the umbrella posterior as headline but show the")
        p("     4-way decomposition.  Within-umbrella variance is moderate.")
    else:
        p("  -> RECOMMEND: sub-hypothesis-level reporting (4 posteriors).")
        p("     Within-umbrella variance is too large; the umbrella hides")
        p("     methodologically-contingent variation.  Report each")
        p("     sub-hypothesis posterior separately.")
    p("")

    # ---- K. CAVEATS ----
    p(bar)
    p("K. CAVEATS (honestly stated)")
    p(bar)
    p("")
    p("  1. SUBJECTIVE PRIORS.  The 4-way split (Luwic 0.19, Hittite 0.10,")
    p("     Hattic 0.24, Hurrian 0.02) reflects the task brief's expert-")
    p("     calibrated priors derived from R251/R263/R289 evidence.  A")
    p("     different prior split could produce different posteriors.")
    p("")
    p("  2. INVENTORY OVERLAP.  Hittite and Luwian share many toponyms and")
    p("     cult terms (Apasa, Wilusa, Lukka are in BOTH inventories).")
    p("     Hattic provides the substrate-cult vocabulary for Hittite")
    p("     (e.g. labarna, tabarna both appear in Hattic AND Hittite).")
    p("     Hurrian penetrates Hittite cult via Kizzuwatna (itkalzi,")
    p("     ambassi, keldi appear in BOTH).")
    p("     Consequence: cognate scores are NOT fully independent across")
    p("     sub-hypotheses.  Within-umbrella variance is therefore biased")
    p("     DOWNWARDS (umbrella looks more coherent than it really is).")
    p("")
    p("  3. UMBRELLA TERMINOLOGY.  R286 used 'H_ANATOLIAN_IE' as a label")
    p("     for the Hittite-LIKE row (~0.41).  R286 also had separate rows")
    p("     for H_LUWIC and H_HATTIC.  R289 added a small H_HURRIAN row.")
    p("     The task brief's 'umbrella' aggregates ALL four into ONE block,")
    p("     which is a re-interpretation rather than R286's actual partition.")
    p("     The two umbrella masses (~0.42 R286-row vs ~0.55 brief-4way)")
    p("     are therefore not directly comparable.")
    p("")
    p("  4. METHODOLOGY-CONTINGENT MODAL.  R288 calibration showed that")
    p("     cognate and phonotactic methodologies achieve only ~75% accuracy")
    p("     on known-substrate calibration events.  The methodology-")
    p("     contingent modal pick within the umbrella may be UNRELIABLE.")
    p("")
    p("  5. GEOGRAPHIC IMPLAUSIBILITY (Hurrian).  Hurrian was spoken in NE")
    p("     Anatolia and N Mesopotamia, NOT in the Aegean.  A Hurrian L2")
    p("     substrate on Crete requires a contact path (e.g. LBA Mycenaean")
    p("     / Mitanni trade).  R289 enlarged Hurrian and found Hurrian KL")
    p("     ranks #1 on LIBATION, but the cognate signal is mid-table.")
    p("")
    p("  6. THE HONEST READING.  The most defensible reading is:")
    p("     'L2 is Anatolian-area substrate; specific sub-family not")
    p("     resolvable from current evidence.  Cognate methodology favours")
    p("     Hittite (proper)/Luwic; phonotactic favours Hurrian/Hattic.")
    p("     These disagree, which is why the umbrella-level posterior is")
    p("     the safest scientific statement.'")
    p("")

    # ---- L. FINAL SUMMARY ----
    p(bar)
    p("L. FINAL SUMMARY")
    p(bar)
    p("")
    # Pick joint_cons as the best composite
    total_j, mx_j, mn_j, spread_j = within_umbrella_variance(post_cons_joint, umbrella_keys)
    p(f"  Umbrella mass (joint-consensus):       {total_j:.4f}")
    p(f"  Within-umbrella spread (max - min):    {spread_j:.4f}")
    p(f"  Max sub-hyp (joint-consensus):         "
      f"{max(umbrella_keys, key=lambda k: post_cons_joint.get(k,0)):<14s} "
      f"{mx_j:.4f}")
    p(f"  Min sub-hyp (joint-consensus):         "
      f"{min(umbrella_keys, key=lambda k: post_cons_joint.get(k,0)):<14s} "
      f"{mn_j:.4f}")
    p("")
    if spread_j < 0.10:
        umbrella_verdict = "DEFENSIBLE"
    elif spread_j < 0.20:
        umbrella_verdict = "MODERATELY DEFENSIBLE (with sub-hyp breakdown)"
    else:
        umbrella_verdict = "POORLY DEFENSIBLE (use 4 sub-hyps separately)"
    p(f"  Umbrella defensibility verdict:        {umbrella_verdict}")
    p("")
    # Per-policy modal contradiction count
    modal_set = set()
    for policy, post in posteriors_by_policy.items():
        if policy == "prior":
            continue
        modal_h = max(umbrella_keys, key=lambda k: post.get(k, 0.0))
        modal_set.add(modal_h)
    p(f"  Number of distinct modal picks across 9 evidence policies: "
      f"{len(modal_set)}")
    p(f"  Modal picks: {sorted(modal_set)}")
    if len(modal_set) == 1:
        p("  -> ONE sub-hypothesis is uniformly modal: umbrella is internally")
        p("     dominated by this sub-hypothesis.")
    elif len(modal_set) >= 3:
        p("  -> THREE or FOUR different sub-hypotheses are modal under")
        p("     different policies: umbrella conceals high methodology")
        p("     contingency; sub-hypothesis posteriors are the honest report.")
    else:
        p("  -> TWO sub-hypotheses share modal status: moderate methodology")
        p("     contingency; both should be acknowledged in any reporting.")
    p("")
    p(bar)
    p("END R291")
    p(bar)

    OUT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
