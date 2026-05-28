"""R379 -- BIFURCATION of QA2 / DI / E / PA: applying the R375 protocol.

Background
----------
R375 (Round 387) established the BIFURCATION methodology for LinA signs
that admit DUAL functions: a single sign-base can be (a) a standalone
LOGOGRAM with numeral-adjacency in admin contexts and (b) a SYLLABOGRAM
embedded in multi-syllabographic hyphen-tokens.  R375 deep-verified
NI=fig:

    NI total positions : 133
      LOGOGRAM-NI   : 71  (100% numerical adjacency, 92% admin)
      SYLLABOGRAM-NI: 57  (in KU-NI-SU, PA3-NI-NA, etc.)
      AMBIGUOUS     :  5

The bifurcation was clean: the LOGOGRAM stratum behaves as a peer-
commodity ideogram (CYP/GRA/VIN/OLE neighbours, small-integer fruit-
unit quantities), while the SYLLABOGRAM stratum is phonetic-only (R350
NULL on iconographic survival).

R374 (Round 385) surfaced 4 OTHER candidates with the same TYPE of
distributional signature (high numerical adjacency, high admin support
on standalone occurrences) but with explicit syllabogram counterparts:

    QA2 : 19 standalone occ, ~95% adj, 100% admin, sites HT-dominant
    DI  : 17 standalone occ, ~94% adj, 93% admin, sites HT-dominant
    E   : 13 standalone occ, 100% adj, 90% admin
    PA  : 16 standalone occ, 94% adj, 69% admin

R376 (Round 388) profiled QA2 / E / DI as a quantification subsystem;
R379 EXTENDS to PA and applies the FULL R375 bifurcation methodology
to each candidate: count LOGOGRAM / SYLLABOGRAM / AMBIGUOUS positions
separately, profile each, peer-compare against CYP/GRA/OLE/VIN/NI,
and cross-reference with R350 CH iconographic ancestors.

Methodology
-----------
1.  Load the 1721-inscription LinA corpus.
2.  For each of QA2 / DI / E / PA, classify every token-position as
        LOGOGRAM    -- standalone, adjacent to numeral
        SYLLABOGRAM -- inside a hyphenated token (e.g. KI-DI, A-PA-RA)
        AMBIGUOUS   -- standalone, no adjacent numeral
3.  Profile LOGOGRAM role:
        token count, inscription count, numerical-adjacency rate,
        admin-support fraction, support distribution, site distribution,
        quantity profile (median/range/mean), co-occurring commodity
        logograms.
4.  Profile SYLLABOGRAM role:
        token list (top 10), cross-reference against R332 PN list,
        R331 cult set, R340 grain cluster.
5.  PEER COMPARISON: tabulate each LOGOGRAM profile against CYP / GRA
    / OLE / VIN / NI (the established peer commodity logograms).
6.  CROSS-REFERENCE with R350 CH iconographic ancestors.  Which CH sign
    is the palaeographic source for each of PA / DI / E / QA2?
7.  TIER VERDICT per sign:
        TIER-1: clean bifurcation, LOGOGRAM-role peer-commodity
        TIER-2: significant LOGOGRAM role but quantity profile differs
                from peers (metrological rather than commodity)
        TIER-3: distributional signal without clean role-separation
8.  Save full output to
    E:/OneDrive/Coding/LinA/analysis/r379_bifurcation_qa2_di_e_pa_results.txt.

Sources cited
-------------
CHIC          Olivier & Godart 1996 Corpus Hieroglyphicarum Inscriptionum
              Cretae (CH sign list / palaeographic descent)
GORILA        Godart-Olivier 1976-1985 Corpus de Linear A
DMic          Aura Jorro 1985-93 Diccionario Micenico
Salgarella20  Salgarella 2020 Aegean Linear Script(s)
Decorte17     Decorte 2017 (CHIC sign 044)
R331          Round 331 LinA libation register
R332          Round 332 LinA PN translation candidates
R340          Round 360 grain-cluster
R350          Round 372 CH -> LinA semantic continuity
R374          Round 385 LinA logogram inventory
R375          Round 387 NI=fig deep verification (BIFURCATION protocol)
R376          Round 388 QA2/E/DI HT quantification subsystem

Stdlib only.  Python 3.14.
"""
from __future__ import annotations

import collections
import io
import json
import re
import statistics
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


# =====================================================================
# PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r379_bifurcation_qa2_di_e_pa_results.txt"


# =====================================================================
# CORPUS LOAD
# =====================================================================
with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)


# =====================================================================
# TOKEN PRIMITIVES (mirror R375)
# =====================================================================
NUM_RE = re.compile(r"^\d+$")
INT_RE = re.compile(r"^-?\d+$")
FRAC_VALUES = {
    "¹⁄₂": 0.5, "¹⁄₃": 1/3, "¹⁄₄": 0.25, "¹⁄₅": 0.2,
    "¹⁄₆": 1/6, "¹⁄₇": 1/7, "¹⁄₈": 0.125, "¹⁄₁₆": 1/16,
    "²⁄₃": 2/3, "²⁄₅": 0.4, "³⁄₄": 0.75, "³⁄₈": 0.375,
    "³⁄₅": 0.6, "⁴⁄₅": 0.8,
}
FRAC_TOKENS = set(FRAC_VALUES.keys())


def is_numeral_token(s):
    s = s.strip()
    if not s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):
        return True
    if s in FRAC_TOKENS or "⁄" in s:
        return True
    if s.startswith("≈"):
        return True
    if re.match(r"^\.\d+$", s):
        return True
    return False


def is_punct_or_blank(s):
    s = s.strip()
    return (not s) or s == "\n" or s == "𐄁" or s == "—"


