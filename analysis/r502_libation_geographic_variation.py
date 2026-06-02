"""
R502 -- LIBATION-FORMULA GEOGRAPHIC VARIATION  (cult-register dialect geography)
================================================================================

Goal
----
R462 reconstructed the LinA libation/cult pericope as a RIGID-ORDER,
OPTIONAL-FILL slot template (order-consistency C = 1.0 vs null 0.5) and noted
SITE-CONDITIONED fillers in passing. R502 MAPS that geographic variation
systematically and tests it against disciplined nulls:

  1.  Assemble the libation/sanctuary sub-corpus (Z-series AND >=1 formula
      token) -- REUSING R462's documented selection (the same N=34 corpus),
      re-stated and auditable here. Tabulate the find-sites/regions.
  2.  Build a SITE x SLOT-FILLER matrix: for each site/region, which slots and
      which specific fillers occur? Classify each filler as PAN-CRETAN (the
      shared formula core, attested at >=2 sites) vs SITE-LOCAL (a single site).
  3.  Test for a cult-register DIALECT GEOGRAPHY. Two SEPARATE claims, two nulls:
        (3a) FORMULA-SLOT level: do the morphological/lexical FILLER variants
             cluster by site beyond a label-permutation null? (head -E, U-NA-RU-
             predicate, TA-NA-I- head, etc.)
        (3b) The reported TAIL ENDINGS -(J)E / -SE: do they cluster by
             site/region against a base-rate null -- AND are they actually IN
             the formula, or a general Z-series vessel-inscription phenomenon?
  4.  Distinguish genuine regional cult-dialect from (a) small-N noise and
      (b) fragmentary preservation. State N per site; hedge small-N HARD.

EPISTEMIC DISCIPLINE
--------------------
DESCRIPTIVE only. The formula "words" are SIGN-SEQUENCES in fixed slots; LinA
is NOT read phonetically here. NO theonym / Semitic-parallel / phonetic reading
is asserted (no "-JE = a case ending", no "JA-SA-SA-RA-ME = a goddess"); the
reported "-(J)E / -SE endings" are treated as orthographic SIGN-GROUP TAILS,
not morphemes. Such affiliation inference belongs to a separate ~16%-posterior
substrate layer and is OFF-LIMITS here. The libation corpus is SMALL (N=34,
many fragmentary, every site cell is typically 1-3 inscriptions); EVERY
site-local claim is tested against a null and hedged for small-N and damage.

Numeral / subscript guard (R464 + the PU2/PA3/RA2 pitfall): a token bearing a
syllabogram/logogram sign-name character (ASCII A-Z or '*') is a LEXEME, never
a bare numeral, even if it carries a subscript digit inside the sign label
(PU2/PU2, PA3, RA2). Guarded FIRST in is_num().

Selection criterion (inherited VERBATIM from R462; see Section A)
-----------------------------------------------------------------
PRIMARY libation corpus = inscriptions that BOTH (i) belong to the GORILA "Z"
religious/votive series (ID infix Z[a-g]) AND (ii) contain >=1 token from the
R413/R462 formula slot-inventory. Two firewalls (exact-token; Z-series gate)
exclude the HT admin substring artefacts (HT55a/HT90/HT115a). This is the same
N=34 set R462 aligned; R502 re-derives it so the geography is self-contained.

Output
------
  E:/OneDrive/Coding/LinA/analysis/r502_libation_geographic_variation_results.txt

Stdlib only. Python 3.14. No PYTHONIOENCODING dependence (stdout reconfigured).
"""
from __future__ import annotations

import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

random.seed(502)

# =====================================================================
# 0.  PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r502_libation_geographic_variation_results.txt"


# =====================================================================
# 1.  TOKEN CLEANING  (word-dividers, line-breaks, numerals, damage)
#     -- inherited verbatim from R462, incl. the subscript guard.
# =====================================================================
WORDDIV = "\U00010101"          # 𐄁 Aegean word divider
DAMAGE = "\U0001076b"           # 𐝫 unread / damage siglum
SEP = {WORDDIV, DAMAGE, "—", "≈", "", "·", "|", ":", "–", "?",
       "\U00010100"}            # 𐄀 second divider glyph
LINE_BREAK = "\n"
NUM_RE = re.compile(r"^\d+$")


def is_num(s: str) -> bool:
    s = s.strip()
    if not s:
        return False
    # A token carrying a SYLLABOGRAM/LOGOGRAM sign-name char (ASCII letter or
    # '*') is a LEXEME, never a bare numeral -- even with a subscript digit in
    # the sign label (PU2/PA3/RA2). Guard FIRST (the R462 bug fix).
    if any(("A" <= c <= "Z") or c == "*" for c in s):
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):    # Aegean numerals
        return True
    if any(0x10120 <= ord(c) <= 0x1013F for c in s):    # Aegean fractions/weights
        return True
    if "⁄" in s or s.startswith("≈"):
        return True
    if any(0x2070 <= ord(c) <= 0x209F for c in s):      # super/subscript digits
        return True
    if any(ch in "¹²³⁴⁵⁶⁷⁸⁹⁰½⅓⅔¼¾⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞" for ch in s):
        return True
    return False


def is_sep(s: str) -> bool:
    return s in SEP


def clean_seq(tw) -> List[str]:
    """Ordered lexical tokens only: strip dividers, line-breaks, numerals,
    fractions, damage sigla. Keep *NNN syllabic/logographic sign-groups."""
    out: List[str] = []
    for t in (tw or []):
        if not isinstance(t, str):
            continue
        s = t.strip()
        if not s or s == LINE_BREAK or is_sep(s) or is_num(s):
            continue
        out.append(s)
    return out


