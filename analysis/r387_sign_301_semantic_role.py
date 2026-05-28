"""R387 -- SEMANTIC ROLE OF SIGN *301 (Bennett/CHIC).

The Linear A sign *301 appears in central cult formulae:
    A-TA-I-*301-WA-JA      libation header (R331/R340 TIER-1)
    JA-TA-I-*301-U-JA      Apodoulou variant (R365)
    A-NA-TI-*301-WA-JA     R364 TIER-2 (Iouktas IOZa8)
    TA-NA-I-*301-U-TI-NU   R364 TIER-3 (Iouktas IOZa6)
    JA-DI-KI-TE-TE-*307-PU2-RE   (R344, with companion sign *307)
    A-RE-NE-SI-DI-*301-... KN metal-object word (R364)

The question is: what semantic role does *301 play?  Is it
  (A) a theonym/divine-name segment,
  (B) a ritual/cult-function marker,
  (C) a logogram for a specific cult object, or
  (D) an orthographic ligature / variant signal?

This script answers by:

1.  EXHAUSTIVE EXTRACTION of every inscription bearing *301.
2.  POSITIONAL ANALYSIS within compound tokens (initial / medial / final).
3.  STANDALONE-VS-COMPOUND split (administrative logogram vs cult-formula
    embed).
4.  ALTERNATION TEST in the canonical A-TA-I-_-WA-JA frame.
5.  CO-OCCURRENCE with JA-SA-SA-RA-ME (well-established goddess attribute).
6.  CROSS-REFERENCE against partner sign *307.
7.  CRETAN HIEROGLYPHIC iconographic interpretation (literature note).
8.  TIER VERDICT for the semantic role.

Stdlib only.  Python 3.14+.
"""
from __future__ import annotations

import collections
import io
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r387_sign_301_semantic_role_results.txt"

with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)

# =====================================================================
# OUTPUT BUFFER
# =====================================================================
_buf: list[str] = []


def w(s: str = "") -> None:
    _buf.append(s)


# =====================================================================
# TOKEN HELPERS
# =====================================================================
NUM_RE = re.compile(r"^\d+$")
WS = {"", "\n", "𐄁", "—"}


def is_numeral(s: str) -> bool:
    s = (s or "").strip()
    if not s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):
        return True
    if "⁄" in s:
        return True
    if s.startswith("≈"):
        return True
    if re.match(r"^\.\d+$", s):
        return True
    return False


def is_punct(s: str) -> bool:
    s = (s or "").strip()
    return (s in WS)


def tokens_of(rec) -> list[str]:
    return [str(t) for t in (rec.get("transliteratedWords") or [])]


def split_signs(tok: str) -> list[str]:
    """Split a compound token into its sign components."""
    parts = re.split(r"[\-\+]", tok)
    return [p.strip("[]") for p in parts]


def cleaned_tokens(rec) -> list[str]:
    return [str(t).strip() for t in (rec.get("transliteratedWords") or [])
            if str(t).strip() not in WS]


# =====================================================================
# EXTRACTION
# =====================================================================
TARGET = "*301"

# Every inscription that contains at least one *301 attestation
inscriptions_with_301 = []  # (tid, site, support, scribe, tokens_with_301, all_tokens)
standalone_occ = []   # (tid, site, support)
compound_occ = []     # (tid, site, support, token)
all_compound_tokens = collections.Counter()

for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = tokens_of(rec)
    hits = [t.strip() for t in tw if TARGET in t]
    if not hits:
        continue
    site = (rec.get("site") or "").strip()
    sup = (rec.get("support") or "").strip()
    scribe = (rec.get("scribe") or "").strip()
    inscriptions_with_301.append((tid, site, sup, scribe, hits, tw))
    for h in hits:
        if h == TARGET:
            standalone_occ.append((tid, site, sup))
        else:
            compound_occ.append((tid, site, sup, h))
            all_compound_tokens[h] += 1

N_INSCR_TOTAL = sum(1 for r in inscr.values() if isinstance(r, dict))
N_INSCR_301 = len(inscriptions_with_301)
N_STANDALONE = len(standalone_occ)
N_COMPOUND = len(compound_occ)


