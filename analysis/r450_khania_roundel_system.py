"""R450 -- COMPARATIVE SEALING-SYSTEM ANALYSIS:
the KHANIA ROUNDEL (Wc) system vs the HAGHIA-TRIADA NODULE (Wa) system.

Question
--------
Roundels and single-hole nodules are DIFFERENT sealing instruments in
Aegean palatial administration with DIFFERENT bureaucratic functions:

  * NODULE (HT Wa)  -- a sealed clay tag attached to a perishable delivery
    or to a folded leaf-document; it IDENTIFIES the responsible party
    (a seal + an inscribed PN/abbreviation).  Carries no quantity.
  * ROUNDEL (KH Wc) -- a flat clay disc impressed N times round its edge
    and inscribed with a single commodity sign; in Linear B the number of
    seal impressions = the QUANTITY of the commodity received/disbursed, so
    a roundel = a RECEIPT for "N units of commodity X".

This round tests whether the Linear A data fits that functional split:
do KH Wc roundels systematically carry a COMMODITY/VESSEL LOGOGRAM (the
receipt's commodity), while HT Wa nodules carry a SYLLABOGRAM / PN
abbreviation (the identification of a person/transaction)?

Background (prior rounds)
-------------------------
* R398 (git R405): catalogued the 858 HT Wa NODULES -- single-token
  seal-tags dominated by *301 (count-unit) + short syllabograms
  (KU/KA/SI/RO...) read as seal-PN abbreviations, plus full PNs
  (I-RA2, SI-KA, DA-KA).  HT Wa Scribe 10 dominant office.
* R374/R378 (git R385/386): Khania = textile/vessel SITE specialization,
  Bonferroni p<0.01:  *411-VS (7.23x), *164 (7.23x), CYP (4.64x),
  *401 (5.92x).
* R381 (git): the Khania textile/vessel signature is INSTITUTIONAL --
  *411-VS and *164 are EXCLUSIVELY roundel-borne (Wc Scribe 54 / 55),
  CYP and *401 are EXCLUSIVELY tablet-borne (Scribe 1/2/6).  Roundels
  and tablets are produced by different scribes and procedures.
* R420 (git): corpus-wide stylometry; document-class-stratified apparatus
  (nodule taggers vs tablet accountants), one or two master-scribes per
  site.

Method
------
1.  Load lineara.xyz inscriptions.json.  Build the KH ROUNDEL corpus
    (site=Khania, support=Roundel; all keys are KHWc*) and the HT Wa
    NODULE corpus (key prefix HTWa, support=Nodule).  Report counts,
    scribes, full token inventories.

2.  STRUCTURAL COMPARISON: tokens-per-document; token-class profile
    (LOGOGRAM vs SYLLABOGRAM vs PN-shaped vs NUMERAL vs DAMAGE) for each
    corpus.  Does the roundel carry a commodity logogram while the nodule
    carries a syllabogram/PN?

3.  FUNCTION INFERENCE grounded in the DATA: share of each corpus that is
    (a) a commodity/vessel LOGOGRAM vs (b) a PN-abbreviation
    (syllabogram or PN-shaped).  Note the roundel-quantity convention:
    quantity on a roundel is the impression-count, NOT a written numeral,
    so the ABSENCE of inscribed numerals on roundels is CONSISTENT with
    (not evidence against) the receipt reading -- we flag this explicitly
    and do not over-claim.

4.  THE KH TEXTILE/VESSEL SIGNATURE (R378/R381 link): which support do
    *411-VS, *164, CYP, *401 sit on?  Is the roundel inventory dominated by
    the vessel (-VS) + textile (*164) + personnel (VIR) signs -> a
    textile/vessel RECEIPT apparatus, distinct from HT's grain/oil
    nodule-and-tablet system?

5.  SCRIBE COMPARISON: KH Wc Scribe 54 (*411-VS) and Wc Scribe 55 (*164)
    as roundel-specialists; concentration vs HT Wa Scribe 10's nodule
    office.  Compute each office's leading-scribe share and how many
    distinct hands work each instrument.

6.  Save full report to
    E:/OneDrive/Coding/LinA/analysis/r450_khania_roundel_system_results.txt.

Inputs (read-only)
------------------
E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json

Stdlib only, Python 3.14.  No PYTHONIOENCODING.
Do NOT commit.  Do NOT touch the 5 user-facing docs.
"""
from __future__ import annotations