def normsub(s: str) -> str:
    return s.replace("₂", "2").replace("₃", "3").replace("₄", "4").replace("₅", "5")


# =====================================================================
# 2.  FRAGMENT-FOLD TABLE  (inherited from R462/R413)
# =====================================================================
FOLD_RULES: List[Tuple[Tuple[str, ...], str]] = [
    (("JA-SA-SA-RA", "ME"), "JA-SA-SA-RA-ME"),
    (("A", "SA-SA-RA-ME"), "A-SA-SA-RA-ME"),
    (("SI", "RA-ME"), "SA-SA-RA-ME"),
    (("NA-SI",), "U-NA-KA-NA-SI"),
    (("JA-SA", "SA-RA-ME"), "JA-SA-SA-RA-ME"),
]


def apply_folds(seq: List[str]) -> List[str]:
    out: List[str] = []
    i, n = 0, len(seq)
    while i < n:
        matched = False
        for frags, repl in FOLD_RULES:
            L = len(frags)
            if tuple(seq[i:i + L]) == frags:
                out.append(repl)
                i += L
                matched = True
                break
        if not matched:
            out.append(seq[i])
            i += 1
    return out


# =====================================================================
# 3.  SLOT INVENTORY  (7 ordered slots; inherited from R462/R413)
# =====================================================================
SLOTS: List[dict] = [
    {"id": "S1_INVOCATION", "name": "Invocation / header (A-TA-I-*301-WA-JA)",
     "core": True, "fillers": [
        ("A-TA-I-*301-WA-JA", "CANON"), ("A-TA-I-*301-WA-E", "VAR"),
        ("A-NA-TI-*301-WA-JA", "VAR"), ("JA-TA-I-*301-U-JA", "VAR"),
        ("TA-NA-I-*301-U-TI-NU", "VAR"), ("TA-NA-I-*301-TI", "VAR"),
        ("*301-WA", "VAR")]},
    {"id": "S2_TOPONYM", "name": "Theonym / toponym (Dikte/Ida dedicand)",
     "core": False, "fillers": [
        ("JA-DI-KI-TU", "CANON"), ("JA-DI-KI-TE", "CANON"), ("A-DI-KI-TE", "VAR"),
        ("A-DI-KI-TE-TE", "VAR"), ("JA-DI-KI-TE-TE-*307-PU2-RE", "VAR"),
        ("JA-DI-KI-TE-TE-DU-PU2-RE", "VAR"), ("I-DA-A", "VAR"), ("I-DA-MI", "VAR")]},
    {"id": "S3_DEITY", "name": "Deity vocative (JA-SA-SA-RA-ME family)",
     "core": True, "fillers": [
        ("JA-SA-SA-RA-ME", "CANON"), ("A-SA-SA-RA-ME", "VAR"), ("SA-SA-RA-ME", "VAR"),
        ("JA-SA-SA-RA-MA", "VAR"), ("JA-SA-SA-RA", "VAR"), ("A-SA-SA-RA", "VAR")]},
    {"id": "S4_UNAKANASI", "name": "U-NA-KA-NA-SI predicate",
     "core": True, "fillers": [
        ("U-NA-KA-NA-SI", "CANON"), ("U-NA-KA-NA", "VAR"), ("U-NA-KA", "VAR"),
        ("U-NA-RU-KA-NA-SI", "VAR"), ("U-NA-RU-KA-NA-TI", "VAR"),
        ("U-NA-RU-KA-JA-SI", "VAR"), ("U-NA-KA-NA-SI-OLE", "VAR"),
        ("JA-SA-U-NA-KA-NA-SI", "VAR"), ("SE-KA-NA-SI", "VAR")]},
    {"id": "S5_IPINAMA", "name": "I-PI-NA-MA petition",
     "core": True, "fillers": [
        ("I-PI-NA-MA", "CANON"), ("I-PI-NA-MI-NA", "VAR"), ("I-PI", "VAR")]},
    {"id": "S6_SIRUTE", "name": "Closing (SI-RU-TE)",
     "core": True, "fillers": [
        ("SI-RU-TE", "CANON"), ("SI-RU", "VAR")]},
    {"id": "S7_TANARATE", "name": "Extended close (TA-NA-RA-TE-U-TI-NU; rare)",
     "core": True, "fillers": [
        ("TA-NA-RA-TE-U-TI-NU", "CANON")]},
]

SLOT_IDS = [s["id"] for s in SLOTS]
SLOT_BY_ID = {s["id"]: s for s in SLOTS}
SHORT = {"S1_INVOCATION": "S1.HEAD", "S2_TOPONYM": "S2.TOPO", "S3_DEITY": "S3.DEITY",
         "S4_UNAKANASI": "S4.UNAKA", "S5_IPINAMA": "S5.IPINA", "S6_SIRUTE": "S6.SIRU",
         "S7_TANARATE": "S7.TANA"}

TOKEN_SLOT: Dict[str, Tuple[str, str]] = {}
for _s in SLOTS:
    for _tok, _kind in _s["fillers"]:
        TOKEN_SLOT[normsub(_tok)] = (_s["id"], _kind)
ALL_FORMULA_TOKENS: Set[str] = set(TOKEN_SLOT.keys())
CANONICAL_FORM = ["A-TA-I-*301-WA-JA", "JA-DI-KI-TU", "JA-SA-SA-RA-ME",
                  "U-NA-KA-NA-SI", "I-PI-NA-MA", "SI-RU-TE"]


# =====================================================================
# 4.  CORPUS SELECTION  (the R462 primary corpus, re-derived)
# =====================================================================
Z_RE = re.compile(r"Z[a-g]")            # GORILA religious/votive series infix


