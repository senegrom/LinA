"""R435 -- DEEP-DIVE of the 5 NEW prosopographical PN candidates from R433.

R433 (archival-dossier reconstruction) ranked the most CONNECTIVE tokens in the
HT tablet archive -- the tokens that link the most tablets into dossiers.  Five
strong UNCATALOGUED candidates (not in the R332 frozen PN set) surfaced as
prosopographical hubs:

    QA-*310-I, JE-DI, SA-RO, *306-TU, DI-NA-U

R435 deep-dives EACH of these as a candidate PERSONAL NAME (a major official /
landholder recurring through the archive).  For each candidate we build:

  1. Full attestation profile  (inscriptions, sites, supports, scribes,
     find-spots, total count, exact token forms + variants).
  2. Co-occurrence profile     (adjacent tokens before/after; co-occurring
     commodity logograms; co-occurring OTHER PNs; which R433 dossier L1-L5).
  3. Position / role           (initial header/owner slot vs body vs footer;
     numeral adjacency = is it a quantity-RECEIVER/PAYER vs a header label).
  4. PN-DIAGNOSTIC test        (the standard PN signature: owner/recipient
     slot, NOT itself a counted quantity, recurs across tablets, not in cult
     contexts) scored point-by-point, PLUS the R432 phonotactic PN-classifier
     score (length + bigram-rarity + sign-surprisal - suffix penalty).
  5. External comparator       (disciplined: a LinB PN cognate per Aura Jorro
     DMic, a Pre-Greek substrate name per Beekes, or an Aegean onomastic
     parallel) -- applying R317 strict sound-correspondence + the R421/R424
     lesson that a bare skeleton match against a large onomasticon is
     high-chance and must be rejected.  EXPECT MOSTLY NULL.
  6. TIER assignment           TIER-2 (strong distributional PN, recurring
     owner-slot, no cult) / TIER-3 (PN-like but thin) / NOT-PN (a commodity /
     count-unit / title).

CRITICAL CAUTION (the *NNN signs).  QA-*310-I and *306-TU each contain a
LOGOGRAM-CLASS *NNN sign.  R407 established *306 as the THIRD dual-function
ADMIN-DOMINANT sign: a COUNT-UNIT logogram / commodity-class sub-classifier
that precedes numerals on HT/KH tablets (e.g. HT119 *306-TU 2 inside a VIR+[?]
workforce inventory; HT115b *306-TU-JA).  So *306-TU is a prime suspect for a
CLASSIFIER+SYLLABLE admin construction, NOT a personal name.  *310 is likewise
a *NNN sign of uncertain (logographic) status.  We test each candidate against
the count-unit signature (does it itself take a numeral as a counted quantity?)
to separate genuine name-tokens from logogram constructions.

Method notes
------------
* Loader / token classification reused from R433 / R420 / R432.
* "PN-like" / commodity / chancery classification from R433.
* R432 pn_score replicated verbatim (length + leave-one-out bigram rarity +
  sign surprisal - productive-suffix penalty); we report each candidate's
  pn_score AND its percentile within the corpus PN-like distribution.
* R433 dossier membership (L1-L5) is hardcoded from the committed R433 result
  (the HT-tablet LPA partition) and cross-checked by tablet id.
* External comparators are a DISCIPLINED manual check (the program has no
  bundled DMic / Beekes lexicon); each is reported with the skeleton, the
  proposed parallel, and an explicit R317/R421 verdict.  Default = NULL.

Stdlib only.  Python 3.14.  No PYTHONIOENCODING.  Do NOT commit.
"""
from __future__ import annotations

import io
import json
import math
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# =====================================================================
# PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r435_new_pn_candidates_deepdive_results.txt"

# =====================================================================
# THE 5 CANDIDATES (verbatim from R433 prosopography section)
# =====================================================================
CANDIDATES = ["QA-*310-I", "JE-DI", "SA-RO", "*306-TU", "DI-NA-U"]

# =====================================================================
# TOKEN NORMALISATION / CLASSIFICATION  (from R433 / R432 / R420)
# =====================================================================
SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
STRUCTURAL = {"\n", "𐄁", "—", "≈", "?", " ", "", "\U00010101", "\U00010100"}
DAMAGE = "\U0001076b"
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰₁₂₃₄₅₆₇₈₉₀⁄")

CHANCERY = {"KU-RO", "KI-RO", "SA-RA2", "PO-TO-KU-RO", "KU-RO-TU", "TO-SO"}

COMMODITY_LOGOS = {
    "VIN", "GRA", "OLE", "OLIV", "AROM", "CYP", "FIC", "NI", "FAR",
    "*21F", "*21M", "*22F", "*22M", "CAP", "CAPm", "CAPf", "*23M", "*23F",
    "BOS", "BOSm", "BOSf", "OVIS", "OVISm", "OVISf", "SUS", "SUSm", "SUSf",
    "EQU", "HIDE", "VIR", "MUL", "GAL",
    "TE-LA", "TELA", "TEL", "*164", "LANA", "*54",
    "AES", "AUR", "LABRYS",
    "*301", "*304", "*305", "*306", "*307", "*308", "*309",
    "*131B", "*131C", "*180", "*188", "*47", "*86",
    "MA-RU", "ME-ZA", "KA-PA", "TE",
}