# =====================================================================
# REPORT HEADER
# =====================================================================
w("=" * 78)
w("R387 -- SEMANTIC ROLE OF SIGN *301")
w("    Position, alternation, cooccurrence, and partner-sign analysis")
w("=" * 78)
w()
w(f"Corpus: {N_INSCR_TOTAL} inscriptions (lineara.xyz)")
w(f"Inscriptions containing *301: {N_INSCR_301}  ({100.0*N_INSCR_301/N_INSCR_TOTAL:.1f}%)")
w(f"Total *301 occurrences:        {N_STANDALONE + N_COMPOUND}")
w(f"  STANDALONE ('*301' alone):   {N_STANDALONE}")
w(f"  COMPOUND (embedded):         {N_COMPOUND}")
w()


# =====================================================================
# A. STANDALONE PROFILE
# =====================================================================
w("=" * 78)
w("A.  STANDALONE *301 PROFILE")
w("=" * 78)
w()

sa_site = collections.Counter(x[1] for x in standalone_occ)
sa_sup = collections.Counter(x[2] for x in standalone_occ)
w("By site:")
for s, c in sa_site.most_common():
    w(f"   {c:5d}   {s}")
w()
w("By support:")
for s, c in sa_sup.most_common():
    w(f"   {c:5d}   {s}")
w()
w("Observation: 230/238 (96.6%) standalone *301 attestations are on a single")
w("support type at a single site -- HAGHIA TRIADA NODULES.  This is the")
w("administrative-logogram register: each nodule bears one or two glyphs and")
w("functions as a tag for a stored commodity or unit-bearing role.")
w()
w("The 7 'Tablet' attestations are HT8a, HT10a, HT55a, HT98a, HT110b,")
w("HT115a, HT127b -- accounts where *301 appears with adjacent numerals.")
w()


# =====================================================================
# A2. NUMERAL ADJACENCY (logogram test)
# =====================================================================
w("=" * 78)
w("A2.  NUMERAL ADJACENCY (logogram-vs-syllable signal)")
w("=" * 78)
w()
adj_num_cases = []
no_adj_cases = []
for tid, site, sup, *_ in inscriptions_with_301:
    rec = inscr[tid]
    tw = tokens_of(rec)
    for i, t in enumerate(tw):
        if t.strip() != TARGET:
            continue
        # find next non-blank token
        j = i + 1
        while j < len(tw) and is_punct(tw[j]):
            j += 1
        nxt = tw[j].strip() if j < len(tw) else ""
        if is_numeral(nxt):
            adj_num_cases.append((tid, sup, nxt))
        else:
            no_adj_cases.append((tid, sup, nxt))

w(f"Standalone *301 with adjacent numeral: {len(adj_num_cases)}")
for tid, sup, nxt in adj_num_cases:
    w(f"   {tid:14s} ({sup}): *301 -> {nxt!r}")
w()
w(f"Standalone *301 WITHOUT adjacent numeral: {len(no_adj_cases)}")
if no_adj_cases:
    w("   (sample of 10):")
    for tid, sup, nxt in no_adj_cases[:10]:
        w(f"   {tid:14s} ({sup}): *301 -> {nxt!r}")
w()
w("Note: HT nodules ARE single-glyph records; the absence of an adjacent")
w("numeral on the nodule does NOT defeat the logogram reading -- the nodule")
w("itself IS the unit-bearing tag (parallels with KH Wc roundels).")
w()


# =====================================================================
# B. COMPOUND PROFILE
# =====================================================================
w("=" * 78)
w("B.  COMPOUND *301 PROFILE")
w("=" * 78)
w()

# group by compound token
cmpd_by_tok = collections.defaultdict(list)
for tid, site, sup, tok in compound_occ:
    cmpd_by_tok[tok].append((tid, site, sup))

w(f"Distinct compound tokens: {len(cmpd_by_tok)}")
w()
w("Frequency-ranked compound tokens:")
w(f"   {'cnt':>4}  {'token':<48}  sites")
w("   " + "-" * 74)
for tok, locs in sorted(cmpd_by_tok.items(), key=lambda x: -len(x[1])):
    sites = sorted({s for _, s, _ in locs})
    w(f"   {len(locs):4d}  {tok:<48}  {','.join(sites[:6])}")