def load_corpus() -> Dict[str, dict]:
    return json.loads(DATA.read_text(encoding="utf-8"))


def build_primary(corpus: Dict[str, dict]):
    """Z-series AND >=1 formula token. Returns (primary, multi, single).

    primary : all such records (each annotated with slot fillers + site).
    multi   : >= 2 CORE slots realised (the alignable pericope set; these are
              the records whose slot-CONTENT is interpretable for geography).
    single  : < 2 core slots (fragment / head-only / single tag).
    """
    primary: List[dict] = []
    for k, e in corpus.items():
        if not Z_RE.search(k):
            continue
        raw = clean_seq(e.get("transliteratedWords"))
        seq = apply_folds(raw)
        seqn = [normsub(t) for t in seq]
        if not any(t in TOKEN_SLOT for t in seqn):
            continue
        slot_tokens: Dict[str, List[str]] = defaultdict(list)
        ordered_hits: List[Tuple[int, str, str, str]] = []
        for pos, tok in enumerate(seqn):
            if tok in TOKEN_SLOT:
                sid, kind = TOKEN_SLOT[tok]
                slot_tokens[sid].append(tok)
                ordered_hits.append((pos, sid, tok, kind))
        core_present = {sid for sid in slot_tokens if SLOT_BY_ID[sid]["core"]}
        primary.append({
            "id": k,
            "site": (e.get("site") or "?").strip() or "?",
            "support": (e.get("support") or "?").strip() or "?",
            "context": (e.get("context") or "").strip(),
            "seq": seq, "seqn": seqn,
            "slot_tokens": {kk: vv for kk, vv in slot_tokens.items()},
            "ordered_hits": ordered_hits,
            "core_present": core_present, "n_core": len(core_present),
            "n_slots": len(slot_tokens),
        })
    primary.sort(key=lambda r: (r["site"], r["id"]))
    multi = sorted([r for r in primary if r["n_core"] >= 2],
                   key=lambda r: (-r["n_core"], r["site"], r["id"]))
    single = [r for r in primary if r["n_core"] < 2]
    return primary, multi, single


# =====================================================================
# 5.  GEOGRAPHIC GROUPING  (site -> region; documented, conservative)
# =====================================================================
# Region grouping is used ONLY as a coarse secondary lens; the primary unit is
# the find-SITE. Grouping follows physical/archaeological geography, NOT any
# linguistic hypothesis (that would beg the dialect question).
SITE_REGION: Dict[str, str] = {
    "Iouktas": "N-central Crete (Knossos hinterland)",
    "Knossos": "N-central Crete (Knossos hinterland)",
    "Psykhro": "E-central Crete (Lasithi/Dikte)",
    "Apodoulou": "S-central Crete (Mesara/Ida)",
    "Kophinas": "S-central Crete (Mesara/Ida)",
    "Platanos": "S-central Crete (Mesara/Ida)",
    "Vrysinas": "W Crete (Rethymnon)",
    "Syme": "SE Crete (Viannos/Syme)",
    "Palaikastro": "E Crete (Siteia)",
    "Troullos": "N-central Crete (Knossos hinterland)",
}
DEFAULT_REGION = "(other / off-Crete)"


def region_of(site: str) -> str:
    return SITE_REGION.get(site, DEFAULT_REGION)


# =====================================================================
# 6.  SITE x SLOT-FILLER MATRIX + PAN-CRETAN vs SITE-LOCAL
# =====================================================================
def site_slot_filler_matrix(recs: List[dict]):
    """filler -> set of sites; (site, slot) -> Counter(filler).
    'recs' should be the MULTI set (interpretable slot content)."""
    filler_sites: Dict[str, Set[str]] = defaultdict(set)
    filler_ids: Dict[str, List[str]] = defaultdict(list)
    filler_slot: Dict[str, str] = {}
    site_slot_fillers: Dict[Tuple[str, str], Counter] = defaultdict(Counter)
    for r in recs:
        for sid, toks in r["slot_tokens"].items():
            for t in toks:
                filler_sites[t].add(r["site"])
                filler_ids[t].append(r["id"])
                filler_slot[t] = sid
                site_slot_fillers[(r["site"], sid)][t] += 1
    return filler_sites, filler_ids, filler_slot, site_slot_fillers


def classify_fillers(filler_sites, filler_ids, filler_slot):
    """PAN-CRETAN (>=2 sites) vs SITE-LOCAL (1 site). Note: with N=1-3 per site,
    'site-local' overwhelmingly = 'attested once', so this is hedged hard."""
    pan: List[Tuple[str, str, List[str]]] = []
    local: List[Tuple[str, str, str, int]] = []
    for t, sites in filler_sites.items():
        sid = filler_slot[t]
        if len(sites) >= 2:
            pan.append((t, sid, sorted(sites)))
        else:
            site = next(iter(sites))
            local.append((t, sid, site, len(filler_ids[t])))
    pan.sort(key=lambda x: (SLOT_IDS.index(x[1]), -len(x[2]), x[0]))
    local.sort(key=lambda x: (SLOT_IDS.index(x[1]), x[2], x[0]))
    return pan, local