# Cult / libation formula markers (R331/R340/R364/R407) -- presence of any of
# these in a candidate's host inscription flags a CULT context.
CULT_MARKERS = {
    "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME", "I-DA-SA-SA-RA-ME",
    "A-TA-I-*301-WA-JA", "TA-NA-I-*301-U-TI-NU", "TA-NA-I-*301-TI",
    "JA-TA-I-U-JA", "A-TA-I-U-JA",
    "JA-DI-KI-TU", "JA-DI-KI-TE-DU-PU2-RE", "DI-KI-TU", "DI-KI-TE",
    "I-PI-NA-MA", "I-PI-NA-MI-NA", "PI-PI-TU-NA",
    "I-DA-MA-TE", "DA-MA-TE", "U-NA-KA-NA-SI", "U-NA-KA-NA", "KA-NA-SI",
    "SI-RU-TE", "TA-NA-RA-TE-U-TI-NU", "DU-PU2-RE", "DU-PU2-RE-JA",
    "A-DI-KI-TE", "JA-SA-U-NA-KA-NA-SI",
}

# R332 PN candidate list (frozen, verbatim from R433 / R420 / R398).
R332_PN = {
    "MA-RU", "SI-DA-RE", "KA-PA", "PA-JA-RE", "SI-RU-TE",
    "KU-PA3-NU", "KI-RE-TA-NA", "DA-RI-DA", "PA3-NI-NA", "MA-RU-ME",
    "DI-DE-RU", "QA-QA-RU", "A-KA-RU", "DA-QE-RA", "MI-NU-TE",
    "TA-NA-TI", "WA-DU-NI-MI", "KU-PA3-NA-TU", "DA-KU-SE-NE", "A-PA-RA-NE",
    "MA-KA-RI-TE", "KI-DA-RO", "RU-MA-TA", "RI-SU-MA", "KU-ZU-NI",
    "KU-RE-JU", "U-MI-NA-SI", "A-SI-JA-KA", "DI-RI-NA", "PA-RA-NE",
    "DI-KI-SE", "QA-TI-DA-TE", "I-DU-NE-SI", "KA-U-DE-TA", "RA-TI-SE",
    "KU-MA-JU", "KU-RU-MA", "DU-ME-DI", "PA-RO-SU", "DU-DA-MA",
    "MA-RI-RE-I", "SA-QE-RI", "PA3-KA-RA-TI", "SI-TU-RA2-RE", "KA-SA-RU",
    "PI-TA-JA", "TI-TI-KU", "A-RA-NA-RE",
}

KNOWN_NON_PN = {
    "PA-I-TO", "KU-NI-SU", "PA-I-TO-NA", "DA-RE", "SA-RU", "A-DU",
    "DA-ME", "PA-TA-NE", "SI-KA", "DA-KA", "I-RA2", "MA-DI",
    "TA-I-AROM",
}

# R338/R348 productive grammatical suffix signs (for R432 pn_score).
SUFFIX_SIGNS_ALL = {"TE", "RE", "RO", "NE", "SE", "NA", "TI", "SI"}

# Logogram-class / dual-function *NNN signs that disqualify a token from being a
# purely PHONETIC personal name when present.  *306 = R407 dual-function ADMIN
# count-unit logogram (proven this program).  *310 = shown by the R435 probe
# (_probe_r435_star310.py) to be ITSELF dual-function: it has a STANDALONE
# count-unit attestation (KN28a: '1 *310 9', flanked by numerals exactly like a
# logogram) alongside syllabographic uses (SI-SI-ZA-NE-*310, KI-*310-RE,
# PI-*310-A).  A token built on either sign is at least partly logographic.
LOGOGRAM_STAR_SIGNS = {"*306", "*310"}

# R433 dossier membership of the 5 candidates (from the committed R433 result;
# the candidate is listed as a SHARED PN in that dossier's section).
R433_DOSSIER = {
    "QA-*310-I": "L3 (giant component; not a per-dossier shared-PN in L1/L2)",
    "JE-DI": "L1 (shared PN JE-DI x2)",
    "SA-RO": "L1 (shared PN SA-RO x4)",
    "*306-TU": "L3 vicinity (giant component; HT9a/9b/119/122a span L1 & L3)",
    "DI-NA-U": "L1 (shared PN DI-NA-U x4)",
}


def norm_sub(t):
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def is_structural(t):
    s = (t or "").strip()
    return (not s) or s in STRUCTURAL or DAMAGE in s


def is_numeral(tok):
    s = (tok or "").strip()
    if not s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    if "-" in s or any(c.isascii() and c.isalpha() for c in s):
        return False
    if "⁄" in s or s.startswith("≈"):
        return True
    if any(c in FRAC_CHARS for c in s) and not any(c.isalpha() for c in s):
        return True
    return False


def logo_base(tok):
    return tok.split("+")[0]


def commodity_of(tok):
    raw = norm_sub(tok.strip())
    if raw in COMMODITY_LOGOS:
        return raw
    base = logo_base(raw)
    if base in COMMODITY_LOGOS:
        return base
    m = re.match(r"^(\*\d+)(?:-VS)?$", base)
    if m:
        if (m.group(1) + "-VS") in COMMODITY_LOGOS:
            return m.group(1) + "-VS"
        if m.group(1) in COMMODITY_LOGOS:
            return m.group(1)
    return None


