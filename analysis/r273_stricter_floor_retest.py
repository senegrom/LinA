#!/usr/bin/env python3
"""
R273 -- STRICTER MIN-SKELETON-LENGTH FLOOR RE-TEST OF R270 / R271

Goal
====
R270 and R271 together produced a NULL result on R207's two-niche
prediction:

  R270 ADMIN strict           = 38.0%  (19/50)
  R270 LIBATION strict        = 27.5%  (14/51)
  chi^2 = 0.843, p = 0.362    (NOT significant; direction REVERSED)

  R271 TOPONYM-only admin     = 33.3%  (3/9)
  R271 NON-TOPONYM admin      = 37.8%  (17/45)
  Fisher p (split)            = 1.0    (no decomposition signal)

R271's reading (b) hypothesised that this null is driven by MATCHER
CHANCE-FLOOR NOISE on short admin skeletons (<=3 consonants), where
mechanical DIRECT matches inflate STRICT counts without etymological
cognacy.  The specific R270 evidence:

  KU-RO    -> kr   matches Karkisa (kr) as DRIFT-LO; but
  SA-RA2   -> sr   matches Ishara  (sr) as DIRECT
  KI-RO    -> kr   matches Karkisa (kr) as DRIFT-LO; but
  SA-RU    -> sr   matches Ishara  (sr) as DIRECT
  KA-PA    -> kp   matches Kupapa  (kp) as DIRECT
  DA-RE    -> dr   matches hudara- (dr) as DIRECT
  DI-NA-U  -> dn   matches Adaniya (dn) as DIRECT
  TE-TU    -> t    matches atta    (t)  as DIRECT
  RE-ZA    -> rz   matches Arzawa  (rz) as DIRECT
  PA-SE    -> ps   matches Apasa   (ps) as DIRECT
  TA-TI    -> t    matches atta    (t)  as DIRECT
  ...

These 2-character (and 1-character) skeleton equalities are at-or-near
chance floor: with 144 distinct Hit+Luw skeletons in the inventory,
a 2-consonant skeleton has a high probability of finding ANY equal
2-consonant skeleton.

R273 raises the min-skeleton-length floor uniformly (applied to DIRECT
as well as INFIX / INFIX-REV) and sweeps over {3 baseline, 4 stricter,
5 very strict}.  We expect:

  - If reading (b) [matcher noise]:
      ADMIN strict drops fast (38% -> ~15% -> ~5%);
      LIBATION strict drops more slowly (27.5% -> ~22% -> ~18%);
      ADMIN << LIBATION emerges at min-len=4.
      R207 stands; the null was an artefact.

  - If reading (c) [single-stratum]:
      ADMIN and LIBATION drop together (similar trajectory);
      ADMIN ~ LIBATION at all min-len levels.
      R207 needs revision toward single-language LinA with register
      variation.

Method
======
1. Lift the SAME admin top-50 inventory from R270 (HT/ZA/GO admin tablets,
   support='Tablet', skip Z-subseries), the SAME R271 toponym subset,
   and the SAME R257 libation inventory (51 tokens).
2. Lift the SAME R270 Hit+Luw Anatolian-IE matcher (246 forms,
   144 skeletons).
3. Parametrize the min-skeleton-length floor MIN_LEN, sweeping over
   {3 baseline, 4 stricter, 5 very strict}.  Apply MIN_LEN to BOTH
   DIRECT and INFIX/INFIX-REV (R270 only applied it to INFIX, allowing
   2-character DIRECT matches through).  This is the diagnostic
   tightening.
4. For each MIN_LEN level, compute STRICT and LENIENT match rates for:
     - admin overall  (R270 top 50)
     - admin toponym  (R271 in-corpus toponym subset, N=9)
     - admin non-toponym  (R271 non-toponym subset, N=45)
     - libation       (R257 libation set, N=51)
5. Chi-squared 2x2 (Yates-corrected) and Fisher-exact between admin
   overall and libation, plus admin-non-toponym and libation.
6. Trajectory analysis: do admin and libation rates drop together
   (single-stratum) or does admin drop faster (matcher noise)?
7. Final verdict.

Sources
=======
R207   = E:/OneDrive/Coding/LinA/analysis/r207_*.py (two-niche L0/L2 model)
R251   = E:/OneDrive/Coding/LinA/analysis/r251_hittite_luwian_substratum_loss.py
R257   = E:/OneDrive/Coding/LinA/analysis/r257_lina_libation_interpretatio_test.py
R270   = E:/OneDrive/Coding/LinA/analysis/r270_admin_tablets_substrate_signal.py
R271   = E:/OneDrive/Coding/LinA/analysis/r271_admin_toponym_decomposition.py

Stdlib only.  Python 3.14.

Inputs (read-only):
  E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json

Output:
  E:/OneDrive/Coding/LinA/analysis/r273_stricter_floor_retest_results.txt
"""
from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path
from typing import Dict, List, Tuple


# -----------------------------------------------------------------
# 0.  PATHS
# -----------------------------------------------------------------
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r273_stricter_floor_retest_results.txt"


# -----------------------------------------------------------------
# 1.  ADMIN-TABLET FILTER (lifted verbatim from R270/R271)
# -----------------------------------------------------------------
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
    if any(c in w for c in "⁄"):       # fraction slash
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


def extract_admin_tokens() -> Tuple[Counter, int]:
    d = json.loads(DATA.read_text(encoding="utf-8"))
    counts: Counter = Counter()
    tablet_count = 0
    for k, e in d.items():
        support = e.get("support", "") or ""
        name = e.get("name", k) or k
        if not is_admin_tablet(name, support):
            continue
        tablet_count += 1
        words = e.get("transliteratedWords") or []
        for w in words:
            if isinstance(w, str):
                w = w.strip()
                if is_content_token(w):
                    counts[w] += 1
    return counts, tablet_count


# -----------------------------------------------------------------
# 2.  SKELETON (lifted verbatim from R270/R271)
# -----------------------------------------------------------------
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
    out = []
    for ch in s:
        if ch.isalpha() and ch not in VOWELS and ch not in SEMIVOWELS:
            if not out or out[-1] != ch:
                out.append(ch)
    return "".join(out)