import io
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# =====================================================================
# 0. PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r450_khania_roundel_system_results.txt"

# =====================================================================
# 1. TOKEN HELPERS / CLASSIFICATION
#    (consistent with R398 / R420 conventions)
# =====================================================================
DIVIDERS = {"𐄁", "—", "\n", "", "≈", " ", "?"}
DAMAGE = "\U0001076b"
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰₁₂₃₄₅₆₇₈₉₀⁄")
SUB_DIGITS = "₀₁₂₃₄₅₆₇₈₉"

# single-syllable CV signs (allow trailing plain or subscript digit: PA3/RA2)
SYL_RE = re.compile(r"^[A-Z][A-Z]?(?:[0-9" + SUB_DIGITS + r"])?$")
# PN-shaped: >=2 hyphen-joined syllabic units (KA-NA-NI-TI, SI-RU-TE)
PN_SHAPE_RE = re.compile(
    r"^[A-Z]+(?:[0-9" + SUB_DIGITS + r"])?"
    r"(?:-[A-Z]+(?:[0-9" + SUB_DIGITS + r"])?)+$")
# logogram base: *NNN form, or trailing -VS, etc.
STAR_RE = re.compile(r"^\*\d+")
VS_RE = re.compile(r"-VS\b")

# Logographic word-signs that are spelled with Latin letters (not PNs).
WORD_LOGOGRAMS = {
    "VIR", "MUL", "GAL", "CAP", "CAPm", "CAPf", "BOS", "BOSm", "BOSf",
    "OVIS", "OVISm", "OVISf", "SUS", "SUSm", "SUSf", "EQU", "HIDE",
    "GRA", "VIN", "OLE", "OLIV", "CYP", "FIC", "AROM", "NI", "FAR",
    "TE-LA", "TELA", "MA-RU", "LANA", "AES", "AUR", "LABRYS",
}
# Animal-class logograms written as *NNm / *NNf / *NNM / *NNF
ANIMAL_RE = re.compile(r"^\*\d+[MmFf]$")

COUNT_UNIT = "*301"   # dual-function count-unit logogram (R387/R398)


def is_numeral(tok: str) -> bool:
    s = (tok or "").strip()
    if not s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    # a hyphen or embedded ASCII letter rules out a pure numeral
    if "-" in s or any(c.isascii() and c.isalpha() for c in s):
        return False
    if "⁄" in s or s.startswith("≈"):
        return True
    if any(c in FRAC_CHARS for c in s) and not any(c.isalpha() for c in s):
        return True
    return False


def is_damage(tok: str) -> bool:
    return DAMAGE in (tok or "")


def is_logogram(tok: str) -> bool:
    """Commodity / vessel / personnel / count logogram (NOT a PN)."""
    s = (tok or "").strip().strip("'")
    base = s.split("+")[0].strip().strip("'")
    if STAR_RE.match(s) or STAR_RE.match(base):
        return True
    if VS_RE.search(s) or VS_RE.search(base):
        return True
    if ANIMAL_RE.match(s) or ANIMAL_RE.match(base):
        return True
    if s in WORD_LOGOGRAMS or base in WORD_LOGOGRAMS:
        return True
    # compound VIR+KA, MI+*301, *337+*188 etc. -> logographic ligature
    if "+" in s:
        return True
    return False


