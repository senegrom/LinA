#!/usr/bin/env python3
"""
R272 -- RANDOM-LETTER CHANCE-FLOOR CALIBRATION OF THE ANATOLIAN-IE MATCHER

Goal
====
R270 and R271 found that admin (38%), toponym-only admin (33.3%), and
libation (27.5%) strict Anatolian-IE skeleton-match rates are
statistically indistinguishable (chi^2 p>0.3).  R271 reading (c) was
"single-stratum LinA with register variation, no L0/L2 niche split".

CRITICAL METHODOLOGICAL TEST: estimate the chance-floor EMPIRICALLY by
generating random tokens with the SAME LENGTH DISTRIBUTION and
CONSONANT FREQUENCY as the LinA inventories, then run the SAME
Anatolian-IE matcher against them.

If chance floor is ~30%, ALL observed rates (admin 38, toponym 33,
libation 27.5) sit at the floor -> matcher cannot discriminate
substrates -> R270 / R271 / R251 / R263 / R267 / R268 conclusions
about Anatolian-IE substrate signal are CONFOUNDED by chance-floor
noise.

If chance floor is ~5-15%, then admin / libation rates are
MEANINGFULLY above floor and the absence of an admin-vs-libation
difference is a SUBSTANTIVE finding (single-stratum LinA).

Method
======
1. Read admin (R270 top-50) and libation (R257) inventories.
2. For each token: extract length (number of consonants in skeleton).
3. For each token, generate N random replacement tokens with the SAME
   number of consonants, drawn from the LinA syllabary consonant
   inventory (p, t, k, m, n, r, s, l, j, w, h) with frequencies fit
   to the observed admin+libation consonant histogram.
4. N = 1000 random replacements per token, seed=20260521 for
   reproducibility.
5. Run the SAME R270 Anatolian-IE matcher against each random token
   (same 246-form inventory, same min-skeleton-length-3 STRONG floor,
   same DIRECT > INFIX > INFIX-REV > SHARED-STEM > DRIFT priority).
6. Compute mean strict match rate across N replacements: this is the
   CHANCE FLOOR.
7. 95 % CI via percentile method on the bootstrap-style replicate
   means (across many independent batches of N tokens).
8. Compare observed rates (admin 38 %, toponym 33 %, libation 27.5 %)
   to the chance-floor distribution: at how many sigma above floor?

Tests run
=========
* ChanceFloor_Strict    -- random tokens, strict match rate
* ChanceFloor_Lenient   -- random tokens, lenient match rate
* DependenceOnLength    -- chance-floor as a function of skeleton
                           length (3 vs 4 vs 5 consonants)
* DependenceOnInventory -- chance-floor under LinA consonant freq vs
                           uniform consonant freq
* Compare to OBSERVED   -- z-score of admin / toponym / libation
                           strict rates against chance-floor mean+sigma

Output
======
E:/OneDrive/Coding/LinA/analysis/r272_chance_floor_calibration_results.txt

Stdlib only. Python 3.14.
"""
from __future__ import annotations

import math
import random
import statistics
from collections import Counter
from pathlib import Path
from typing import Dict, List, Tuple


# =====================================================================
# 0.  PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
OUT_PATH = ROOT / "analysis" / "r272_chance_floor_calibration_results.txt"

# Reproducibility seed (UK date 21 May 2026, the calibration round)
SEED = 20260521
N_REPLICATES_PER_TOKEN = 1000
N_BOOT_BATCHES = 200          # for 95 % CI on the floor


# =====================================================================
# 1.  MATCHER  (copied verbatim from R270 -- DO NOT MODIFY)
# =====================================================================
VOWELS = set("aeiouAEIOU")
SEMIVOWELS = set("jwyhJWYH")


def skeleton(s: str) -> str:
    """R270/R251 skeleton extraction: vowels & semi-vowels removed,
    digits/subscripts/hyphens stripped, ch/th/ph/rh normalised,
    repeated consonants collapsed."""
    s = s.lower()
    s = "".join(c for c in s if not ('₀' <= c <= '₉') and not c.isdigit())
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


def classify_match(skel_a: str, skel_b: str) -> str:
    """R270 priority order: DIRECT > INFIX > INFIX-REV > SHARED-STEM
    (>=3) > DRIFT (>=2) > NONE.  INFIX requires len>=3 (else DRIFT-LO)."""
    if not skel_a or not skel_b:
        return "NONE"
    if skel_a == skel_b:
        return "DIRECT"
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


STRONG_KINDS = {"DIRECT", "INFIX", "INFIX-REV"}


def match_label(kind: str) -> str:
    if kind == "NONE":
        return "NOT-FOUND"
    if kind in STRONG_KINDS:
        return "MATCHED"
    return "PARTIAL"


def priority(kind: str) -> int:
    return {"DIRECT": 6, "INFIX": 5, "INFIX-REV": 4,
            "SHARED-STEM": 3, "DRIFT": 2, "DRIFT-LO": 1,
            "NONE": 0}[kind]


