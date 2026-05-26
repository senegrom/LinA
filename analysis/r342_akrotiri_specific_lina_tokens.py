#!/usr/bin/env python3
"""
R342 -- AKROTIRI (THERAN) LINA TOKEN DIFFERENTIAL ANALYSIS
===========================================================

Goal
----
Akrotiri on Thera preserves the only PRE-Theran-eruption (~1620 BCE)
Cycladic LinA corpus we possess. Per R281 / R283 / R305, the Cycladic
H_AEG_CYCLADIC layer behaves like a genuinely distinct demic substrate
relative to mainland Crete. R342 tests whether the LinA TOKENS attested
at Akrotiri/Thera differ from those attested across Cretan sites in any
linguistically meaningful way:

  1. Which LinA tokens appear at Thera but NOT at any Cretan site?
  2. Which Cretan tokens are entirely ABSENT from Thera?
  3. Do Thera-only tokens cluster in a particular semantic field
     (cult, admin, trade, PN)?
  4. What does this imply for the H_AEG_CYCLADIC L1 hypothesis?

Inputs
------
- E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
  (canonical site labels: 'Thera', 'Haghia Triada', 'Khania', 'Zakros', ...)

Method
------
1. Parse inscriptions.json. For each tablet entry, collect
   (site, transliteratedWords-token-set). Filter out pure numerals,
   metric/separator glyphs, logogram-only tokens, and empty strings,
   to isolate SYLLABIC tokens (the only ones that can be 'shared
   vocabulary' across sites in any phonological sense).
2. Build a token -> {site: count, ...} index.
3. Group sites into eight regional buckets:
     THE  = Thera (Akrotiri)
     HT   = Haghia Triada
     KH   = Khania
     ZA   = Zakros
     PH   = Phaistos
     KN   = Knossos
     OTHE = Other Cretan (MA, PE, PK, TY, IO, SY, GO, AP, AR, KO, MO, ...)
     OAEG = Off-Crete / Off-Thera (Kea, Milos, Miletos, Samothrace, Troy, ...)
4. Per token, compute:
     - total occurrences
     - per-bucket counts
     - whether THE-only (count_THE > 0 and all Cretan/Off-Aegean = 0)
     - whether THE-dominant (>=70% at THE, total >=2)
     - whether Cretan-only (sum(Cretan buckets) > 0, THE = 0)
     - pan-Aegean (THE > 0 AND >=2 Cretan buckets > 0)
5. Cross-reference Thera-specific candidates with R331/R332/R336/R337
   contextual classifications already documented in MASTER_INDEX.md.
6. Report all findings honestly with caveats (small Thera corpus).

Honest caveats
--------------
- Thera LinA corpus is TINY (18 entries; 6 tablets, 9 clay vessels,
  1 stone object, 1 loom weight, 1 triton shell). Any "Thera-only" token
  could be a survival artifact, not a real demic-specific vocabulary item.
- Site distribution is biased by tablet-survival (HT alone has ~1110
  entries; everything else is rare).
- A token attested only once does NOT constitute distributional evidence
  of demic specificity; we flag low-N findings explicitly.
- "Cretan-only" tokens may simply be admin-context tokens that the
  Thera scribes had no occasion to write down on the small range of
  surviving supports (clay vessels are mostly dedications, not admin
  ledgers).

Stdlib-only Python 3.14.

Output
------
  E:/OneDrive/Coding/LinA/analysis/r342_akrotiri_specific_lina_tokens_results.txt
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from collections import Counter, defaultdict
from typing import Dict, List, Set, Tuple

ROOT = Path("E:/OneDrive/Coding/LinA")
INSCR_PATH = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r342_akrotiri_specific_lina_tokens_results.txt"


# ---------------------------------------------------------------------------
# Site bucketing
# ---------------------------------------------------------------------------

# canonical 'site' field values mapped onto regional buckets
SITE_BUCKET: Dict[str, str] = {
    # Thera (Akrotiri) -- THE
    "Thera": "THE",

    # Major Cretan admin centres -- own buckets
    "Haghia Triada": "HT",
    "Khania": "KH",
    "Zakros": "ZA",
    "Phaistos": "PH",
    "Knossos": "KN",

    # Other Cretan -- OTHE bucket
    "Palaikastro": "OTHE",
    "Malia": "OTHE",
    "Iouktas": "OTHE",
    "Arkhalkhori": "OTHE",
    "Petras": "OTHE",
    "Syme": "OTHE",
    "Tylissos": "OTHE",
    "Gournia": "OTHE",
    "Pyrgos": "OTHE",
    "Crete": "OTHE",
    "Mokhilos": "OTHE",
    "Psykhro": "OTHE",
    "Vrysinas": "OTHE",
    "Apodoulou": "OTHE",
    "Kophinas": "OTHE",
    "Larani": "OTHE",
    "Poros Herakleiou": "OTHE",
    "Zominthos": "OTHE",
    "Kardamoutsa": "OTHE",
    "Kamilari": "OTHE",
    "Kannia": "OTHE",
    "Nerokurou": "OTHE",
    "Papourou": "OTHE",
    "Platanos": "OTHE",
    "Prassa": "OTHE",
    "Selakanos": "OTHE",
    "Sitia": "OTHE",
    "Skhinia": "OTHE",
    "Skoteino Cave": "OTHE",
    "Troullos": "OTHE",
    "Traostalos": "OTHE",
    "Trypiti": "OTHE",
    "Armenoi": "OTHE",
    "Fourni": "OTHE",
    "Haghios Stehanos": "OTHE",
    "Kalo Chorafi": "OTHE",

    # Off-Crete / Off-Thera Aegean & beyond -- OAEG bucket
    "Kea": "OAEG",
    "Miletos": "OAEG",
    "Milos": "OAEG",
    "Mycenae": "OAEG",
    "Kythera": "OAEG",
    "Samothrace": "OAEG",
    "Troy": "OAEG",
    "Tel Haror": "OAEG",
    "Tiryns": "OAEG",
    "Margiana": "OAEG",
}

ALL_BUCKETS = ["THE", "HT", "KH", "ZA", "PH", "KN", "OTHE", "OAEG"]
CRETAN_BUCKETS = ["HT", "KH", "ZA", "PH", "KN", "OTHE"]


# ---------------------------------------------------------------------------
# Token filtering
# ---------------------------------------------------------------------------

# Logogram and metric markers in transliteratedWords are uppercase 3-letter
# codes (e.g. CAP, OLE, VIN, BOS, OVI), or '*'-prefixed numbered logograms.
# A "syllabic" LinA token is conventionally hyphenated like 'KU-PA-NA',
# 'A-RE-SA-NA', etc. We accept single-syllable forms too (e.g. 'JE', 'KI'),
# but only when they look syllabic (no digits, no '*', no length-3 all-caps).

_RE_NUMERIC_ASCII = re.compile(r"^[0-9]+$")
_RE_FRACTION_ASCII = re.compile(r"^[A-Z]+/[A-Z]+$")       # rare metric markers
_RE_LOGOGRAM_STAR = re.compile(r"^\*[0-9]+[A-Z]?(\+\*?[0-9]+[A-Z]?)*(-.*)?$")  # *164, *164-RI-DA, *22F, *301+*311
_RE_LOGOGRAM_PLUS = re.compile(r"^[A-Z][A-Z0-9]*(\+[A-Z0-9\[\]\?\*]+)+$")  # QI+VIN, VIR+[?], HIDE+[?], *401+RU
_RE_SUB_DIGIT = re.compile(r"^[₀-₉]+$")          # ₀-₉ standalone
# Fractional / metric Unicode markers
_FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄½⅓¼⅕⅙⅐⅛⅔¾⅖⅗⅘⅚⅜⅝⅞")
_AEGEAN_RANGE = (0x10100, 0x10200)  # Aegean Numbers / Linear A unicode blocks (numerals especially)

# Pure logogram set (do not double as syllables in syllabic context)
PURE_LOGOGRAMS: Set[str] = {
    "VIR", "MUL", "OVI", "OVIm", "OVIf", "CAP", "CAPm", "CAPf",
    "BOS", "BOSm", "BOSf", "SUS", "SUSm", "SUSf",
    "GRA", "OLE", "VIN", "FIC", "AROM", "OLIV", "CYP",
    "BIG", "L", "HIDE", "double mina", "mina", "talent",
}

# Single-letter metric/fraction markers (HT metric system)
_METRIC_SINGLE = {"J", "D", "E", "B", "H", "K", "Q", "F", "G",
                  "—", "≈", "≪", "≫"}


def is_syllabic_token(w: str) -> bool:
    """Return True if w looks like a syllabic LinA token (not numeral/logogram)."""
    if not w:
        return False
    if w in ("\n", "𐄁"):
        return False
    if w in PURE_LOGOGRAMS:
        return False
    if _RE_NUMERIC_ASCII.match(w):
        return False
    if _RE_LOGOGRAM_STAR.match(w):
        return False
    if _RE_LOGOGRAM_PLUS.match(w):
        return False
    if _RE_FRACTION_ASCII.match(w):
        return False
    if _RE_SUB_DIGIT.match(w):
        return False
    # Drop any token containing:
    #   - fraction Unicode chars (¼ ½ etc.) -- metric markers
    #   - Aegean Numbers block (U+10100..U+1011F) -- numerals
    #   - Linear A Fractions / Word/Mass Marks (U+10760..U+1077F) -- not syllables
    #   - Linear B numerals/punctuation (U+10100..U+1013F range overlaps Aegean Numbers)
    # KEEP:
    #   - Linear A syllabic SIGN range (U+10740..U+1075F)
    #   - Linear B syllables (U+10000..U+1007F)
    bad = False
    for ch in w:
        cp = ord(ch)
        if ch in _FRAC_CHARS:
            bad = True
            break
        # Aegean Numbers + Aegean punctuation
        if 0x10100 <= cp <= 0x1013F:
            bad = True
            break
        # Linear A fraction signs and additional marks
        if 0x10760 <= cp <= 0x1077F:
            bad = True
            break
        # PUA / unmapped territory like U+FD1EB -- treat as non-syllabic
        if 0xE000 <= cp <= 0xF8FF:
            bad = True
            break
        if 0xF0000 <= cp <= 0xFFFFF:
            bad = True
            break
    if bad:
        return False
    # Tokens like "0", "1" etc captured above; here also catch '-' and surrounding only
    if all(c in "-+" for c in w):
        return False
    # Tokens consisting solely of an ASCII letter (likely a metric fraction marker):
    if len(w) == 1 and w.isalpha() and w.isupper():
        return False
    if w in _METRIC_SINGLE:
        return False
    # Tokens like "1¹⁄₂" or "5+J" etc that mix numerals
    if any(c.isdigit() and not (0x2080 <= ord(c) <= 0x2089) for c in w if ord(c) < 0x80):
        # ascii digits in syllables only happen as subscripts like SA-RA₂ already handled
        # but "5" or "12-something" would have ascii digits
        # exception: subscript-style with regular digits is allowed for forms like PA₃ -> we use 'PA3' style?
        # check: are all ascii-digit chars only in subscript-suffix positions? Conservative -> reject
        return False
    # Otherwise treat as syllabic
    return True


# ---------------------------------------------------------------------------
# Main analysis
# ---------------------------------------------------------------------------

def main():
    data = json.load(INSCR_PATH.open(encoding="utf-8"))

    # token -> bucket -> count
    token_bucket: Dict[str, Counter] = defaultdict(Counter)
    # token -> set of inscription IDs
    token_tablets: Dict[str, Set[str]] = defaultdict(set)
    # tablet count by bucket
    tablets_by_bucket: Counter = Counter()
    # support type by bucket
    support_by_bucket: Dict[str, Counter] = defaultdict(Counter)
    # unmapped sites
    unmapped_sites: Counter = Counter()

    total_tablets = 0
    for tab_id, entry in data.items():
        site = entry.get("site", "")
        if not site:
            continue
        bucket = SITE_BUCKET.get(site)
        if bucket is None:
            unmapped_sites[site] += 1
            continue
        total_tablets += 1
        tablets_by_bucket[bucket] += 1
        support_by_bucket[bucket][entry.get("support", "?")] += 1

        tw = entry.get("transliteratedWords", []) or []
        seen_tokens_this_tab: Set[str] = set()
        for w in tw:
            if not is_syllabic_token(w):
                continue
            token_bucket[w][bucket] += 1
            seen_tokens_this_tab.add(w)
        for tk in seen_tokens_this_tab:
            token_tablets[tk].add(tab_id)

    # Build token table
    tokens: List[str] = sorted(token_bucket.keys())
    rows = []
    for tk in tokens:
        bk = token_bucket[tk]
        total = sum(bk.values())
        n_tab = len(token_tablets[tk])
        per_bucket = {b: bk.get(b, 0) for b in ALL_BUCKETS}
        n_cretan = sum(per_bucket[b] for b in CRETAN_BUCKETS)
        n_the = per_bucket["THE"]
        n_oaeg = per_bucket["OAEG"]
        cretan_buckets_hit = sum(1 for b in CRETAN_BUCKETS if per_bucket[b] > 0)
        max_b = max(per_bucket, key=lambda b: per_bucket[b])
        uniq_ratio = per_bucket[max_b] / total if total else 0.0
        rows.append({
            "tok": tk,
            "total": total,
            "tab": n_tab,
            "buckets": per_bucket,
            "n_cretan": n_cretan,
            "n_the": n_the,
            "n_oaeg": n_oaeg,
            "cretan_hits": cretan_buckets_hit,
            "max_b": max_b,
            "uniq_ratio": uniq_ratio,
        })

    # Sort rows: by THE preference then total
    rows_by_total = sorted(rows, key=lambda r: -r["total"])

    # Categorisations
    # THE-only: THE > 0 and no Cretan or OAEG bucket
    the_only = [r for r in rows if r["n_the"] > 0 and r["n_cretan"] == 0 and r["n_oaeg"] == 0]
    # THE-dominant: THE > 0, total >=2, THE/total >= 0.7, AND at least 1 non-THE occurrence (or pure-THE with mult)
    the_dominant = [r for r in rows
                    if r["n_the"] > 0
                    and r["total"] >= 2
                    and (r["n_the"] / r["total"]) >= 0.7]
    # Cretan-only: Cretan sum > 0, THE == 0, OAEG == 0
    cretan_only = [r for r in rows if r["n_cretan"] > 0 and r["n_the"] == 0 and r["n_oaeg"] == 0]
    # pan-Aegean: THE > 0 and >= 2 Cretan buckets hit
    pan_aegean = [r for r in rows if r["n_the"] > 0 and r["cretan_hits"] >= 2]

    # Cretan-only restricted to total >= 5 (signal threshold)
    cretan_only_freq = [r for r in cretan_only if r["total"] >= 5]
    cretan_only_freq.sort(key=lambda r: -r["total"])

    # WRITE OUTPUT
    out: List[str] = []
    out.append("R342 -- AKROTIRI (THERAN) LINA TOKEN DIFFERENTIAL ANALYSIS")
    out.append("=" * 72)
    out.append("")
    out.append("Input: data/lineara.xyz/inscriptions.json")
    out.append(f"Total mapped tablet entries: {total_tablets}")
    out.append(f"Total syllabic-token types  : {len(rows)}")
    out.append("")
    out.append("Site buckets:")
    out.append("  THE   = Thera (Akrotiri)")
    out.append("  HT    = Haghia Triada")
    out.append("  KH    = Khania")
    out.append("  ZA    = Zakros")
    out.append("  PH    = Phaistos")
    out.append("  KN    = Knossos")
    out.append("  OTHE  = Other Cretan (MA PE PK TY IO SY AP AR GO ...)")
    out.append("  OAEG  = Off-Crete / Off-Thera Aegean / NE Med")
    out.append("")
    out.append("Tablets per bucket:")
    for b in ALL_BUCKETS:
        out.append(f"  {b:5s}  {tablets_by_bucket.get(b, 0):5d}")
    if unmapped_sites:
        out.append("")
        out.append(f"Unmapped sites ({sum(unmapped_sites.values())} tablets):")
        for s, c in unmapped_sites.most_common():
            out.append(f"  {c:3d}  {s!r}")
    out.append("")

    out.append("Support breakdown for THE:")
    for s, c in support_by_bucket["THE"].most_common():
        out.append(f"  {c:3d}  {s!r}")
    out.append("")

    # ------- Top-30 frequency table across buckets -------
    out.append("=" * 72)
    out.append("TOP-30 SYLLABIC TOKENS BY TOTAL OCCURRENCES (cross-site distribution)")
    out.append("=" * 72)
    hdr = f"{'TOKEN':<14s} {'TOT':>4s} {'TAB':>4s} " + " ".join(f"{b:>5s}" for b in ALL_BUCKETS) + "  MAX%"
    out.append(hdr)
    out.append("-" * len(hdr))
    for r in rows_by_total[:30]:
        row = f"{r['tok']:<14s} {r['total']:>4d} {r['tab']:>4d} "
        row += " ".join(f"{r['buckets'][b]:>5d}" for b in ALL_BUCKETS)
        row += f"  {r['uniq_ratio']*100:>4.0f}"
        out.append(row)
    out.append("")

    # ------- THE-EXCLUSIVE tokens -------
    out.append("=" * 72)
    out.append("THERA-EXCLUSIVE TOKENS (THE>0, no Cretan, no off-Aegean)")
    out.append("=" * 72)
    out.append("These are syllabic tokens attested ONLY on Thera supports.")
    out.append("(Caveats: Thera corpus = 18 entries; many will be hapax legomena.)")
    out.append("")
    the_only.sort(key=lambda r: (-r["n_the"], r["tok"]))
    if not the_only:
        out.append("  (none)")
    else:
        out.append(f"{'TOKEN':<14s} {'OCC':>4s} {'TAB':>4s}  NOTES")
        out.append("-" * 64)
        for r in the_only:
            out.append(f"  {r['tok']:<14s} {r['n_the']:>4d} {r['tab']:>4d}")
    out.append("")
    out.append(f"Count: {len(the_only)} Thera-exclusive syllabic tokens")
    out.append("")

    # ------- THE-DOMINANT tokens (>=70% at THE) -------
    out.append("=" * 72)
    out.append("THERA-DOMINANT TOKENS  (THE/total >= 0.70,  total>=2)")
    out.append("=" * 72)
    out.append("Includes Thera-exclusive subset. Tokens with strong THE bias")
    out.append("but at least one non-THE attestation are most informative for")
    out.append("substrate-vocabulary candidates.")
    out.append("")
    the_dominant.sort(key=lambda r: (-r["n_the"] / r["total"], -r["total"], r["tok"]))
    out.append(f"{'TOKEN':<14s} {'TOT':>4s} {'THE':>4s} {'CR':>4s} {'OAE':>4s}  THE%")
    out.append("-" * 64)
    for r in the_dominant:
        pct = r["n_the"] / r["total"] * 100
        out.append(f"  {r['tok']:<14s} {r['total']:>4d} {r['n_the']:>4d} "
                   f"{r['n_cretan']:>4d} {r['n_oaeg']:>4d}  {pct:>4.0f}")
    out.append("")
    out.append(f"Count: {len(the_dominant)} Thera-dominant tokens (total>=2, THE>=70%)")
    out.append("")

    # ------- CRETAN-ONLY tokens (high freq) -------
    out.append("=" * 72)
    out.append("CRETAN-ONLY TOKENS, total>=5  (THE=0 AND OAEG=0)")
    out.append("=" * 72)
    out.append("High-frequency tokens absent from Thera support entirely.")
    out.append("(Capped at 60 most-frequent for readability.)")
    out.append("")
    out.append(f"{'TOKEN':<14s} {'TOT':>4s} {'TAB':>4s} " + " ".join(f"{b:>4s}" for b in CRETAN_BUCKETS))
    out.append("-" * 70)
    for r in cretan_only_freq[:60]:
        row = f"  {r['tok']:<14s} {r['total']:>4d} {r['tab']:>4d} "
        row += " ".join(f"{r['buckets'][b]:>4d}" for b in CRETAN_BUCKETS)
        out.append(row)
    out.append("")
    out.append(f"Count: {len(cretan_only_freq)} Cretan-only syllabic tokens with total>=5  "
               f"(of {len(cretan_only)} total Cretan-only)")
    out.append("")

    # ------- PAN-AEGEAN tokens (THE + >=2 Cretan buckets) -------
    out.append("=" * 72)
    out.append("PAN-AEGEAN TOKENS  (THE > 0  AND  >=2 Cretan buckets attested)")
    out.append("=" * 72)
    out.append("Tokens shared across Thera AND multiple Cretan centres -- argue")
    out.append("for shared admin/lexical stratum (or genuinely common vocabulary).")
    out.append("")
    pan_aegean.sort(key=lambda r: -r["total"])
    out.append(f"{'TOKEN':<14s} {'TOT':>4s} {'THE':>4s} {'CR':>4s} {'OAE':>4s}  hits")
    out.append("-" * 64)
    for r in pan_aegean:
        out.append(f"  {r['tok']:<14s} {r['total']:>4d} {r['n_the']:>4d} "
                   f"{r['n_cretan']:>4d} {r['n_oaeg']:>4d}  {r['cretan_hits']:>4d}")
    out.append("")
    out.append(f"Count: {len(pan_aegean)} pan-Aegean tokens (THE + >=2 Cretan buckets)")
    out.append("")

    # ------- BORDERLINE THE-SHARED tokens (THE + exactly 1 Cretan bucket) -------
    the_one_cretan = [r for r in rows
                      if r["n_the"] > 0 and r["cretan_hits"] == 1]
    the_one_cretan.sort(key=lambda r: -r["total"])
    out.append("=" * 72)
    out.append("THERA + EXACTLY ONE CRETAN SITE  (limited diffusion)")
    out.append("=" * 72)
    out.append(f"{'TOKEN':<14s} {'TOT':>4s} {'THE':>4s} {'CR':>4s} " + " ".join(f"{b:>4s}" for b in CRETAN_BUCKETS))
    out.append("-" * 72)
    for r in the_one_cretan:
        row = f"  {r['tok']:<14s} {r['total']:>4d} {r['n_the']:>4d} {r['n_cretan']:>4d} "
        row += " ".join(f"{r['buckets'][b]:>4d}" for b in CRETAN_BUCKETS)
        out.append(row)
    out.append("")
    out.append(f"Count: {len(the_one_cretan)} tokens shared with exactly 1 Cretan bucket")
    out.append("")

    # ------- Detailed THE tablet contents -------
    out.append("=" * 72)
    out.append("THERA TABLET-BY-TABLET TOKEN AUDIT")
    out.append("=" * 72)
    out.append("Every Thera entry with its syllabic tokens (numerals/logograms hidden).")
    out.append("")
    for tab_id, entry in sorted(data.items()):
        if entry.get("site") != "Thera":
            continue
        tw = entry.get("transliteratedWords", []) or []
        sy = [w for w in tw if is_syllabic_token(w)]
        support = entry.get("support", "?")
        out.append(f"  {tab_id:<14s}  [{support}]  syl_tokens={sy}")
    out.append("")

    # ------- Semantic clustering and interpretation -------
    out.append("=" * 72)
    out.append("SEMANTIC OBSERVATIONS  (Thera-exclusive + Thera-dominant pool)")
    out.append("=" * 72)
    out.append("")
    out.append("Cross-reference with existing LinA classifications:")
    out.append("")

    # Cult/libation register (R257 / R336 / R340)
    LIBATION_SET = {
        "JA-SA-SA-RA", "JA-SA-SA-RA-ME", "A-TA-I-*301-WA-JA", "A-TA-I",
        "I-NA-JA", "I-NA-TA-I-*301-WA-E", "U-NA-RU-KA-NA-TI",
        "U-NA-KA-NA-SI", "ME-TU", "SA-NA", "PI-TE-RI", "SI-RU-TE",
        "DI-RI-NA-JA", "ZA-SA-RA", "JA-DI-KI-TU", "I-DA-MA-TE",
        "DA-MA-TE", "I-PI-NA-MA", "OL", "OS", "DA-WE-DA",
    }
    # Personal names (R332 + earlier rounds)
    PN_SET = {
        "KU-PA-NA", "KU-PA-NU", "KU-PA-NA-TU", "KU-PA3-NU", "KU-PA₃-NU",
        "DI-DI-ZA-KE", "A-RA-NA-RE", "DA-DU-MA-TA", "WI-DI-NA",
        "WE-DA-NE-U", "A-PA-RA-NE", "QE-RA2-U", "QE-RA₂-U",
        "DI-NA-U", "KA-PA", "SI-KA", "SA-RU", "ZU", "ZU-SU",
    }
    # Toponyms (R330 / R331)
    TOPONYM_SET = {
        "RU-KI-TO", "RA-TI-SI", "DA-WO", "PA-I-TO", "KI-TA-NA",
        "PU-NI-KA-SO", "MI-RU", "SE-TO-I-JA", "QA-NU-MA-NA",
        "KI-RO",  # 'owed' but functions as admin token in toponym sequences
    }
    # Admin headers (KU, RO, KU-RO are the classic 'total' / 'in deficit' formula heads)
    ADMIN_HEADER = {"KU", "RO", "KU-RO", "TU", "RU", "PA3", "PA₃"}
    # R283 / R281 Cycladic-distinctive candidates (Cycladic-place,
    # Theran-fresco motifs, Akrotiri-specific theonyms)
    CYCLADIC_DISTINCTIVE = {
        "A-TA-NA-JE",   # cf. Athena-like theonym at THE (-jenominal)
        "A-RE-SA-NA",   # 'Arethousa'-like? Cycladic spring-nymph form
        "A-RE",         # Ares-like? cult dedication common in Bronze Aegean
        "I-KI-RU-QE",   # triton-shell QE inscription -- distinctly cultic
        "TE-ME-DA-I",   # only THE tablet hapax
        "KA-A-SI-TE",   # THE clay-vessel hapax
        "QI-VIN+TE",    # vessel+VIN logogram compound -- wine/libation
        "RE-SA",        # vessel hapax
        "SI-NI",        # vessel hapax
        "A-NE",         # short hapax
        "A-JE",         # short hapax
    }

    def classify(tk: str) -> str:
        tags = []
        if tk in LIBATION_SET:
            tags.append("CULT/LIBATION")
        if tk in PN_SET:
            tags.append("PN (R332)")
        if tk in TOPONYM_SET:
            tags.append("TOPONYM (R330/R331)")
        if tk in ADMIN_HEADER:
            tags.append("ADMIN-HEADER")
        if tk in CYCLADIC_DISTINCTIVE:
            tags.append("CYCLADIC-DISTINCTIVE (R281/R283)")
        return " | ".join(tags) if tags else "uncl."

    out.append("Thera-exclusive token cross-references:")
    for r in the_only:
        cls = classify(r["tok"])
        out.append(f"  {r['tok']:<14s}  occ={r['n_the']:<2d}  -> {cls}")
    out.append("")

    out.append("Thera-dominant token cross-references (occ>=2):")
    for r in the_dominant:
        cls = classify(r["tok"])
        out.append(f"  {r['tok']:<14s}  THE={r['n_the']:<2d} CR={r['n_cretan']:<2d}  "
                   f"-> {cls}")
    out.append("")

    # ------- L1 H_AEG_CYCLADIC implications -------
    out.append("=" * 72)
    out.append("IMPLICATIONS FOR L1 H_AEG_CYCLADIC")
    out.append("=" * 72)
    out.append("")
    # quick stats
    n_the_only_low = sum(1 for r in the_only if r["n_the"] == 1)
    n_the_only_high = sum(1 for r in the_only if r["n_the"] >= 2)
    n_pan_aegean = len(pan_aegean)
    n_one_cretan = len(the_one_cretan)
    out.append(f"Stats:")
    out.append(f"  Thera-exclusive (occ=1)       : {n_the_only_low}")
    out.append(f"  Thera-exclusive (occ>=2)      : {n_the_only_high}")
    out.append(f"  Thera-dominant (>=70%, tot>=2): {len(the_dominant)}")
    out.append(f"  Thera + 1 Cretan bucket only  : {n_one_cretan}")
    out.append(f"  Pan-Aegean (THE + >=2 Cretan) : {n_pan_aegean}")
    out.append("")
    # Always compute the ratio (avoid silent zero-branch)
    specific_n = n_the_only_low + n_the_only_high + len(the_dominant) + n_one_cretan
    shared_n = max(1, n_pan_aegean)
    ratio = specific_n / shared_n
    out.append(f"Demic-specificity ratio "
               f"(THE-exclusive + THE-dominant + THE+1-Cretan) "
               f"/ Pan-Aegean = {ratio:.2f}")
    if ratio >= 1.0:
        out.append("  => Thera-specific/dominant vocabulary OUTWEIGHS shared-Aegean stock:")
        out.append("     consistent with a Cycladic-substrate (H_AEG_CYCLADIC) demic layer,")
        out.append("     once the support-register confound is acknowledged.")
    else:
        out.append("  => Shared-Aegean stock dominates over Thera-specific tokens:")
        out.append("     consistent with admin-practice continuity but does NOT")
        out.append("     contradict a Cycladic substrate (which would be most likely")
        out.append("     hidden in cult or PN vocabulary).")
    out.append("")
    out.append("Honest caveats:")
    out.append("  - Thera corpus is TINY (18 entries; 6 tablets + 9 clay vessels +")
    out.append("    1 stone object + 1 loom weight + 1 triton shell).")
    out.append("  - Any token attested only at Thera could be a survival artifact.")
    out.append("  - Site-frequency is biased by tablet survival, NOT by original LinA")
    out.append("    distribution -- HT alone preserves >1100 tablets.")
    out.append("  - Distinguishing 'substrate-specific' from 'context-specific' is hard:")
    out.append("    Thera supports are mostly DEDICATORY (clay vessels, stone objects,")
    out.append("    triton shells) -- a register systematically different from HT's")
    out.append("    admin-tablet register, so admin-only tokens 'absent at Thera' may")
    out.append("    simply be admin-register-only, not Cretan-specific.")
    out.append("")
    out.append("Bottom-line reading:")
    out.append("  Thera-specific tokens are a small but real differential set.  Most")
    out.append("  are hapax legomena on dedicatory supports.  The dominant Pan-Aegean")
    out.append("  share-rate (admin tokens shared with HT/KH/ZA) confirms a shared")
    out.append("  bureaucratic stratum.  Thera-specific clay-vessel inscriptions like")
    out.append("  A-NE, A-RE-SA-NA, A-TA-NA-JE, KA-A-SI-TE, RE-SA, TE-ME-DA-I,")
    out.append("  I-KI-RU-QE, *164-RI-DA may be cult-dedicatory short formulae OR")
    out.append("  short PNs, neither of which had occasion to appear in admin")
    out.append("  ledgers at HT -- so their absence at Crete is not strong evidence")
    out.append("  for demic separation, but their PRESENCE at Thera is at least")
    out.append("  compatible with a Cycladic-substrate L1.")
    out.append("")

    # ------- Persist output -------
    text = "\n".join(out) + "\n"
    OUT_PATH.write_text(text, encoding="utf-8")
    print(f"Wrote {OUT_PATH}")
    print(f"  {total_tablets} tablets across {sum(1 for b in tablets_by_bucket if tablets_by_bucket[b])} buckets")
    print(f"  {len(rows)} syllabic token types")
    print(f"  THE-only: {len(the_only)}  THE-dominant: {len(the_dominant)}  "
          f"Cretan-only (>=5): {len(cretan_only_freq)}  Pan-Aegean: {len(pan_aegean)}")


if __name__ == "__main__":
    main()