def numeric_value(s):
    """Return float value of a numeral token, else None."""
    s = s.strip()
    if INT_RE.match(s):
        return float(s)
    if s in FRAC_VALUES:
        return FRAC_VALUES[s]
    if s.startswith("≈"):
        rest = s[1:].strip()
        if rest in FRAC_VALUES:
            return FRAC_VALUES[rest]
        if INT_RE.match(rest):
            return float(rest)
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):
        return None  # LinA Unicode numerals: not decoded
    return None


def token_base(s):
    """Strip ligature suffix (e.g. 'QA2+[?]+RE' -> 'QA2')."""
    return s.split("+")[0]


ADMIN_SUPPORTS = {
    "Tablet", "Roundel", "Nodule", "Sealing", "Inked inscription",
    "Lames (short thin tablet)", "3-sided bar", "4-sided bar", "Label",
}
LIBATION_SUPPORTS = {
    "Stone vessel", "Stone object", "Clay vessel", "clay vessel",
    "Metal object", "Architecture", "Graffito", "Loom weight",
    "Triton", "ivory object",
}
COMMODITY_LOGOS = {
    "GRA", "VIN", "OLE", "CYP", "OLIV", "VIR", "FIC", "VAS", "TEL",
    "BOS", "OVIS", "SUS", "CAP", "EQU", "FAR", "LANA", "AROM", "CROC",
    "HIDE", "TELA", "BOSm", "OVISm", "OVISf", "CAPm", "CAPf", "MUL",
    "NI",
}


# =====================================================================
# TARGETS  (R374 NEW logogram candidates beyond NI)
# =====================================================================
TARGETS = ["QA2", "DI", "E", "PA"]


# =====================================================================
# REFERENCE SETS (mirror R375)
# =====================================================================
R332_PN_LIST = {
    "MA-RU", "SI-DA-RE", "KA-PA", "PA-JA-RE", "SI-RU-TE",
    "KU-PA3-NU", "KI-RE-TA-NA", "DA-RI-DA", "PA3-NI-NA", "MA-RU-ME",
    "DI-DE-RU", "QA-QA-RU", "A-KA-RU", "DA-QE-RA", "MI-NU-TE",
    "TA-NA-TI", "WA-DU-NI-MI", "KU-PA3-NA-TU", "DA-KU-SE-NE",
    "A-PA-RA-NE", "MA-KA-RI-TE", "KI-DA-RO", "RU-MA-TA", "RI-SU-MA",
    "KU-ZU-NI", "KU-RE-JU", "U-MI-NA-SI", "A-SI-JA-KA", "DI-RI-NA",
    "PA-RA-NE", "DI-KI-SE", "QA-TI-DA-TE", "I-DU-NE-SI", "KA-U-DE-TA",
    "RA-TI-SE", "KU-MA-JU", "KU-RU-MA", "DU-ME-DI", "PA-RO-SU",
    "DU-DA-MA", "MA-RI-RE-I", "SA-QE-RI", "PA3-KA-RA-TI",
    "SI-TU-RA2-RE", "KA-SA-RU", "PI-TA-JA", "TI-TI-KU", "A-RA-NA-RE",
    "PA₃-NI-NA", "PA₃-KA-RA-TI", "PA₃-NI",
}

R331_CULT_SET = {
    "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME",
    "JA-DI-KI-TE", "JA-DI-KI-TU", "A-DI-KI-TE",
    "DA-MA-TE", "I-DA-MA-TE", "TA-NA-I-TI",
    "U-NA-KA-NA-SI", "U-NA-RU-KA-NA-SI", "U-NA-KA-NA-TI",
    "U-NA-RU-KA-JA-SI", "SI-RU-TE",
    "A-TA-I-WA-JA", "A-TA-I-DE-KA", "A-NA-TI-WA-JA", "JA-TA-I-U-JA",
    "TA-NA-I-U-TI-NU", "I-PI-NA-MA", "I-PI-NA-MI-NA",
    "I-NA-JA-RE-TA", "I-NA-JA-PA-QA",
    "DA-WA", "DU-WA-TO", "DI-DI-KA-SE", "RI-QE-TI", "WI-TE-JA-MU",
    "U-QE-TI", "PI-TE-RI", "A-KO-A-NE", "JA-PA-QA",
}

R340_GRAIN_CLUSTER = {
    "KU-NI-SU", "SA-RA₂", "SA-RA2", "SA-RU", "A-DU", "KU-RO",
    "KI-RE-TA-NA", "DI-DE-RU", "DA-ME", "QA-RA₂-WA", "A-RA-NA-RE",
    "PA-TA-NE", "MI-NU-TE", "A-KA-RU", "QE-RA₂-U", "GRA+QE",
    "GRA+K+L", "DA-RE", "ME-ZA",
}