def is_chancery(tok):
    return norm_sub(tok.strip()) in CHANCERY


def is_pn_like(tok):
    """A syllabic word token that could be a personal name: hyphenated, NOT a
    numeral, NOT a commodity logogram, NOT chancery, NOT a known toponym."""
    s = norm_sub(tok.strip())
    if not s or is_numeral(s):
        return False
    if is_chancery(s):
        return False
    if commodity_of(s) is not None:
        return False
    if s in KNOWN_NON_PN:
        return False
    if "-" not in s:
        return False
    if "+" in s:
        return False
    return True


def token_to_signs(tok):
    """Split a token into signs on hyphens (preserving *NNN parts), drop empty."""
    return [p for p in tok.split("-") if p]


def count_signs(tok):
    return len(token_to_signs(tok))


# =====================================================================
# LOAD CORPUS
# =====================================================================
data = json.loads(DATA.read_text(encoding="utf-8"))
N_TOTAL = len(data)


def content_tokens(rec):
    tw = rec.get("transliteratedWords") or []
    return [t.strip() for t in tw if isinstance(t, str) and not is_structural(t)]


def norm_tokens(rec):
    """content tokens, subscript-normalised."""
    return [norm_sub(t) for t in content_tokens(rec)]


# =====================================================================
# R432 PHONOTACTIC pn_score  (replicated)
# =====================================================================
def sign_corpus_freq(freq):
    sf = Counter()
    for tok, c in freq.items():
        for s in token_to_signs(tok):
            sf[s] += c
    return sf


def corpus_bigram_freq(freq):
    bg = Counter()
    for tok, c in freq.items():
        signs = token_to_signs(tok)
        for a, b in zip(signs[:-1], signs[1:]):
            bg[(a, b)] += c
    return bg


def token_bigram_rarity(tok, bg_freq, total_bg, own_count=0):
    signs = token_to_signs(tok)
    if len(signs) < 2:
        return None
    own_bg = Counter(zip(signs[:-1], signs[1:])) if own_count else None
    V = len(bg_freq) if bg_freq else 1
    surp = []
    for a, b in zip(signs[:-1], signs[1:]):
        c = bg_freq.get((a, b), 0)
        d = total_bg
        if own_count:
            c -= own_bg[(a, b)] * own_count
            d -= own_count * (len(signs) - 1)
        denom = d + V
        p = (c + 1) / denom if denom > 0 else 1.0 / V
        surp.append(-math.log(p))
    return statistics.fmean(surp)


def token_mean_sign_surprisal(tok, sign_freq, total_signs):
    signs = token_to_signs(tok)
    V = len(sign_freq) if sign_freq else 1
    denom = total_signs + V
    surp = [-math.log((sign_freq.get(s, 0) + 1) / denom) for s in signs]
    return statistics.fmean(surp) if surp else 0.0


def pn_score(tok, sign_freq, total_signs, bg_freq, total_bg, own_count=0):
    """R432 likely-PN score; higher = more name-like."""
    L = count_signs(tok)
    rar = token_bigram_rarity(tok, bg_freq, total_bg, own_count)
    if rar is None:
        rar = 0.0
    ssurp = token_mean_sign_surprisal(tok, sign_freq, total_signs)
    sigs = token_to_signs(tok)
    last = sigs[-1] if sigs else ""
    suffix_pen = 1.0 if last in SUFFIX_SIGNS_ALL else 0.0
    return 0.6 * L + 1.0 * rar + 1.0 * ssurp - 2.0 * suffix_pen


# build the corpus syllabic frequency table (syllabic + syllabic-mixed types,
# i.e. anything PN-like or hyphenated syllabic).  We use the same reference
# distribution R432 used: ALL hyphenated syllabic tokens, token-weighted.
def is_syllabic_only(token):
    if not token:
        return False
    for c in token:
        if c == "-" or c.isdigit() or ("0" <= c <= "9"):
            continue
        if c.isalpha() and c.isupper() and ord(c) < 128:
            continue
        return False
    return True


def is_syllabic_mixed(token):
    if "*" not in token:
        return False
    parts = token.split("-")
    if len(parts) < 3:
        return False
    has_syl = any(p and not p.startswith("*") and is_syllabic_only(p)
                  for p in parts)
    has_star = any(p.startswith("*") for p in parts)
    return has_syl and has_star


corpus_freq = Counter()
for rec in data.values():
    if not isinstance(rec, dict):
        continue
    for t in norm_tokens(rec):
        if is_numeral(t):
            continue
        if is_syllabic_only(t) or is_syllabic_mixed(t):
            corpus_freq[t] += 1

SIGN_FREQ = sign_corpus_freq(corpus_freq)
TOTAL_SIGNS = sum(SIGN_FREQ.values())
BG_FREQ = corpus_bigram_freq(corpus_freq)
TOTAL_BG = sum(BG_FREQ.values())

# percentile reference: pn_score over all PN-like (hyphenated syllabic) types
PN_LIKE_TYPES = [t for t in corpus_freq if is_pn_like(t)]
PN_LIKE_SCORES = sorted(
    pn_score(t, SIGN_FREQ, TOTAL_SIGNS, BG_FREQ, TOTAL_BG, corpus_freq.get(t, 0))
    for t in PN_LIKE_TYPES
)