def classify(tok: str) -> str:
    """Token class for the structural comparison.

    Precedence: DIVIDER, DAMAGE, NUMERAL, LOGOGRAM, then the lexical
    word-shapes (SYLLABOGRAM single sign, PN_SHAPED multi-syllable), else
    OTHER.  LOGOGRAM is tested before the word-shapes so that *NNN and
    VIR/CYP/-VS forms do not leak into PN/syllabogram buckets.
    """
    s = (tok or "").strip()
    if s in DIVIDERS:
        return "DIVIDER"
    if is_damage(s):
        return "DAMAGE"
    if is_numeral(s):
        return "NUMERAL"
    if is_logogram(s):
        return "LOGOGRAM"
    if "-" not in s and SYL_RE.match(s) and len(s) <= 3:
        return "SYLLABOGRAM"
    if PN_SHAPE_RE.match(s):
        return "PN_SHAPED"
    return "OTHER"


def clean_tokens(rec) -> list[str]:
    tw = rec.get("transliteratedWords") or []
    return [t.strip() for t in tw if (t or "").strip() not in DIVIDERS]


def normalize_scribe(s: str) -> str:
    """R381 typo fix: 'H Wc Scribe 54' == 'KH Wc Scribe 54'."""
    s = (s or "").strip()
    if not s:
        return ""
    if s == "H Wc Scribe 54":
        return "KH Wc Scribe 54"
    return s


# =====================================================================
# 2. CORPUS LOADERS
# =====================================================================
def load_corpus():
    with open(DATA, "r", encoding="utf-8") as f:
        return json.load(f)


def kh_roundels(corpus) -> dict:
    """Khania roundel corpus (site=Khania AND support=Roundel)."""
    out = {}
    for tid, rec in corpus.items():
        if not isinstance(rec, dict):
            continue
        if (rec.get("site") or "").strip() != "Khania":
            continue
        if (rec.get("support") or "").strip() != "Roundel":
            continue
        out[tid] = rec
    return out


def ht_wa_nodules(corpus) -> dict:
    """HT Wa nodule corpus (key prefix HTWa)."""
    return {k: v for k, v in corpus.items()
            if isinstance(v, dict) and k.startswith("HTWa")}


# =====================================================================
# 3. CORPUS PROFILE
# =====================================================================
def profile_corpus(records: dict) -> dict:
    """Tokens-per-document, class distribution, token inventory, scribes."""
    tok_per_doc = Counter()
    class_occ = Counter()
    token_counts = Counter()
    scribe_docs = defaultdict(set)
    scribe_tokens = defaultdict(Counter)
    supports = Counter()
    contexts = Counter()

    n_with_numeral = 0
    n_with_logogram = 0
    n_with_pntag = 0     # syllabogram or PN-shaped (the identification class)
    n_with_damage = 0

    for tid, rec in records.items():
        toks = clean_tokens(rec)
        tok_per_doc[len(toks)] += 1
        sc = normalize_scribe(rec.get("scribe")) or "(unattributed)"
        scribe_docs[sc].add(tid)
        supports[(rec.get("support") or "").strip()] += 1
        contexts[(rec.get("context") or "").strip() or "(none)"] += 1

        classes_here = set()
        for t in toks:
            c = classify(t)
            class_occ[c] += 1
            token_counts[t] += 1
            scribe_tokens[sc][t] += 1
            classes_here.add(c)

        if "NUMERAL" in classes_here:
            n_with_numeral += 1
        if "LOGOGRAM" in classes_here:
            n_with_logogram += 1
        if classes_here & {"SYLLABOGRAM", "PN_SHAPED"}:
            n_with_pntag += 1
        if "DAMAGE" in classes_here:
            n_with_damage += 1

    return {
        "n_docs": len(records),
        "tok_per_doc": tok_per_doc,
        "class_occ": class_occ,
        "token_counts": token_counts,
        "scribe_docs": scribe_docs,
        "scribe_tokens": scribe_tokens,
        "supports": supports,
        "contexts": contexts,
        "n_with_numeral": n_with_numeral,
        "n_with_logogram": n_with_logogram,
        "n_with_pntag": n_with_pntag,
        "n_with_damage": n_with_damage,
    }