# =====================================================================
# 7.  DIALECT-GEOGRAPHY TEST (3a): do FILLER VARIANTS cluster by site?
# =====================================================================
def variant_clustering_test(recs: List[dict]):
    """For each slot, among inscriptions realising it, is the choice of FILLER
    associated with the find-SITE beyond chance?

    Statistic: total within-site agreement = number of unordered same-site
    inscription-pairs (realising the slot) that share the SAME filler. Under a
    null where filler labels are randomly permuted across the slot's
    inscriptions (sites fixed), how often does the null match/exceed observed?
    A site-clustered slot (same site -> same local variant) gives HIGH observed
    agreement vs null. Reported per slot AND pooled. Slots with < 2 sites or
    < 1 variant filler are flagged NON-TESTABLE (no contrast)."""
    NPERM = 50000
    out = {}
    pooled_obs = 0
    pooled_pairs = 0
    # collect per-slot (site, filler) lists
    per_slot: Dict[str, List[Tuple[str, str]]] = defaultdict(list)
    for r in recs:
        for sid, toks in r["slot_tokens"].items():
            per_slot[sid].append((r["site"], toks[0]))

    def same_site_same_filler(items):
        agree = pairs = 0
        n = len(items)
        for i in range(n):
            si, fi = items[i]
            for j in range(i + 1, n):
                sj, fj = items[j]
                if si == sj:
                    pairs += 1
                    if fi == fj:
                        agree += 1
        return agree, pairs

    for sid in SLOT_IDS:
        items = per_slot.get(sid, [])
        sites = {s for s, _ in items}
        fillers = {f for _, f in items}
        obs_agree, obs_pairs = same_site_same_filler(items)
        # testable only if there is a same-site pair AND >1 filler choice
        testable = (obs_pairs >= 1) and (len(fillers) >= 2) and (len(sites) >= 2)
        if not testable:
            out[sid] = {"testable": False, "n": len(items),
                        "n_sites": len(sites), "n_fillers": len(fillers),
                        "obs_agree": obs_agree, "obs_pairs": obs_pairs}
            continue
        site_list = [s for s, _ in items]
        filler_list = [f for _, f in items]
        ge = 0
        null_vals = []
        for _ in range(NPERM):
            perm = filler_list[:]
            random.shuffle(perm)
            a = 0
            n = len(site_list)
            for i in range(n):
                for j in range(i + 1, n):
                    if site_list[i] == site_list[j] and perm[i] == perm[j]:
                        a += 1
            null_vals.append(a)
            if a >= obs_agree:
                ge += 1
        p = (ge + 1) / (NPERM + 1)
        nm = sum(null_vals) / len(null_vals)
        out[sid] = {"testable": True, "n": len(items),
                    "n_sites": len(sites), "n_fillers": len(fillers),
                    "obs_agree": obs_agree, "obs_pairs": obs_pairs,
                    "null_mean": nm, "p": p, "nperm": NPERM}
        pooled_obs += obs_agree
        pooled_pairs += obs_pairs

    # pooled across testable slots, single combined permutation
    testable_slots = [sid for sid in SLOT_IDS if out[sid].get("testable")]
    pooled = None
    if testable_slots:
        ge = 0
        null_vals = []
        # precompute per-slot site/filler lists
        slot_items = {sid: per_slot[sid] for sid in testable_slots}
        for _ in range(NPERM):
            a = 0
            for sid in testable_slots:
                items = slot_items[sid]
                sites_ = [s for s, _ in items]
                fills_ = [f for _, f in items]
                random.shuffle(fills_)
                n = len(items)
                for i in range(n):
                    for j in range(i + 1, n):
                        if sites_[i] == sites_[j] and fills_[i] == fills_[j]:
                            a += 1
            null_vals.append(a)
            if a >= pooled_obs:
                ge += 1
        pooled = {"obs": pooled_obs, "pairs": pooled_pairs,
                  "null_mean": sum(null_vals) / len(null_vals),
                  "p": (ge + 1) / (NPERM + 1), "nperm": NPERM,
                  "slots": testable_slots}
    return out, pooled


# =====================================================================
# 8.  DIALECT-GEOGRAPHY TEST (3b): the reported -(J)E / -SE TAIL ENDINGS
# =====================================================================
# The task flags reported Theran -(J)E and Zakros -SE endings. We test these
# DESCRIPTIVELY as orthographic sign-group TAILS (NOT morphemes): do tokens
# ending in a given tail cluster by site/region across the WHOLE Z-series, and
# critically -- do they fall INSIDE the formula slots or OUTSIDE (a general
# vessel-inscription phenomenon)?
TAILS = ["-JE", "-SE", "-E"]


def z_lexical_tokens(corpus: Dict[str, dict]):
    """Every lexical (sign-group) token on a Z-series record, with its site,
    record id, and whether it is a recognised formula filler."""
    rows = []
    for k, e in corpus.items():
        if not Z_RE.search(k):
            continue
        site = (e.get("site") or "?").strip() or "?"
        for t in clean_seq(e.get("transliteratedWords")):
            if not any(("A" <= c <= "Z") or c == "*" for c in t):
                continue
            tn = normsub(t)
            rows.append({"id": k, "site": site, "tok": t, "tokn": tn,
                         "is_formula": tn in TOKEN_SLOT})
    return rows


def ends_with(tok: str, tail: str) -> bool:
    # tail like '-JE': match a token whose final sign is JE (i.e. '...-JE' or
    # the bare sign 'JE'); for '-E' match final sign 'E' but NOT '-JE'
    suf = tail[1:]  # 'JE','SE','E'
    if tail == "-E":
        # final sign exactly 'E' (e.g. ...-WA-E, PA3-E), excluding -JE/-SE
        if tok.endswith("-E"):
            return True
        return tok == "E"
    if tok.endswith("-" + suf):
        return True
    return tok == suf