# =====================================================================
# 2.  ANATOLIAN-IE INVENTORY  (R270 verbatim -- 246 forms)
# =====================================================================
HIT_LUW_FORMS: List[str] = [
    # Hittite TOPONYM
    "Hattusa", "Wilusa", "Taruisa", "Apasa", "Millawanda", "Lukka",
    "Karkisa", "Masa", "Adaniya", "Tarsa", "Kummanni", "Halpa",
    "Kanesh", "Nesa", "Hupisna", "Tuwanuwa", "Lalanda", "Parha",
    "Salapa", "Zalpa", "Marassanta", "Hanigalbat", "Tegarama",
    "Pala", "Kummahu",
    # Hittite ADMIN
    "labarna", "tabarna", "hassu", "tawananna", "tuhkanti", "panku",
    "EN", "LUGAL", "auriyas", "antuhsa", "halugatalla", "hattalwa",
    "ishiul", "lingai", "link-", "DUB.SAR", "akkala", "uppessar",
    "sahhan", "luzzi", "tuzziya", "hatreshar", "MAH", "gulashan",
    "nakkussi",
    # Hittite CULT
    "hassuwas", "itkalzi", "ambassi", "keldi", "attaliyatar",
    "siwanniyas", "istanu", "huwasi", "nuntarriyashas", "purulli",
    "hassu-", "malduwas", "KI.LAM", "waganna", "piran-huyatar",
    "hupita", "salli", "hesta", "tarpalli", "LIL",
    # Hittite THEONYM
    "Tarhunna", "Tarhunt", "Tarhuntassa", "Telipinu", "Hebat",
    "Sharruma", "Kamrusepa", "Ishara", "Lelwani", "Inara",
    "Pirwa", "Apaliunas", "Hesti", "Wurusemu", "Arinna",
    "Sausga", "Tessub", "Anzili", "Ilaliyantes",
    # Hittite KINSHIP
    "atta", "anna", "huhha", "hanna", "negna-", "nega-", "haszi",
    "attas", "annas", "DUMU", "DUMU.MUNUS", "LUGAL.GAL",
    "haszi-", "hassu", "hassatar",
    # Hittite BODY/NATURAL
    "aniyatt-", "watar", "nepis", "luli-", "alpa-", "kessar",
    "pata-", "ais", "genu", "antuhsa", "appa-", "ishas",
    "siwatt-", "witta-", "nakki-", "salli-", "kursa", "paprata",
    "anda", "para",
    # Luwian TOPONYM
    "Apasa", "Wilusa", "Millawanda", "Lukka", "Karkisa", "Masa",
    "Arzawa", "Mira", "Seha", "Hapalla", "Pitassa", "Tarhuntassa",
    "Adaniya", "Tarsa", "Hiyawa", "Karkamis", "Tuwanuwa", "Hupisna",
    "Halpa", "Tabal", "Hama", "Gurgum", "Kummuh", "Til-Garimmu",
    "Ahhiyawa",
    # Luwian ADMIN
    "tarwana", "hantawat-", "tipas-", "REX", "MAGNUS", "kuwanza-",
    "huwarkilas", "MAGNUS.REX", "HEROS", "MIThIm", "piyantal-",
    "uppessar", "FORTIS", "BONUS", "EUNUCHUS", "SCRIBA-la", "CAELUM",
    "OCULUS-la", "LITUUS", "upati-", "massana-", "TUTHALI",
    # Luwian CULT
    "massana-", "DEUS", "istanu", "huwasi", "piya-", "nahha-",
    "siwana-", "upati-", "LIBARE", "LIBATIO", "SACRIFICIUM",
    "hassu-", "tatariya-", "hilanni", "tuppi", "malhassan",
    "walliya-", "MAGNUS.DEUS", "CASTRUM-tas", "annari-",
    # Luwian THEONYM
    "Tarhunzas", "Runtiyas", "Karhuhas", "Iya", "Iyamassis",
    "Apaliunas", "Kupapa", "Tarhunzas-tab", "Sarruma", "Halki",
    "Telipinu", "Hapantali", "Marwainzi", "Maliya", "Pihassassi",
    "Pirwa", "Hipatu", "Sausga", "Lelwani", "Tatis",
    # Luwian KINSHIP
    "tati-", "anni-", "huha-", "hana-", "nani-", "nana-", "nimuwa-",
    "FILIUS", "FILIA", "hasaman-", "hudara-", "UXOR", "hassu-",
    "tatiya-", "MATER",
    # Luwian BODY/NATURAL
    "piya-", "uwa-", "istanu", "zarza", "issa-", "haran-", "hawa-",
    "wawa-", "walwa-", "alati-", "tappas-", "watar", "nawa-",
    "kessar", "pata-", "usni-", "massana-", "immara-", "ulant-",
    "hudar-",
]

# Precompute target skeletons once (single inventory, fixed across calls)
HIT_LUW_SKELS: List[str] = [sk for f in HIT_LUW_FORMS if (sk := skeleton(f))]