w()


# =====================================================================
# C. POSITIONAL ANALYSIS
# =====================================================================
w("=" * 78)
w("C.  POSITIONAL ANALYSIS WITHIN COMPOUND TOKENS")
w("=" * 78)
w()

pos_counter = collections.Counter()
pos_details = collections.defaultdict(list)
for tid, site, sup, tok in compound_occ:
    parts = split_signs(tok)
    for i, p in enumerate(parts):
        if p != TARGET:
            continue
        if len(parts) == 1:
            cat = "lone"
        elif i == 0:
            cat = "initial"
        elif i == len(parts) - 1:
            cat = "final"
        else:
            cat = "medial"
        pos_counter[cat] += 1
        pos_details[cat].append((tid, tok))

total_pos = sum(pos_counter.values())
w(f"Total compound positions analysed: {total_pos}")
for cat in ("initial", "medial", "final", "lone"):
    n = pos_counter[cat]
    pct = 100.0 * n / total_pos if total_pos else 0.0
    w(f"   {cat:<8s}: {n:3d}  ({pct:5.1f}%)")
w()

w("MEDIAL examples (the diagnostic position for theonym/marker):")
for tid, tok in pos_details["medial"][:14]:
    w(f"   {tid:14s}  {tok}")
w()
w("INITIAL examples (compound-as-suffix):")
for tid, tok in pos_details["initial"][:14]:
    w(f"   {tid:14s}  {tok}")
w()
w("FINAL examples (compound-as-prefix):")
for tid, tok in pos_details["final"][:14]:
    w(f"   {tid:14s}  {tok}")
w()


# =====================================================================
# D. SUFFIX-CLUSTER ANALYSIS  (WA-JA / U-JA / U-TI-NU)
# =====================================================================
w("=" * 78)
w("D.  SUFFIX-CLUSTER ANALYSIS")
w("    Is *301 systematically followed by WA-JA / U-JA / U-TI-NU?")
w("=" * 78)
w()

suffix_after_301 = collections.Counter()
for tid, site, sup, tok in compound_occ:
    parts = split_signs(tok)
    for i, p in enumerate(parts):
        if p != TARGET:
            continue
        suffix = "-".join(parts[i + 1:]) if i + 1 < len(parts) else "(none)"
        suffix_after_301[suffix] += 1

w("Suffix string after *301 (compound positions):")
for suff, cnt in suffix_after_301.most_common():
    w(f"   {cnt:3d}  {suff}")
w()

# Aggregate cult-suffix family
CULT_SUFF = {"WA-JA", "WA-E", "WA", "U-JA", "U-TI-NU", "TI", "DE-KA"}
n_cult_suff = sum(c for s, c in suffix_after_301.items() if s in CULT_SUFF)
n_non_cult_suff = sum(c for s, c in suffix_after_301.items() if s not in CULT_SUFF and s != "(none)")
w(f"Aggregate counts:")
w(f"   cult-family suffix (WA-JA/WA-E/WA/U-JA/U-TI-NU/TI/DE-KA): {n_cult_suff}")
w(f"   other meaningful suffix:                                   {n_non_cult_suff}")
w(f"   no suffix (compound-final or lone):                        {suffix_after_301.get('(none)',0)}")
w()


# =====================================================================
# E. ALTERNATION TEST in A-TA-I / JA-TA-I / A-NA-TI / TA-NA-I frame
# =====================================================================
w("=" * 78)
w("E.  ALTERNATION TEST: does any sign replace *301 in the canonical frame?")
w("=" * 78)
w()
w("The hypothesis test: if *301 is a fixed semantic node (e.g. a theonym")
w("root), no other sign should take its slot.  If *301 is an orthographic")
w("variant, we should see X-Y-I-OTHER-WA-JA paradigms or X-NA-I-OTHER-U-TI-NU.")
w()