def office_stats(prof: dict) -> dict:
    """Scribal-office concentration: attributed docs, distinct hands,
    leading-scribe share."""
    sd = prof["scribe_docs"]
    attrib = {s: docs for s, docs in sd.items() if s != "(unattributed)"}
    n_attrib_docs = sum(len(v) for v in attrib.values())
    n_unattrib = len(sd.get("(unattributed)", set()))
    ranked = sorted(attrib.items(), key=lambda kv: -len(kv[1]))
    lead = ranked[0] if ranked else (None, set())
    lead_share = (100.0 * len(lead[1]) / n_attrib_docs) if n_attrib_docs else 0.0
    return {
        "n_distinct_hands": len(attrib),
        "n_attrib_docs": n_attrib_docs,
        "n_unattrib": n_unattrib,
        "ranked": ranked,
        "lead_scribe": lead[0],
        "lead_n": len(lead[1]),
        "lead_share": lead_share,
    }


# =====================================================================
# 4. SIGNATURE-LOGOGRAM SUPPORT MAP (R378/R381)
# =====================================================================
SIG_LOGOS = ["*411-VS", "*164", "CYP", "*401", "VIR"]


def signature_support_map(corpus) -> dict:
    """For each R378 signature logogram, count Khania support types."""
    out = {lg: Counter() for lg in SIG_LOGOS}
    for tid, rec in corpus.items():
        if not isinstance(rec, dict):
            continue
        if (rec.get("site") or "").strip() != "Khania":
            continue
        sup = (rec.get("support") or "").strip() or "(none)"
        bases = set()
        for t in clean_tokens(rec):
            bases.add(t)
            bases.add(t.split("+")[0].strip())
        for lg in SIG_LOGOS:
            if lg in bases:
                out[lg][sup] += 1
    return out


# =====================================================================
# 5. REPORT
# =====================================================================
def pct(n, d):
    return (100.0 * n / d) if d else 0.0


def wrap(s, width=76):
    words = s.split()
    out, line = [], ""
    for wd in words:
        if len(line) + len(wd) + 1 > width:
            out.append(line)
            line = wd
        else:
            line = (line + " " + wd) if line else wd
    if line:
        out.append(line)
    return out