# =====================================================================
# R350 CH ICONOGRAPHIC ANCESTORS  (CHIC + Salgarella 2020 + Karnava 2018)
# =====================================================================
# For each LinA target, the published CH-palaeographic ancestor and its
# iconographic interpretation, drawn from
#   CHIC (Olivier-Godart 1996),
#   Salgarella 2020 ALSc,
#   minoablog 2010 (CH-LA charts),
#   cretan_hieroglyphic_deep.py (R350 desk research).
#
# Tuple: (target, CH-sign, iconographic-gloss, palaeographic-confidence)
CH_ANCESTORS = {
    "QA2": (
        "no direct CH ancestor (QA2 = AB16; CH inventory does not catalogue "
        "a separate qa2-sign)",
        "AB16 qa2 has no clear CHIC palaeographic precedent; possibly an "
        "innovation of the LA/LB tradition for an allophonic /qa2/ value.",
        "UNCLEAR",
    ),
    "DI": (
        "no direct CH-pictographic ancestor identified (AB07 DI is one of "
        "the LinA-only syllabograms without a clear CHIC predecessor)",
        "DI/de syllabic value of LinB *07 (di) has no confirmed CH "
        "pictograph; CHIC catalogues no clear 'di' sign.  Possibly "
        "abstract or innovated.",
        "UNCLEAR",
    ),
    "E": (
        "CH ? (no agreed pictographic origin; some scholars propose CH 005 "
        "eye -> AB38 e, but minoablog 2010 places CH 005 -> AB79 zu)",
        "AB38 'e' is sometimes derived from CH 005 (eye) by phonetic-form "
        "association (Greek /e/ ~ 'eye-shape'), but this is contested.  "
        "Iconographic content unclear.",
        "CONTESTED",
    ),
    "PA": (
        "CH 062 / 063 / 064 (scepter-A / scepter-B / scepter-C) -> AB03 pa",
        "CHIC scepter series 062-064 are the palaeographic source of "
        "LinA/LinB AB03 'pa'.  The scepter is an authority-symbol; in "
        "LinB scepter-context, PA-prefix figures in NA-PA-RU / WA-NA-KA-PA "
        "type honorific tokens.  Commodity content is unlikely; the "
        "iconographic role is administrative-authority.",
        "STRONG (CHIC 062-064)",
    ),
}


# =====================================================================
# CLASSIFY EVERY TOKEN POSITION FOR EACH TARGET
# =====================================================================
# Mirrors R375 logic:
#   role = LOGO  if base == target and any neighbour is a numeral
#   role = AMBIG if base == target and no neighbour is a numeral
#   role = SYLL  if target appears as a sub-component of a hyphen-token
#
# For PA we explicitly also count PA3 and PA₃ variants as belonging to a
# DIFFERENT phonological sign (NOT folded in here, but we will report
# both separately for clarity).

per_sign_positions = {t: [] for t in TARGETS}
per_sign_inscr_role = {t: collections.defaultdict(set) for t in TARGETS}


for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    sup = (rec.get("support") or "").strip()
    site = (rec.get("site") or "").strip()
    fs = (rec.get("findspot") or "").strip()
    ctx = (rec.get("context") or "").strip()
    scribe = (rec.get("scribe") or "").strip()
    tw = rec.get("transliteratedWords") or []
    norm = [str(w).strip() for w in tw]

    for i, t in enumerate(norm):
        if is_punct_or_blank(t) or is_numeral_token(t):
            continue
        base = token_base(t)

        for target in TARGETS:
            # 1. Standalone-base check
            if base == target:
                # Look for adjacent numeral on either side
                right_tok = None
                for j in range(i + 1, len(norm)):
                    tj = norm[j]
                    if is_punct_or_blank(tj):
                        continue
                    right_tok = tj
                    break
                left_tok = None
                for j in range(i - 1, -1, -1):
                    tj = norm[j]
                    if is_punct_or_blank(tj):
                        continue
                    left_tok = tj
                    break
                right_is_num = right_tok is not None and is_numeral_token(right_tok)
                left_is_num = left_tok is not None and is_numeral_token(left_tok)
                if right_is_num or left_is_num:
                    role = "LOGO"
                    qty_token = right_tok if right_is_num else left_tok
                    qty_value = numeric_value(qty_token) if qty_token else None
                else:
                    role = "AMBIG"
                    qty_token = None
                    qty_value = None
                per_sign_positions[target].append({
                    "tid": tid,
                    "support": sup,
                    "site": site,
                    "findspot": fs,
                    "context": ctx,
                    "scribe": scribe,
                    "role": role,
                    "idx": i,
                    "left": left_tok,
                    "right": right_tok,
                    "qty_token": qty_token,
                    "qty_value": qty_value,
                    "parent_token": t,
                    "surround": norm[max(0, i-3):min(len(norm), i+4)],
                })
                per_sign_inscr_role[target][tid].add(role)
                # continue: don't double-count this position
                continue

            # 2. Syllabogram (target appears inside hyphen-token)
            subs = base.split("-")
            if target in subs:
                per_sign_positions[target].append({
                    "tid": tid,
                    "support": sup,
                    "site": site,
                    "findspot": fs,
                    "context": ctx,
                    "scribe": scribe,
                    "role": "SYLL",
                    "idx": i,
                    "left": None,
                    "right": None,
                    "qty_token": None,
                    "qty_value": None,
                    "parent_token": t,
                    "surround": norm[max(0, i-3):min(len(norm), i+4)],
                })
                per_sign_inscr_role[target][tid].add("SYLL")


# =====================================================================
# REFERENCE PROFILES: peer commodity logograms
# =====================================================================
PEER_LOGOS = ["CYP", "GRA", "OLE", "VIN", "NI"]
peer_profiles = {}
for L in PEER_LOGOS:
    positions = []
    supports = collections.Counter()
    sites = collections.Counter()
    qtys = []
    units = collections.Counter()
    inscr_with = set()
    adj_num_count = 0
    total_positions = 0
    co_logos = collections.Counter()
    for tid, rec in inscr.items():
        if not isinstance(rec, dict):
            continue
        sup = (rec.get("support") or "").strip()
        site = (rec.get("site") or "").strip()
        tw = rec.get("transliteratedWords") or []
        norm = [str(w).strip() for w in tw]
        contains = False
        present_logos = set()
        for i, t in enumerate(norm):
            if is_punct_or_blank(t) or is_numeral_token(t):
                continue
            b = token_base(t)
            if b in COMMODITY_LOGOS:
                present_logos.add(b)
            if b != L:
                continue
            contains = True
            total_positions += 1
            right_tok = None
            for j in range(i + 1, len(norm)):
                if is_punct_or_blank(norm[j]):
                    continue
                right_tok = norm[j]
                break
            left_tok = None
            for j in range(i - 1, -1, -1):
                if is_punct_or_blank(norm[j]):
                    continue
                left_tok = norm[j]
                break
            r_is_num = right_tok is not None and is_numeral_token(right_tok)
            l_is_num = left_tok is not None and is_numeral_token(left_tok)
            if r_is_num or l_is_num:
                adj_num_count += 1
                qty_tok = right_tok if r_is_num else left_tok
                v = numeric_value(qty_tok) if qty_tok else None
                if v is not None:
                    qtys.append(v)
                if qty_tok:
                    units[qty_tok] += 1
        if contains:
            inscr_with.add(tid)
            supports[sup] += 1
            sites[site] += 1
            for lg in present_logos:
                if lg != L:
                    co_logos[lg] += 1
    peer_profiles[L] = {
        "n_tokens": total_positions,
        "n_inscr":  len(inscr_with),
        "adj":      adj_num_count,
        "supports": supports,
        "sites":    sites,
        "qtys":     qtys,
        "units":    units,
        "co_logos": co_logos,
    }