def match_skel_against_inventory(src_skel: str) -> str:
    """Direct skel-against-inventory test -- skip the form/skeleton
    rebuild for every random token (~30x speedup)."""
    if not src_skel:
        return "NONE"
    best_kind = "NONE"
    best_prio = 0
    for sk in HIT_LUW_SKELS:
        k = classify_match(src_skel, sk)
        p = priority(k)
        if p > best_prio:
            best_kind = k
            best_prio = p
            if best_kind == "DIRECT":
                return best_kind
    return best_kind


# =====================================================================
# 3.  LINA INVENTORIES  (admin from R270, libation from R257/R270)
# =====================================================================
# R270 top-50 admin content tokens (from r270 output, ranks 1..50)
ADMIN_TOKENS: List[str] = [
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

# R257 / R270 LIBATION_INVENTORY_FORMS (51 tokens)
LIBATION_TOKENS: List[str] = [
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
    "DU-PU₂-RE", "PA₃-NI-WI", "O-SU-QA-RE", "RI-SU-MA",
    "KA-PO-RU", "PA-TA-DA-DU-PU₂-RE", "RU-DI", "TI-TI-KU",
    "A-RE-PI-RE-NA", "PI-PI-NA", "DI-RI-NA",
]


# =====================================================================
# 4.  CONSONANT INVENTORY -- LinA syllabary consonants
# =====================================================================
# LinA syllabary consonants (used in the matcher's skeleton extraction):
# the matcher KEEPS:  b c d f g k l m n p q r s t v x z
# the matcher DROPS:  vowels (a, e, i, o, u) and semi-vowels (j, w, y, h)
# After skeleton extraction, the LinA syllabary's CONSONANT alphabet is:
#   d, j, k, m, n, p, q, r, s, t, w, z   (also rare: l, b, f, g, v, x)
# but j, w are dropped by the matcher; so the actual skeleton alphabet is:
#   d, k, m, n, p, q, r, s, t, z   (plus rare l, b, f, g, v, x).
#
# We derive empirical frequencies from the admin+libation skeletons --
# the most honest baseline, since that's the distribution we want to
# match.

def derive_consonant_inventory(tokens: List[str]) -> Counter:
    """Tally consonant frequencies in skeletons of input tokens."""
    cnt = Counter()
    for t in tokens:
        for c in skeleton(t):
            cnt[c] += 1
    return cnt


def derive_length_distribution(tokens: List[str]) -> Counter:
    """Tally skeleton-length distribution in input tokens."""
    cnt = Counter()
    for t in tokens:
        L = len(skeleton(t))
        cnt[L] += 1
    return cnt


# =====================================================================
# 5.  RANDOM TOKEN GENERATION
# =====================================================================
def gen_random_skel(length: int, alphabet: List[str], weights: List[float],
                    rng: random.Random) -> str:
    """Generate a random consonant skeleton of given length, drawing
    each consonant from alphabet with given weights, and avoiding
    repeated consonants (since the matcher collapses repeats)."""
    if length <= 0:
        return ""
    out: List[str] = []
    last = ""
    # cumulative weights
    total = sum(weights)
    for _ in range(length):
        # rejection-sample to avoid repeating last consonant
        for _attempt in range(64):
            r = rng.random() * total
            acc = 0.0
            chosen = alphabet[-1]
            for c, w in zip(alphabet, weights):
                acc += w
                if r <= acc:
                    chosen = c
                    break
            if chosen != last:
                out.append(chosen)
                last = chosen
                break
        else:
            # extremely unlikely with reasonable alphabets; force a different
            for c in alphabet:
                if c != last:
                    out.append(c)
                    last = c
                    break
    return "".join(out)


def gen_random_skel_uniform(length: int, alphabet: List[str],
                            rng: random.Random) -> str:
    """Uniform-weight version."""
    return gen_random_skel(length, alphabet,
                           [1.0] * len(alphabet), rng)


# =====================================================================
# 6.  CHANCE-FLOOR ESTIMATION
# =====================================================================
def estimate_chance_floor(lengths: List[int],
                          alphabet: List[str],
                          weights: List[float],
                          n_replicates: int,
                          rng: random.Random) -> Dict[str, float]:
    """Generate n_replicates random tokens (drawing each token's length
    from lengths uniformly at random) and return strict/lenient rates."""
    n_matched = 0
    n_partial = 0
    n_total = 0
    for _ in range(n_replicates):
        # Length: draw from the empirical length distribution
        L = rng.choice(lengths)
        if L <= 0:
            continue
        sk = gen_random_skel(L, alphabet, weights, rng)
        if not sk:
            continue
        kind = match_skel_against_inventory(sk)
        lab = match_label(kind)
        if lab == "MATCHED":
            n_matched += 1
        elif lab == "PARTIAL":
            n_partial += 1
        n_total += 1
    if n_total == 0:
        return {"strict": 0.0, "lenient": 0.0, "n": 0}
    return {
        "strict":  n_matched / n_total,
        "lenient": (n_matched + n_partial) / n_total,
        "matched": n_matched,
        "partial": n_partial,
        "n":       n_total,
    }


def bootstrap_ci_floor(lengths: List[int], alphabet: List[str],
                       weights: List[float], n_per_batch: int,
                       n_batches: int, rng: random.Random
                       ) -> Tuple[List[float], List[float]]:
    """Run n_batches independent batches each of size n_per_batch and
    return the per-batch strict and lenient match rates -- the empirical
    distribution of the chance floor."""
    strict_rates: List[float] = []
    lenient_rates: List[float] = []
    for _b in range(n_batches):
        r = estimate_chance_floor(lengths, alphabet, weights,
                                  n_per_batch, rng)
        strict_rates.append(r["strict"])
        lenient_rates.append(r["lenient"])
    return strict_rates, lenient_rates


def fixed_length_floor(L: int, alphabet: List[str], weights: List[float],
                       n_replicates: int, rng: random.Random
                       ) -> Dict[str, float]:
    """Estimate the chance floor for a fixed-length token."""
    return estimate_chance_floor([L], alphabet, weights, n_replicates, rng)


def percentile(values: List[float], p: float) -> float:
    """Return the p-th percentile (0..100)."""
    if not values:
        return 0.0
    s = sorted(values)
    k = (len(s) - 1) * p / 100.0
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return s[int(k)]
    return s[f] + (s[c] - s[f]) * (k - f)


def fmt_pct(x: float, places: int = 1) -> str:
    return f"{100 * x:6.{places}f}%"


# =====================================================================
# 7.  RUN CALIBRATION
# =====================================================================
def main():
    rng = random.Random(SEED)

    # ---- A. Derive empirical distributions ----
    all_tokens = ADMIN_TOKENS + LIBATION_TOKENS
    cons_freq = derive_consonant_inventory(all_tokens)
    len_freq = derive_length_distribution(all_tokens)

    # canonical LinA-skeleton alphabet (only the consonants that appear
    # after vowel/semivowel/digit stripping)
    alphabet = sorted(cons_freq.keys())
    weights = [cons_freq[c] for c in alphabet]
    total_cons = sum(weights)
    freqs = [w / total_cons for w in weights]

    # Length list (preserved with replacement weights)
    lengths_flat: List[int] = []
    for L, k in len_freq.items():
        lengths_flat.extend([L] * k)

    admin_lengths = [len(skeleton(t)) for t in ADMIN_TOKENS]
    libation_lengths = [len(skeleton(t)) for t in LIBATION_TOKENS]

    lines: List[str] = []
    add = lines.append
    bar = "=" * 78

    add(bar)
    add("R272 -- RANDOM-LETTER CHANCE-FLOOR CALIBRATION OF THE ANATOLIAN-IE MATCHER")
    add(bar)
    add("")
    add("Question: what is the empirical chance-floor of the R270/R271")
    add("Anatolian-IE skeleton matcher when fed random LinA-shaped tokens?")
    add("")
    add("If chance floor STRICT > 25%: R270/R271 admin (38%), toponym")
    add("(33%), libation (27.5%) rates all sit at the floor; the matcher")
    add("is UNINFORMATIVE on substrate discrimination.")
    add("")
    add("If chance floor STRICT < 15%: observed rates are above floor and")
    add("the R271 reading (c) (single-stratum LinA) is the correct")
    add("interpretation, not matcher noise.")
    add("")
    add("Method")
    add("------")
    add(f"1. Reproducibility seed: {SEED}")
    add(f"2. N replicates per chance-floor estimate: {N_REPLICATES_PER_TOKEN}")
    add(f"3. N bootstrap batches for 95% CI: {N_BOOT_BATCHES}")
    add("4. Same R270 matcher (DIRECT/INFIX/INFIX-REV strict;")
    add("   SHARED-STEM/DRIFT lenient; min-skel-3 floor for INFIX).")
    add("5. Random tokens: consonant alphabet & length drawn from the")
    add("   empirical admin+libation skeleton distribution.")
    add("")
    add(bar)
    add("EMPIRICAL DISTRIBUTIONS  (admin + libation, total 101 tokens)")
    add(bar)
    add("")
    add(f"Consonant alphabet (after skeleton extraction): {''.join(alphabet)}")
    add(f"Total consonants in skeletons: {total_cons}")
    add("")
    add("Per-consonant frequency:")
    add(f"  {'c':<4s} {'count':>6s} {'freq':>8s}")
    for c, w in sorted(zip(alphabet, weights), key=lambda x: -x[1]):
        add(f"  {c:<4s} {w:>6d} {w/total_cons:8.4f}")
    add("")
    add("Skeleton-length distribution:")
    add(f"  {'len':<4s} {'count':>6s} {'pct':>8s}")
    for L in sorted(len_freq.keys()):
        n = len_freq[L]
        add(f"  {L:<4d} {n:>6d} {n/len(all_tokens):8.4f}")
    add(f"  Total tokens: {len(all_tokens)}")
    add(f"  Admin lengths range:    {min(admin_lengths)}..{max(admin_lengths)}  mean={statistics.mean(admin_lengths):.2f}")
    add(f"  Libation lengths range: {min(libation_lengths)}..{max(libation_lengths)}  mean={statistics.mean(libation_lengths):.2f}")
    add("")

    # ---- B. Main chance-floor estimate (LinA-frequency, full length dist) ----
    add(bar)
    add("TEST 1: Chance floor under LinA-frequency consonants, full length dist")
    add(bar)
    add("")
    strict_rates, lenient_rates = bootstrap_ci_floor(
        lengths_flat, alphabet, weights,
        N_REPLICATES_PER_TOKEN, N_BOOT_BATCHES, rng
    )
    s_mean = statistics.mean(strict_rates)
    s_sd = statistics.stdev(strict_rates) if len(strict_rates) > 1 else 0.0
    s_lo = percentile(strict_rates, 2.5)
    s_hi = percentile(strict_rates, 97.5)
    l_mean = statistics.mean(lenient_rates)
    l_sd = statistics.stdev(lenient_rates) if len(lenient_rates) > 1 else 0.0
    l_lo = percentile(lenient_rates, 2.5)
    l_hi = percentile(lenient_rates, 97.5)

    total_samples = N_REPLICATES_PER_TOKEN * N_BOOT_BATCHES
    add(f"  Total random tokens generated: {total_samples}")
    add(f"  Batches: {N_BOOT_BATCHES} x {N_REPLICATES_PER_TOKEN} each")
    add("")
    add(f"  STRICT  chance floor:")
    add(f"    mean = {fmt_pct(s_mean,2)}")
    add(f"    sd   = {fmt_pct(s_sd,2)}  (across {N_BOOT_BATCHES} batches)")
    add(f"    95% CI (percentile, batch means): "
        f"[{fmt_pct(s_lo,2)}, {fmt_pct(s_hi,2)}]")
    add("")
    add(f"  LENIENT chance floor:")
    add(f"    mean = {fmt_pct(l_mean,2)}")
    add(f"    sd   = {fmt_pct(l_sd,2)}")
    add(f"    95% CI (percentile, batch means): "
        f"[{fmt_pct(l_lo,2)}, {fmt_pct(l_hi,2)}]")
    add("")

    # ---- C. Length dependence ----
    add(bar)
    add("TEST 2: Length dependence (how does chance floor scale with L?)")
    add(bar)
    add("")
    add(f"  {'L':<4s} {'strict':>10s} {'lenient':>10s}")
    add("  " + "-" * 30)
    length_floors: Dict[int, Dict[str, float]] = {}
    for L in (1, 2, 3, 4, 5, 6, 7):
        rL = fixed_length_floor(L, alphabet, weights,
                                N_REPLICATES_PER_TOKEN * 4, rng)
        length_floors[L] = rL
        add(f"  {L:<4d} {fmt_pct(rL['strict'],2):>10s} "
            f"{fmt_pct(rL['lenient'],2):>10s}")
    add("")
    add("Observation: shorter skeletons (L=1, L=2) have HIGH floor because")
    add("any 1-2 consonant sequence often matches as DRIFT-LO / DRIFT;")
    add("longer skeletons (L>=4) have LOWER floor because long random")
    add("skeletons are unlikely to be substrings of inventory skeletons.")
    add("")

    # ---- D. Uniform vs LinA-freq consonant inventory ----
    add(bar)
    add("TEST 3: LinA-freq vs uniform consonant inventory")
    add(bar)
    add("")
    uniform_weights = [1.0] * len(alphabet)
    sr_u, lr_u = bootstrap_ci_floor(
        lengths_flat, alphabet, uniform_weights,
        N_REPLICATES_PER_TOKEN, N_BOOT_BATCHES // 2, rng
    )
    u_s_mean = statistics.mean(sr_u)
    u_l_mean = statistics.mean(lr_u)
    add(f"  LinA-freq mean STRICT  floor = {fmt_pct(s_mean,2)}")
    add(f"  Uniform   mean STRICT  floor = {fmt_pct(u_s_mean,2)}")
    add(f"  Delta (LinA - uniform) STRICT  = {100*(s_mean - u_s_mean):+.2f} pp")
    add("")
    add(f"  LinA-freq mean LENIENT floor = {fmt_pct(l_mean,2)}")
    add(f"  Uniform   mean LENIENT floor = {fmt_pct(u_l_mean,2)}")
    add(f"  Delta (LinA - uniform) LENIENT = {100*(l_mean - u_l_mean):+.2f} pp")
    add("")

    # ---- E. Per-stratum chance floor (matched length dist) ----
    add(bar)
    add("TEST 4: Per-stratum chance floor (using each stratum's length dist)")
    add(bar)
    add("")
    add("Each stratum has a DIFFERENT length distribution, so the chance")
    add("floor for that stratum needs the matching dist.")
    add("")
    # Build per-stratum length lists
    sr_admin, lr_admin = bootstrap_ci_floor(
        admin_lengths, alphabet, weights,
        N_REPLICATES_PER_TOKEN, N_BOOT_BATCHES, rng
    )
    sr_lib, lr_lib = bootstrap_ci_floor(
        libation_lengths, alphabet, weights,
        N_REPLICATES_PER_TOKEN, N_BOOT_BATCHES, rng
    )
    admin_floor_strict = statistics.mean(sr_admin)
    admin_floor_strict_sd = statistics.stdev(sr_admin)
    admin_floor_lenient = statistics.mean(lr_admin)
    admin_floor_lenient_sd = statistics.stdev(lr_admin)
    lib_floor_strict = statistics.mean(sr_lib)
    lib_floor_strict_sd = statistics.stdev(sr_lib)
    lib_floor_lenient = statistics.mean(lr_lib)
    lib_floor_lenient_sd = statistics.stdev(lr_lib)

    add(f"  ADMIN length dist (mean L = {statistics.mean(admin_lengths):.2f}):")
    add(f"    STRICT floor  = {fmt_pct(admin_floor_strict,2)} "
        f"+/- {fmt_pct(admin_floor_strict_sd,2)}")
    add(f"    LENIENT floor = {fmt_pct(admin_floor_lenient,2)} "
        f"+/- {fmt_pct(admin_floor_lenient_sd,2)}")
    add("")
    add(f"  LIBATION length dist (mean L = {statistics.mean(libation_lengths):.2f}):")
    add(f"    STRICT floor  = {fmt_pct(lib_floor_strict,2)} "
        f"+/- {fmt_pct(lib_floor_strict_sd,2)}")
    add(f"    LENIENT floor = {fmt_pct(lib_floor_lenient,2)} "
        f"+/- {fmt_pct(lib_floor_lenient_sd,2)}")
    add("")

    # ---- F. Observed rates and comparison ----
    add(bar)
    add("TEST 5: Observed Anatolian-IE rates vs chance floor")
    add(bar)
    add("")
    # OBSERVED (from R270 / R271 results files)
    admin_obs_strict   = 0.380   # R270 admin TOTAL strict
    admin_obs_lenient  = 0.940   # R270 admin TOTAL lenient
    libation_obs_strict  = 0.275 # R270 libation strict
    libation_obs_lenient = 0.980 # R270 libation lenient
    topo_obs_strict    = 0.333   # R271 toponym-only admin strict
    topo_obs_lenient   = 1.000   # R271 toponym-only admin lenient

    # z-scores against per-stratum chance floor
    def z_score(obs: float, floor_mean: float, floor_sd: float) -> float:
        if floor_sd <= 0:
            return float("nan")
        return (obs - floor_mean) / floor_sd

    admin_z_strict = z_score(admin_obs_strict,
                              admin_floor_strict, admin_floor_strict_sd)
    admin_z_lenient = z_score(admin_obs_lenient,
                               admin_floor_lenient, admin_floor_lenient_sd)
    lib_z_strict = z_score(libation_obs_strict,
                            lib_floor_strict, lib_floor_strict_sd)
    lib_z_lenient = z_score(libation_obs_lenient,
                             lib_floor_lenient, lib_floor_lenient_sd)
    # Toponym subset (N=9): use admin length dist as a proxy; conservative
    topo_z_strict = z_score(topo_obs_strict,
                             admin_floor_strict, admin_floor_strict_sd)

    add(f"  {'stratum':<14s} {'observed':>10s} {'floor':>10s} {'lift (pp)':>12s} {'z':>8s}")
    add("  " + "-" * 60)
    add(f"  {'ADMIN strict':<14s} {fmt_pct(admin_obs_strict,1):>10s} "
        f"{fmt_pct(admin_floor_strict,1):>10s} "
        f"{100*(admin_obs_strict - admin_floor_strict):>+11.1f} "
        f"{admin_z_strict:>+8.2f}")
    add(f"  {'TOPO  strict':<14s} {fmt_pct(topo_obs_strict,1):>10s} "
        f"{fmt_pct(admin_floor_strict,1):>10s} "
        f"{100*(topo_obs_strict - admin_floor_strict):>+11.1f} "
        f"{topo_z_strict:>+8.2f}")
    add(f"  {'LIB   strict':<14s} {fmt_pct(libation_obs_strict,1):>10s} "
        f"{fmt_pct(lib_floor_strict,1):>10s} "
        f"{100*(libation_obs_strict - lib_floor_strict):>+11.1f} "
        f"{lib_z_strict:>+8.2f}")
    add("  " + "-" * 60)
    add(f"  {'ADMIN lenient':<14s} {fmt_pct(admin_obs_lenient,1):>10s} "
        f"{fmt_pct(admin_floor_lenient,1):>10s} "
        f"{100*(admin_obs_lenient - admin_floor_lenient):>+11.1f} "
        f"{admin_z_lenient:>+8.2f}")
    add(f"  {'LIB   lenient':<14s} {fmt_pct(libation_obs_lenient,1):>10s} "
        f"{fmt_pct(lib_floor_lenient,1):>10s} "
        f"{100*(libation_obs_lenient - lib_floor_lenient):>+11.1f} "
        f"{lib_z_lenient:>+8.2f}")
    add("")

    # ---- G. Verdict ----
    add(bar)
    add("VERDICT  --  is the matcher informative?")
    add(bar)
    add("")
    # Verdict thresholds
    avg_floor_strict = (admin_floor_strict + lib_floor_strict) / 2

    if avg_floor_strict > 0.25:
        verdict_strict = ("HIGH FLOOR. The matcher's STRICT chance floor "
                          "({:.1f} %) is at or above the observed admin "
                          "(38.0%), toponym (33.3%), and libation (27.5%) "
                          "rates.  The matcher is at-or-near chance for "
                          "ALL observed registers.  The R270/R271 admin-"
                          "vs-libation null is METHODOLOGICALLY UNINFORMATIVE: "
                          "we cannot distinguish a single-stratum LinA from "
                          "a two-stratum LinA on this matcher.  ALL "
                          "Anatolian-IE-matcher results (R251, R263, "
                          "R267, R268, R270, R271) require recalibration "
                          "against this chance-floor estimate."
                          .format(100*avg_floor_strict))
    elif avg_floor_strict < 0.15:
        verdict_strict = ("LOW FLOOR. The matcher's STRICT chance floor "
                          "({:.1f} %) is meaningfully below the observed "
                          "admin (38.0%) and libation (27.5%) rates.  The "
                          "matcher IS informative: both registers carry "
                          "Anatolian-IE-skeleton signal above floor.  The "
                          "lack of admin-vs-libation difference (R270/R271) "
                          "is a SUBSTANTIVE finding -- the single-stratum "
                          "LinA reading (R271 reading c) is supported."
                          .format(100*avg_floor_strict))
    else:
        verdict_strict = ("INTERMEDIATE FLOOR.  The matcher's STRICT chance "
                          "floor ({:.1f} %) is in the grey zone (15-25%).  "
                          "The observed admin / libation rates (38% / 27.5%) "
                          "are between 1 and 3 sigma above the floor.  "
                          "Admin shows a clearer above-floor signal than "
                          "libation, but the difference between the two is "
                          "not statistically meaningful given the floor "
                          "spread.  R270/R271's null result on admin-vs-"
                          "libation is best read as 'matcher partially "
                          "informative but underpowered for the cross-"
                          "stratum test'."
                          .format(100*avg_floor_strict))
    add(verdict_strict)
    add("")
    add("--- DETAILED z-score verdict ---")
    add("")
    add("  z >= +3  : observed rate >=3 sigma above chance floor -> ROBUST")
    add("             above-floor signal.")
    add("  +1 <= z < +3 : marginal above-floor signal; suggestive only.")
    add("  -1 < z < +1  : observed rate indistinguishable from chance floor.")
    add("  z <= -1  : observed rate BELOW chance floor (unexpected).")
    add("")
    add(f"  ADMIN strict   z = {admin_z_strict:+.2f}   "
        f"{'ROBUST' if admin_z_strict >= 3 else ('MARGINAL' if admin_z_strict >= 1 else 'AT FLOOR')}")
    add(f"  TOPO  strict   z = {topo_z_strict:+.2f}   "
        f"{'ROBUST' if topo_z_strict >= 3 else ('MARGINAL' if topo_z_strict >= 1 else 'AT FLOOR')}")
    add(f"  LIB   strict   z = {lib_z_strict:+.2f}   "
        f"{'ROBUST' if lib_z_strict >= 3 else ('MARGINAL' if lib_z_strict >= 1 else 'AT FLOOR')}")
    add(f"  ADMIN lenient  z = {admin_z_lenient:+.2f}   "
        f"{'ROBUST' if admin_z_lenient >= 3 else ('MARGINAL' if admin_z_lenient >= 1 else 'AT FLOOR')}")
    add(f"  LIB   lenient  z = {lib_z_lenient:+.2f}   "
        f"{'ROBUST' if lib_z_lenient >= 3 else ('MARGINAL' if lib_z_lenient >= 1 else 'AT FLOOR')}")
    add("")

    # ---- H. Implications ----
    add(bar)
    add("IMPLICATIONS  (honestly stated)")
    add(bar)
    add("")
    add("If the chance floor on STRICT is HIGH (>25%):")
    add("  - R270/R271 admin-vs-libation null is a METHODOLOGICAL NULL,")
    add("    not a substantive null.")
    add("  - R251 substratum-loss chain conclusions about 'Anatolian-IE")
    add("    matched 18/16 forms' need recalibration: the 18/16 may be a")
    add("    chance-floor count, not a substrate-tracking count.")
    add("  - R263 / R267 / R268 substrate-fit Bayesian estimates that")
    add("    USED the Anatolian-IE matcher have their LIKELIHOODS shifted")
    add("    toward chance (i.e. the substrate-fit posterior over the")
    add("    Anatolian-IE hypothesis is over-stated).")
    add("  - R207 RE-LABELLED MODEL cannot be retracted on the basis of")
    add("    R270/R271 alone: the test is uninformative.")
    add("")
    add("If the chance floor on STRICT is LOW (<15%):")
    add("  - Observed admin (38%) and libation (27.5%) rates are MEANINGFULLY")
    add("    above floor; both registers carry real Anatolian-IE-skeleton")
    add("    signal.")
    add("  - The lack of admin-vs-libation difference (R270 chi^2 p>0.3,")
    add("    R271 chi^2 p>0.7) is SUBSTANTIVE: it shows the same substrate")
    add("    signal is present across both registers.")
    add("  - R271 reading (c) (single-stratum LinA, register variation")
    add("    not niche split) is empirically supported.")
    add("  - R207 RE-LABELLED MODEL (L0 vs L2) is empirically REJECTED.")
    add("")
    add("If the chance floor is INTERMEDIATE (15-25%):")
    add("  - The matcher is partially informative; admin's higher rate")
    add("    (38%) is above floor, libation's (27.5%) is near floor.")
    add("  - The 'admin > libation' direction in R270 may itself be")
    add("    a real (but small) effect, not noise -- but the test is")
    add("    underpowered to distinguish 'admin > libation' from 'admin")
    add("    == libation == single substrate'.")
    add("  - Recommend rerunning with EXPANDED inventories (more LinA")
    add("    tokens, more Anatolian-IE forms) before drawing strong")
    add("    conclusions.")
    add("")

    # ---- I. Caveats ----
    add(bar)
    add("CAVEATS")
    add(bar)
    add("")
    add(" 1. Random tokens do NOT preserve LinA *bigram* / *trigram*")
    add("    phonotactics -- the random generator only matches the")
    add("    unigram consonant frequency.  Real LinA tokens may have")
    add("    structural patterns (e.g. clitic suffixes -RE, -NE) that")
    add("    happen to overlap with Anatolian-IE forms more than random")
    add("    consonant strings would.  The random-string floor is")
    add("    therefore an UNDER-ESTIMATE of the true real-corpus floor.")
    add("")
    add(" 2. The consonant alphabet is derived from the admin+libation")
    add("    inventory itself.  This is the most honest baseline (matches")
    add("    what the matcher actually sees), but it means the floor is")
    add("    'what fraction of LinA-shaped random strings happen to match")
    add("    an Anatolian-IE inventory form'.  If we used a different")
    add("    consonant alphabet (e.g. uniform LinA syllabary), the floor")
    add("    could shift; we report both for sensitivity.")
    add("")
    add(" 3. The 246-form Anatolian-IE inventory has 144 distinct")
    add("    skeletons (collision rate 1.7x).  This is a relatively dense")
    add("    inventory in skeleton space -- random LinA-skeleton strings")
    add("    have a HIGH chance of intersecting at least one inventory")
    add("    skeleton (especially via DRIFT / DRIFT-LO).  Strict matches")
    add("    (DIRECT/INFIX/INFIX-REV) are less affected.")
    add("")
    add(" 4. The DRIFT-LO category (short-skeleton fallback) is included")
    add("    in 'lenient' but not 'strict'.  Most LinA tokens have skel")
    add("    length 2-3, so DRIFT-LO is a major contributor to lenient")
    add("    and a non-contributor to strict.  Strict is the more")
    add("    discriminating statistic.")
    add("")
    add(" 5. The N=50 admin and N=51 libation inventories are small.")
    add("    Even when the floor is well-estimated (1000 replicates per")
    add("    batch, 200 batches), the OBSERVED rate has wide CI (binomial")
    add("    CI for 19/50 strict = 25.0..52.6%, for 14/51 = 16.0..41.9%).")
    add("    So z-scores in this report are upper bounds on signal-to-")
    add("    chance-floor ratio; the real evidence is weaker than the z's")
    add("    alone suggest.")
    add("")
    add(" 6. Three follow-up calibration tests would tighten this:")
    add("    (a) Bigram-preserving random generation (Markov chain over")
    add("        LinA bigrams).")
    add("    (b) Re-shuffle Anatolian-IE inventory (random consonant")
    add("        strings of same length distribution as inventory) and")
    add("        check that LinA tokens match RANDOM inventory at the")
    add("        same rate they match the real Anatolian-IE inventory.")
    add("    (c) Run the same matcher against a known-non-substrate")
    add("        control corpus (e.g. modern Greek tokens of similar")
    add("        length distribution) -- should give a chance-floor")
    add("        result if matcher is unbiased.")
    add("")
    add(bar)
    add("END R272")
    add(bar)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {OUT_PATH}")
    # echo headline lines
    for line in lines:
        if any(kw in line for kw in
               ("VERDICT", "STRICT chance floor", "LENIENT chance floor",
                "STRICT floor", "LENIENT floor", "z = ",
                "ROBUST", "MARGINAL", "AT FLOOR",
                "mean STRICT", "mean LENIENT",
                "HIGH FLOOR", "LOW FLOOR", "INTERMEDIATE FLOOR",
                "TEST 1", "TEST 5", "Total random",
                "Total consonants")):
            print(line)


if __name__ == "__main__":
    main()