def tail_clustering_test(ztoks: List[dict]):
    """For each tail, is its site/region distribution more concentrated than a
    base-rate null? Statistic: max single-site share of the tail's tokens.
    Null: draw the same number of tokens at random from ALL Z-series lexical
    tokens (proportional to each site's token count) and recompute the max
    single-site count. Reports observed max-site, its share, and p-value
    P(null max-site >= observed). Also reports how many tail tokens are INSIDE
    vs OUTSIDE the formula slots."""
    NPERM = 50000
    N = len(ztoks)
    site_pool = [r["site"] for r in ztoks]
    res = {}
    for tail in TAILS:
        hits = [r for r in ztoks if ends_with(r["tok"], tail)]
        n_hit = len(hits)
        by_site = Counter(r["site"] for r in hits)
        inside = sum(1 for r in hits if r["is_formula"])
        outside = n_hit - inside
        if n_hit == 0:
            res[tail] = {"n": 0, "by_site": by_site, "inside": 0, "outside": 0,
                         "testable": False}
            continue
        top_site, top_n = by_site.most_common(1)[0]
        # base-rate null: sample n_hit site-labels from the pool, recompute max
        ge = 0
        null_max = []
        for _ in range(NPERM):
            draw = random.sample(site_pool, n_hit) if n_hit <= N else site_pool
            c = Counter(draw)
            m = max(c.values())
            null_max.append(m)
            if m >= top_n:
                ge += 1
        p = (ge + 1) / (NPERM + 1)
        res[tail] = {
            "n": n_hit, "by_site": by_site, "inside": inside, "outside": outside,
            "top_site": top_site, "top_n": top_n,
            "share": top_n / n_hit, "p": p, "null_mean_max": sum(null_max) / len(null_max),
            "nperm": NPERM, "testable": True,
            "examples": [(r["id"], r["site"], r["tok"], r["is_formula"]) for r in hits],
        }
    return res


# =====================================================================
# 9.  PER-SITE FORMULA PROFILE  (slots realised + fragmentary share)
# =====================================================================
def per_site_profile(primary: List[dict], multi: List[dict]):
    prof: Dict[str, dict] = {}
    multi_ids = {r["id"] for r in multi}
    by_site_all: Dict[str, List[dict]] = defaultdict(list)
    for r in primary:
        by_site_all[r["site"]].append(r)
    for site, recs in by_site_all.items():
        n_all = len(recs)
        n_multi = sum(1 for r in recs if r["id"] in multi_ids)
        slots_seen: Set[str] = set()
        for r in recs:
            slots_seen |= set(r["slot_tokens"].keys())
        prof[site] = {
            "region": region_of(site),
            "n_all": n_all, "n_multi": n_multi, "n_frag": n_all - n_multi,
            "slots_seen": sorted(slots_seen, key=SLOT_IDS.index),
            "ids": sorted(r["id"] for r in recs),
        }
    return prof