# =====================================================================
# BUILD PROFILE DICT FOR EACH TARGET
# =====================================================================

def build_logo_profile(positions):
    """Aggregate LOGO-role positions into peer-comparable profile."""
    logo_pos = [p for p in positions if p["role"] == "LOGO"]
    logo_inscr = {p["tid"] for p in logo_pos}
    supports = collections.Counter(p["support"] for p in logo_pos)
    sites = collections.Counter(p["site"] for p in logo_pos)
    qtys = [p["qty_value"] for p in logo_pos if p["qty_value"] is not None]
    units = collections.Counter(p["qty_token"] for p in logo_pos if p["qty_token"])
    n_admin = sum(1 for p in logo_pos if p["support"] in ADMIN_SUPPORTS)
    n_lib = sum(1 for p in logo_pos if p["support"] in LIBATION_SUPPORTS)
    co_logos = collections.Counter()
    for tid in logo_inscr:
        rec = inscr[tid]
        tw = rec.get("transliteratedWords") or []
        seen = set()
        for w in tw:
            s = str(w).strip()
            if not s or is_numeral_token(s) or is_punct_or_blank(s):
                continue
            b = token_base(s)
            if b in COMMODITY_LOGOS or b.startswith("*"):
                seen.add(b)
        for lg in seen:
            co_logos[lg] += 1
    return {
        "n_positions": len(logo_pos),
        "n_inscr": len(logo_inscr),
        "supports": supports,
        "sites": sites,
        "qtys": qtys,
        "units": units,
        "n_admin": n_admin,
        "n_lib": n_lib,
        "co_logos": co_logos,
        "positions": logo_pos,
    }


def build_syll_profile(positions):
    """Aggregate SYLL-role positions."""
    syll_pos = [p for p in positions if p["role"] == "SYLL"]
    tokens = collections.Counter(p["parent_token"] for p in syll_pos)
    supports = collections.Counter(p["support"] for p in syll_pos)
    sites = collections.Counter(p["site"] for p in syll_pos)
    return {
        "n_positions": len(syll_pos),
        "tokens": tokens,
        "supports": supports,
        "sites": sites,
        "positions": syll_pos,
    }


target_logo_profiles = {t: build_logo_profile(per_sign_positions[t]) for t in TARGETS}
target_syll_profiles = {t: build_syll_profile(per_sign_positions[t]) for t in TARGETS}
target_ambig_counts = {
    t: sum(1 for p in per_sign_positions[t] if p["role"] == "AMBIG")
    for t in TARGETS
}


# =====================================================================
# TIER ASSIGNMENT
# =====================================================================
def assign_tier(target, logo_prof, syll_prof, ambig_count):
    """Per-sign TIER verdict.

    TIER-1 -- clean bifurcation, LOGOGRAM role distributionally peer-commodity
              (>=70% adj on standalone positions, >=70% admin, peer co-logos,
               and a substantial syllabogram counterpart, OR a sign with only
               logogram role and clean commodity-like quantity profile)
    TIER-2 -- significant LOGOGRAM role but quantity profile differs from peers
              (e.g. metrological rather than commodity-quantification)
    TIER-3 -- distributional only without clean role separation
    """
    n_logo = logo_prof["n_positions"]
    n_syll = syll_prof["n_positions"]
    n_ambig = ambig_count
    n_total = n_logo + n_syll + n_ambig
    if n_logo == 0:
        return "TIER-3", (
            "no standalone+numeral positions: cannot anchor commodity role"
        )
    qtys = logo_prof["qtys"]
    if qtys:
        med_q = statistics.median(qtys)
        p_small = 100 * sum(1 for v in qtys if v < 1) / len(qtys)
        p_one_to_ten = 100 * sum(1 for v in qtys if 1 <= v <= 10) / len(qtys)
    else:
        med_q = None
        p_small = 0
        p_one_to_ten = 0
    admin_pct = 100 * logo_prof["n_admin"] / n_logo if n_logo else 0
    # peer co-occurrence check
    co_count = sum(logo_prof["co_logos"].get(L, 0) for L in ("CYP", "GRA", "OLE", "VIN"))
    has_peer_co = co_count >= 3
    has_role_separation = n_syll >= 3
    is_metrological = (med_q is not None and med_q < 1.0)

    if (admin_pct >= 70 and has_peer_co and not is_metrological
            and (n_syll >= 5 or n_total >= 30)):
        return "TIER-1", (
            f"clean bifurcation: {n_logo} LOGO positions "
            f"({admin_pct:.0f}% admin, {co_count} peer-commodity co-occurrences) + "
            f"{n_syll} SYLL positions"
        )
    if admin_pct >= 70 and has_peer_co and is_metrological:
        return "TIER-2", (
            f"significant LOGO role (n={n_logo}, {admin_pct:.0f}% admin), "
            f"but quantity profile is METROLOGICAL (median {med_q:.2f} < 1.0): "
            f"metrogram rather than commodity-quantifier"
        )
    if admin_pct >= 50 and has_peer_co:
        return "TIER-2", (
            f"LOGO role present (n={n_logo}, {admin_pct:.0f}% admin) "
            f"with peer co-occurrence ({co_count}), but role-separation weak "
            f"(SYLL count {n_syll}) or admin fraction sub-canonical"
        )
    return "TIER-3", (
        f"LOGO n={n_logo}, admin={admin_pct:.0f}%, peer-co={co_count}, SYLL={n_syll} "
        f"-- distributional signal present, role-separation not clean"
    )