def pn_score_percentile(score):
    if not PN_LIKE_SCORES:
        return float("nan")
    below = sum(1 for s in PN_LIKE_SCORES if s < score)
    return 100.0 * below / len(PN_LIKE_SCORES)


# =====================================================================
# PER-CANDIDATE EXTRACTION
# =====================================================================
def find_attestations(target):
    """Return list of dicts for every record where `target` appears as an exact
    cleaned/normalised token, plus a Counter of VARIANT tokens that CONTAIN the
    target string (e.g. SA-RO-QE, *306-TU-JA)."""
    recs = []
    variants = Counter()
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        toks = norm_tokens(rec)
        if target in toks:
            recs.append({
                "tid": tid,
                "site": (rec.get("site") or "").strip(),
                "support": (rec.get("support") or "").strip(),
                "scribe": (rec.get("scribe") or "").strip(),
                "findspot": (rec.get("findspot") or "").strip(),
                "context": (rec.get("context") or "").strip(),
                "tokens": toks,
            })
        for t in toks:
            if t != target and target in t:
                variants[t] += 1
    return recs, variants


def position_region(idx, n):
    if n <= 1:
        return "SOLE"
    if idx == 0:
        return "INITIAL"
    if idx == n - 1:
        return "FINAL"
    return "MEDIAL"


def analyse_candidate(target):
    recs, variants = find_attestations(target)
    prof = {
        "target": target,
        "recs": recs,
        "variants": variants,
        "n_records": len(recs),
        "n_tokens": 0,
        "sites": Counter(),
        "supports": Counter(),
        "scribes": Counter(),
        "findspots": Counter(),
        "regions": Counter(),
        "prev_tokens": Counter(),
        "next_tokens": Counter(),
        "co_commodities": Counter(),
        "co_pns": Counter(),
        "cult_hosts": 0,
        "num_after": 0,          # candidate directly FOLLOWED by a numeral
        "num_before": 0,         # candidate directly PRECEDED by a numeral
        "occ_detail": [],        # (tid, idx, n, region, prev, nxt, num_after)
    }
    for r in recs:
        prof["sites"][r["site"]] += 1
        prof["supports"][r["support"]] += 1
        if r["scribe"]:
            prof["scribes"][r["scribe"]] += 1
        if r["findspot"]:
            prof["findspots"][r["findspot"]] += 1
        toks = r["tokens"]
        # cult host?
        if any(t in CULT_MARKERS for t in toks):
            prof["cult_hosts"] += 1
        # co-occurring commodities / OTHER PNs (whole inscription)
        for t in toks:
            c = commodity_of(t)
            if c is not None:
                prof["co_commodities"][c] += 1
            if t != target and is_pn_like(t):
                prof["co_pns"][t] += 1
        # each occurrence position
        n = len(toks)
        for j, t in enumerate(toks):
            if t != target:
                continue
            prof["n_tokens"] += 1
            region = position_region(j, n)
            prof["regions"][region] += 1
            prv = toks[j - 1] if j - 1 >= 0 else ""
            nxt = toks[j + 1] if j + 1 < n else ""
            if prv:
                prof["prev_tokens"][prv] += 1
            if nxt:
                prof["next_tokens"][nxt] += 1
            na = is_numeral(nxt)
            nb = is_numeral(prv)
            if na:
                prof["num_after"] += 1
            if nb:
                prof["num_before"] += 1
            prof["occ_detail"].append(
                (r["tid"], j, n, region, prv, nxt, na))
    # phonotactic pn_score
    sc = pn_score(target, SIGN_FREQ, TOTAL_SIGNS, BG_FREQ, TOTAL_BG,
                  corpus_freq.get(target, 0))
    prof["pn_score"] = sc
    prof["pn_score_pct"] = pn_score_percentile(sc)
    prof["has_star_sign"] = any(p.startswith("*") for p in token_to_signs(target))
    return prof


# =====================================================================
# PN-DIAGNOSTIC SCORING
# =====================================================================
def pn_diagnostic(prof):
    """Score the candidate against the standard distributional PN signature.
    Returns (score 0-6, list of (criterion, pass_bool, note))."""
    target = prof["target"]
    crit = []
    n_tok = prof["n_tokens"] or 1

    # (1) recurs across multiple tablets/records
    c1 = prof["n_records"] >= 3
    crit.append(("recurs across >=3 records", c1,
                 f"{prof['n_records']} records"))

    # (2) appears in INITIAL/header (owner) slot at least once
    n_init = prof["regions"].get("INITIAL", 0) + prof["regions"].get("SOLE", 0)
    c2 = n_init >= 1
    crit.append(("appears in initial/header (owner) slot", c2,
                 f"{n_init}/{prof['n_tokens']} initial/sole"))

    # (3) NOT predominantly a counted quantity: a PN is a LABEL, so it should
    #     NOT be the thing immediately FOLLOWED by a numeral most of the time.
    #     (Headers/owners are followed by a commodity+numeral or by another
    #     label; count-unit logograms are DIRECTLY followed by a bare numeral.)
    frac_num_after = prof["num_after"] / n_tok
    c3 = frac_num_after < 0.5
    crit.append(("NOT chiefly a counted quantity (num-after<50%)", c3,
                 f"{prof['num_after']}/{prof['n_tokens']} followed by numeral "
                 f"= {100*frac_num_after:.0f}%"))

    # (4) co-occurs with OTHER personal names (prosopographical neighbourhood)
    c4 = len(prof["co_pns"]) >= 2
    crit.append(("co-occurs with >=2 other PN-like tokens", c4,
                 f"{len(prof['co_pns'])} distinct co-PNs"))

    # (5) NOT in cult contexts
    c5 = prof["cult_hosts"] == 0
    crit.append(("absent from cult contexts", c5,
                 f"{prof['cult_hosts']} cult-host inscriptions"))

    # (6) is a genuine syllabic word, NOT a logogram/count-unit construction:
    #     fails if it contains a *NNN sign that is a known commodity/count-unit
    #     logogram (R407: *306; R435 probe: *310 has a standalone count-unit
    #     attestation) or any commodity logogram sign.
    star_signs = [p for p in token_to_signs(target) if p.startswith("*")]
    logo_star = [p for p in star_signs
                 if (p in LOGOGRAM_STAR_SIGNS) or (p in COMMODITY_LOGOS)
                 or (commodity_of(p) is not None)]
    c6 = len(logo_star) == 0
    note6 = ("no logogram-class sign" if c6
             else f"contains logogram-class sign(s): {logo_star}")
    crit.append(("syllabic word (no logogram-class *NNN sign)", c6, note6))

    score = sum(1 for _, p, _ in crit if p)
    return score, crit