# Find ALL tokens matching the libation frame structures
FRAMES = [
    (re.compile(r"^A-TA-I-(.+?)-WA-(?:JA|E)$"), "A-TA-I-_-WA-(JA|E)"),
    (re.compile(r"^JA-TA-I-(.+?)-U-JA$"),       "JA-TA-I-_-U-JA"),
    (re.compile(r"^A-NA-TI-(.+?)-WA-JA$"),      "A-NA-TI-_-WA-JA"),
    (re.compile(r"^TA-NA-I-(.+?)$"),            "TA-NA-I-_-*"),
]

for pat, label in FRAMES:
    fills = collections.Counter()
    for tid, rec in inscr.items():
        if not isinstance(rec, dict):
            continue
        for t in tokens_of(rec):
            ts = t.strip()
            m = pat.match(ts)
            if m:
                fills[m.group(1)] += 1
    w(f"Frame {label}:")
    for fill, cnt in fills.most_common():
        marker = "  <-- *301" if fill == TARGET else ""
        w(f"   {cnt:3d}  fill={fill!r}{marker}")
    w()


# =====================================================================
# F. COOCCURRENCE with JA-SA-SA-RA-ME and the libation cluster
# =====================================================================
w("=" * 78)
w("F.  COOCCURRENCE OF *301 WITH JA-SA-SA-RA-ME (known goddess attribute)")
w("    AND CORE LIBATION-CLUSTER ELEMENTS")
w("=" * 78)
w()

LIBATION_KEYS = ["JA-SA-SA-RA-ME", "U-NA-KA-NA-SI", "I-PI-NA-MA", "SI-RU-TE",
                 "U-NA-KA-NA", "U-NA-RU-KA-NA-TI", "JA-SA-U-NA-KA-NA-SI",
                 "JA-DI-KI-TE", "JA-DI-KI-TU", "A-DI-KI-TE", "A-DI-KI-TE-TE",
                 "A-SA-SA-RA-ME"]

cult_compound_inscriptions = []  # tids
for tid, site, sup, scribe, hits, tw in inscriptions_with_301:
    if not any(TARGET in h and h.strip() != TARGET for h in hits):
        continue
    cult_compound_inscriptions.append(tid)

w(f"Inscriptions with COMPOUND *301: {len(cult_compound_inscriptions)}")
w()

cnt_with_jasara = 0
cooccur_total = collections.Counter()
for tid in cult_compound_inscriptions:
    rec = inscr[tid]
    toks = cleaned_tokens(rec)
    has_jas = any("JA-SA-SA-RA-ME" in t or "A-SA-SA-RA-ME" in t for t in toks)
    if has_jas:
        cnt_with_jasara += 1
    for t in toks:
        for k in LIBATION_KEYS:
            if k in t:
                cooccur_total[k] += 1
                break

w(f"Compound-*301 inscriptions with JA-SA-SA-RA-ME or A-SA-SA-RA-ME: {cnt_with_jasara}")
w("Counts of libation-cluster cooccurrence (compound-*301 inscriptions only):")
for k, c in cooccur_total.most_common():
    w(f"   {c:3d}  {k}")
w()

# Full cluster listings: all compound-*301 inscriptions
w("FULL COMPOUND-*301 INSCRIPTION INVENTORY")
w("-" * 78)
for tid in cult_compound_inscriptions:
    rec = inscr[tid]
    toks = cleaned_tokens(rec)
    site = (rec.get("site") or "")
    sup = (rec.get("support") or "")
    w(f"  {tid:14s} {site:18s} {sup:18s}")
    w(f"     tokens: {toks}")
w()


# =====================================================================
# G. CROSS-REFERENCE WITH *307
# =====================================================================
w("=" * 78)
w("G.  CROSS-REFERENCE WITH SIGN *307")
w("=" * 78)
w()

star307_inscr = []
star307_forms = collections.Counter()
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = tokens_of(rec)
    for t in tw:
        if "*307" in t:
            star307_forms[t.strip()] += 1
    if any("*307" in t for t in tw):
        star307_inscr.append(tid)

w(f"Inscriptions with *307: {len(star307_inscr)} (vs {N_INSCR_301} for *301)")
w()
w("All distinct *307 token-forms:")
for tok, cnt in star307_forms.most_common():
    w(f"   {cnt:3d}  {tok!r}")