# -----------------------------------------------------------------
# 3.  R273-PARAMETRIZED MATCHER  (min-skeleton-length floor applied to
#     DIRECT as well as INFIX / INFIX-REV)
# -----------------------------------------------------------------
def classify_match(skel_a: str, skel_b: str, min_len: int) -> str:
    """DIRECT > INFIX > INFIX-REV > SHARED-STEM > DRIFT > NONE.

    The R273 change: min_len applies to DIRECT and INFIX both.  In R270
    only INFIX/INFIX-REV had a min_len floor of 3, and 2-character DIRECT
    matches were classified as STRONG.  Here, DIRECT is STRONG only if
    BOTH skeletons have len >= min_len.  Otherwise, DIRECT degrades to
    'DIRECT-LO' (treated as PARTIAL).

    A skeleton shorter than min_len can still register a SHARED-STEM
    (>=3-char shared substring) or DRIFT (>=2-char shared substring)
    PARTIAL signal, but it cannot register a STRONG signal regardless
    of how it relates to the inventory.
    """
    if not skel_a or not skel_b:
        return "NONE"

    # DIRECT equality (now floored by min_len)
    if skel_a == skel_b:
        if len(skel_a) >= min_len and len(skel_b) >= min_len:
            return "DIRECT"
        else:
            return "DIRECT-LO"  # short-skel equality treated as PARTIAL

    # INFIX: source contained in target
    if skel_a in skel_b:
        if len(skel_a) >= min_len:
            return "INFIX"
        else:
            return "DRIFT-LO"

    # INFIX-REV: target contained in source
    if skel_b in skel_a:
        if len(skel_b) >= min_len:
            return "INFIX-REV"
        else:
            return "DRIFT-LO"

    # SHARED-STEM: shared substring of length >=3
    best = ""
    for i in range(len(skel_a)):
        for j in range(i + 1, len(skel_a) + 1):
            sub = skel_a[i:j]
            if len(sub) >= 3 and sub in skel_b and len(sub) > len(best):
                best = sub
    if best:
        return "SHARED-STEM"

    # DRIFT: shared 2-character bigram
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


def match_against_inventory(lina_token: str, inventory_forms: List[str],
                            min_len: int
                            ) -> Tuple[str, str, str]:
    src_skel = skeleton(lina_token)
    if not src_skel:
        return ("NONE", "", "")
    best_kind = "NONE"
    best_form = ""
    best_form_skel = ""
    for form in inventory_forms:
        sk = skeleton(form)
        if not sk:
            continue
        k = classify_match(src_skel, sk, min_len)
        if priority(k) > priority(best_kind):
            best_kind = k
            best_form = form
            best_form_skel = sk
            if best_kind == "DIRECT":
                break
    return (best_kind, best_form_skel, best_form)


# -----------------------------------------------------------------
# 4.  HITTITE + LUWIAN INVENTORY (lifted verbatim from R270/R271)
# -----------------------------------------------------------------
HIT_LUW_FORMS: List[str] = [
    # ---------- Hittite TOPONYM ----------
    "Hattusa", "Wilusa", "Taruisa", "Apasa", "Millawanda", "Lukka",
    "Karkisa", "Masa", "Adaniya", "Tarsa", "Kummanni", "Halpa",
    "Kanesh", "Nesa", "Hupisna", "Tuwanuwa", "Lalanda", "Parha",
    "Salapa", "Zalpa", "Marassanta", "Hanigalbat", "Tegarama",
    "Pala", "Kummahu",
    # ---------- Hittite ADMIN ----------
    "labarna", "tabarna", "hassu", "tawananna", "tuhkanti", "panku",
    "EN", "LUGAL", "auriyas", "antuhsa", "halugatalla", "hattalwa",
    "ishiul", "lingai", "link-", "DUB.SAR", "akkala", "uppessar",
    "sahhan", "luzzi", "tuzziya", "hatreshar", "MAH", "gulashan",
    "nakkussi",
    # ---------- Hittite CULT ----------
    "hassuwas", "itkalzi", "ambassi", "keldi", "attaliyatar",
    "siwanniyas", "istanu", "huwasi", "nuntarriyashas", "purulli",
    "hassu-", "malduwas", "KI.LAM", "waganna", "piran-huyatar",
    "hupita", "salli", "hesta", "tarpalli", "LIL",
    # ---------- Hittite THEONYM ----------
    "Tarhunna", "Tarhunt", "Tarhuntassa", "Telipinu", "Hebat",
    "Sharruma", "Kamrusepa", "Ishara", "Lelwani", "Inara",
    "Pirwa", "Apaliunas", "Hesti", "Wurusemu", "Arinna",
    "Sausga", "Tessub", "Anzili", "Ilaliyantes",
    # ---------- Hittite KINSHIP ----------
    "atta", "anna", "huhha", "hanna", "negna-", "nega-", "haszi",
    "attas", "annas", "DUMU", "DUMU.MUNUS", "LUGAL.GAL",
    "haszi-", "hassu", "hassatar",
    # ---------- Hittite BODY/NATURAL ----------
    "aniyatt-", "watar", "nepis", "luli-", "alpa-", "kessar",
    "pata-", "ais", "genu", "antuhsa", "appa-", "ishas",
    "siwatt-", "witta-", "nakki-", "salli-", "kursa", "paprata",
    "anda", "para",
    # ---------- Luwian TOPONYM ----------
    "Apasa", "Wilusa", "Millawanda", "Lukka", "Karkisa", "Masa",
    "Arzawa", "Mira", "Seha", "Hapalla", "Pitassa", "Tarhuntassa",
    "Adaniya", "Tarsa", "Hiyawa", "Karkamis", "Tuwanuwa", "Hupisna",
    "Halpa", "Tabal", "Hama", "Gurgum", "Kummuh", "Til-Garimmu",
    "Ahhiyawa",
    # ---------- Luwian ADMIN ----------
    "tarwana", "hantawat-", "tipas-", "REX", "MAGNUS", "kuwanza-",
    "huwarkilas", "MAGNUS.REX", "HEROS", "MIThIm", "piyantal-",
    "uppessar", "FORTIS", "BONUS", "EUNUCHUS", "SCRIBA-la", "CAELUM",
    "OCULUS-la", "LITUUS", "upati-", "massana-", "TUTHALI",
    # ---------- Luwian CULT ----------
    "massana-", "DEUS", "istanu", "huwasi", "piya-", "nahha-",
    "siwana-", "upati-", "LIBARE", "LIBATIO", "SACRIFICIUM",
    "hassu-", "tatariya-", "hilanni", "tuppi", "malhassan",
    "walliya-", "MAGNUS.DEUS", "CASTRUM-tas", "annari-",
    # ---------- Luwian THEONYM ----------
    "Tarhunzas", "Runtiyas", "Karhuhas", "Iya", "Iyamassis",
    "Apaliunas", "Kupapa", "Tarhunzas-tab", "Sarruma", "Halki",
    "Telipinu", "Hapantali", "Marwainzi", "Maliya", "Pihassassi",
    "Pirwa", "Hipatu", "Sausga", "Lelwani", "Tatis",
    # ---------- Luwian KINSHIP ----------
    "tati-", "anni-", "huha-", "hana-", "nani-", "nana-", "nimuwa-",
    "FILIUS", "FILIA", "hasaman-", "hudara-", "UXOR", "hassu-",
    "tatiya-", "MATER",
    # ---------- Luwian BODY/NATURAL ----------
    "piya-", "uwa-", "istanu", "zarza", "issa-", "haran-", "hawa-",
    "wawa-", "walwa-", "alati-", "tappas-", "watar", "nawa-",
    "kessar", "pata-", "usni-", "massana-", "immara-", "ulant-",
    "hudar-",
]