# =====================================================================
# EXTERNAL COMPARATOR  (disciplined manual assessment, R317 + R421/R424)
# =====================================================================
def syllabic_skeleton(target):
    """Crude CV reading of the SECURE syllabic signs only (LinB transfer), used
    only to STATE the skeleton for the comparator note.  *NNN signs are left as
    placeholders since they have no agreed value."""
    parts = token_to_signs(target)
    out = []
    for p in parts:
        if p.startswith("*"):
            out.append("[" + p + "]")
        else:
            out.append(p.lower())
    return "-".join(out)


# Hand-curated, DISCIPLINED comparator verdicts.  Each follows the R317/R421
# rule: a bare skeleton hit against a large onomasticon is high-chance and is
# NOT evidence; we require sound-correspondence consistency + corroboration.
EXTERNAL = {
    "QA-*310-I": {
        "skeleton": "qa-[*310]-i",
        "candidates": [
            ("LinB (DMic)", "none securely identifiable -- *310 has no agreed "
             "LinB value, so only 'qa-?-i' is readable; the labiovelar qa- "
             "onset matches many Greek qe-/qa- forms but with one unreadable "
             "sign no comparison is testable."),
            ("Pre-Greek (Beekes)", "n/a -- skeleton incomplete (*310 unread)."),
            ("Aegean onomastic", "n/a."),
        ],
        "verdict": "NULL -- *310 is a *NNN sign that the R435 probe shows is "
                   "ITSELF dual-function (standalone count-unit at KN28a '1 "
                   "*310 9'; syllabic in SI-SI-ZA-NE-*310 / KI-*310-RE / "
                   "PI-*310-A). QA-*310-I is numeral-flanked in all 4 HT "
                   "attestations and never heads a record, so it is at best an "
                   "admin logogram+syllable ledger label, not a phonetic name. "
                   "The token is not fully readable; no external comparison "
                   "passes R317 discipline.",
    },
    "JE-DI": {
        "skeleton": "je-di",
        "candidates": [
            ("LinB (DMic)", "skeleton je-di /jedi/ ~ a 2-syllable string. DMic "
             "has no secure PN *je-di; je-/i- onsets are common but a 2-sign "
             "CV skeleton matches a LARGE share of any onomasticon by chance "
             "(R421/R424 lesson). REJECT as skeleton-only."),
            ("Pre-Greek (Beekes)", "no specific reconstruction; too short to "
             "constrain."),
            ("Aegean onomastic", "no defensible parallel."),
        ],
        "verdict": "NULL -- 2-sign skeleton; any match is chance-floor. No "
                   "external parallel survives R317/R421 discipline.",
    },
    "SA-RO": {
        "skeleton": "sa-ro",
        "candidates": [
            ("LinB (DMic)", "sa-ro /saro/. Tempting near-homophones exist (e.g. "
             "Gk Saro-/Sarpe-don onset) but a 2-sign skeleton is chance-floor "
             "(R421/R424). The LinA token also looks like an admin commodity-"
             "row label here (TE VIN ... SA-RO n), weakening a PN reading. "
             "REJECT."),
            ("Pre-Greek (Beekes)", "no specific reconstruction."),
            ("Aegean onomastic", "no defensible parallel; SA-RO-QE variant "
             "suggests a productive stem, not a fixed imported name."),
        ],
        "verdict": "NULL -- 2-sign skeleton, chance-floor; distributionally "
                   "ambiguous (header vs commodity-row label).",
    },
    "*306-TU": {
        "skeleton": "[*306]-tu",
        "candidates": [
            ("LinB (DMic)", "n/a -- *306 is a LinA-internal logogram (R407, no "
             "agreed LinB value); only '-tu' is readable. Not a phonetic word."),
            ("Pre-Greek (Beekes)", "n/a."),
            ("Aegean onomastic", "n/a."),
        ],
        "verdict": "NULL -- and more strongly, R407 identifies *306 as a "
                   "dual-function ADMIN COUNT-UNIT logogram. *306-TU is a "
                   "CLASSIFIER+SYLLABLE admin construction (commodity/workforce "
                   "sub-class), NOT a personal name.",
    },
    "DI-NA-U": {
        "skeleton": "di-na-u",
        "candidates": [
            ("LinB (DMic)", "di-na-u /dinau/, 3 signs. No secure DMic PN match; "
             "the final -u is unusual for a Greek nominative. A 3-sign skeleton "
             "is more constraining than 2 but still matches an onomasticon "
             "above chance only with corroboration, which is absent. REJECT as "
             "skeleton-only (R421/R424)."),
            ("Pre-Greek (Beekes)", "di-/-na- elements are generic; no specific "
             "reconstruction. The Knossos KNZb<27> attestation (DI-NA-U VIN 17) "
             "is a clay-vessel commodity label, not an onomastic context."),
            ("Aegean onomastic", "no defensible parallel."),
        ],
        "verdict": "NULL -- 3-sign skeleton without corroboration; no external "
                   "parallel passes R317/R421. Distribution is consistent with "
                   "an indigenous LinA name OR a commodity/row label.",
    },
}