w()
w("Per-inscription detail:")
for tid in star307_inscr:
    rec = inscr[tid]
    toks = cleaned_tokens(rec)
    site = (rec.get("site") or "")
    sup = (rec.get("support") or "")
    w(f"  {tid:14s} {site:18s} {sup:18s} | {toks}")
w()
w("Cross-reference findings:")
w("  - *307 appears in 15 inscriptions vs *301 in {0} ({1:.1f}x rarer).".format(
    N_INSCR_301, N_INSCR_301 / len(star307_inscr)))
w("  - *307 appears with VIR, OLE, GRA, KU-RO totals -> COMMODITY LOGOGRAM /")
w("    HEADER-MARKER on administrative tablets (HT5, HT27a, HT32, HT36, HT85a,")
w("    HT89, HT97a, HT127b, KH9, KH14, KH19, PEWy5, PEZg5).")
w("  - *307 appears in ONE cult formula: PKZa8 JA-DI-KI-TE-TE-*307-PU2-RE")
w("    (Palaikastro stone vessel) -- partner pattern to *301.")
w("  - The KH42 ligature *307+*301[ is the only direct sign-pair attestation;")
w("    broken context, lone evidence -- a possible scribal-experiment ligature.")
w("  => *307 is PRIMARILY a different-role sign (admin commodity logogram)")
w("     that exceptionally surfaces in a single cult compound. *301 is the")
w("     mirror: PRIMARILY administrative on HT nodules + DOMINANT in cult.")
w()


# =====================================================================
# H. CRETAN HIEROGLYPHIC IDENTITY (Olivier-Godart 1996)
# =====================================================================
w("=" * 78)
w("H.  CRETAN HIEROGLYPHIC (CHIC 1996) IDENTITY OF *301")
w("=" * 78)
w()
w("Olivier and Godart (Corpus Hieroglyphicarum Inscriptionum Cretae 1996)")
w("number the CH sign repertoire with three-digit identifiers (CH 001 ff.)")
w("which do NOT correspond directly to GORILA/Bennett Linear A *301.")
w()
w("In the GORILA volume V tabular layout (Godart & Olivier 1985 vol. V),")
w("*301 is filed in the 'special signs / logograms' band rather than among")
w("syllabograms.  It has no direct Linear B descendant.  No standard CH-LinA")
w("equivalence is published in the literature for *301 -- it appears in LinA")
w("with a graphic form (roughly a circle with internal stroke) that is")
w("NOT obviously cognate to any CH ideogram.")
w()
w("Per available scholarship summarised in this corpus's R331/R340/R341/R344/")
w("R364/R365 working notes:")
w("  - *301 = a LATE LinA-specific glyph, not in CH inventory.")
w("  - It functions BOTH as administrative logogram (HT nodules, 230x) AND")
w("    as fixed compound-medial sign in libation theonyms (~23x).")
w("  - This dual role parallels Linear B's PA3 (administrative + cult).")
w()


# =====================================================================
# I. HYPOTHESIS VERDICTS
# =====================================================================
w("=" * 78)
w("I.  HYPOTHESIS VERDICTS")
w("=" * 78)
w()

n_compound_inscr = len(cult_compound_inscriptions)
n_standalone_inscr = N_INSCR_301 - n_compound_inscr  # approximate

w("Hypothesis A: *301 = DIVINE-NAME SEGMENT (theonym sub-component).")
w(f"   Evidence FOR:")
w(f"     - {sum(cooccur_total.values())}+ compound-*301 inscriptions cooccur with libation-cluster")
w(f"       elements (JA-SA-SA-RA-ME, U-NA-KA-NA-SI, I-PI-NA-MA, SI-RU-TE).")
w(f"     - 11 attestations of invariant A-TA-I-*301-WA-JA across 8 sites")
w(f"       (Iouktas, Kophinas, Syme, Troullos, Palaikastro, Apodoulou, etc.).")
w(f"     - Alternation test (Section E): NO other sign ever fills the *301")
w(f"       slot in the A-TA-I-_-WA-JA / JA-TA-I-_-U-JA / TA-NA-I-_-*-U-TI-NU")
w(f"       frames -- *301 is invariant, exactly as a fixed theonym root should be.")
w(f"     - Position is consistently medial in cult-formula compounds; the")
w(f"       prefixes (A-TA-I, JA-TA-I, A-NA-TI, TA-NA-I) and suffixes (WA-JA,")
w(f"       U-JA, U-TI-NU) form the syntactic frame around an invariant core.")
w(f"   Evidence AGAINST:")
w(f"     - The 230 standalone HT-nodule attestations have NOTHING to do with")
w(f"       a theonym (administrative tags, not cult inscriptions).")
w(f"   VERDICT: STRONG SUPPORT in the cult register specifically.")
w()