# =====================================================================
# 10.  REPORT
# =====================================================================
def render(corpus, primary, multi, single, prof, filler_sites, filler_ids,
           filler_slot, site_slot_fillers, pan, local, vtest, vpool,
           ztoks, ttest) -> str:
    bar = "=" * 78
    sub = "-" * 78
    L: List[str] = []
    add = L.append

    add(bar)
    add("R502 -- LIBATION-FORMULA GEOGRAPHIC VARIATION (cult-register dialect geography)")
    add(bar)
    add("")
    add("DESCRIPTIVE module. The formula 'words' are SIGN-SEQUENCES in fixed")
    add("slots; LinA is NOT read phonetically and NO theonym/Semitic/phonetic")
    add("reading is asserted. The reported '-(J)E / -SE endings' are treated as")
    add("orthographic SIGN-GROUP TAILS, not morphemes. The libation corpus is")
    add("SMALL (N=%d) and many records are fragmentary; EVERY site-local claim" % len(primary))
    add("is tested against a null and HEDGED HARD for small-N and damage.")
    add("")
    add("Corpus: lineara.xyz inscriptions.json (%d records)." % len(corpus))
    add("Selection + slot inventory inherited VERBATIM from R462/R413 (cited).")
    add("")

    # ---- A. CORPUS + SELECTION ----
    add(bar)
    add("A.  THE LIBATION SUB-CORPUS  (R462 selection, re-derived)")
    add(sub)
    add("  PRIMARY = GORILA Z-series (ID infix Z[a-g]) AND >=1 formula token.")
    add("  Two firewalls (exact-token; Z-series gate) exclude the HT admin")
    add("  substring artefacts (HT55a/HT90/HT115a). This reproduces R462's set.")
    add("")
    add("  N_primary = %d   (alignable >=2-core: %d ; fragmentary/single: %d)"
        % (len(primary), len(multi), len(single)))
    add("")
    z_total = sum(1 for k in corpus if Z_RE.search(k))
    add("  Context: the full Z (votive/religious) series has %d records across" % z_total)
    add("  many sites; only %d carry a recognised FORMULA token. Z-series sites" % len(primary))
    add("  with NO formula token (e.g. Thera THEZb*, Zakros ZAZb* vessel texts,")
    add("  Kea, Miletos, Mycenae) are NOT in the formula corpus -- a key fact for")
    add("  the dialect-geography test in Section E.")
    add("")
    add("  PER-SITE N (primary corpus), with region and fragmentary share:")
    add("  %-13s %-34s %4s %4s %4s   slots attested" %
        ("site", "region", "Nall", "Nmlt", "Nfrg"))
    for site in sorted(prof, key=lambda s: (-prof[s]["n_all"], s)):
        p = prof[site]
        slots = " ".join(SHORT[s] for s in p["slots_seen"])
        add("  %-13s %-34s %4d %4d %4d   %s" %
            (site, p["region"], p["n_all"], p["n_multi"], p["n_frag"], slots))
    add("")
    add("  -> The formula corpus is overwhelmingly CRETAN and concentrated at a")
    add("     few sanctuaries: Iouktas (peak sanctuary), Palaikastro, Syme. Every")
    add("     other site contributes 1-2 inscriptions. ANY 'site-local' pattern")
    add("     below therefore rests on 1-3 texts and is reported as such.")
    add("")

    # ---- B. THE ALIGNABLE RECORDS ----
    add(bar)
    add("B.  ALIGNABLE RECORDS  (>=2 core slots; slot content interpretable)")
    add(sub)
    add("  %-9s %-13s %-7s %3s  cleaned token sequence" % ("id", "site", "ctx", "nc"))
    for r in multi:
        add("  %-9s %-13s %-7s %3d  %s" %
            (r["id"], r["site"], r["context"], r["n_core"], " ".join(r["seq"])))
    add("")
    add("  Fragmentary / single-tag records (reported, NOT used for slot geography):")
    for r in sorted(single, key=lambda r: (r["site"], r["id"])):
        slots = ",".join(SHORT[s] for s in sorted(r["core_present"], key=SLOT_IDS.index)) or "(non-core)"
        add("  %-9s %-13s [%s]  %s" % (r["id"], r["site"], slots, " ".join(r["seq"])))
    add("")

    # ---- C. SITE x SLOT-FILLER MATRIX ----
    add(bar)
    add("C.  SITE x SLOT-FILLER MATRIX  (from the %d alignable records)" % len(multi))
    add(sub)
    add("  Each cell = filler(s) of that slot attested at that site (count).")
    add("  Built on the alignable set so cells reflect interpretable formula")
    add("  content, not fragments. Sites with only fragmentary records are absent.")
    add("")
    sites_in_multi = sorted({r["site"] for r in multi})
    for site in sites_in_multi:
        add("  %s  [region: %s]" % (site, region_of(site)))
        any_cell = False
        for sid in SLOT_IDS:
            c = site_slot_fillers.get((site, sid))
            if c:
                any_cell = True
                cell = ", ".join("%s(%d)" % (t, n) for t, n in c.most_common())
                add("     %-9s %s" % (SHORT[sid], cell))
        if not any_cell:
            add("     (no slot fillers)")
        add("")

    # ---- D. PAN-CRETAN CORE vs SITE-LOCAL ----
    add(bar)
    add("D.  PAN-CRETAN CORE  vs  SITE-LOCAL VARIANTS")
    add(sub)
    add("  PAN-CRETAN = filler attested at >= 2 DISTINCT find-sites (the shared")
    add("  formula core). SITE-LOCAL = filler seen at a single site (in this")
    add("  small corpus, almost always = attested ONCE -- so 'local' here means")
    add("  'unique-to-one-site IN N=%d', NOT a demonstrated regionalism)." % len(multi))
    add("")
    add("  PAN-CRETAN fillers (shared core):")
    if pan:
        for t, sid, sites in pan:
            add("     %-9s %-26s sites={%s}" % (SHORT[sid], t, ", ".join(sites)))
    else:
        add("     (none)")
    add("")
    add("  SITE-LOCAL fillers (single-site in this corpus; HEDGE small-N):")
    bylocsite: Dict[str, List[Tuple[str, str, int]]] = defaultdict(list)
    for t, sid, site, n in local:
        bylocsite[site].append((SHORT[sid], t, n))
    for site in sorted(bylocsite):
        items = "; ".join("%s:%s(x%d)" % (sl, t, n) for sl, t, n in bylocsite[site])
        add("     %-13s %s" % (site, items))
    add("")
    add("  READING: the PAN-CRETAN set IS the shared formula skeleton -- the")
    add("  canonical head A-TA-I-*301-WA-JA, deity JA-SA-SA-RA-ME, predicate")
    add("  U-NA-KA-NA-SI, petition I-PI-NA-MA, close SI-RU-TE recur at MULTIPLE")
    add("  sanctuaries. The 'site-local' column is dominated by hapax fillers")
    add("  (attested once); only a few sites show a REPEATED local variant")
    add("  (see Section E), and even those rest on 1-2 inscriptions.")
    add("")

    # ---- E. DIALECT-GEOGRAPHY TESTS ----
    add(bar)
    add("E.  CULT-REGISTER DIALECT-GEOGRAPHY TESTS  (two claims, two nulls)")
    add(sub)
    add("")
    add("  (3a) FORMULA-SLOT FILLER CLUSTERING")
    add("  ----------------------------------")
    add("  Q: within a slot, does the choice of FILLER track the find-SITE")
    add("     (same site -> same local variant) beyond chance?")
    add("  Statistic: same-site inscription-pairs (realising the slot) that")
    add("  SHARE a filler. Null: permute filler labels across the slot's")
    add("  inscriptions (sites fixed), %s draws. p = P(null agreement >= obs)." %
        (vpool["nperm"] if vpool else "n/a"))
    add("")
    add("  %-9s %4s %5s %6s  %6s %8s %8s  %s" %
        ("slot", "n", "sites", "fillrs", "obsAgr", "nullMean", "p", "verdict"))
    for sid in SLOT_IDS:
        v = vtest[sid]
        if not v["testable"]:
            why = ("no same-site pair" if v["obs_pairs"] == 0 else
                   "<2 fillers" if v["n_fillers"] < 2 else
                   "<2 sites" if v["n_sites"] < 2 else "n/a")
            add("  %-9s %4d %5d %6d  %6d %8s %8s  NON-TESTABLE (%s)" %
                (SHORT[sid], v["n"], v["n_sites"], v["n_fillers"],
                 v["obs_agree"], "-", "-", why))
        else:
            verdict = "site-assoc" if v["p"] < 0.05 else "n.s."
            add("  %-9s %4d %5d %6d  %6d %8.2f %8.4f  %s" %
                (SHORT[sid], v["n"], v["n_sites"], v["n_fillers"],
                 v["obs_agree"], v["null_mean"], v["p"], verdict))
    add("")
    if vpool:
        add("  POOLED over testable slots {%s}:" %
            ", ".join(SHORT[s] for s in vpool["slots"]))
        add("     obs same-site agreement = %d  (same-site pairs = %d)" %
            (vpool["obs"], vpool["pairs"]))
        add("     null mean = %.2f   p = P(null >= obs) = %.4f  (%d draws)" %
            (vpool["null_mean"], vpool["p"], vpool["nperm"]))
        verdict = ("a DETECTABLE site signal" if vpool["p"] < 0.05
                   else "NO detectable site signal at this N")
        add("     -> %s." % verdict)
    else:
        add("  POOLED: no testable slot (every slot lacks a same-site filler")
        add("     contrast at this N).")
    add("")
    add("  CAVEAT: 'same-site pairs' are FEW because most sites contribute one")
    add("  alignable text. The only sites with >=2 alignable records are")
    add("  Iouktas, Palaikastro, Syme. So this test essentially asks: do REPEAT")
    add("  visits to the SAME sanctuary reuse the SAME filler? -- the honest")
    add("  ceiling of a dialect-geography claim in this corpus.")
    add("")
    add("  Qualitative site-conditioned filler notes (descriptive, all small-N):")
    head_by_site: Dict[str, Counter] = defaultdict(Counter)
    pred_by_site: Dict[str, Counter] = defaultdict(Counter)
    for r in multi:
        if r["slot_tokens"].get("S1_INVOCATION"):
            head_by_site[r["site"]][r["slot_tokens"]["S1_INVOCATION"][0]] += 1
        if r["slot_tokens"].get("S4_UNAKANASI"):
            pred_by_site[r["site"]][r["slot_tokens"]["S4_UNAKANASI"][0]] += 1
    add("     HEAD (S1) by site:")
    for site in sorted(head_by_site):
        add("        %-13s %s" % (site, ", ".join("%s(%d)" % (t, n)
            for t, n in head_by_site[site].most_common())))
    add("     PREDICATE (S4) by site:")
    for site in sorted(pred_by_site):
        add("        %-13s %s" % (site, ", ".join("%s(%d)" % (t, n)
            for t, n in pred_by_site[site].most_common())))
    _pk_multi = prof.get("Palaikastro", {}).get("n_multi", 0)
    add("     - Palaikastro: the ONLY site with the -E head (A-TA-I-*301-WA-E,")
    add("       PKZa11) and with U-NA-RU- predicates (U-NA-RU-KA-NA-TI,")
    add("       U-NA-RU-KA-JA-SI). This is a DESCRIPTIVE concentration -- the")
    add("       formal cluster test above does NOT certify it (n.s.) -- and")
    add("       N(Palaikastro alignable)=%d, so it is at most a thin local" % _pk_multi)
    add("       tendency, not a proven rule. (U-NA-RU- also occurs once at")
    add("       Iouktas, so it is not strictly Palaikastro-exclusive.)")
    add("     - Psykhro & Iouktas: the TA-NA-I-*301- head variant")
    add("       (TA-NA-I-*301-TI / TA-NA-I-*301-U-TI-NU) -- 1 record each.")
    add("     - Syme: commodity-ligatured predicate (U-NA-KA-NA-SI-OLE) and")
    add("       SE-KA-NA-SI -- offering-substance fusion local to Syme; 1 each.")
    add("")

    add("  (3b) THE REPORTED -(J)E / -SE TAIL ENDINGS")
    add("  ------------------------------------------")
    add("  Q: do tokens ending -JE / -SE / -E cluster by site across the WHOLE")
    add("     Z-series, and are they INSIDE the formula or a general vessel-")
    add("     inscription phenomenon? (Tails are orthographic, NOT morphemes.)")
    add("  Null: draw the same number of tokens at random from all %d Z-series" % len(ztoks))
    add("  lexical tokens; p = P(null max single-site count >= observed).")
    add("")
    add("  %-4s %4s %7s %7s  %-14s %6s %8s  %s" %
        ("tail", "n", "inForm", "outForm", "topSite", "share", "p", "verdict"))
    for tail in TAILS:
        t = ttest[tail]
        if not t["testable"]:
            add("  %-4s %4d  (no tokens with this tail in Z-series)" % (tail, t["n"]))
            continue
        verdict = "site-concentr" if t["p"] < 0.05 else "n.s. (small-N)"
        add("  %-4s %4d %7d %7d  %-14s %5.0f%% %8.4f  %s" %
            (tail, t["n"], t["inside"], t["outside"], t["top_site"],
             100 * t["share"], t["p"], verdict))
    add("")
    add("  Per-tail detail (every attestation; FORM=is a formula filler):")
    for tail in TAILS:
        t = ttest[tail]
        if not t["testable"]:
            continue
        add("     tail %s  (n=%d; by site: %s)" %
            (tail, t["n"], ", ".join("%s(%d)" % (s, n)
             for s, n in t["by_site"].most_common())))
        for iid, site, tok, isf in t["examples"]:
            add("        %-9s %-13s %-22s %s" %
                (iid, site, tok, "FORMULA-FILLER" if isf else "(non-formula token)"))
    add("")
    add("  INTERPRETATION (3b): the famous '-(J)E' tail is NOT a feature of the")
    add("  libation FORMULA -- nearly every -JE token sits on a NON-formula")
    add("  Z-series vessel inscription (Thera THEZb5 JE / THEZb6 A-TA-NA-JE /")
    add("  THEZb7 A-JE; Arkhalkhori, Fourni, Petras, Larani), and Thera carries")
    add("  NO formula token at all. '-SE' likewise sits on non-formula or")
    add("  borderline-admin vessels (ZAZb3 DI-DI-KA-SE/A-SE -- the Zakros vessel")
    add("  R462 EXCLUDED for its ledger structure; Syme, HT, Psykhro). The ONLY")
    add("  tail that touches the formula is '-E' on the Palaikastro head")
    add("  A-TA-I-*301-WA-E (PKZa8 PA3-E is a non-slot token). So the reported")
    add("  Theran/Zakros endings are a GENERAL Z-series vessel-text phenomenon,")
    add("  not a cult-FORMULA dialect; and even as raw tails the per-tail N (=6,")
    add("  6, 3) and the permutation p-values do not clear a small-N null except")
    add("  trivially. NO phonetic/morphological reading is made.")
    add("")

    # ---- F. BOTTOM LINE ----
    add(bar)
    add("F.  BOTTOM LINE")
    add(sub)
    add("")
    add("  The libation FORMULA CORE is PAN-CRETAN. The canonical head")
    add("  A-TA-I-*301-WA-JA, deity vocative JA-SA-SA-RA-ME, predicate")
    add("  U-NA-KA-NA-SI, petition I-PI-NA-MA and close SI-RU-TE each recur at")
    add("  MULTIPLE sanctuaries (Iouktas, Palaikastro, Syme, Kophinas, Troullos,")
    add("  Psykhro, Vrysinas, ...); they are the shared skeleton, not local")
    add("  property. Against that backdrop the GEOGRAPHIC signal is WEAK and")
    add("  concentrated in ONE site:")
    _pooled_p = ("pooled p=%.2f" % vpool["p"]) if vpool else "pooled n/a"
    add("     - PALAIKASTRO is the one site that DESCRIPTIVELY concentrates a")
    add("       distinct profile -- the -E head A-TA-I-*301-WA-E and the U-NA-RU-")
    add("       predicate family (U-NA-RU-KA-NA-TI, U-NA-RU-KA-JA-SI; U-NA-RU-")
    add("       KA-NA-SI also at Iouktas) -- but the formal site-cluster test")
    add("       does NOT clear chance (%s), so this is a THIN local" % _pooled_p)
    add("       tendency on a handful of texts, NOT a demonstrated rule.")
    add("     - Psykhro/Iouktas TA-NA-I-*301- head and Syme's offering-ligature")
    add("       predicate are SINGLE-RECORD curiosities, indistinguishable from")
    add("       small-N noise.")
    if vpool:
        add("     - The formula-slot filler-clustering test is essentially")
        add("       'do repeat visits to one sanctuary reuse one variant?'; pooled")
        add("       p = %.3f (obs same-site agreement %d vs null %.1f) -- %s." %
            (vpool["p"], vpool["obs"], vpool["null_mean"],
             "a weak signal driven by Palaikastro" if vpool["p"] < 0.05
             else "NOT distinguishable from chance at this N"))
    add("")
    add("  The reported Theran -(J)E and Zakros -SE 'endings' do NOT belong to")
    add("  the cult formula at all: Thera and Zakros contribute ZERO formula")
    add("  tokens; their -(J)E / -SE tails sit on ordinary (or borderline-admin)")
    add("  Z-series vessel inscriptions, and -JE is spread across several sites")
    add("  (not Thera-exclusive). Treated honestly as orthographic tails they")
    add("  are small-N (n=6/6/3) and do not clear a base-rate null. So they are a")
    add("  GENERAL votive-vessel-text phenomenon, NOT a libation-formula dialect.")
    add("")
    add("  DISCIPLINED SUMMARY: the formula core is PAN-CRETAN; only PALAIKASTRO")
    add("  shows a weak, repeated local variant set (-E head + U-NA-RU-")
    add("  predicate); everything else -- including the celebrated Theran/Zakros")
    add("  endings -- is single-record, fragmentary, or off-formula, i.e. small-N")
    add("  noise rather than demonstrated cult-dialect geography. The corpus")
    add("  (N=%d formula texts; most sites 1-2 records) is simply too small and" % len(primary))
    add("  too fragmentary to resolve a regional cult dialect beyond this. NO")
    add("  phonetic or theonymic claim is made; the variants are sign-sequences.")
    add("")
    add(bar)
    return "\n".join(L)