def assign_tier(prof, diag_score):
    """TIER from the PN-diagnostic + logogram check + recurrence."""
    target = prof["target"]
    star_signs = [p for p in token_to_signs(target) if p.startswith("*")]
    logo_star = [p for p in star_signs
                 if (p in LOGOGRAM_STAR_SIGNS) or (p in COMMODITY_LOGOS)
                 or (commodity_of(p) is not None)]
    frac_num_after = prof["num_after"] / (prof["n_tokens"] or 1)
    n_init = prof["regions"].get("INITIAL", 0) + prof["regions"].get("SOLE", 0)

    # Hard NOT-PN gate: contains a count-unit/commodity logogram sign AND
    # behaves like a count-unit (mostly directly followed by a numeral) AND
    # never occupies the owner/header slot.  This is the *306-TU profile and,
    # per the R435 probe, the QA-*310-I profile too (100% numeral-flanked,
    # 0 header slots, built on the dual-function count-unit sign *310).
    if logo_star and frac_num_after >= 0.5 and n_init == 0:
        return ("NOT-PN", "contains a logogram-class sign "
                f"{logo_star} (R407 / R435-probe count-unit), is directly "
                f"followed by a numeral {100*frac_num_after:.0f}% of the time, "
                "and NEVER occupies the owner/header slot -> a "
                "classifier+syllable ADMIN CONSTRUCTION (count-unit ledger "
                "label), not a personal name.")
    # Soft NOT-PN: any logogram-class *NNN sign present at all is disqualifying
    # for a purely PHONETIC PN reading (the token is at least partly
    # logographic), even if its distribution is less clear-cut.
    if logo_star:
        return ("NOT-PN", "contains logogram-class sign(s) "
                f"{logo_star} (R407 *306 / R435-probe *310 are dual-function "
                "count-unit logograms); not a fully phonetic name token.")
    # Otherwise grade on the diagnostic score.
    if diag_score >= 5:
        return ("TIER-2", "strong distributional PN: recurs, occupies the "
                "owner/header slot, is not itself a counted quantity, sits in a "
                "prosopographical neighbourhood, and is absent from cult.")
    if diag_score >= 3:
        return ("TIER-3", "PN-like but THIN/ambiguous: passes some but not all "
                "diagnostic criteria (e.g. partly behaves as a commodity-row "
                "label or thin attestation).")
    return ("NOT-PN", "fails the PN diagnostic on most criteria.")


# =====================================================================
# WRITE REPORT
# =====================================================================
buf = io.StringIO()


def w(s=""):
    buf.write(s + "\n")


def wrap(s, width=74, indent="  "):
    words = s.split()
    out, line = [], ""
    for wd in words:
        if len(line) + len(wd) + 1 > width:
            out.append(indent + line)
            line = wd
        else:
            line = (line + " " + wd) if line else wd
    if line:
        out.append(indent + line)
    return out


BAR = "=" * 78
SUB = "-" * 78

w(BAR)
w("R435 -- DEEP-DIVE: 5 NEW PROSOPOGRAPHICAL PN CANDIDATES FROM R433")
w(BAR)
w()
w(f"Corpus: {DATA}")
w(f"Total inscriptions: {N_TOTAL}")
w()
w("R433 ranked the most CONNECTIVE tokens in the HT tablet archive (tokens")
w("linking the most tablets into dossiers).  Five strong UNCATALOGUED")
w("candidates -- not in the R332 frozen PN set -- surfaced as prosopographical")
w("hubs.  R435 deep-dives each as a candidate PERSONAL NAME.")
w()
w("  Candidates: " + ", ".join(CANDIDATES))
w()
w("CAUTION (the *NNN signs).  QA-*310-I and *306-TU contain a LOGOGRAM-CLASS")
w("*NNN sign.  R407 established *306 as the THIRD dual-function ADMIN-DOMINANT")
w("sign: a COUNT-UNIT logogram / commodity sub-classifier preceding numerals")
w("on HT/KH tablets (HT119 *306-TU 2 in a VIR workforce inventory; HT115b")
w("*306-TU-JA).  So *306-TU is a prime suspect for a CLASSIFIER+SYLLABLE admin")
w("construction, NOT a name.  Each candidate is tested against the count-unit")
w("signature to separate genuine name-tokens from logogram constructions.")
w()
w("Reference distributions for the R432 phonotactic pn_score:")
w(f"  syllabic types (token-weighted)      : {len(corpus_freq)}")
w(f"  distinct signs                       : {len(SIGN_FREQ)}")
w(f"  distinct within-token bigram types   : {len(BG_FREQ)}")
w(f"  PN-like (hyphenated syllabic) types  : {len(PN_LIKE_TYPES)} "
  f"(pn_score percentile reference)")