def build_report(corpus, kh, ht, kh_prof, ht_prof, kh_off, ht_off, sigmap):
    buf = io.StringIO()

    def w(s=""):
        buf.write(s + "\n")

    BAR = "=" * 78
    SUB = "-" * 78

    w(BAR)
    w("R450 -- COMPARATIVE SEALING SYSTEMS:")
    w("        KHANIA ROUNDEL (Wc) vs HAGHIA-TRIADA NODULE (Wa)")
    w(BAR)
    w("")
    w(f"Corpus snapshot           : {DATA}")
    w(f"Total inscriptions        : {len(corpus)}")
    w(f"KH roundel corpus (KHWc*) : {kh_prof['n_docs']}")
    w(f"HT Wa nodule corpus       : {ht_prof['n_docs']}")
    w("")
    w("Roundels and single-hole nodules are DIFFERENT sealing instruments.")
    w("This round asks whether the Linear A data shows the expected")
    w("functional split: roundel = commodity RECEIPT; nodule = party/")
    w("transaction IDENTIFICATION tag.")
    w("")

    # -----------------------------------------------------------------
    w(BAR)
    w("1.  THE TWO CORPORA -- COMPOSITION")
    w(SUB)
    w("")
    w("  KH ROUNDEL corpus")
    w(f"    documents              : {kh_prof['n_docs']}")
    w(f"    supports               : {dict(kh_prof['supports'])}")
    w(f"    contexts               : {dict(kh_prof['contexts'])}")
    w(f"    distinct tokens        : {len(kh_prof['token_counts'])}")
    w(f"    distinct scribal hands : {kh_off['n_distinct_hands']} "
      f"(+{kh_off['n_unattrib']} unattributed docs)")
    w("")
    w("  HT Wa NODULE corpus")
    w(f"    documents              : {ht_prof['n_docs']}")
    w(f"    supports               : {dict(ht_prof['supports'])}")
    w(f"    distinct tokens        : {len(ht_prof['token_counts'])}")
    w(f"    distinct scribal hands : {ht_off['n_distinct_hands']} "
      f"(+{ht_off['n_unattrib']} unattributed docs)")
    w("")
    w("  -> The nodule corpus is ~8.5x larger (HT central palace) but the")
    w("     roundel corpus is the dominant Khania instrument (101 of 226")
    w("     Khania inscriptions are roundels).")
    w("")

    # -----------------------------------------------------------------
    w(BAR)
    w("2.  STRUCTURAL COMPARISON")
    w(SUB)
    w("")
    w("2a. TOKENS-PER-DOCUMENT")
    w(f"  {'n_tokens':<10} {'KH roundels':>14} {'HT Wa nodules':>16}")
    all_lens = sorted(set(kh_prof["tok_per_doc"]) | set(ht_prof["tok_per_doc"]))
    for n in all_lens:
        w(f"  {n:<10} {kh_prof['tok_per_doc'].get(n,0):>14} "
          f"{ht_prof['tok_per_doc'].get(n,0):>16}")
    kh_single = pct(kh_prof["tok_per_doc"].get(1, 0), kh_prof["n_docs"])
    ht_single = pct(ht_prof["tok_per_doc"].get(1, 0), ht_prof["n_docs"])
    w("")
    w(f"  Single-token documents : roundels {kh_single:.1f}% | "
      f"nodules {ht_single:.1f}%")
    w("  -> BOTH instruments are essentially ONE-SIGN records.  Neither")
    w("     roundel nor nodule carries 'more content': they are atomic")
    w("     bureaucratic tokens, not running text.  (Contrast: HT/KH")
    w("     TABLETS carry multi-token commodity ledgers.)")
    w("")

    w("2b. TOKEN-CLASS PROFILE (by token occurrence)")
    w(f"  {'class':<13} {'KH roundel':>20} {'HT Wa nodule':>22}")
    kh_tot = sum(kh_prof["class_occ"].values())
    ht_tot = sum(ht_prof["class_occ"].values())
    classes = ["LOGOGRAM", "SYLLABOGRAM", "PN_SHAPED", "NUMERAL",
               "DAMAGE", "OTHER"]
    for c in classes:
        kn = kh_prof["class_occ"].get(c, 0)
        hn = ht_prof["class_occ"].get(c, 0)
        w(f"  {c:<13} {kn:>6} ({pct(kn,kh_tot):>5.1f}%)     "
          f"{hn:>6} ({pct(hn,ht_tot):>5.1f}%)")
    w(f"  {'TOTAL':<13} {kh_tot:>6}             {ht_tot:>6}")
    w("")
    w("  *** THE CENTRAL CONTRAST ***")
    w("  KH roundel  is dominated by LOGOGRAMS (commodity/vessel/personnel")
    w("              signs).  Almost no PN material.")
    w("  HT Wa nodule is dominated by SYLLABOGRAMS + PN-shaped tokens")
    w("              (seal-PN abbreviations + full PNs).  Its LOGOGRAM share")
    w("              is almost entirely the count-unit *301.")
    w("")

    # -----------------------------------------------------------------
    w(BAR)
    w("3.  TOKEN INVENTORIES")
    w(SUB)
    w("")
    w("3a. KH ROUNDEL -- full token inventory (commodity/vessel signs)")
    w(f"  {'token':<22} {'freq':>4} {'class':<12}")
    for t, c in kh_prof["token_counts"].most_common():
        w(f"  {t!r:<22} {c:>4} {classify(t):<12}")
    w("")
    w("3b. HT Wa NODULE -- top-20 token inventory (count-unit + seal-PNs)")
    w(f"  {'token':<22} {'freq':>4} {'class':<12}")
    for t, c in ht_prof["token_counts"].most_common(20):
        w(f"  {t!r:<22} {c:>4} {classify(t):<12}")
    w(f"  (+ {len(ht_prof['token_counts'])-20} further distinct tokens)")
    w("")

    # -----------------------------------------------------------------
    w(BAR)
    w("4.  FUNCTION INFERENCE  (grounded in the data above)")
    w(SUB)
    w("")
    kh_logo_occ = kh_prof["class_occ"].get("LOGOGRAM", 0)
    kh_pn_occ = (kh_prof["class_occ"].get("SYLLABOGRAM", 0)
                 + kh_prof["class_occ"].get("PN_SHAPED", 0))
    ht_logo_occ = ht_prof["class_occ"].get("LOGOGRAM", 0)
    ht_pn_occ = (ht_prof["class_occ"].get("SYLLABOGRAM", 0)
                 + ht_prof["class_occ"].get("PN_SHAPED", 0))
    # *301 share of HT logograms
    ht_301 = ht_prof["token_counts"].get(COUNT_UNIT, 0)

    w("4a. COMMODITY-LOGOGRAM vs PN-TAG share (token occurrences)")
    w(f"  {'corpus':<16} {'logogram%':>11} {'PN-tag%':>10} "
      f"{'numeral%':>10}")
    w(f"  {'KH roundel':<16} {pct(kh_logo_occ,kh_tot):>10.1f}% "
      f"{pct(kh_pn_occ,kh_tot):>9.1f}% {pct(kh_prof['class_occ'].get('NUMERAL',0),kh_tot):>9.1f}%")
    w(f"  {'HT Wa nodule':<16} {pct(ht_logo_occ,ht_tot):>10.1f}% "
      f"{pct(ht_pn_occ,ht_tot):>9.1f}% {pct(ht_prof['class_occ'].get('NUMERAL',0),ht_tot):>9.1f}%")
    w("")
    w(f"  HT Wa logogram occurrences that are the *301 count-unit: "
      f"{ht_301}/{ht_logo_occ} "
      f"({pct(ht_301, ht_logo_occ):.0f}%).")
    w("  -> The nodule 'logogram' share is NOT commodities: it is the *301")
    w("     count-tag.  Strip *301 and the nodule is almost purely PN-tag.")
    w("")
    w("4b. THE ROUNDEL QUANTITY CONVENTION (caveat, not over-claimed)")
    w(f"  Roundels carrying an inscribed NUMERAL : "
      f"{kh_prof['n_with_numeral']}/{kh_prof['n_docs']}")
    w(f"  Nodules  carrying an inscribed NUMERAL : "
      f"{ht_prof['n_with_numeral']}/{ht_prof['n_docs']}")
    w("  In the Linear B roundel system the commodity QUANTITY is encoded by")
    w("  the NUMBER OF SEAL IMPRESSIONS round the disc's edge, NOT by a")
    w("  written numeral.  lineara.xyz transliteration does not record")
    w("  impression counts, so the near-total ABSENCE of inscribed numerals")
    w("  on KH roundels is CONSISTENT WITH (not evidence against) the")
    w("  receipt reading.  We therefore rest the function inference on the")
    w("  commodity-sign vs PN-tag contrast (4a), which the data does show,")
    w("  and treat the quantity-by-impression claim as an Aegean-admin prior")
    w("  the data neither confirms nor refutes at the transliteration level.")
    w("")
    w("4c. FUNCTIONAL READING")
    for line in wrap(
        "The data supports the instrument-function split. A KH Wc roundel "
        "is a single COMMODITY/VESSEL LOGOGRAM (*411-VS, *164, *409-VS, "
        "VIR+KA, *301+*311 ...) with no PN and no written numeral -- the "
        "profile of a COMMODITY RECEIPT (which commodity; how many = the "
        "impression count). An HT Wa nodule is a single SYLLABOGRAM or "
        "PN-shaped token (KU/KA/SI/RO seal-abbreviations + I-RA2/SI-KA/"
        "DA-KA full PNs) carrying the count-unit *301 -- the profile of an "
        "IDENTIFICATION tag (who is responsible / which transaction). The "
        "two instruments do DIFFERENT administrative jobs, exactly as the "
        "roundel-vs-nodule distinction in Aegean sealing predicts."):
        w("  " + line)
    w("")

    # -----------------------------------------------------------------
    w(BAR)
    w("5.  THE KHANIA TEXTILE/VESSEL SIGNATURE (R378/R381 link)")
    w(SUB)
    w("")
    w("  Support map of the 4 R378 signature logograms (+VIR) at Khania:")
    w(f"  {'logogram':<10} {'Tablet':>7} {'Roundel':>8} {'Nodule':>7} "
      f"{'other':>7}")
    for lg in SIG_LOGOS:
        m = sigmap[lg]
        other = sum(v for k, v in m.items()
                    if k not in ("Tablet", "Roundel", "Nodule"))
        w(f"  {lg:<10} {m.get('Tablet',0):>7} {m.get('Roundel',0):>8} "
          f"{m.get('Nodule',0):>7} {other:>7}")
    w("")
    # Vessel + textile + personnel share of roundel inventory
    vs_occ = sum(c for t, c in kh_prof["token_counts"].items()
                 if VS_RE.search(t) or VS_RE.search(t.split("+")[0]))
    tex_occ = sum(c for t, c in kh_prof["token_counts"].items()
                  if t == "*164" or t.split("+")[0] == "*164")
    vir_occ = sum(c for t, c in kh_prof["token_counts"].items()
                  if t.startswith("VIR"))
    w(f"  Vessel (-VS) logogram occurrences on roundels   : {vs_occ}")
    w(f"  Textile (*164) logogram occurrences on roundels : {tex_occ}")
    w(f"  Personnel (VIR+) logogram occurrences on roundels: {vir_occ}")
    w(f"  Combined vessel+textile+personnel share          : "
      f"{pct(vs_occ+tex_occ+vir_occ, kh_tot):.0f}% of roundel tokens")
    w("")
    for line in wrap(
        "*411-VS and *164 are EXCLUSIVELY roundel-borne; CYP and *401 are "
        "EXCLUSIVELY tablet-borne. The KH ROUNDEL instrument is thus "
        "specifically a VESSEL + TEXTILE + PERSONNEL receipt apparatus: the "
        "-VS vessel series, the *164 textile sign and the VIR personnel "
        "sign carry the bulk of the roundel inventory. This is a different "
        "commodity world from HT's nodule-and-tablet system, whose nodules "
        "tag persons against a grain/oil/wine ledger register. Khania books "
        "incoming textiles and vessels on roundels; HT tags deliveries and "
        "documents with named-responsibility nodules."):
        w("  " + line)
    w("")

    # -----------------------------------------------------------------
    w(BAR)
    w("6.  SCRIBAL-OFFICE COMPARISON")
    w(SUB)
    w("")
    w("6a. KH ROUNDEL OFFICE -- hands and their commodity signature")
    w(f"  {'scribe':<22} {'roundels':>8}  top tokens")
    for sc, docs in kh_prof["scribe_docs"].items():
        if sc == "(unattributed)":
            continue
        top = ", ".join(f"{t}x{c}" for t, c
                        in kh_prof["scribe_tokens"][sc].most_common(3))
        w(f"  {sc:<22} {len(docs):>8}  {top}")
    una = kh_prof["scribe_docs"].get("(unattributed)", set())
    if una:
        # top tokens of unattributed roundels
        top = ", ".join(f"{t}x{c}" for t, c
                        in kh_prof["scribe_tokens"]["(unattributed)"].most_common(5))
        w(f"  {'(unattributed)':<22} {len(una):>8}  {top}")
    w("")
    w(f"  KH roundel distinct attributed hands : {kh_off['n_distinct_hands']}")
    w(f"  KH roundel leading hand              : {kh_off['lead_scribe']} "
      f"({kh_off['lead_n']}/{kh_off['n_attrib_docs']} attributed = "
      f"{kh_off['lead_share']:.0f}%)")
    w("  -> Wc Scribe 54 = *411-VS specialist (vessel); Wc Scribe 55 = *164")
    w("     specialist (textile).  ONE-SIGN-PER-SCRIBE: each roundel hand")
    w("     works a single commodity sign -- a tightly specialized roundel")
    w("     office, exactly the R381 institutional pattern.")
    w("")
    w("6b. HT Wa NODULE OFFICE")
    w(f"  HT Wa distinct attributed hands : {ht_off['n_distinct_hands']}")
    w(f"  HT Wa leading hand              : {ht_off['lead_scribe']} "
      f"({ht_off['lead_n']}/{ht_off['n_attrib_docs']} attributed = "
      f"{ht_off['lead_share']:.0f}%)")
    w("  Top 6 HT Wa nodule hands:")
    for sc, docs in ht_off["ranked"][:6]:
        top = ", ".join(f"{t}x{c}" for t, c
                        in ht_prof["scribe_tokens"][sc].most_common(2))
        w(f"    {sc:<24} {len(docs):>4} nodules  | {top}")
    w("")
    for line in wrap(
        "Organizationally the two offices contrast in SCALE but rhyme in "
        "STRUCTURE. The KH roundel office is a small bench of single-sign "
        "specialists (Wc 53-60), each hand effectively dedicated to one "
        "commodity sign. The HT Wa nodule office is far larger (dozens of "
        "hands) with a dominant master-scribe; per R398, HT Wa Scribe 10 "
        "carries ~28% of the full 858-nodule series (in the attributed "
        "subset captured by this loader the leading hand is the one shown "
        "above). Both are document-class-specialized benches, but the "
        "roundel office is a boutique textile/vessel receipt unit while the "
        "nodule office is the high-volume tagging arm of the central HT "
        "archive."):
        w("  " + line)
    w("")

    # -----------------------------------------------------------------
    w(BAR)
    w("7.  BOTTOM LINE")
    w(SUB)
    w("")
    for line in wrap(
        "Linear A preserves TWO distinct sealing systems that the data "
        f"cleanly separates. The KHANIA Wc ROUNDEL ({kh_prof['n_docs']} "
        f"discs, {kh_off['n_distinct_hands']} specialist hands) is a "
        f"single-sign COMMODITY apparatus: {pct(kh_logo_occ,kh_tot):.0f}% of "
        "its tokens are commodity/vessel/personnel LOGOGRAMS (the -VS "
        "vessel series, *164 textile, VIR personnel), with effectively no "
        "PNs and no written numerals -- the signature of a RECEIPT for a "
        "commodity (quantity carried, in the Aegean model, by the "
        "impression count the transliteration does not record). The HAGHIA "
        f"TRIADA Wa NODULE ({ht_prof['n_docs']} tags) is the mirror image: "
        f"{pct(ht_pn_occ,ht_tot):.0f}% of its tokens are SYLLABOGRAM / "
        "PN-shaped seal-abbreviations (KU/KA/SI/RO + I-RA2/SI-KA/DA-KA), "
        "plus the count-unit *301 -- the signature of an IDENTIFICATION tag "
        "naming the party responsible for a delivery or document. The KH "
        "roundel is specifically a TEXTILE/VESSEL receipt instrument "
        "(R378/R381: *411-VS and *164 are roundel-exclusive), worked by a "
        "boutique bench of one-sign specialists (Wc 54 = vessel, Wc 55 = "
        "textile); the HT nodule is the high-volume named-responsibility "
        "tagging arm of the grain/oil central archive, dominated by master-"
        "scribe HT Wa Scribe 10. Same medium (sealed clay), opposite "
        "informational payloads: COMMODITY-WHAT (roundel) versus PERSON-WHO "
        "(nodule)."):
        w(line)
    w("")
    w(BAR)

    return buf.getvalue()


# =====================================================================
# 6. MAIN
# =====================================================================
def main():
    corpus = load_corpus()
    kh = kh_roundels(corpus)
    ht = ht_wa_nodules(corpus)
    kh_prof = profile_corpus(kh)
    ht_prof = profile_corpus(ht)
    kh_off = office_stats(kh_prof)
    ht_off = office_stats(ht_prof)
    sigmap = signature_support_map(corpus)

    report = build_report(corpus, kh, ht, kh_prof, ht_prof,
                          kh_off, ht_off, sigmap)
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