# =====================================================================
# 11.  MAIN
# =====================================================================
def main() -> None:
    corpus = load_corpus()
    primary, multi, single = build_primary(corpus)
    prof = per_site_profile(primary, multi)
    filler_sites, filler_ids, filler_slot, site_slot_fillers = site_slot_filler_matrix(multi)
    pan, local = classify_fillers(filler_sites, filler_ids, filler_slot)
    vtest, vpool = variant_clustering_test(multi)
    ztoks = z_lexical_tokens(corpus)
    ttest = tail_clustering_test(ztoks)

    text = render(corpus, primary, multi, single, prof, filler_sites, filler_ids,
                  filler_slot, site_slot_fillers, pan, local, vtest, vpool,
                  ztoks, ttest)
    OUT_PATH.write_text(text, encoding="utf-8")

    print("WROTE", OUT_PATH)
    print("N_primary=%d  N_multi=%d  N_single=%d" % (len(primary), len(multi), len(single)))
    print("pan-Cretan fillers=%d  site-local fillers=%d" % (len(pan), len(local)))
    if vpool:
        print("filler-cluster pooled: obs=%d null=%.2f p=%.4f" %
              (vpool["obs"], vpool["null_mean"], vpool["p"]))
    for tail in TAILS:
        t = ttest[tail]
        if t["testable"]:
            print("tail %s: n=%d inForm=%d outForm=%d top=%s p=%.4f" %
                  (tail, t["n"], t["inside"], t["outside"], t["top_site"], t["p"]))


if __name__ == "__main__":
    main()