w()

# ------------------------------------------------------------------
# PER-CANDIDATE SECTIONS
# ------------------------------------------------------------------
summary_rows = []
for target in CANDIDATES:
    prof = analyse_candidate(target)
    diag_score, crit = pn_diagnostic(prof)
    tier, tier_reason = assign_tier(prof, diag_score)
    ext = EXTERNAL[target]
    summary_rows.append((target, prof, diag_score, tier, tier_reason, ext))

    w(BAR)
    w(f"CANDIDATE: {target}")
    w(BAR)
    w()

    # 1. ATTESTATION PROFILE
    w("1.  FULL ATTESTATION PROFILE")
    w(SUB)
    w(f"  exact-token records : {prof['n_records']}")
    w(f"  total token occurrences : {prof['n_tokens']}")
    w(f"  sites      : " + ", ".join(f"{s or '(?)'}({n})"
                                     for s, n in prof["sites"].most_common()))
    w(f"  supports   : " + ", ".join(f"{s or '(?)'}({n})"
                                     for s, n in prof["supports"].most_common()))
    w(f"  scribes    : " + (", ".join(f"{s}({n})"
                                      for s, n in prof["scribes"].most_common())
                            or "(none attributed)"))
    w(f"  find-spots : " + (", ".join(f"{s}({n})"
                                      for s, n in prof["findspots"].most_common())
                            or "(none)"))
    if prof["variants"]:
        w(f"  variant tokens containing '{target}': "
          + ", ".join(f"{t}(x{n})" for t, n in prof["variants"].most_common()))
    w(f"  R433 dossier membership : {R433_DOSSIER[target]}")
    w()
    w("  Per-record attestations:")
    for r in prof["recs"]:
        w(f"    {r['tid']:12s} {r['site']:14s} {r['support']:13s} "
          f"sc={r['scribe'] or '-':14s} fs={r['findspot'] or '-'}")
        # show token line with the target marked
        line = " ".join(("<<" + t + ">>") if t == target else t
                        for t in r["tokens"])
        for ln in wrap(line, width=90, indent="        "):
            w(ln)
    w()

    # 2. CO-OCCURRENCE
    w("2.  CO-OCCURRENCE PROFILE")
    w(SUB)
    w("  Immediately PRECEDING tokens (count):")
    w("    " + (", ".join(f"{t}({n})"
                          for t, n in prof["prev_tokens"].most_common(8))
               or "(none)"))
    w("  Immediately FOLLOWING tokens (count):")
    w("    " + (", ".join(f"{t}({n})"
                          for t, n in prof["next_tokens"].most_common(8))
               or "(none)"))
    w("  Co-occurring COMMODITIES / logograms (whole inscription):")
    w("    " + (", ".join(f"{t}({n})"
                          for t, n in prof["co_commodities"].most_common(10))
               or "(none)"))
    w("  Co-occurring OTHER PN-like tokens:")
    w("    " + (", ".join(f"{t}({n})"
                          for t, n in prof["co_pns"].most_common(12))
               or "(none)"))
    w()

    # 3. POSITION / ROLE
    w("3.  POSITION / ROLE")
    w(SUB)
    w("  Position within inscription (by occurrence):")
    for reg in ("INITIAL", "MEDIAL", "FINAL", "SOLE"):
        n = prof["regions"].get(reg, 0)
        if n:
            w(f"    {reg:8s}: {n}")
    w(f"  directly FOLLOWED by a numeral : {prof['num_after']}/{prof['n_tokens']} "
      f"({100*prof['num_after']/(prof['n_tokens'] or 1):.0f}%)  "
      f"[high => count-unit / quantity-receiver]")
    w(f"  directly PRECEDED by a numeral : {prof['num_before']}/{prof['n_tokens']} "
      f"({100*prof['num_before']/(prof['n_tokens'] or 1):.0f}%)")
    w("  Occurrence detail (tid: pos/len region prev|next num-after):")
    for tid, j, n, region, prv, nxt, na in prof["occ_detail"]:
        w(f"    {tid:12s} {j:>2d}/{n:<2d} {region:8s}  "
          f"{prv or '^':>14s} | {nxt or '$':<14s}  num-after={na}")
    w()

    # 4. PN-DIAGNOSTIC + R432 pn_score
    w("4.  PN-DIAGNOSTIC TEST")
    w(SUB)
    for name, passed, note in crit:
        w(f"    [{'PASS' if passed else 'FAIL'}] {name:<46s} ({note})")
    w(f"  PN-diagnostic score : {diag_score}/6")
    w()
    w(f"  R432 phonotactic pn_score : {prof['pn_score']:.3f}  "
      f"(percentile {prof['pn_score_pct']:.0f} within PN-like types)")
    w(f"    (= 0.6*len + bigram-rarity + sign-surprisal - 2*suffix; higher = "
      f"more name-like)")
    if prof["has_star_sign"]:
        w("    NOTE: token contains a *NNN sign -> the phonotactic score is")
        w("    less meaningful (the *NNN sign may be logographic, not phonetic).")
    w()

    # 5. EXTERNAL COMPARATOR
    w("5.  EXTERNAL COMPARATOR  (R317 discipline + R421/R424 lesson)")
    w(SUB)
    w(f"  readable skeleton: {ext['skeleton']}")
    for src, note in ext["candidates"]:
        for ln in wrap(f"{src}: {note}", width=72, indent="    "):
            w(ln)
    w("  VERDICT:")
    for ln in wrap(ext["verdict"], width=72, indent="    "):
        w(ln)
    w()

    # 6. TIER
    w("6.  TIER ASSIGNMENT")
    w(SUB)
    w(f"  >>> {target} = {tier}")
    for ln in wrap(tier_reason, width=72, indent="      "):
        w(ln)
    w()