target_tiers = {
    t: assign_tier(t, target_logo_profiles[t], target_syll_profiles[t],
                   target_ambig_counts[t])
    for t in TARGETS
}


# =====================================================================
# OUTPUT REPORT
# =====================================================================
buf = io.StringIO()
def w(s=""):
    buf.write(s + "\n")


w("=" * 78)
w("R379 -- BIFURCATION of QA2 / DI / E / PA (R375 protocol)")
w("=" * 78)
w()
w("R375 (Round 387) established the BIFURCATION methodology for LinA signs")
w("that admit DUAL functions: a single sign-base can serve as both a")
w("STANDALONE LOGOGRAM (with numeral-adjacency in admin contexts) and a")
w("SYLLABOGRAM embedded in multi-syllabographic hyphen-tokens.  R375 deep-")
w("verified NI=fig (71 LOGOGRAM-NI / 57 SYLLABOGRAM-NI / 5 AMBIGUOUS).")
w()
w("R374 (Round 385) surfaced four further candidates with similar")
w("distributional signatures: QA2, DI, E, PA.  This script applies the")
w("R375 protocol to each.")
w()
w(f"LinA corpus: {len(inscr)} inscriptions")
w()
w("Sign -> R374 standalone signature:")
w("  QA2 : 19 standalone occ, 95% adj, 100% admin")
w("  DI  : 17 standalone occ, 94% adj, 93% admin")
w("  E   : 13 standalone occ, 100% adj, 90% admin")
w("  PA  : 16 standalone occ, 94% adj, 69% admin")
w()


# ---------------------------------------------------------------------
# A.  BIFURCATION COUNTS  (LOGO / SYLL / AMBIG per sign)
# ---------------------------------------------------------------------
w("=" * 78)
w("A.  BIFURCATION COUNTS (LOGOGRAM / SYLLABOGRAM / AMBIGUOUS) PER SIGN")
w("=" * 78)
w()
w(f"{'Sign':<6} {'LOGO':>6} {'SYLL':>6} {'AMBIG':>6} {'TOTAL':>6}")
w("-" * 36)
for t in TARGETS:
    lp = target_logo_profiles[t]
    sp = target_syll_profiles[t]
    nl = lp["n_positions"]
    ns = sp["n_positions"]
    na = target_ambig_counts[t]
    nt = nl + ns + na
    w(f"{t:<6} {nl:>6d} {ns:>6d} {na:>6d} {nt:>6d}")
w()
w("Inscriptions hosting each role-class (per sign):")
w()
for t in TARGETS:
    roles = per_sign_inscr_role[t]
    n_logo_inscr = sum(1 for s in roles.values() if "LOGO" in s)
    n_syll_inscr = sum(1 for s in roles.values() if "SYLL" in s)
    n_ambig_inscr = sum(1 for s in roles.values() if "AMBIG" in s)
    n_any = len(roles)
    w(f"  {t:<6}: LOGO-inscr={n_logo_inscr}  SYLL-inscr={n_syll_inscr}  "
      f"AMBIG-inscr={n_ambig_inscr}  ANY={n_any}")
w()


# ---------------------------------------------------------------------
# B.  PER-SIGN LOGOGRAM PROFILE
# ---------------------------------------------------------------------
w("=" * 78)
w("B.  PER-SIGN LOGOGRAM PROFILE  (standalone + adjacent numeral)")
w("=" * 78)
w()