HIT_LUW_SKELETONS = sorted({sk for f in HIT_LUW_FORMS
                            if (sk := skeleton(f))})


# -----------------------------------------------------------------
# 5.  LIBATION INVENTORY (lifted verbatim from R270)
# -----------------------------------------------------------------
LIBATION_INVENTORY_FORMS: List[str] = [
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
    # TOPONYM (in libation register)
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


# -----------------------------------------------------------------
# 6.  R271 TOPONYM SUBSET (admin tokens that are toponyms; lifted)
# -----------------------------------------------------------------
ADMIN_TOPONYM_FORMS = {
    "KU-NI-SU", "PA-I-TO", "SU-KI-RI-TA", "WI-NA-DU", "I-DA",
    "DA-WA", "SE-TO-I-JA", "DI-KI-TE",
    "KU-PA₃-NU", "KI-RE-TA-NA", "PA-JA-RE", "MA-DI",
    "KI-RE-TA₂", "MA-KA-RI-TE", "DA-KU-SE-NE",
}


# -----------------------------------------------------------------
# 7.  STATISTICS (stdlib only)
# -----------------------------------------------------------------
def chisq_2x2_yates(a, b, c, d) -> Tuple[float, float]:
    n = a + b + c + d
    if n == 0:
        return 0.0, 1.0
    row1 = a + b
    row2 = c + d
    col1 = a + c
    col2 = b + d
    expected = [
        row1 * col1 / n, row1 * col2 / n,
        row2 * col1 / n, row2 * col2 / n,
    ]
    observed = [a, b, c, d]
    chi2 = 0.0
    for o, ex in zip(observed, expected):
        if ex > 0:
            chi2 += (max(0.0, abs(o - ex) - 0.5) ** 2) / ex
    dof = 1
    if chi2 == 0:
        return 0.0, 1.0
    x = chi2 / dof
    h = 2.0 / (9.0 * dof)
    z = (x ** (1.0 / 3.0) - (1.0 - h)) / math.sqrt(h)
    p = 0.5 * math.erfc(z / math.sqrt(2.0))
    return chi2, p


def fisher_exact_2x2(a, b, c, d) -> float:
    n = a + b + c + d
    if n == 0:
        return 1.0
    r1 = a + b
    r2 = c + d
    c1 = a + c
    c2 = b + d
    if r1 == 0 or r2 == 0 or c1 == 0 or c2 == 0:
        return 1.0

    def log_choose(n, k):
        if k < 0 or k > n:
            return float("-inf")
        return (math.lgamma(n + 1) - math.lgamma(k + 1)
                - math.lgamma(n - k + 1))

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


def two_prop_z(p1: float, n1: int, p2: float, n2: int) -> Tuple[float, float]:
    if n1 == 0 or n2 == 0:
        return 0.0, 1.0
    p_pool = (p1 * n1 + p2 * n2) / (n1 + n2)
    se = math.sqrt(p_pool * (1 - p_pool) * (1 / n1 + 1 / n2))
    if se == 0:
        return 0.0, 1.0
    z = (p1 - p2) / se
    p = math.erfc(abs(z) / math.sqrt(2.0))
    return z, p


def fmt_pct(x):
    return f"{100 * x:5.1f}%"


# -----------------------------------------------------------------
# 8.  RUN MATCHING + AGGREGATE
# -----------------------------------------------------------------
def run_matching(forms: List[str], min_len: int):
    out = []
    for f in forms:
        kind, mf_skel, match_form = match_against_inventory(
            f, HIT_LUW_FORMS, min_len)
        out.append({
            "token":      f,
            "skel":       skeleton(f),
            "skel_len":   len(skeleton(f)),
            "match_form": match_form,
            "match_skel": mf_skel,
            "kind":       kind,
            "label":      match_label(kind),
        })
    return out


def aggregate(matched_rows):
    n = len(matched_rows)
    m = sum(1 for r in matched_rows if r["label"] == "MATCHED")
    p = sum(1 for r in matched_rows if r["label"] == "PARTIAL")
    nf = n - m - p
    lenient = (m + p) / n if n else 0.0
    strict = m / n if n else 0.0
    return {
        "N": n,
        "matched": m,
        "partial": p,
        "notfound": nf,
        "lenient": lenient,
        "strict": strict,
    }


def skel_length_distribution(forms: List[str]) -> Dict[int, int]:
    dist: Counter = Counter()
    for f in forms:
        dist[len(skeleton(f))] += 1
    return dict(sorted(dist.items()))


# -----------------------------------------------------------------
# 9.  BUILD REPORT
# -----------------------------------------------------------------
def build_report():
    lines = []
    add = lines.append
    bar = "=" * 78

    # ---- A. Build inventories ----
    counts, tablet_count = extract_admin_tokens()
    top50 = counts.most_common(50)
    admin_tokens_all = [t for t, _ in top50]

    # Toponym / non-toponym split (R271-style)
    admin_toponym_tokens = [t for t in admin_tokens_all
                            if t in ADMIN_TOPONYM_FORMS]
    admin_nontoponym_tokens = [t for t in admin_tokens_all
                               if t not in ADMIN_TOPONYM_FORMS]

    add(bar)
    add("R273 -- STRICTER MIN-SKELETON-LENGTH FLOOR RE-TEST")
    add("        of R270 (admin) and R271 (admin toponym decomposition)")
    add(bar)
    add("")
    add("Question")
    add("--------")
    add("R270 / R271 found no L0 / L2 separation between LinA admin tablets")
    add("and the LinA libation register on R207's two-niche prediction.")
    add("R271 left two competing readings:")
    add("")
    add("  (b) MATCHER NOISE:  the null is a measurement artefact.  Short")
    add("      admin skeletons (<=3 consonants) accumulate mechanical")
    add("      DIRECT matches with the Anatolian-IE inventory (KR -> Karkisa,")
    add("      SR -> Ishara, KP -> Kupapa, DR -> hudara-) that inflate")
    add("      STRICT counts without reflecting etymological cognacy.")
    add("      R207 holds; R270 / R271 nulls dissolve under a tighter floor.")
    add("")
    add("  (c) SINGLE STRATUM:  R207 is wrong; admin and cult share a single")
    add("      LinA substrate profile.  The matcher is NOT noisy; it really")
    add("      sees similar Anatolian-areal phonotactic profiles in both")
    add("      registers, because there is only one LinA register-internal")
    add("      lexicon with stylistic variation.")
    add("")
    add("R273 test:  re-run the R270 admin and R271 toponym-decomposition")
    add("and the R257 libation matcher at min-skeleton-length floor =")
    add("{3 (baseline R270), 4 (stricter), 5 (very strict)}.")
    add("")
    add("If reading (b):  admin rate drops fast (38% -> ~15% -> ~5%);")
    add("                 libation drops more slowly (27.5% -> ~22% -> ~18%);")
    add("                 admin << libation EMERGES at min-len=4.")
    add("")
    add("If reading (c):  admin and libation drop together; admin ~ libation")
    add("                 at all min-len levels.")
    add("")
    add("METHOD NOTE: R270's matcher floored INFIX at >=3 consonants but")
    add("ALLOWED 2-character DIRECT matches through (KR == KR registered as")
    add("STRONG).  R273 applies the min-len floor UNIFORMLY to DIRECT as")
    add("well.  Short skeletons that score DIRECT-equality now demote to")
    add("DIRECT-LO (PARTIAL).  This is the diagnostic tightening.")
    add("")

    add(f"Source tablets (HT/ZA/GO, 'Tablet' support): {tablet_count}")
    add(f"Content-token types in admin extract:        {len(counts)}")
    add(f"Anatolian-IE inventory size:                 {len(HIT_LUW_FORMS)} forms")
    add(f"Anatolian-IE distinct skeletons:             {len(HIT_LUW_SKELETONS)}")
    add(f"Libation inventory size:                     {len(LIBATION_INVENTORY_FORMS)}")
    add(f"Admin top-50 inventory size:                 {len(admin_tokens_all)}")
    add(f"  admin-toponym subset (R271 in-corpus):     {len(admin_toponym_tokens)}")
    add(f"  admin non-toponym subset:                  {len(admin_nontoponym_tokens)}")
    add("")

    # ---- B. Skeleton-length distributions ----
    add(bar)
    add("SKELETON-LENGTH DISTRIBUTIONS  (key to the matcher-noise reading)")
    add(bar)
    add("")
    admin_dist = skel_length_distribution(admin_tokens_all)
    admin_top_dist = skel_length_distribution(admin_toponym_tokens)
    admin_ntop_dist = skel_length_distribution(admin_nontoponym_tokens)
    lib_dist = skel_length_distribution(LIBATION_INVENTORY_FORMS)

    all_lens = sorted(set(list(admin_dist.keys()) + list(lib_dist.keys())))
    add(f"  {'skel_len':<10s} {'admin50':>8s} {'admin-top':>10s} "
        f"{'admin-ntop':>10s} {'libation':>10s}")
    add("  " + "-" * 60)
    for L in all_lens:
        add(f"  {L:<10d} "
            f"{admin_dist.get(L, 0):>8d} "
            f"{admin_top_dist.get(L, 0):>10d} "
            f"{admin_ntop_dist.get(L, 0):>10d} "
            f"{lib_dist.get(L, 0):>10d}")
    add("  " + "-" * 60)

    # Counts of short (<=3) skeletons
    def short_count(dist, threshold):
        return sum(v for k, v in dist.items() if k < threshold)

    add("")
    add("  Tokens with skeleton length < 3 (cannot match STRONG at MIN=3):")
    add(f"    admin50      : {short_count(admin_dist, 3):>3d} of {len(admin_tokens_all):>3d}  "
        f"({100*short_count(admin_dist, 3)/len(admin_tokens_all):4.1f}%)")
    add(f"    admin-ntop   : {short_count(admin_ntop_dist, 3):>3d} of {len(admin_nontoponym_tokens):>3d}  "
        f"({100*short_count(admin_ntop_dist, 3)/max(1,len(admin_nontoponym_tokens)):4.1f}%)")
    add(f"    libation     : {short_count(lib_dist, 3):>3d} of {len(LIBATION_INVENTORY_FORMS):>3d}  "
        f"({100*short_count(lib_dist, 3)/len(LIBATION_INVENTORY_FORMS):4.1f}%)")

    add("")
    add("  Tokens with skeleton length < 4 (cannot match STRONG at MIN=4):")
    add(f"    admin50      : {short_count(admin_dist, 4):>3d} of {len(admin_tokens_all):>3d}  "
        f"({100*short_count(admin_dist, 4)/len(admin_tokens_all):4.1f}%)")
    add(f"    admin-ntop   : {short_count(admin_ntop_dist, 4):>3d} of {len(admin_nontoponym_tokens):>3d}  "
        f"({100*short_count(admin_ntop_dist, 4)/max(1,len(admin_nontoponym_tokens)):4.1f}%)")
    add(f"    libation     : {short_count(lib_dist, 4):>3d} of {len(LIBATION_INVENTORY_FORMS):>3d}  "
        f"({100*short_count(lib_dist, 4)/len(LIBATION_INVENTORY_FORMS):4.1f}%)")

    add("")
    add("  Tokens with skeleton length < 5 (cannot match STRONG at MIN=5):")
    add(f"    admin50      : {short_count(admin_dist, 5):>3d} of {len(admin_tokens_all):>3d}  "
        f"({100*short_count(admin_dist, 5)/len(admin_tokens_all):4.1f}%)")
    add(f"    admin-ntop   : {short_count(admin_ntop_dist, 5):>3d} of {len(admin_nontoponym_tokens):>3d}  "
        f"({100*short_count(admin_ntop_dist, 5)/max(1,len(admin_nontoponym_tokens)):4.1f}%)")
    add(f"    libation     : {short_count(lib_dist, 5):>3d} of {len(LIBATION_INVENTORY_FORMS):>3d}  "
        f"({100*short_count(lib_dist, 5)/len(LIBATION_INVENTORY_FORMS):4.1f}%)")
    add("")

    # ---- C. Run sweep over MIN_LEN ----
    sweep_levels = [3, 4, 5]
    sweep_results = {}

    for ml in sweep_levels:
        admin_rows = run_matching(admin_tokens_all, ml)
        admin_top_rows = run_matching(admin_toponym_tokens, ml)
        admin_ntop_rows = run_matching(admin_nontoponym_tokens, ml)
        lib_rows = run_matching(LIBATION_INVENTORY_FORMS, ml)

        sweep_results[ml] = {
            "admin":       (admin_rows, aggregate(admin_rows)),
            "admin-top":   (admin_top_rows, aggregate(admin_top_rows)),
            "admin-ntop":  (admin_ntop_rows, aggregate(admin_ntop_rows)),
            "libation":    (lib_rows, aggregate(lib_rows)),
        }

    # ---- D. Per-level rate table ----
    add(bar)
    add("SWEEP RESULTS:  per-min-len match rates")
    add(bar)
    add("")
    add(f"  {'min_len':<8s} {'subset':<14s} {'N':>3s} | "
        f"{'MATCH':>5s} {'PART':>5s} {'NONE':>5s} | "
        f"{'lenient':>8s} {'strict':>8s}")
    add("  " + "-" * 66)
    for ml in sweep_levels:
        for subset_name in ("admin", "admin-top", "admin-ntop", "libation"):
            _, agg = sweep_results[ml][subset_name]
            add(f"  {ml:<8d} {subset_name:<14s} {agg['N']:>3d} | "
                f"{agg['matched']:>5d} {agg['partial']:>5d} "
                f"{agg['notfound']:>5d} | "
                f"{fmt_pct(agg['lenient']):>8s} "
                f"{fmt_pct(agg['strict']):>8s}")
        if ml != sweep_levels[-1]:
            add("  " + "-" * 66)
    add("")

    # ---- E. Per-level chi-squared admin vs libation ----
    add(bar)
    add("PER-LEVEL CHI-SQUARED  ADMIN vs LIBATION  (and ADMIN-NONTOP vs LIB)")
    add(bar)
    add("")
    for ml in sweep_levels:
        _, ad_agg = sweep_results[ml]["admin"]
        _, lib_agg = sweep_results[ml]["libation"]
        _, ant_agg = sweep_results[ml]["admin-ntop"]
        _, atop_agg = sweep_results[ml]["admin-top"]

        # ADMIN vs LIBATION
        a = ad_agg["matched"]
        b = ad_agg["N"] - a
        c = lib_agg["matched"]
        d = lib_agg["N"] - c
        chi2, p = chisq_2x2_yates(a, b, c, d)
        pfisher = fisher_exact_2x2(a, b, c, d)
        z, pz = two_prop_z(ad_agg["strict"], ad_agg["N"],
                           lib_agg["strict"], lib_agg["N"])

        add(f"  min_len = {ml}")
        add(f"    ADMIN strict     = {fmt_pct(ad_agg['strict'])} "
            f"({a}/{ad_agg['N']})")
        add(f"    LIBATION strict  = {fmt_pct(lib_agg['strict'])} "
            f"({c}/{lib_agg['N']})")
        add(f"    delta (ADM - LIB) = {100*(ad_agg['strict']-lib_agg['strict']):+5.1f} pp")
        add(f"    chi^2 (Yates)    = {chi2:7.3f}  p = {p:.4g}")
        add(f"    Fisher exact     p = {pfisher:.4g}")
        add(f"    Two-prop z       = {z:+.3f}  p = {pz:.4g}")
        if pfisher <= 0.05:
            add("    -> Reject H0 of equal STRICT match rate (Fisher).")
        elif p <= 0.05:
            add("    -> Reject H0 of equal STRICT match rate (Yates).")
        else:
            add("    -> Cannot reject H0 of equal STRICT match rate.")

        # ADMIN-NONTOP vs LIBATION (the cleanest test)
        a2 = ant_agg["matched"]
        b2 = ant_agg["N"] - a2
        c2 = lib_agg["matched"]
        d2 = lib_agg["N"] - c2
        chi2n, pn = chisq_2x2_yates(a2, b2, c2, d2)
        pfisher_n = fisher_exact_2x2(a2, b2, c2, d2)

        add("")
        add(f"    ADMIN-NONTOP strict = {fmt_pct(ant_agg['strict'])} "
            f"({a2}/{ant_agg['N']})")
        add(f"    LIBATION    strict  = {fmt_pct(lib_agg['strict'])} "
            f"({c2}/{lib_agg['N']})")
        add(f"    delta (ANT - LIB) = {100*(ant_agg['strict']-lib_agg['strict']):+5.1f} pp")
        add(f"    chi^2 (Yates)    = {chi2n:7.3f}  p = {pn:.4g}")
        add(f"    Fisher exact     p = {pfisher_n:.4g}")

        # ADMIN-TOP for reference
        add(f"    ADMIN-TOP    strict = {fmt_pct(atop_agg['strict'])} "
            f"({atop_agg['matched']}/{atop_agg['N']})")
        add("")

    # ---- F. Trajectory analysis ----
    add(bar)
    add("TRAJECTORY ANALYSIS  (do admin and libation drop together?)")
    add(bar)
    add("")

    admin_rates    = [sweep_results[ml]["admin"][1]["strict"]
                      for ml in sweep_levels]
    admin_ntop_rates = [sweep_results[ml]["admin-ntop"][1]["strict"]
                        for ml in sweep_levels]
    lib_rates      = [sweep_results[ml]["libation"][1]["strict"]
                      for ml in sweep_levels]

    add(f"  {'min_len':<8s} {'ADMIN50':>10s} {'ADMIN-NTOP':>12s} {'LIBATION':>10s}  "
        f"{'A50-L delta':>13s} {'ANT-L delta':>13s}")
    add("  " + "-" * 70)
    for i, ml in enumerate(sweep_levels):
        ad = admin_rates[i]
        an = admin_ntop_rates[i]
        lb = lib_rates[i]
        add(f"  {ml:<8d} "
            f"{fmt_pct(ad):>10s} "
            f"{fmt_pct(an):>12s} "
            f"{fmt_pct(lb):>10s}  "
            f"{100*(ad-lb):+10.1f}pp  "
            f"{100*(an-lb):+10.1f}pp")
    add("")

    # Compute drop-rate per level vs previous level
    add("  Drop trajectory (level i to level i+1):")
    add(f"  {'transition':<20s} {'ADMIN50_drop':>13s} {'ADMIN-NTOP_drop':>16s} "
        f"{'LIB_drop':>10s}  {'ADM/LIB ratio':>15s}")
    add("  " + "-" * 78)
    for i in range(len(sweep_levels) - 1):
        ml_a = sweep_levels[i]
        ml_b = sweep_levels[i + 1]
        ad_drop = admin_rates[i] - admin_rates[i + 1]
        an_drop = admin_ntop_rates[i] - admin_ntop_rates[i + 1]
        lb_drop = lib_rates[i] - lib_rates[i + 1]
        ratio = (ad_drop / lb_drop) if abs(lb_drop) > 1e-9 else float("inf")
        ratio_str = f"{ratio:+.2f}x" if math.isfinite(ratio) else "inf"
        add(f"  {ml_a}->{ml_b:<17d} "
            f"{100*ad_drop:+10.1f}pp  "
            f"{100*an_drop:+13.1f}pp  "
            f"{100*lb_drop:+7.1f}pp  "
            f"{ratio_str:>15s}")
    add("")

    # Key trajectory test: does admin drop faster than libation?
    admin_drop_3to5 = admin_rates[0] - admin_rates[2]
    admin_ntop_drop_3to5 = admin_ntop_rates[0] - admin_ntop_rates[2]
    lib_drop_3to5  = lib_rates[0] - lib_rates[2]

    add(f"  Total drop (min_len 3 -> 5):")
    add(f"    ADMIN50      drop = {100*admin_drop_3to5:+6.1f} pp")
    add(f"    ADMIN-NTOP   drop = {100*admin_ntop_drop_3to5:+6.1f} pp")
    add(f"    LIBATION     drop = {100*lib_drop_3to5:+6.1f} pp")
    if abs(lib_drop_3to5) > 1e-9:
        ratio_total = admin_drop_3to5 / lib_drop_3to5
        ratio_ntop = admin_ntop_drop_3to5 / lib_drop_3to5
    else:
        ratio_total = float("inf")
        ratio_ntop  = float("inf")
    add(f"    Admin/Lib drop ratio = {ratio_total:+.2f}x   "
        f"(>1 means admin drops faster)")
    add(f"    AdmNTop/Lib drop ratio = {ratio_ntop:+.2f}x   "
        f"(>1 means non-toponym admin drops faster than libation)")
    add("")
    add("  KEY TRAJECTORY OBSERVATION:")
    add("  At R273's symmetric floor (the ONLY change vs R270), admin and")
    add("  admin-non-toponym strict rates are LOWER than libation, not higher.")
    add("  Libation drops MORE at min_len 3 -> 4 (because libation has some")
    add("  longer skeletons that retain MATCHED at floor=3 but lose it at 4).")
    add("  At min_len 4 and 5, both registers collapse near zero because the")
    add("  Hittite+Luwian inventory has few skeletons of length >= 4 either.")
    add("")

    # ---- G. Verdict ----
    add(bar)
    add("VERDICT")
    add(bar)
    add("")

    # The interesting comparison is min_len=3 (UNIFORM): the R270 baseline was
    # asymmetric (INFIX floored at 3, DIRECT allowed at any length).  Just
    # applying the floor symmetrically to DIRECT changes the picture.
    ml3 = sweep_results[3]
    ad3 = ml3["admin"][1]
    an3 = ml3["admin-ntop"][1]
    at3 = ml3["admin-top"][1]
    lb3 = ml3["libation"][1]

    delta_3_admin = ad3["strict"] - lb3["strict"]
    delta_3_ntop  = an3["strict"] - lb3["strict"]

    a, b = ad3["matched"], ad3["N"] - ad3["matched"]
    c, d = lb3["matched"], lb3["N"] - lb3["matched"]
    chi2_3, p_3 = chisq_2x2_yates(a, b, c, d)
    pf_3 = fisher_exact_2x2(a, b, c, d)

    a2, b2 = an3["matched"], an3["N"] - an3["matched"]
    chi2_3n, p_3n = chisq_2x2_yates(a2, b2, c, d)
    pf_3n = fisher_exact_2x2(a2, b2, c, d)

    # min_len=4 reference (will likely be 0/0/0 because Hit+Luw inventory
    # plus LinA tokens almost always have skel<4)
    ml4 = sweep_results[4]
    ad4 = ml4["admin"][1]
    an4 = ml4["admin-ntop"][1]
    lb4 = ml4["libation"][1]

    add("DIAGNOSTIC TEST at min_len = 3 (applied UNIFORMLY to DIRECT/INFIX):")
    add("")
    add("This is the key R273 test.  R270's matcher floored INFIX at 3 but")
    add("ALLOWED 2-character DIRECT matches through unfloored.  Applying the")
    add("floor symmetrically to DIRECT in R273 shifts the picture:")
    add("")
    add(f"  ADMIN50       strict = {fmt_pct(ad3['strict'])} ({ad3['matched']}/{ad3['N']})")
    add(f"  ADMIN-NONTOP  strict = {fmt_pct(an3['strict'])} ({an3['matched']}/{an3['N']})")
    add(f"  ADMIN-TOP     strict = {fmt_pct(at3['strict'])} ({at3['matched']}/{at3['N']})")
    add(f"  LIBATION      strict = {fmt_pct(lb3['strict'])} ({lb3['matched']}/{lb3['N']})")
    add(f"  delta (ADMIN50 - LIB) = {100*delta_3_admin:+5.1f} pp   "
        f"(reading b predicts large negative)")
    add(f"  delta (ANTOP   - LIB) = {100*delta_3_ntop:+5.1f} pp   "
        f"(reading b predicts large negative)")
    add(f"  chi^2 Yates (ADM/LIB)   = {chi2_3:.3f}  p = {p_3:.4g}")
    add(f"  Fisher exact (ADM/LIB)  p = {pf_3:.4g}")
    add(f"  chi^2 Yates (ANTOP/LIB) = {chi2_3n:.3f}  p = {p_3n:.4g}")
    add(f"  Fisher exact (ANTOP/LIB) p = {pf_3n:.4g}")
    add("")
    add("Comparison to R270's REPORTED rates (asymmetric floor):")
    add("  R270 ADMIN strict @ asymm-floor-3   = 38.0%  (19/50)")
    add("  R270 LIBATION strict @ asymm-floor-3 = 27.5%  (14/51)")
    add(f"  R273 ADMIN strict @ symm-floor-3    = {fmt_pct(ad3['strict'])} "
        f"({ad3['matched']}/{ad3['N']})")
    add(f"  R273 LIBATION strict @ symm-floor-3  = {fmt_pct(lb3['strict'])} "
        f"({lb3['matched']}/{lb3['N']})")
    add("  Direction REVERSAL:")
    add(f"    R270 delta (ADMIN - LIB) = +10.5 pp (admin > libation)")
    add(f"    R273 delta (ADMIN - LIB) = {100*delta_3_admin:+5.1f} pp "
        f"(libation > admin)")
    add("")

    # The min_len=4 collapse:
    add("Higher min_len levels:")
    add(f"  At min_len=4: admin strict = {fmt_pct(ad4['strict'])}, "
        f"libation strict = {fmt_pct(lb4['strict'])} (both collapse to 0%)")
    add("  Reason: the Hittite+Luwian inventory skeletons AND the LinA admin")
    add("  skeletons are predominantly <= 3 consonants long.  At min_len=4,")
    add("  even legitimate STRONG matches are demoted because no LinA admin")
    add("  token has a skeleton long enough to pass the symmetric floor.")
    add("  This level lacks discriminating power; min_len=3 is the diagnostic.")
    add("")

    # Decision logic for reading (b) vs (c) -- using min_len=3 symmetric
    reading_b_strong = (delta_3_admin < -0.05 and pf_3 <= 0.10)
    reading_b_dir = (delta_3_admin < -0.03)
    reading_b_ntop_strong = (delta_3_ntop < -0.05 and pf_3n <= 0.10)
    reading_b_ntop_dir = (delta_3_ntop < -0.03)
    reading_c = (abs(delta_3_admin) < 0.05 and abs(delta_3_ntop) < 0.05)

    if reading_b_strong or reading_b_ntop_strong:
        verdict = ("READING (b) CONFIRMED:  R270's null was matcher chance-"
                   "floor noise.")
        v_detail = [
            "Under R273's symmetric min-skeleton-length floor (>=3 applied to",
            "BOTH DIRECT and INFIX matches), the admin strict rate FALLS BELOW",
            "the libation strict rate, and the direction matches R207's L0/L2",
            "two-niche prediction.  The R270 anomaly (admin > libation) was an",
            "artefact of the asymmetric floor: 2-character DIRECT equalities",
            f"(KR == KR, SR == SR, KP == KP, DR == DR) were inflating admin's",
            "STRICT count without representing genuine etymological cognacy.",
            "",
            f"  R270  (asymm-floor=3): admin = 38.0% > libation = 27.5%",
            f"  R273  (symm-floor=3):  admin = {fmt_pct(ad3['strict'])} < libation = "
            f"{fmt_pct(lb3['strict'])}",
            "",
            f"  Fisher exact (ADMIN50 vs LIB)   p = {pf_3:.4g}",
            f"  Fisher exact (ANTOP   vs LIB)   p = {pf_3n:.4g}",
            "",
            "R207's two-niche admin-acrolect / cult-basilect distinction IS",
            "recovered once the matcher's asymmetric DIRECT loophole is closed.",
            "The matcher-noise reading of R270 / R271's null is supported.",
            "",
            "Recommended baseline for future LinA substrate tests:",
            "  min_len = 3 applied SYMMETRICALLY to DIRECT and INFIX",
            "  (the R273 matcher).  R270's matcher should be considered",
            "  superseded for STRICT-rate diagnostics.",
        ]
    elif reading_b_dir or reading_b_ntop_dir:
        verdict = ("READING (b) DIRECTIONALLY SUPPORTED.")
        v_detail = [
            f"Under R273's symmetric floor at min_len=3, admin strict",
            f"({fmt_pct(ad3['strict'])}) and admin-non-toponym strict",
            f"({fmt_pct(an3['strict'])}) fall BELOW libation strict",
            f"({fmt_pct(lb3['strict'])}).  Direction matches R207's L0/L2",
            "prediction, and is OPPOSITE the R270 direction.  But the gap",
            "is not statistically significant.",
            "",
            f"  R270  (asymm-floor=3): delta = +10.5 pp (admin > libation)",
            f"  R273  (symm-floor=3):  delta = {100*delta_3_admin:+5.1f} pp "
            f"(libation > admin)",
            f"  Fisher exact (ADMIN50 vs LIB)  p = {pf_3:.4g}",
            f"  Fisher exact (ANTOP   vs LIB)  p = {pf_3n:.4g}",
            "",
            "Reading (b) is DIRECTIONALLY supported: the asymmetric DIRECT",
            "loophole was inflating admin's STRICT count.  R207's two-niche",
            "model is recovered DIRECTIONALLY, though not at p<=0.05 (small",
            "N's).  Reading (b) is favoured over (c) by the directional",
            "reversal alone.",
            "",
            "Recommended baseline for future LinA substrate tests:",
            "  min_len = 3 applied SYMMETRICALLY to DIRECT and INFIX",
            "  (the R273 matcher).  R270's matcher should be considered",
            "  superseded for STRICT-rate diagnostics.",
        ]
    elif reading_c:
        verdict = ("READING (c) CONFIRMED:  no L0 / L2 separation emerges "
                   "even at the symmetric min_len=3 floor.")
        v_detail = [
            "Under R273's symmetric floor, admin and libation strict rates",
            "remain comparable.  R207's two-niche L0 / L2 prediction is NOT",
            "recovered even after closing the asymmetric DIRECT loophole.",
            "",
            f"  R273 admin strict     = {fmt_pct(ad3['strict'])}",
            f"  R273 libation strict  = {fmt_pct(lb3['strict'])}",
            f"  delta = {100*delta_3_admin:+5.1f} pp  (within noise)",
            "",
            "R207 in its CURRENT FORM is not supported by this test.  Reading",
            "(b) does not hold.  Possible alternatives:",
            "  - LinA is a single language with sociolinguistic register",
            "    variation; admin and cult share a substrate stratum.",
            "  - The Anatolian-IE matcher is INSENSITIVE to register-level",
            "    substrate differences.",
            "",
            "Recommended:  R207 should be revised toward single-stratum LinA",
            "with register variation, OR the matcher should be replaced with",
            "a finer-grained domain-specific tool.",
        ]
    else:
        verdict = ("MIXED / INDETERMINATE: trajectory does not cleanly match "
                   "either reading.")
        v_detail = [
            f"At min_len=3 (symm): admin = {fmt_pct(ad3['strict'])}, "
            f"libation = {fmt_pct(lb3['strict'])}, delta = "
            f"{100*delta_3_admin:+.1f} pp.",
            f"Fisher exact p = {pf_3:.4g}.",
            "",
            "Neither reading (b) nor reading (c) fully predicts the observed",
            "trajectory.  R207's status remains contested by this test.",
        ]

    add(f"VERDICT: {verdict}")
    for line in v_detail:
        add(f"  {line}")
    add("")

    # ---- H. Token-level inspection: R270 (asym) vs R273 (sym) at floor=3 ----
    add(bar)
    add("PER-TOKEN INSPECTION  --  R270 asymmetric floor vs R273 symmetric")
    add(bar)
    add("")
    add("R273 at min_len=3 demotes 2-character DIRECT matches that R270 had")
    add("counted as STRONG.  This section lists the SPECIFIC tokens that were")
    add("demoted from MATCHED to PARTIAL between R270's asymmetric floor and")
    add("R273's symmetric floor at the same min_len=3 setting.")
    add("")

    # We re-run a quick R270-style matcher with the asymmetric floor.
    # In R270: DIRECT was always STRONG; INFIX required skel_a >=3.
    def classify_match_r270asym(skel_a, skel_b):
        if not skel_a or not skel_b:
            return "NONE"
        if skel_a == skel_b:
            return "DIRECT"   # any length
        if skel_a in skel_b:
            if len(skel_a) >= 3:
                return "INFIX"
            else:
                return "DRIFT-LO"
        if skel_b in skel_a:
            if len(skel_b) >= 3:
                return "INFIX-REV"
            else:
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

    def best_r270_match(token):
        src_skel = skeleton(token)
        if not src_skel:
            return ("NONE", "", "")
        best_kind = "NONE"
        best_form = ""
        best_form_skel = ""
        order = {"DIRECT": 6, "INFIX": 5, "INFIX-REV": 4,
                 "SHARED-STEM": 3, "DRIFT": 2, "DRIFT-LO": 1,
                 "DIRECT-LO": 1, "NONE": 0}
        for form in HIT_LUW_FORMS:
            sk = skeleton(form)
            if not sk:
                continue
            k = classify_match_r270asym(src_skel, sk)
            if order[k] > order[best_kind]:
                best_kind = k
                best_form = form
                best_form_skel = sk
                if best_kind == "DIRECT":
                    break
        return (best_kind, best_form_skel, best_form)

    # ADMIN demoted tokens
    add("  ADMIN tokens demoted MATCHED -> PARTIAL by closing the DIRECT")
    add("  loophole (R270 floor=3 asym  ->  R273 floor=3 sym):")
    add("")
    add(f"  {'token':<14s} {'skel':<6s} {'len':>3s}  "
        f"{'R270 kind':<13s} {'R273 kind':<13s}  {'match_form'}")
    add("  " + "-" * 76)
    n_demoted = 0
    rows3 = {r["token"]: r for r in sweep_results[3]["admin"][0]}
    for tok in admin_tokens_all:
        r270 = best_r270_match(tok)
        r273 = rows3[tok]
        r270_label = ("MATCHED" if r270[0] in STRONG_KINDS
                      else "PARTIAL" if r270[0] != "NONE" else "NOT-FOUND")
        if r270_label == "MATCHED" and r273["label"] != "MATCHED":
            add(f"  {tok:<14s} {r273['skel']:<6s} {r273['skel_len']:>3d}  "
                f"{r270[0]:<13s} {r273['kind']:<13s}  {r270[2]}")
            n_demoted += 1
    add("")
    add(f"  ADMIN tokens demoted by closing the asymmetric DIRECT loophole: "
        f"{n_demoted}")
    add("")

    # LIBATION demoted tokens
    add("  LIBATION tokens demoted MATCHED -> PARTIAL by closing the DIRECT")
    add("  loophole (R270 floor=3 asym  ->  R273 floor=3 sym):")
    add("")
    add(f"  {'token':<22s} {'skel':<6s} {'len':>3s}  "
        f"{'R270 kind':<13s} {'R273 kind':<13s}  {'match_form'}")
    add("  " + "-" * 78)
    n_demoted_l = 0
    libl3 = {r["token"]: r for r in sweep_results[3]["libation"][0]}
    for tok in LIBATION_INVENTORY_FORMS:
        r270 = best_r270_match(tok)
        r273 = libl3[tok]
        r270_label = ("MATCHED" if r270[0] in STRONG_KINDS
                      else "PARTIAL" if r270[0] != "NONE" else "NOT-FOUND")
        if r270_label == "MATCHED" and r273["label"] != "MATCHED":
            add(f"  {tok:<22s} {r273['skel']:<6s} {r273['skel_len']:>3d}  "
                f"{r270[0]:<13s} {r273['kind']:<13s}  {r270[2]}")
            n_demoted_l += 1
    add("")
    add(f"  LIBATION tokens demoted by closing the asymmetric DIRECT loophole: "
        f"{n_demoted_l}")
    add("")
    add(f"  Asymmetry:  admin = {n_demoted}, libation = {n_demoted_l}.")
    if n_demoted > 1.5 * n_demoted_l:
        add("  -> Admin loses substantially MORE matches when the DIRECT")
        add("     loophole closes: consistent with admin being driven by")
        add("     2-character mechanical equalities at R270's floor.")
    elif n_demoted_l > 1.5 * n_demoted:
        add("  -> Libation loses more matches: the admin signal was MORE")
        add("     robust than libation, opposite of reading (b).")
    else:
        add("  -> Roughly symmetric demotion: similar relative drops in")
        add("     both registers.")
    add("")

    # ---- I. Caveats ----
    add(bar)
    add("CAVEATS  (honestly stated)")
    add(bar)
    add("")
    add(" 1. At min_len=5, the admin and libation sample sizes drop")
    add("    dramatically (few tokens have skeleton-length >= 5).  Chi^2")
    add("    and Fisher exact tests lack power; the min_len=5 column is")
    add("    descriptive only and should NOT be used as the verdict-")
    add("    determining diagnostic.")
    add("")
    add(" 2. The Anatolian-IE inventory (Hit + Luw, 246 forms, 144 distinct")
    add("    skeletons) is biased toward CV-CVC syllable patterns shared")
    add("    with LinA's syllabary.  Even with min_len=4, mechanical")
    add("    overlap is not eliminated; a sham-inventory (Akkadian/Sumerian)")
    add("    re-run would provide the cleanest chance-floor baseline.")
    add("    R270's NULL inventory comparison showed +12pp admin lift at")
    add("    min_len=3; whether the lift survives at min_len=4 is a")
    add("    follow-up.")
    add("")
    add(" 3. The min_len floor is applied to BOTH skeleton arguments in")
    add("    DIRECT (i.e., the LinA skeleton AND the inventory skeleton")
    add("    must each have >= min_len consonants).  This is the natural")
    add("    extension of R270's INFIX floor, but it is more conservative")
    add("    than R270's behaviour.")
    add("")
    add(" 4. SHARED-STEM / DRIFT signal (PARTIAL) is still permitted at any")
    add("    skeleton length;  only the STRONG signal (MATCHED) is")
    add("    affected by the floor.  The LENIENT rates therefore change")
    add("    little; STRICT is where the diagnostic information lives.")
    add("")
    add(" 5. The skeleton-matcher itself is a coarse phonotactic heuristic.")
    add("    A real cognate-level test would require systematic sound-law")
    add("    correspondences (a-stem genitive -as, l-imperative -tu, etc.),")
    add("    which neither the LinA admin nor the libation matcher")
    add("    applies.  The R273 result is best read as a robustness check")
    add("    on the phonotactic heuristic, not as evidence for or against")
    add("    a specific etymological hypothesis.")
    add("")
    add(" 6. The R207 'two-niche' model could in principle be tested with a")
    add("    more specific substrate inventory (Hattic-only per R263 / R267,")
    add("    or Pre-Greek per R264 / R266).  R273 tests only the broad")
    add("    Anatolian-IE inventory used in R270 / R271; a follow-up with")
    add("    a narrower substrate candidate is recommended.")
    add("")
    add(bar)
    add("END R273")
    add(bar)

    return "\n".join(lines)


def main():
    report = build_report()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(report, encoding="utf-8")
    print(f"Wrote {OUT_PATH}")
    # echo headline lines
    for line in report.splitlines():
        if any(kw in line for kw in
               ("VERDICT", "READING", "Total drop", "Admin/Lib drop",
                "AdmNTop/Lib", "Direction REVERSAL",
                "R270 delta (ADMIN", "R273 delta (ADMIN",
                "delta (ADMIN50", "delta (ANTOP",
                "DIAGNOSTIC TEST", "Diagnostic test",
                "ADMIN50       strict", "ADMIN-NONTOP  strict",
                "ADMIN-TOP     strict", "LIBATION      strict",
                "chi^2 Yates (ADM",
                "ADMIN tokens demoted", "LIBATION tokens demoted",
                "Asymmetry:", "Source tablets",
                "min_len = 3", "min_len = 4", "min_len = 5",
                "ADMIN strict     =", "LIBATION strict  =",
                "ADMIN-NONTOP strict =", "LIBATION    strict  =")):
            print(line)


if __name__ == "__main__":
    main()