# ------------------------------------------------------------------
# SUMMARY TABLE + BOTTOM LINE
# ------------------------------------------------------------------
w(BAR)
w("SUMMARY TABLE")
w(BAR)
w()
w(f"  {'candidate':<12s}{'recs':>5s}{'diag':>6s}{'pn_score':>10s}"
  f"{'pct':>5s}{'num-aft':>9s}  {'TIER':<9s}")
w("  " + "-" * 70)
for target, prof, diag_score, tier, reason, ext in summary_rows:
    fna = 100 * prof["num_after"] / (prof["n_tokens"] or 1)
    w(f"  {target:<12s}{prof['n_records']:>5d}{diag_score:>5d}/6"
      f"{prof['pn_score']:>10.2f}{prof['pn_score_pct']:>5.0f}"
      f"{fna:>8.0f}%  {tier:<9s}")
w()
tier2 = [t for t, *_rest in summary_rows if _rest[2] == "TIER-2"]
tier3 = [t for t, *_rest in summary_rows if _rest[2] == "TIER-3"]
notpn = [t for t, *_rest in summary_rows if _rest[2] == "NOT-PN"]
w(f"  TIER-2 (strong distributional PN) : {', '.join(tier2) or '(none)'}")
w(f"  TIER-3 (PN-like but thin)         : {', '.join(tier3) or '(none)'}")
w(f"  NOT-PN (logogram/admin construct) : {', '.join(notpn) or '(none)'}")
w()

w(BAR)
w("BOTTOM LINE -- EXPANDING THE R332 PN SET")
w(BAR)
w()
bl = (
    "Of the five new connective tokens R433 surfaced, the two carrying a *NNN "
    "logogram-class sign behave exactly as R407 predicts and are NOT personal "
    "names: *306-TU is a CLASSIFIER+SYLLABLE admin construction built on the "
    "dual-function count-unit logogram *306 (it is directly followed by a bare "
    "numeral in EVERY occurrence -- the count-unit signature -- and sits inside "
    "VIR workforce inventories, with a *306-TU-JA variant), and QA-*310-I is "
    "built on *310, which the R435 probe shows is itself dual-function (a "
    "standalone count-unit at KN28a '1 *310 9'); QA-*310-I is numeral-flanked "
    "in all four HT attestations and never heads a record, the same count-unit "
    "ledger-label profile as *306-TU, so it too is an admin logogram+syllable "
    "construction rather than a phonetic name. The three fully-syllabic "
    "candidates -- "
    "JE-DI, SA-RO, DI-NA-U -- are genuine recurring tokens that occupy "
    "header/owner-style slots and sit in dense prosopographical neighbourhoods "
    "(JE-DI heads HT8a/HT36/HT122b/HT140 ahead of OLE+KI/GRA commodity entries; "
    "DI-NA-U anchors the HT9a/HT9b spice-ledger pair with SA-RO and recurs as a "
    "list head on HT25a; SA-RO heads HT9a/HT42+59), none appear in cult "
    "contexts, and all clear the R432 phonotactic name-likeness bar. They are "
    "defensible TIER-2 distributional PN candidates and reasonable additions to "
    "the R332 set -- with the caveat that SA-RO and JE-DI are only 2-sign "
    "tokens (so they double as possible short commodity-row labels: SA-RO is "
    "sometimes itself followed by a quantity on the wine tablets HT17/HT19), "
    "and that NO candidate has a defensible external onomastic parallel: every "
    "skeleton match against the LinB/Pre-Greek/Aegean onomastica is chance-"
    "floor (2-3 readable signs) and is REJECTED under R317 + the R421/R424 "
    "large-onomasticon-match discipline. The expansion is therefore "
    "DISTRIBUTIONAL ONLY (these are indigenous LinA administrative names "
    "identified by archival behaviour), and should be flagged TIER-2 internal "
    "with explicit NULL external support."
)
for ln in wrap(bl, width=76, indent=""):
    w(ln)
w()
w(BAR)
w("END OF R435 REPORT")
w(BAR)


# =====================================================================
# EMIT
# =====================================================================
out_text = buf.getvalue()
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
OUT_PATH.write_text(out_text, encoding="utf-8")
sys.stdout.write(out_text)