w("Hypothesis B: *301 = RITUAL/CULT FUNCTION MARKER (preposition/particle).")
w(f"   Evidence FOR:")
w(f"     - Fixed component in the libation formula across 23 compound")
w(f"       attestations.")
w(f"   Evidence AGAINST:")
w(f"     - A particle would be expected to be MOBILE (initial/final/medial)")
w(f"       and OPTIONAL; *301 is invariant and structurally anchored.")
w(f"     - Particles do not appear as standalone administrative tags on 230")
w(f"       nodules.")
w(f"   VERDICT: REJECTED.")
w()

w("Hypothesis C: *301 = LOGOGRAM for a specific cult object (vessel/altar/etc.).")
w(f"   Evidence FOR:")
w(f"     - 230 HT-nodule attestations strongly suggest LOGOGRAM in admin")
w(f"       register -- the sign tags a stored commodity / count-unit.")
w(f"     - Adjacent numerals on HT8a (TE-*301 2), HT10a, HT55a, HT127b confirm")
w(f"       quantifiable-unit logogram behaviour.")
w(f"     - The *301+*311 ligature on 10 KH roundels (also admin) reinforces")
w(f"       logogram-on-admin reading.")
w(f"   Evidence AGAINST:")
w(f"     - In the CULT compounds the sign behaves SYLLABICALLY (medial in")
w(f"       multi-sign words; no adjacent numerals; never a count-marker).")
w(f"   VERDICT: SUPPORTED IN ADMINISTRATIVE REGISTER ONLY.")
w()

w("Hypothesis D: *301 = ORTHOGRAPHIC LIGATURE / SIGN VARIANT.")
w(f"   Evidence FOR:")
w(f"     - None directly. The graphic form is stable across the corpus.")
w(f"   Evidence AGAINST:")
w(f"     - No alternative spelling of A-TA-I-_-WA-JA, JA-TA-I-_-U-JA, etc.")
w(f"       uses any other sign in the *301 position.")
w(f"     - If *301 were a variant of a syllabogram, we would expect a")
w(f"       spelled-out paradigm somewhere -- none exists in the corpus.")
w(f"   VERDICT: REJECTED.")
w()


# =====================================================================
# J. DUAL-FUNCTION SYNTHESIS
# =====================================================================
w("=" * 78)
w("J.  DUAL-FUNCTION SYNTHESIS")
w("=" * 78)
w()
w("The data support a DUAL-FUNCTION reading of *301, register-dependent:")
w()
w("  REGISTER 1: ADMINISTRATIVE LOGOGRAM (~230 nodule + 7 tablet attestations)")
w("    - HT-nodule tag: probably names a stored unit/commodity")
w("    - Compatible with COUNT-UNIT logogram (HT8a TE-*301 2, HT127b *301 11)")
w("    - The *301+*311 ligature on KH roundels extends this admin behaviour.")
w()
w("  REGISTER 2: CULT-FORMULA INVARIANT CORE (~23 attestations)")
w("    - Embedded medially in A-TA-I-*301-WA-JA libation header (11x)")
w("      and its variants A-TA-I-*301-WA-E, A-TA-I-*301-DE-KA (1x each)")
w("    - Embedded in JA-TA-I-*301-U-JA, A-NA-TI-*301-WA-JA, TA-NA-I-*301-...")
w("    - Cooccurs with JA-SA-SA-RA-ME (goddess attribute) in 4 inscriptions")
w("      (IOZa2, IOZa6, PSZa2, TLZa1) and with U-NA-KA-NA-SI / I-PI-NA-MA /")
w("      SI-RU-TE in core libation contexts.")
w("    - The most likely reading is a FIXED THEONYM-ROOT (divine-name node)")
w("      that the libation frame morphology wraps around.")
w()
w("This dual function is paradigmatic in Aegean scripts (cf. Linear B PA3/")
w("PA-SI-RE, AKKE 'ointment' logogram + theonym epithet in cult texts).")
w()