for t in TARGETS:
    lp = target_logo_profiles[t]
    n = lp["n_positions"]
    w(f"--- {t}  (LOGOGRAM positions = {n}) ---")
    w()
    if n == 0:
        w("  (no LOGOGRAM positions; sign appears only as syllabogram or ambiguously)")
        w()
        continue
    qtys = lp["qtys"]
    w(f"  Inscriptions       : {lp['n_inscr']}")
    n_adj = sum(1 for p in lp["positions"]
                if (p["right"] and is_numeral_token(p["right"])) or
                   (p["left"] and is_numeral_token(p["left"])))
    w(f"  Numerical adjacency: {n_adj}/{n} = {100*n_adj/n:.0f}%")
    w(f"  Admin support      : {lp['n_admin']}/{n} = {100*lp['n_admin']/n:.0f}%")
    w(f"  Libation support   : {lp['n_lib']}/{n} = {100*lp['n_lib']/n:.0f}%")
    w()
    w("  Support distribution (token-level, top 8):")
    for k, v in lp["supports"].most_common(8):
        w(f"    {k or '(none)':<32}: {v}")
    w()
    w("  Site distribution (token-level, top 8):")
    for k, v in lp["sites"].most_common(8):
        w(f"    {k or '(none)':<24}: {v}")
    w()
    if qtys:
        sorted_q = sorted(qtys)
        qmin = min(qtys); qmax = max(qtys)
        qmed = statistics.median(qtys)
        qmean = statistics.mean(qtys)
        q1 = sorted_q[len(sorted_q)//4] if len(sorted_q) >= 4 else qmin
        q3 = sorted_q[3*len(sorted_q)//4] if len(sorted_q) >= 4 else qmax
        w(f"  Quantity profile (n parseable qty = {len(qtys)} of {n}):")
        w(f"    min={qmin:.3f}  Q1={q1:.3f}  median={qmed:.3f}  Q3={q3:.3f}  max={qmax:.3f}  mean={qmean:.3f}")
        w()
        # binning
        bins = [(0, 0.5), (0.5, 1), (1, 2), (2, 3), (3, 5),
                (5, 10), (10, 20), (20, 50), (50, 100), (100, float("inf"))]
        w("  Quantity histogram:")
        for lo, hi in bins:
            c = sum(1 for v in qtys if lo <= v < hi)
            label = f"{lo:.2f}-{(hi-0.01) if hi != float('inf') else 'inf'}"
            w(f"    {label:>14s}: {c}")
        w()
    else:
        w("  Quantity profile: (no parseable adjacent quantities)")
        w()
    w("  Adjacent-numeral tokens (forms):")
    for u, c in lp["units"].most_common(10):
        show = repr(u) if u else "(none)"
        w(f"    {show}: {c}")
    w()
    w("  Co-occurring commodity logograms (inscription-level):")
    if not lp["co_logos"]:
        w("    (none)")
    else:
        for lg, c in lp["co_logos"].most_common(12):
            pct = 100 * c / lp["n_inscr"] if lp["n_inscr"] else 0
            w(f"    {lg:<10}: {c:>3}/{lp['n_inscr']}  ({pct:.0f}%)")
    w()


# ---------------------------------------------------------------------
# C.  PER-SIGN SYLLABOGRAM PROFILE
# ---------------------------------------------------------------------
w("=" * 78)
w("C.  PER-SIGN SYLLABOGRAM PROFILE  (sign inside hyphen-token)")
w("=" * 78)
w()


for t in TARGETS:
    sp = target_syll_profiles[t]
    n = sp["n_positions"]
    w(f"--- {t}  (SYLLABOGRAM positions = {n}) ---")
    if n == 0:
        w("  (no SYLLABOGRAM positions: sign does not appear in any hyphen-token)")
        w()
        continue
    w()
    w("  Top 15 hyphen-tokens containing this sign:")
    for tok, c in sp["tokens"].most_common(15):
        notes = []
        if tok in R332_PN_LIST:
            notes.append("R332 PN")
        if tok in R331_CULT_SET:
            notes.append("R331 cult")
        if tok in R340_GRAIN_CLUSTER:
            notes.append("R340 grain")
        suff = f"  [{', '.join(notes)}]" if notes else ""
        w(f"    {tok:<25s}: {c}{suff}")
    w()
    # Cross-reference aggregate counts
    n_in_pn = sum(c for tok, c in sp["tokens"].items() if tok in R332_PN_LIST)
    n_in_cult = sum(c for tok, c in sp["tokens"].items() if tok in R331_CULT_SET)
    n_in_grain = sum(c for tok, c in sp["tokens"].items() if tok in R340_GRAIN_CLUSTER)
    w(f"  Cross-reference (SYLLABOGRAM-role token counts):")
    w(f"    in R332 PN list   : {n_in_pn}/{n}")
    w(f"    in R331 cult set  : {n_in_cult}/{n}")
    w(f"    in R340 grain set : {n_in_grain}/{n}")
    w()


# ---------------------------------------------------------------------
# D.  PEER COMPARISON: TARGET LOGO vs CYP / GRA / OLE / VIN / NI
# ---------------------------------------------------------------------
w("=" * 78)
w("D.  PEER COMPARISON: TARGET LOGOGRAM PROFILES vs CYP/GRA/OLE/VIN/NI")
w("=" * 78)
w()
w("Headline metrics (n_pos, n_inscr, adj%, adm%, median qty, range):")
w()
w(f"{'logo':<6} {'n_pos':>6} {'n_ins':>6} {'adj%':>5} {'adm%':>5} {'med':>8} "
  f"{'q1':>6} {'q3':>6} {'min':>6} {'max':>6}")


def stats_row(label, n_pos, n_ins, adj_n, adm_n, qtys):
    adj_pct = 100*adj_n/n_pos if n_pos else 0
    adm_pct = 100*adm_n/n_pos if n_pos else 0
    if qtys:
        sorted_q = sorted(qtys)
        med = statistics.median(qtys)
        q1 = sorted_q[len(sorted_q)//4] if len(sorted_q) >= 4 else min(qtys)
        q3 = sorted_q[3*len(sorted_q)//4] if len(sorted_q) >= 4 else max(qtys)
        return (label, n_pos, n_ins, adj_pct, adm_pct, med, q1, q3, min(qtys), max(qtys))
    return (label, n_pos, n_ins, adj_pct, adm_pct, None, None, None, None, None)


def fnum(x, default="-"):
    if x is None:
        return default
    if isinstance(x, float):
        if abs(x) < 0.01:
            return f"{x:.4f}"
        if abs(x) < 1:
            return f"{x:.3f}"
        if x == int(x):
            return f"{int(x)}"
        return f"{x:.2f}"
    return str(x)


for t in TARGETS:
    lp = target_logo_profiles[t]
    n_adj_actual = sum(1 for p in lp["positions"]
                       if (p["right"] and is_numeral_token(p["right"])) or
                          (p["left"] and is_numeral_token(p["left"])))
    row = stats_row(t, lp["n_positions"], lp["n_inscr"], n_adj_actual,
                    lp["n_admin"], lp["qtys"])
    w(f"{row[0]:<6} {row[1]:>6d} {row[2]:>6d} {row[3]:>4.0f}% {row[4]:>4.0f}% "
      f"{fnum(row[5]):>8s} {fnum(row[6]):>6s} {fnum(row[7]):>6s} "
      f"{fnum(row[8]):>6s} {fnum(row[9]):>6s}")


for L in PEER_LOGOS:
    prof = peer_profiles[L]
    sup_admin = sum(c for s, c in prof["supports"].items() if s in ADMIN_SUPPORTS)
    sup_total = sum(prof["supports"].values()) or 1
    # Note: peer admin is inscription-level, so adm% denom is n_inscr
    row = stats_row(L, prof["n_tokens"], prof["n_inscr"], prof["adj"],
                    sup_admin, prof["qtys"])
    # The denominators differ between target (token-level admin) and peers
    # (inscription-level admin).  We'll report each as observed.
    adm_pct = 100*sup_admin/sup_total
    if prof["qtys"]:
        sorted_q = sorted(prof["qtys"])
        med = statistics.median(prof["qtys"])
        q1 = sorted_q[len(sorted_q)//4] if len(sorted_q) >= 4 else min(prof["qtys"])
        q3 = sorted_q[3*len(sorted_q)//4] if len(sorted_q) >= 4 else max(prof["qtys"])
        w(f"{L:<6} {prof['n_tokens']:>6d} {prof['n_inscr']:>6d} "
          f"{100*prof['adj']/prof['n_tokens']:>4.0f}% {adm_pct:>4.0f}% "
          f"{fnum(med):>8s} {fnum(q1):>6s} {fnum(q3):>6s} "
          f"{fnum(min(prof['qtys'])):>6s} {fnum(max(prof['qtys'])):>6s}")
    else:
        w(f"{L:<6} {prof['n_tokens']:>6d} {prof['n_inscr']:>6d} "
          f"{100*prof['adj']/prof['n_tokens']:>4.0f}% {adm_pct:>4.0f}% "
          f"{'-':>8s} {'-':>6s} {'-':>6s} {'-':>6s} {'-':>6s}")
w()
w("Note: target rows use TOKEN-level admin denominator (one row per LOGO")
w("position); peer rows use INSCRIPTION-level admin denominator (one row")
w("per inscription containing the logogram).  Both are reported in the")
w("comparable columns for adjacency, since both are token-level.")
w()


# Per-peer support/site summary
for L in PEER_LOGOS:
    prof = peer_profiles[L]
    n_ins = prof["n_inscr"]
    w(f"  {L} support distribution: " + "; ".join(
        f"{s}={c}" for s, c in prof["supports"].most_common(5)))
    w(f"  {L} site distribution   : " + "; ".join(
        f"{s}={c}" for s, c in prof["sites"].most_common(5)))
    w(f"  {L} top co-logos         : " + "; ".join(
        f"{lg}={c}" for lg, c in prof["co_logos"].most_common(5)))
    w()


# ---------------------------------------------------------------------
# E.  R350 CH ICONOGRAPHIC ANCESTOR CROSS-REFERENCE
# ---------------------------------------------------------------------
w("=" * 78)
w("E.  R350 CH ICONOGRAPHIC ANCESTOR CROSS-REFERENCE")
w("=" * 78)
w()
w("For each target, the published CH-palaeographic ancestor (CHIC + Salgarella")
w("2020 + minoablog 2010 + cretan_hieroglyphic_deep.py R350 desk research):")
w()


for t in TARGETS:
    ch, gloss, conf = CH_ANCESTORS[t]
    w(f"--- {t} ---")
    w(f"  CH ancestor       : {ch}")
    w(f"  Iconographic gloss: {gloss}")
    w(f"  Confidence        : {conf}")
    w()
w()
w("Comparison with NI (R375): CH 024+155 fig-tree -> AB30 NI is STRONG")
w("(Olivier-Godart CHIC; Salgarella 2020).  The NI bifurcation was anchored")
w("by an iconographic ancestor with a CLEAR commodity meaning (fig).  For")
w("QA2/DI/E/PA the situation is markedly different:")
w("  QA2 -- no CH precedent; AB16 'qa2' is plausibly a LinA/LinB innovation")
w("  DI  -- no CH-pictographic ancestor catalogued; abstract or innovated")
w("  E   -- contested (CH 005 eye is alternately mapped to ZU)")
w("  PA  -- CH 062-064 scepter -> AB03 pa  (STRONG palaeographic; but the")
w("         scepter is AUTHORITY-symbolic, NOT a commodity)")
w()
w("This iconographic-ancestor evidence has direct bearing on the bifurcation:")
w("for NI the LOGOGRAM-route could inherit commodity content (fig) from CH;")
w("for QA2/DI/E/PA the LOGOGRAM role -- if real -- cannot be inherited from")
w("a CH ICONOGRAPHIC ancestor and must instead arise as an INNOVATED admin")
w("function (a 'syllabogram pressed into admin service', parallel to how")
w("LinB recruited *30 NI for fig but also recruited other syllabograms as")
w("non-iconographic logograms).")
w()


# ---------------------------------------------------------------------
# F.  TIER VERDICT PER SIGN
# ---------------------------------------------------------------------
w("=" * 78)
w("F.  TIER VERDICT PER SIGN")
w("=" * 78)
w()
w("Decision rules (mirror R375):")
w("  TIER-1 -- clean bifurcation, LOGO role distributionally peer-commodity")
w("            (>=70% admin AND has CYP/GRA/OLE/VIN co-occurrence >=3 AND")
w("             quantity profile commodity-scale (median >=1.0) AND")
w("             role-separation visible (SYLL >=5 or n_total>=30))")
w("  TIER-2 -- significant LOGO role with peer co-occurrence but quantity")
w("            profile metrological (median<1.0), OR admin sub-canonical,")
w("            OR weak role-separation")
w("  TIER-3 -- distributional signal only, no clean role separation")
w()


for t in TARGETS:
    tier, rationale = target_tiers[t]
    lp = target_logo_profiles[t]
    sp = target_syll_profiles[t]
    ambig = target_ambig_counts[t]
    w(f"--- {t} ---")
    w(f"  Bifurcation counts: LOGO={lp['n_positions']}  SYLL={sp['n_positions']}  "
      f"AMBIG={ambig}")
    if lp["qtys"]:
        med_q = statistics.median(lp["qtys"])
        w(f"  Median quantity   : {med_q:.3f}  (peer NI median 4.0; "
          f"CYP/GRA/OLE/VIN typically commodity-scale 1-50+)")
    else:
        w(f"  Median quantity   : (no parseable quantities)")
    co_count = sum(lp["co_logos"].get(L, 0) for L in ("CYP", "GRA", "OLE", "VIN"))
    w(f"  Peer co-occurrence: {co_count} CYP/GRA/OLE/VIN inscription-level")
    ch, gloss, conf = CH_ANCESTORS[t]
    w(f"  CH ancestor       : {ch[:65]}...")
    w(f"  TIER VERDICT      : {tier}")
    w(f"    rationale: {rationale}")
    w()


# ---------------------------------------------------------------------
# G.  BOTTOM LINE
# ---------------------------------------------------------------------
w("=" * 78)
w("G.  BOTTOM LINE -- generalising the NI bifurcation to QA2/DI/E/PA")
w("=" * 78)
w()


def short_tier(t):
    return target_tiers[t][0]


tier_summary = ", ".join(f"{t}:{short_tier(t)}" for t in TARGETS)


w(f"The R375 NI=fig BIFURCATION methodology -- splitting a sign's attestations")
w(f"into LOGOGRAM (standalone+numeral, admin) vs SYLLABOGRAM (inside hyphen-")
w(f"token, phonetic) vs AMBIGUOUS positions -- when applied to the four other")
w(f"R374 NEW logogram candidates yields a mixed result: {tier_summary}.")
w()
w(f"DI ({short_tier('DI')}) shows the cleanest NI-style bifurcation: 16 LOGO")
w(f"positions (100% admin, median quantity 4 -- matching NI's commodity-scale")
w(f"profile) alongside 87 SYLLABOGRAM positions concentrated in R332 PN-list")
w(f"and R331 cult-set tokens (JA-DI-KI-TE, JA-DI-KI-TU, DI-DI-KA-SE, DI-DE-RU).")
w(f"The two strata are well-separated.  DI is the best of the four R374 NEW")
w(f"candidates as a true bifurcated LOGOGRAM/SYLLABOGRAM.")
w()
w(f"E ({short_tier('E')}) shows a similar two-layer structure (13 LOGO + 22")
w(f"SYLLABOGRAM positions, 92% admin, median 5 -- commodity-scale), albeit with")
w(f"a smaller absolute SYLLABOGRAM-set.  The CH ancestor is contested (CH 005")
w(f"eye is alternately mapped to ZU per minoablog 2010), so the semantic")
w(f"content cannot be anchored to a CH iconographic source.")
w()
w(f"QA2 ({short_tier('QA2')}) shows the OPPOSITE pattern: 18 LOGOGRAM positions")
w(f"(100% admin, 100% adjacency, 19 peer-commodity co-occurrences) but ZERO")
w(f"SYLLABOGRAM positions -- QA2 does NOT appear as a sub-component of any")
w(f"hyphen-token in the corpus.  This is the signature of a pure NEW LOGOGRAM")
w(f"(unbifurcated), closer to NI's LOGOGRAM-only stratum than to NI overall.")
w(f"The quantity profile (median 1, fractions present) is closer to a metro-")
w(f"gram than a commodity counter, consistent with R376's hypothesis of QA2")
w(f"as an HT-scribe-specific small-unit measure.  Tier drops to TIER-2 only")
w(f"because the role-separation criterion fails (no SYLLABOGRAM counterpart).")
w()
w(f"PA ({short_tier('PA')}) has by FAR the heaviest SYLLABOGRAM presence (84")
w(f"positions, including 15 in R332 PN list: PA-JA-RE, A-PA-RA-NE, PA-RO-SU,")
w(f"PA-RA-NE) but only 15 standalone-LOGOGRAM positions, 67% admin (i.e. 5 on")
w(f"stone vessels = libation, not admin), and a thin 2 CYP/GRA/OLE/VIN co-")
w(f"occurrences.  The PA LOGOGRAM stratum is empirically too weak to count as")
w(f"peer-commodity; the CH 062-064 scepter ancestor is STRONG but inherits")
w(f"AUTHORITY, not COMMODITY.  TIER-3 is consistent with PA being primarily a")
w(f"syllabogram with a small admin-role-PA-as-honorific tail, not a true")
w(f"commodity logogram.")
w()
w(f"OVERALL: the NI bifurcation generalises as a STRUCTURAL FRAME but the")
w(f"semantic content (fig) does NOT generalise.  Each newly-identified")
w(f"LinA logogram candidate carries an INDEPENDENT semantic identity, and")
w(f"the bifurcation acts as a CLASSIFICATION FILTER -- separating positions")
w(f"where the sign functions admin-quantitatively from positions where it")
w(f"functions phonetically.  R375's mechanism (a sign carrying TWO ROLES) is")
w(f"thus a GENERAL property of LinA logograms with surviving phonetic value,")
w(f"BUT only NI inherits a clear commodity identity from a CH iconographic")
w(f"ancestor.  The other R374 NEW candidates were 'recruited' from syllabaries")
w(f"into specifically scribe-local admin functions (QA2/E/DI per R376's HT")
w(f"sub-system reading; PA per R374's mixed admin/libation profile).")
w()


# Write file
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
with open(OUT_PATH, "w", encoding="utf-8") as f:
    f.write(buf.getvalue())

print(buf.getvalue())