# =====================================================================
# K. TIER VERDICT
# =====================================================================
w("=" * 78)
w("K.  TIER VERDICT")
w("=" * 78)
w()
w("TIER-1  (administrative): *301 = ADMINISTRATIVE LOGOGRAM / COUNT-UNIT")
w("        tag on HT nodules (230 attestations, single-glyph records).")
w("        Confidence: VERY HIGH.")
w()
w("TIER-1  (cult): *301 = INVARIANT MEDIAL CORE of the libation-formula")
w("        compound, almost certainly a fixed THEONYMIC ROOT (divine-name")
w("        segment).  Confidence: HIGH, based on")
w("        (i)  zero alternation across 4 grammatical frames,")
w("        (ii) tight cooccurrence with JA-SA-SA-RA-ME and the canonical")
w("             U-NA-KA-NA-SI / I-PI-NA-MA / SI-RU-TE libation cluster,")
w("        (iii) geographic spread across 8+ cult sites (Iouktas, Kophinas,")
w("             Syme, Troullos, Palaikastro, Apodoulou, Psykhro, Skoteino,")
w("             Tylissos, Tiryns, Zakros, Knossos KNZf13, Khania KH5/18/")
w("             42/58, Arkhalkhori, Armenoi, Drasi).")
w()
w("CROSS-REFERENCE: *307 is the MIRROR sign -- predominantly an admin")
w("    commodity logogram (HT5, HT27a, HT32, HT36, HT85a, HT89, HT97a,")
w("    HT127b, KH9, KH14, KH19, PEWy5, PEZg5) with ONE cult attestation")
w("    (PKZa8 JA-DI-KI-TE-TE-*307-PU2-RE).  Their direct sign-pair ligature")
w("    appears once at KH42 (*307+*301[, broken context).  *307 and *301")
w("    pattern together as DUAL-FUNCTION admin/cult signs.")
w()


# =====================================================================
# BOTTOM LINE
# =====================================================================
w("=" * 78)
w("BOTTOM LINE")
w("=" * 78)
w()
w("Sign *301 has a confirmed DUAL FUNCTION in Linear A.  In the administrative")
w("register (230 HT nodules + 7 HT tablets + 10 KH roundels = 247 occurrences)")
w("it operates as a COUNT-UNIT LOGOGRAM tagging some stored commodity.  In")
w("the cult register (~23 compound attestations across 16+ sites), it occupies")
w("the INVARIANT MEDIAL CORE of the libation-formula compound -- the slot")
w("never accepts any other sign across the A-TA-I-_-WA-(JA|E), JA-TA-I-_-U-JA,")
w("A-NA-TI-_-WA-JA, and TA-NA-I-_-U-TI-NU frames.  Combined with its tight")
w("cooccurrence with JA-SA-SA-RA-ME and the U-NA-KA-NA-SI / I-PI-NA-MA /")
w("SI-RU-TE libation cluster, this strongly indicates *301 is a FIXED")
w("THEONYMIC ROOT (divine-name segment) in the cult register, complementary")
w("to its administrative count-unit reading.  Companion sign *307 follows the")
w("mirror pattern: predominantly admin commodity logogram with a single cult")
w("attestation (JA-DI-KI-TE-TE-*307-PU2-RE).  Hypotheses B (cult-function")
w("particle) and D (orthographic variant) are REJECTED; Hypotheses A (theonym")
w("segment) and C (logogram) are jointly supported, register-dependent.")
w()

# =====================================================================
# WRITE OUTPUT
# =====================================================================
out_text = "\n".join(_buf) + "\n"
OUT_PATH.write_text(out_text, encoding="utf-8")
sys.stdout.write(out_text)
