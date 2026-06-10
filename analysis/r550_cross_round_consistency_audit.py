# -*- coding: utf-8 -*-
"""
R550 -- CROSS-ROUND CONSISTENCY AUDIT (program QA round)

GOAL. After ~220 analysis rounds (r418-r547 post-audit), reconcile the
program's own ledger: do the committed results files agree with each other
on every load-bearing number?  This round scans all analysis/r4*_results.txt
and analysis/r5*_results.txt files, extracts occurrences of the headline
claims by regex (with context), builds a claim x round table, flags every
numeric mismatch, spot-verifies the three genuinely disputed counts against
the corpus JSON, and grades each discrepancy:

  OK                 -- numbers agree (or differences are pure rounding)
  DEFINITIONAL       -- different denominators / gates / units; fine, but
                        should be (and usually is) stated
  SUPERSEDED-FLAGGED -- a later round corrected an earlier one AND says so
  UNFLAGGED-DRIFT    -- genuine inconsistency nobody noticed (the catches)
  ERROR              -- a number that is simply wrong somewhere

FIREWALL. This is program QA; NO new corpus claims are made.  The corpus
JSON is touched only to spot-verify already-published counts (exact-token
census, scribe-label census).  R464 numeral guard applies (str.isdecimal()
on raw tokens only; *NNN ids and subscript digits are never numerals); the
ZA support-tag correction (r529/r534) is respected in the commentary.

Run:  D:/PyEnv/p14/Scripts/python.exe \
        E:/OneDrive/Coding/LinA/analysis/r550_cross_round_consistency_audit.py
Output: analysis/r550_cross_round_consistency_audit_results.txt
Python 3, STDLIB ONLY.
"""

import glob
import json
import os
import re
from collections import OrderedDict, defaultdict

ROOT = "E:/OneDrive/Coding/LinA"
ANALYSIS = ROOT + "/analysis"
CORPUS = ROOT + "/data/lineara.xyz/inscriptions.json"
OUT = ANALYSIS + "/r550_cross_round_consistency_audit_results.txt"

MAX_HITS_PER_PATTERN = 45        # raw-extraction cap per pattern
MAX_CITE_PER_FILE = 8            # cross-citation sweep cap per file
LINE_TRIM = 168                  # context line trim length

# =============================================================================
# CLAIM EXTRACTION SPECS
# Each claim: (claim id, title, [(pattern label, compiled regex), ...]).
# Where a regex has a named group 'v', the distinct captured values are
# summarised; >1 distinct value => automatic mismatch flag for adjudication.
# =============================================================================

def C(p, flags=0):
    return re.compile(p, flags)

CLAIMS = [
    ("C01", "KU-RO closure rate (16/26 = 61.5%; r547 bound [61.5%, 80%])", [
        ("closed/26",        C(r"^(?=.*(?:61\.5|clos|CLOS|testable|TESTABLE)).*?(?P<v>\d+)/26\b.*$", re.M)),
        ("61.5-percent",     C(r"(?P<v>61\.5\d*)\s*%")),
        ("bound-61.5-80",    C(r"\[61\.5%?,\s*80(?:\.0)?%?\]")),
        ("16/20-upper",      C(r"(?P<v>16/20)\s*=\s*80")),
        ("testable-sections",C(r"(?P<v>2[0-9]) testable sections")),
    ]),
    ("C02", "KU-RO document / occurrence counts (37 occ / 34 docs; HT 35/32; tablets 27)", [
        ("kuro-count-line",  C(r"^(?=.*KU-RO).*(?:(?:docs?|occ\w*|tokens?|tablets?|records?|count)\s*[=:]\s*\d+|\b\d+\s+(?:docs?|occurrences?|tokens?|tablets?|records?)\b|Of\s+\d+\s+admin inscriptions|inscriptions carrying).*$", re.M)),
    ]),
    ("C03", "Operator counts: SA-RA2=20, KI-RO=12/16, PO-TO-KU-RO=2, A-DU=10", [
        ("sara2-count-line", C(r"^(?=.*SA-RA[2₂])(?=.*\d).*(?:docs?|occ\b|tablets?|records?|tokens?|n\s*=|\b2[01]\b).*$", re.M)),
        ("kiro-count-line",  C(r"^(?=.*KI-RO)(?=.*\d).*(?:docs?|occ\b|tablets?|records?|tokens?|n\s*=).*$", re.M)),
        ("adu-count-line",   C(r"^(?=.*A-DU\b)(?=.*\d).*(?:docs?|occ\b|tablets?|records?|tokens?|n\s*=).*$", re.M)),
        ("potokuro-line",    C(r"^(?=.*PO-TO-KU-RO)(?=.*\d).*(?:docs?|occ\b|tablets?|records?|tokens?|n\s*=).*$", re.M)),
    ]),
    ("C04", "Entry-template order-consistency C (0.9919 RAW / 0.9925 HOISTED / per-site)", [
        ("C-equals",         C(r"C(?:_obs|\s*\(RAW\))?\s*=\s*(?P<v>0\.9\d{1,4})")),
        ("known-C-values",   C(r"(?P<v>0\.9(?:919|925|936|878|774|549|469|872|545|897|764))\b")),
        ("entries-915",      C(r"(?P<v>915)\s+entries|entries[^\n]{0,12}:\s*(?:915)\b")),
    ]),
    ("C05", "Coverage scorecard: 1252 types = 81/897/274; 3610 tokens = 570/1631/1409; r537 update", [
        ("types-1252",       C(r"(?P<v>1252)\b")),
        ("type-split",       C(r"81\s*/\s*897\s*/\s*274|READ\s+81\b|(?<![\d.])897\b[^\n]{0,30}(?:FUNCTION|FUNC|types)|(?:FUNCTION|FUNC)[^\n]{0,12}(?<![\d.])897\b")),
        ("tokens-3610",      C(r"(?P<v>3610)\b")),
        ("token-split",      C(r"570\s*/\s*1631\s*/\s*1409|READ\s+570\b")),
        ("r537-update",      C(r"6\.5\s*/\s*73\.3\s*/\s*20\.2")),
        ("token-opacity",    C(r"(?P<v>31\.3)\s*%")),
    ]),
    ("C06", "Corpus denominators: 1721; 1442 admin; 1110+611; 944; 1034; 450; 72.9%", [
        ("corpus-1721",      C(r"(?P<v>\b1721\b)")),
        ("corpus-not-1721",  C(r"\b(?P<v>17(?:1[89]|2[02]))\b\s*(?:records|inscriptions|entries)")),
        ("admin-1442",       C(r"(?P<v>1442)\b")),
        ("ht-1110",          C(r"(?P<v>1110)\b")),
        ("nonht-611",        C(r"(?P<v>(?<![\d.])611(?![\d.]))")),
        ("ht-lines-944",     C(r"(?P<v>(?<![\d.+])944(?![\d.]))")),
        ("entries-1034",     C(r"(?P<v>1034)\b")),
        ("records-450",      C(r"(?P<v>450)\b[^\n]{0,50}(?:record|tablet|analysed)|(?:record|tablet|analysed)[^\n]{0,50}\b450\b")),
        ("lines-72.9",       C(r"(?P<v>72\.9)\s*%")),
    ]),
    ("C07", "Fraction system: J=1/2 pinned; 1/8 firm; 1/4+3/20 weak; 18 signs/414 tokens/481 components vs r521's 418", [
        ("J-half",           C(r"J\s*=\s*1/2")),
        ("eighth-pinned",    C(r"U\+10744\s*=\s*1/8|1/8\s*(?:firm|pinned|\(pinned)")),
        ("weak-pair",        C(r"(?:1/4|3/20)[^\n]{0,60}(?:weak|N=1)|weak[^\n]{0,40}(?:1/4|3/20)")),
        ("tokens-414",       C(r"(?P<v>(?<![\d.*])414(?![\d.]))(?![^\n]*\*414)")),
        ("tokens-418",       C(r"(?P<v>(?<![\d.*])418(?![\d.]))")),
        ("components-481",   C(r"(?P<v>(?<![\d.])481(?![\d.]))")),
        ("signs-18",         C(r"\b18\b[^\n]{0,12}signs|signs\b[^\n]{0,12}\b18\b|14/18")),
    ]),
    ("C08", "Logography index: 0.449 [0.419,0.478] corpus; 0.434 tablets; HT 0.376/0.375; ZA 0.272 vs 0.254", [
        ("LI-0.449",         C(r"(?P<v>0\.449)\b")),
        ("LI-CI",            C(r"\[0\.419,\s*0\.478\]")),
        ("LI-per-site",      C(r"(?P<v>0\.(?:434|376|375|272|254))\b[^\n]{0,70}(?:index|logograph|lean|HT|ZA|tablet|\[0\.)|(?:index|logograph|lean)[^\n]{0,40}(?P<w>0\.(?:434|376|375|272|254))\b")),
    ]),
    ("C09", "Hands: 101/102 labels; Gini 0.60; 23 hands / 77 attributed HT tablets", [
        ("hands-101-102",    C(r"(?P<v>10[12])\b[^\n]{0,60}(?:hand|scribe|label)|(?:hand|scribe|label)[^\n]{0,60}\b(?P<w>10[12])\b", re.I)),
        ("gini",             C(r"Gini[^\n]{0,16}(?P<v>0\.\d{1,3})", re.I)),
        ("pool-23-77",       C(r"\b23\b[^\n]{0,16}hands|hands[^\n]{0,30}\b23\b|N\s*=\s*77\b|\b77\b[^\n]{0,30}(?:attributed|pool|tablets)")),
    ]),
    ("C10", "OCP: identical-onset rate 0.0506, n=1167 (r528 vs r536 reproduction)", [
        ("ocp-rate",         C(r"(?P<v>0\.0506)\b")),
        ("ocp-n",            C(r"n\s*=\s*(?P<v>1167)\b")),
    ]),
    ("C11", "Damage stats: r538 489 removed; r547 26.0% / 2.9-13.8-18.4%; r542 72.9% lines", [
        ("removed-489",      C(r"(?P<v>(?<![\d.])489(?![\d.]))")),
        ("marked-1384",      C(r"(?P<v>1384)\b")),
        ("pct-26.0",         C(r"(?P<v>26\.0)\s*%")),
        ("tier-pcts",        C(r"(?P<v>(?:2\.9|13\.8|18\.4))\s*%")),
    ]),
    ("C12", "Zipf/Heaps: r531 ML s=0.88 / Heaps beta~0.88 vs r463 regression b~-1.01 / beta 0.81-0.86", [
        ("zm-s",             C(r"s\s*=\s*(?P<v>0\.88)\b|s:?\s*full\s*(?P<w>0\.88)\b")),
        ("heaps-beta",       C(r"beta[^\n]{0,24}(?P<v>0\.8(?:8|101|577|1))\b", re.I)),
        ("zipf-slope",       C(r"(?P<v>-1\.0087)|b\s*=\s*(?P<w>-1\.01)\b|slope[^\n]{0,12}~?\s*(?P<x>-1\.0\d?)\b")),
        ("beta-band-cite",   C(r"0\.81\s*-+\s*0?\.?86|~0\.81")),
    ]),
    ("C13", "Reproduction statements (AGREES / vs published / re-derived)", [
        ("agrees",           C(r"^.*\b(?:AGREES|DISAGREES)\b.*$", re.M)),
        ("vs-published",     C(r"^.*vs published.*$", re.M)),
    ]),
    ("C14", "ZA15b / non-HT closure record (r529 vs r534)", [
        ("za15b",            C(r"^.*ZA15b?.*(?:close|EXACT|MISMATCH|residual).*$", re.M | re.I)),
    ]),
]

# Cross-round citation sweep (claims cited with a number attached)
CITE_RE = C(r"^.*\b[Rr][45]\d{2}\b[^\n]{0,90}?\d.*$", re.M)
CITE_KEY_RE = C(r"\b([Rr][45]\d{2})\b")

# =============================================================================
# ADJUDICATIONS (authored; the discrepancy register).  Severity grades:
# OK / DEFINITIONAL / SUPERSEDED-FLAGGED / UNFLAGGED-DRIFT / ERROR
# =============================================================================

REGISTER = [
 dict(id="R01", claim="KU-RO closure 16/26 = 61.5%", severity="OK", note=(
    "r459, r489, r527, r529 and r547 all reproduce EXACTLY 16/26 = 61.5% under the "
    "same gate (undamaged structural KU-RO sections; 26 sections from 25 tablets; "
    "r489 bootstrap n=25 tablets).  Same section definition throughout.")),
 dict(id="R02", claim="The 16 'closed' include 5 near-miss sections (0<|r|<=1)", severity="DEFINITIONAL", note=(
    "r459's full/half closure policy counts |residual|<=1 as closing; implicit in "
    "r459's table, made fully explicit in r527 ('counted as closing in the 61.5%', "
    "n=5).  Consistent definition, now stated -- keep stating it.")),
 dict(id="R03", claim="r547's new bound [61.5%, 80%]", severity="OK", note=(
    "Arithmetic checks: 6 of the 10 non-closing sections sit on damage-band parents; "
    "attributing those to truncation gives 16/20 = 80.0% (upper), 16/26 = 61.5% "
    "(lower).  Internally coherent with the r527 typology (r527's 4/4 positive "
    "residuals on its subset).")),
 dict(id="R04", claim="KU-RO census 37 occ / 34 docs (HT 35 occ / 32 docs + PH31a + ZA15b)", severity="OK", note=(
    "r477 (37/34, HT occ 35), r493 (34/37), r496 (whole-token 37), r529 (HT 35/32 + "
    "non-HT 2/2), r531 (n=37, docs=34), r535 (HT records=32), r544 (.../34) all agree. "
    "Corpus spot-verification below confirms 37 exact-token occurrences on 34 face-"
    "records (32 HT + PH(?)31a + ZA15b).")),
 dict(id="R05", claim="r533 'KU-RO docs=33' at HT vs 32 everywhere else", severity="UNFLAGGED-DRIFT", note=(
    "r533 line 58 flags 33 HT KU-RO docs; r529/r535 print 32, and the corpus exact-"
    "token census (spot (a)) gives 32 HT face-records / 35 HT occurrences.  No HT "
    "doc carries any damaged/ligatured near-miss KU-RO form (spot: none), so the "
    "only way to reach 33 is substring matching: HT131b carries PO-TO-KU-RO but no "
    "plain KU-RO and is exactly the one HT doc a substring-based flag would add "
    "(32+1=33; HT122b, the other PO-TO-KU-RO doc, has its own exact KU-RO).  r533's "
    "doc flag evidently matched KU-RO inside PO-TO-KU-RO on HT131b -- which its own "
    "PO-TO-KU-RO flag counts AGAIN (docs=2), double-counting the doc across rows. "
    "Cosmetic for r533's conclusions: its mass flows ride on the LINE census (33 "
    "valued KU-RO lines -- correct, independently re-cited by r552), not the doc "
    "flag.  But the printed doc count is wrong and was never flagged.  Correction "
    "when citing r533: HT KU-RO docs = 32, not 33.")),
 dict(id="R06", claim="r456 'Of 32 admin inscriptions carrying KU-RO ... 35 occurrences'", severity="DEFINITIONAL", note=(
    "r456's population is 'admin inscriptions' under the pre-r534 support tags: "
    "ZA15b was then classified a cult stone vessel and PH(?)31a fell outside its "
    "admin gate, so 34-2=32 docs / 37-2=35 occ.  Not an error, but the exclusion is "
    "not itemised in r456; superseded by the r477 corpus census (37/34).")),
 dict(id="R07", claim="r534 operator table 'HT tok/doc = 35/27' (and 16/11, 20/19, 7/7, 2/2)", severity="DEFINITIONAL", note=(
    "r534's '/doc' column counts PHYSICAL TABLETS (HT9a+HT9b = one tablet), matching "
    "r535's 'tablets=' line exactly (27/11/19/7/2) and its own 'tablet-rate' "
    "denominators (27/154=17.5% etc.).  The column header says 'doc' where it means "
    "'tablet' -- label sloppiness, but the round states tablet-rates explicitly and "
    "r535 prints both units side by side (KU-RO tablets=27, records=32).  Spot (a) "
    "verifies the collapse: 32 HT face-docs -> 27 physical tablets (and 12->11 "
    "KI-RO, 20->19 SA-RA2, 7->7 A-DU, 2->2 PO-TO-KU-RO).")),
 dict(id="R08", claim="r542 'KU-RO instances 27 on 25 docs'", severity="DEFINITIONAL", note=(
    "Population is the 450-record physical-line subcorpus with aligned undamaged "
    "lines (stated in r542); a doc subset of the 34, not a rival census.")),
 dict(id="R09", claim="SA-RA2 = 20 docs / 20 occ (all HT)", severity="OK", note=(
    "r453, r477, r496 (whole-token 20), r506, r531, r533 (doc flag), r535 (records="
    "20), r536 agree; corpus spot-verification confirms 20/20.  Three deviating "
    "numbers are all unit changes: (i) r533's flow-table '19' = quantity-bearing-doc "
    "population (caveat stated at r533 lines 58-60; spot (b) confirms HT97b is the "
    "single SA-RA2 doc with no integer token at all, the doc that drops out); (ii) "
    "r534/r535's '19' = physical tablets (HT28a/b is one tablet; spot-verified); "
    "(iii) r496/r528's '21' = within-word SIGN-BIGRAM tokens (the SA+RA2 sign pair, "
    "incl. one token inside a longer word), a different unit which r496 itself "
    "separates from its whole-token count of 20.")),
 dict(id="R10", claim="KI-RO = 12 docs / 16 occ", severity="OK", note=(
    "r446 (16x), r453 (16), r477 (12/16), r481, r488, r493 (12/16), r533 (12), r535 "
    "(records=12, tablets=11), r534 (16/11 tok/tablet), r544 (12) -- unanimous; "
    "tablets-vs-records definitional as in R07.  Corpus confirms 12 docs / 16 occ.")),
 dict(id="R11", claim="PO-TO-KU-RO = 2 docs / 2 occ", severity="OK", note=(
    "r459 (HT122b, HT131b), r477, r493, r496, r529, r531, r533, r534, r535 (tablets="
    "2) unanimous; r535's 'docs=1' in the hand-pool table is the attributed-pool "
    "subset (stated [SMALL-N]).  Corpus confirms 2/2.")),
 dict(id="R12", claim="A-DU = 10 docs / 10 occ at 3 sites (HT 7, KH 2, TY 1)", severity="OK", note=(
    "r446, r477, r481, r488, r493, r506 (site split), r531, r533 (HT flag=7), r534 "
    "(HT 7/7 + KH 2/2), r535 (HT 7), r536, r544 dossier ('10 occurrences on 10 "
    "documents at 3 sites HT 7, KH 2, TY 1') -- exact agreement.  Corpus confirms.")),
 dict(id="R13", claim="r544 genre rows do not sum to their denominators", severity="UNFLAGGED-DRIFT", note=(
    "r544 section 5 prints 'KU-RO docs NAMED_ALLOC 16/34, LEDGER 9/34, MIXED 5/34, "
    "MUSTER 3/34' = 33/34, and 'SA-RA2 docs ... ' = 19/20: one KU-RO doc and one "
    "SA-RA2 doc are missing from the printed distribution (A-DU 10/10 and KI-RO "
    "12/12 do sum).  Most plausibly a top-4-genres print cap (KI-RO has only 2 "
    "classes; the missing docs are likely TOTAL_ONLY/UNCLASSIFIABLE).  The "
    "denominators 34 and 20 are right; only the printed breakdown is incomplete, "
    "and nothing downstream cites the missing cell.  Minor, previously unnoticed.")),
 dict(id="R14", claim="Entry-template C = 0.992 headline", severity="OK", note=(
    "r478 RAW C=0.9919 (915 entries, 1106/1115 pairs) and HOISTED C=0.9925 (1188/"
    "1197); r489 re-derives RAW C=0.9919 with identical pair counts; r529 and r547 "
    "reproduce 915 entries / C=0.9919 EXACTLY and say so.  All reproductions use the "
    "same RAW estimator and gate; '0.992' rounds both variants.")),
 dict(id="R15", claim="Per-site / per-gate C values (non-HT 0.9878/0.9774; ZA 0.9469 vs 0.9549; KH 0.9878)", severity="SUPERSEDED-FLAGGED", note=(
    "r529: non-HT gate A C=0.9878 (329 pairs), gate B 0.9774 (442 pairs), ZA face-"
    "gate C=0.9469 (printed 0.947).  r534 recomputes ZA on 19 physical tablets: C="
    "0.9549, and prints the calibration against r529's own implementation in the "
    "same breath -- a stated, reconciled supersession.  r543 reproduces r534's ZA "
    "0.9549 and KH 0.9878 exactly.  The just-landed r548 adds its own per-site C "
    "gate (HT 0.9949, KH 0.9937, ZA 0.9469, PH 0.9231) -- its ZA row carries the "
    "identical pair counts (107/6) as r529's implementation, and it prints its "
    "calibration against r543's PH 0.9455 explicitly.  No silent drift in the "
    "family, but it now spans FIVE per-site C estimators: cite Ns with the value.")),
 dict(id="R16", claim="The 0.9878 coincidence", severity="OK", note=(
    "CITATION HAZARD, not an error: C=0.9878 is simultaneously (i) r529's non-HT "
    "gate-A C (329 pairs), (ii) r547's full-corpus gate-B published-rule C (1006 "
    "entries), and (iii) r534/r543's KH C (164 pairs).  Three different populations "
    "happen to share four decimals.  Future rounds should cite the population with "
    "the number.")),
 dict(id="R17", claim="Coverage scorecard 1252 = 81/897/274; 3610 = 570/1631/1409", severity="OK", note=(
    "r490 (sums verified: 81+897+274=1252; 570+1631+1409=3610), r537 (prints R490 "
    "reference values, matches exactly), r547 V0 (reproduces both levels exactly and "
    "says AGREES).  r537's update arithmetic verified: +21 types -> 918/1252=73.3% "
    "FUNC, 253/1252=20.2% OPAQUE; +280 tokens -> 1911/3610=52.9%, 1129/3610=31.3%. "
    "The just-landed r553 (scorecard v2) re-runs the v1 pipeline and prints PASS on "
    "both levels and reproduces r537's S2 row (73.3/20.2; 31.3%) exactly.  Four-"
    "round exact agreement.")),
 dict(id="R18", claim="r490's 'OPAQUE 1409 26.5%' line", severity="DEFINITIONAL", note=(
    "26.5% is 1409/5315 (all content tokens incl. numerals, table (b) with its own "
    "stated denominator), not 1409/3610=39.0% (table (a)).  Both printed with "
    "explicit denominators; no error.")),
 dict(id="R19", claim="Denominator family: 1721 / 1442 / 1110+611 / 944 / 1034 / 450 / 72.9%", severity="DEFINITIONAL", note=(
    "All definitionally distinct and each stated in situ: 1721 corpus records "
    "(universal, spot-verified); 1442 admin docs harvested (r526 = r533, identical); "
    "1110 HT + 611 non-HT = 1721 by ID prefix (r529; matches r420/r458's HT=1110); "
    "944 HT quantity-bearing lines, full fraction policy (r533); 1034 undamaged "
    "ENTRY-context quantity groups of 1431 (r539, corpus-wide incl. ZA gate B; its "
    "POPULATION NOTE explicitly flags the SA-RA2-exclusion divergence from r526 -- "
    "a stated supersession); 450 tablet-class records with physical-line data and "
    "1339/1837 = 72.9% damaged lines (r542, line-level).  No collisions.")),
 dict(id="R20", claim="Fraction values: J=1/2 pinned; 1/8 firm; 1/4 + 3/20 weak/N=1", severity="OK", note=(
    "Phrasing and epistemic grading consistent across r419/r451/r459/r468/r499/r507/"
    "r521/r527/r533/r539/r541: J=1/2 sole arithmetic anchor; U+10744=1/8 firm via "
    "the priced ligatures; U+10743=1/4 and U+10749=3/20 weak (additivity-dependent), "
    "flagged wherever used.")),
 dict(id="R21", claim="Fraction inventory: r541's 18 signs / 414 tokens / 481 components vs r521's 418-token basis", severity="SUPERSEDED-FLAGGED", note=(
    "r541 states the reconciliation (414 pure + 4 mixed = r521's 418) -- and this "
    "audit independently re-verified it from r521's own printed tables: singles sum "
    "to 357 tokens, multi-sign attestations to 61, total 418 (r521 never printed the "
    "total itself); distinct signs = 17 singles + U+1074C (combo-only) = 18.  "
    "r541's singles J=122/E=57 match r521 exactly.  Clean.")),
 dict(id="R22", claim="Logography index: 0.449 corpus vs per-site 0.376/0.375 HT, 0.272 ZA, 0.254 r530-ZA", severity="DEFINITIONAL", note=(
    "0.449 [0.419,0.478] = r530's corpus-wide primary rule; 0.434 = r530 TABLET "
    "support group; 0.376 = r534's HT_TAB tablets-only gate; 0.375 [0.32,0.44] = "
    "r543's tablet-series/admin gate (same quantity, marginally different token "
    "gate; delta 0.001 is immaterial); ZA corrected-gate 0.272 agrees EXACTLY "
    "between r534 and r543; r530's ZA 0.254 is the pre-correction all-supports "
    "value, and r534 explicitly supplies 'a corrected LIB_VESSEL index for R530'.  "
    "All gates stated; no contradiction.")),
 dict(id="R23", claim="Hands: r494/r420 '101' vs r543 '102 scribe labels'", severity="DEFINITIONAL", note=(
    "r494 prints BOTH numbers with the rule: 101 distinct hands AFTER the R381 typo "
    "merge ('H Wc 54' -> 'KH Wc 54'), 102 raw strings.  r543 counts raw labels "
    "(102 on 592 records) and says 'labels', which is literally correct, but it "
    "does not repeat the typo-merge note, so one of its 102 'labels' is a known "
    "catalogue typo.  Corpus spot-verification below confirms 592 attributed "
    "records, 102 raw labels, 101 after the documented merge.  Recommend: cite "
    "'101 hands (102 raw labels)' going forward.  ~100-hands-floor and Gini 0.60 "
    "headlines unaffected.")),
 dict(id="R24", claim="r535's 23 hands / 77 attributed HT tablets vs r494's 75 HT hands / 22 plain-series hands", severity="DEFINITIONAL", note=(
    "Different slicings of the same attribution field, spot-verified in (d): 75 = "
    "all HT hands on any support (r420=r494, identical); 22 = hands whose ID-series "
    "token is 'plain' (r494's series census); 23 = distinct hands attested on HT "
    "Tablet-support records (the +1 is HT Wa Scribe 10, the nodule master, who also "
    "signed tablet faces).  r535's N=77 = attributed HT tablet FACES collapsed to "
    "single-hand PHYSICAL tablets (spot (d) reconstructs the count from the corpus). "
    "Each round states its own pool; no contradiction.")),
 dict(id="R25", claim="Gini 0.60 corpus-wide", severity="OK", note=(
    "r494 GINI=0.597 ('0.60' in prose) with HT site-level 0.613 -- identical to "
    "r420's HT 0.613 and corpus 'Gini 0.60'.  r535's 0.511 is the 23-hand tablet "
    "pool, a different population, stated.")),
 dict(id="R26", claim="OCP 0.0506 / n=1167", severity="OK", note=(
    "r536 reproduces r528's headline EXACTLY and prints the cross-check ('r528 "
    "reported 0.0506 (n=1167)').  Null means differ only in MC jitter (0.0780 vs "
    "0.0781, B stated).  Model audit reproduction.")),
 dict(id="R27", claim="Damage stats: r538's 489; r547's 26.0% and 2.9/13.8/18.4%; r542's 72.9%", severity="OK", note=(
    "r547 tier arithmetic verified: 50/1721=2.9%, 237/1721=13.8%, 317/1721=18.4%; "
    "1384/5315=26.0% (and 5315 cross-matches BOTH r490's content-token denominator "
    "and r463's full-stream N -- a three-round convergence).  r538's 489 removed "
    "occurrences is internal to its spelling-family guard (no cross-round rival).  "
    "r542's 72.9% is line-level on its 450-record subpopulation (1339/1837) -- "
    "definitionally distinct from r547's token-level 26.0%, both stated.  r552 "
    "re-verifies r547's banded slot counts item by item (all AGREE).")),
 dict(id="R28", claim="Zipf/Heaps: r531 (ML s=0.88; Heaps beta~0.88) vs r463 (b~-1.01; beta 0.81-0.86)", severity="SUPERSEDED-FLAGGED", note=(
    "r531 states the method change in its header (R463 regression vs r531 maximum "
    "likelihood + cluster bootstrap) AND carries an explicit AGREEMENT paragraph "
    "citing R463's regression beta '~0.81-0.86' -- which matches r463's printed "
    "0.8101 (full) / 0.8577 (syllabic) exactly.  r463's '-1.01' is its hapax-"
    "trimmed slope (-1.0087), stated as such.  Numbers match where they should; "
    "differences are explained where they exist.")),
 dict(id="R29", claim="ZA15b closure record (r529 vs r534)", severity="OK", note=(
    "Both committed files agree ZA15b does NOT close (r529: MISMATCH, KU-RO=78 vs "
    "items=3, non-HT closure 1/2 carried by PH(?)31a; r534: residual 75, 'agreeing "
    "with R529').  No 'ZA15b closes EXACT' claim survives anywhere in the committed "
    "r4xx/r5xx results; the earlier slip was corrected before/at commit.  Verified "
    "clean.")),
 dict(id="R30", claim="Corpus total 1721", severity="OK", note=(
    "Universal across every round that prints a corpus banner; no file states a "
    "different total; spot-verified len(corpus)=1721.")),
 dict(id="R31", claim="Post-r547 wave (r548-r553) landed during this audit", severity="OK", note=(
    "Every cross-check the new wave prints AGREES with the audited ledger: r552 vs "
    "r547 (damage bands 1188/29/56/211/237; 5875 slots; 1936=33.0%; 50 zero-content "
    "docs; 317 fragments) and vs r533 (944 lines/194 damaged; PLAIN 872=17099.8; "
    "KURO 33 lines=4081.4; POTO 2=548.5 -- NB these cite r533's correct LINE "
    "census, not the R05 doc-flag) and vs r459/r489/r527/r547 (16/26); r553 vs "
    "r490/r537 (scorecard PASS at both levels); r548 prints its calibration vs "
    "r543/r529 (see R15).  r549/r551 introduce no rival numbers (r551 cites "
    "SA-RA2 docs=20, consistent).  The reproduction discipline is holding.")),
]

# =============================================================================
# Extraction engine
# =============================================================================

def round_of(fname):
    m = re.match(r"(r\d{3})_", os.path.basename(fname))
    return m.group(1) if m else "?"

def scan_files():
    files = sorted(glob.glob(os.path.join(ANALYSIS, "r4*_results.txt")) +
                   glob.glob(os.path.join(ANALYSIS, "r5*_results.txt")))
    files = [f for f in files if "r550_cross_round" not in os.path.basename(f)]
    texts = OrderedDict()
    for f in files:
        with open(f, encoding="utf-8", errors="replace") as fh:
            texts[f] = fh.read()
    return texts

def line_no(text, pos):
    return text.count("\n", 0, pos) + 1

def extract(texts):
    """=> {cid: {pattern_label: {'hits': [(round,file,line,context)], 'values': set}}}"""
    res = OrderedDict()
    for cid, title, pats in CLAIMS:
        res[cid] = OrderedDict()
        for label, rx in pats:
            hits, values, n_total = [], set(), 0
            seen = set()
            for f, text in texts.items():
                rnd = round_of(f)
                for m in rx.finditer(text):
                    v = None
                    gd = m.groupdict()
                    for g in ("v", "w", "x"):
                        if gd.get(g):
                            v = gd[g]
                            break
                    if v:
                        values.add(v)
                    ln = line_no(text, m.start())
                    if (f, ln) in seen:
                        continue            # one hit per file line
                    seen.add((f, ln))
                    n_total += 1
                    if len(hits) < MAX_HITS_PER_PATTERN:
                        ls = text.rfind("\n", 0, m.start()) + 1
                        le = text.find("\n", m.end())
                        le = len(text) if le == -1 else le
                        ctx = text[ls:le].strip()[:LINE_TRIM]
                        hits.append((rnd, os.path.basename(f), ln, ctx))
            res[cid][label] = {"hits": hits, "values": values, "n_total": n_total}
    return res

def cite_sweep(texts):
    """Cross-round citations with a number attached, grouped by cited round."""
    cites = defaultdict(list)
    for f, text in texts.items():
        rnd = round_of(f)
        per_file = 0
        for m in CITE_RE.finditer(text):
            if per_file >= MAX_CITE_PER_FILE:
                break
            line = m.group(0).strip()
            keys = {k.lower() for k in CITE_KEY_RE.findall(line)}
            keys.discard(rnd)  # self-references are not cross-citations
            if not keys:
                continue
            per_file += 1
            for k in keys:
                cites[k].append((rnd, os.path.basename(f), line[:LINE_TRIM]))
    return cites

# =============================================================================
# Corpus spot-verification (stdlib json; R464 guard; descriptive QA only)
# =============================================================================

SUB = str.maketrans("₀₁₂₃₄₅₆₇₈₉",
                    "0123456789")

def norm_tok(t):
    return t.translate(SUB)

def spot_verify(w):
    with open(CORPUS, encoding="utf-8") as fh:
        data = json.load(fh)
    w("Corpus file : %s" % CORPUS)
    w("Records     : %d   (claimed everywhere: 1721)  -> %s"
      % (len(data), "MATCH" if len(data) == 1721 else "MISMATCH"))
    face_keys = [k for k in data if re.match(r"^HT\d+[ab]$", k)]
    w("Face-level record ids confirmed (e.g. HT9a/HT9b separate records): "
      "%d ids match ^HT\\d+[ab]$ (sample: %s)" % (len(face_keys), ", ".join(sorted(face_keys)[:4])))
    w("")

    ops = ["KU-RO", "PO-TO-KU-RO", "KI-RO", "SA-RA2", "A-DU"]
    occ = {o: 0 for o in ops}
    docs = {o: [] for o in ops}
    near_kuro = {}
    for rid, rec in sorted(data.items()):
        toks = [norm_tok(t) for t in (rec.get("transliteratedWords") or [])]
        for o in ops:
            c = sum(1 for t in toks if t == o)
            if c:
                occ[o] += c
                docs[o].append(rid)
        near = sorted({t for t in toks
                       if "KU-RO" in t and t not in ("KU-RO", "PO-TO-KU-RO")})
        if near:
            near_kuro[rid] = near

    w("(a) OPERATOR EXACT-TOKEN CENSUS (subscripts normalised; exact token match")
    w("    over transliteratedWords; '\\n'/dividers/damage marks are separate")
    w("    tokens and never match):")
    w("    %-12s %5s %5s %6s %7s   published" % ("operator", "occ", "docs", "HT", "non-HT"))
    pub = {"KU-RO": "37 occ / 34 docs (r477); HT 35/32 (r529); r533 HT flag 33",
           "PO-TO-KU-RO": "2 / 2 (r477/r493/r529)",
           "KI-RO": "16 / 12 (r477/r493)",
           "SA-RA2": "20 / 20 (r477/r453/r506)",
           "A-DU": "10 / 10 (r477/r544)"}
    for o in ops:
        ht = [d for d in docs[o] if d.startswith("HT")]
        nht = [d for d in docs[o] if not d.startswith("HT")]
        w("    %-12s %5d %5d %6d %7d   %s" % (o, occ[o], len(docs[o]), len(ht), len(nht), pub[o]))
    w("")
    w("    KU-RO docs (all %d): %s" % (len(docs["KU-RO"]), ", ".join(docs["KU-RO"])))
    w("    KU-RO non-HT docs: %s" % ", ".join(d for d in docs["KU-RO"] if not d.startswith("HT")))
    w("    SA-RA2 docs (all %d): %s" % (len(docs["SA-RA2"]), ", ".join(docs["SA-RA2"])))
    w("    A-DU docs by site prefix: %s" % ", ".join(docs["A-DU"]))
    w("")
    w("    Docs carrying 'KU-RO' only INSIDE another token (near-miss forms,")
    w("    PO-TO-KU-RO excluded from near-miss listing):")
    extra = {rid: v for rid, v in near_kuro.items() if rid not in docs["KU-RO"]}
    if extra:
        for rid, v in sorted(extra.items()):
            w("       %-12s tokens: %s   [doc has NO exact KU-RO token]" % (rid, ", ".join(v)))
    else:
        w("       (none)")
    both = {rid: v for rid, v in near_kuro.items() if rid in docs["KU-RO"]}
    for rid, v in sorted(both.items()):
        w("       %-12s also has exact KU-RO; extra forms: %s" % (rid, ", ".join(v)))
    poto_only = [d for d in docs["PO-TO-KU-RO"] if d not in docs["KU-RO"]]
    w("    Docs with PO-TO-KU-RO but NO exact KU-RO token: %s"
      % (", ".join(poto_only) if poto_only else "(none)"))
    w("    -> a substring-based KU-RO doc flag would count 32 + %d = %d HT docs;"
      % (len([d for d in poto_only if d.startswith('HT')]),
         32 + len([d for d in poto_only if d.startswith('HT')])))
    w("       this reconstructs r533's 'KU-RO docs=33' exactly (see register R05).")
    w("")

    def phys(rid):
        return re.sub(r"(?<=\d)[ab]$", "", rid)

    w("    PHYSICAL-TABLET COLLAPSE of the HT doc lists (face ids a/b merged):")
    for o in ops:
        ht = [d for d in docs[o] if d.startswith("HT")]
        tabs = sorted({phys(d) for d in ht})
        w("       %-12s HT docs=%2d -> physical tablets=%2d   (r534/r535: %s)"
          % (o, len(ht), len(tabs),
             {"KU-RO": "27", "PO-TO-KU-RO": "2", "KI-RO": "11", "SA-RA2": "19",
              "A-DU": "7"}[o]))
    w("")

    # SA-RA2 docs without any R464-decimal token (raw tokens; subscripts are
    # NOT decimal under str.isdecimal, per the R464 guard)
    sara_no_int = []
    for rid in docs["SA-RA2"]:
        raw = [t for t in (data[rid].get("transliteratedWords") or [])]
        if not any(t.isdecimal() for t in raw):
            sara_no_int.append(rid)
    w("(b) SA-RA2 DOCS WITH NO INTEGER TOKEN AT ALL (R464 isdecimal on raw")
    w("    tokens; approximates r533's quantity-bearing gate):")
    w("       %s" % (", ".join(sara_no_int) if sara_no_int else "(none)"))
    w("    -> r533's flow-table 'SA-RA2 docs 19' vs flag '20' is explained if one")
    w("       SA-RA2 doc contributes no valued line to its 189-doc population.")
    w("")

    # scribe labels
    scribes = defaultdict(list)
    for rid, rec in data.items():
        s = (rec.get("scribe") or "").strip()
        if s:
            scribes[s].append(rid)
    n_attr = sum(len(v) for v in scribes.values())
    raw_labels = sorted(scribes)
    merged = {}
    for s in raw_labels:
        key = re.sub(r"^H\s+Wc", "KH Wc", s)
        merged.setdefault(key, []).append(s)
    collisions = {k: v for k, v in merged.items() if len(v) > 1}
    w("(c) SCRIBE-LABEL CENSUS:")
    w("    attributed records (scribe field non-empty) : %d   (r420/r494/r543: 592)" % n_attr)
    w("    distinct RAW labels                          : %d   (r543: 102)" % len(raw_labels))
    w("    distinct after R381 typo merge (H Wc->KH Wc) : %d   (r420/r494: 101)" % len(merged))
    for k, v in collisions.items():
        w("    merge collision: %s  <-  %s" % (k, "  +  ".join(v)))
    multi = [s for s in raw_labels if "+" in s or "&" in s or "," in s]
    w("    labels that look multi-hand ('+','&',','): %s" % (", ".join(multi) if multi else "(none)"))
    w("")

    # HT tablet hand pool (r535's 23 hands / 77 tablets vs r494's 75 / 22)
    ht_hands_all = sorted({s for s, rids in scribes.items()
                           if any(r.startswith("HT") for r in rids)})
    ht_tab_recs = [rid for rid, rec in data.items()
                   if rid.startswith("HT") and rec.get("support") == "Tablet"
                   and (rec.get("scribe") or "").strip()]
    ht_tab_hands = sorted({(data[r]["scribe"] or "").strip() for r in ht_tab_recs})
    plain_series = [s for s in ht_hands_all if " Wa " not in s and " Wc " not in s]
    w("(d) HT HAND-POOL SLICINGS:")
    w("    distinct hands on ANY HT support             : %d   (r420/r494: 75)" % len(ht_hands_all))
    w("    HT Tablet-support FACE-records w/ attribution: %d" % len(ht_tab_recs))
    w("    distinct hands on HT Tablet-support records  : %d   (r535: 23)" % len(ht_tab_hands))
    w("    HT hands with 'plain' series id (no Wa/Wc)   : %d   (r494: 22)" % len(plain_series))
    non_plain_tab = [s for s in ht_tab_hands if " Wa " in s or " Wc " in s]
    w("    tablet-pool hands with Wa/Wc series id       : %s"
      % (", ".join(non_plain_tab) if non_plain_tab else "(none)"))
    by_phys = defaultdict(set)
    for rid in ht_tab_recs:
        by_phys[phys(rid)].add((data[rid]["scribe"] or "").strip())
    multi_hand = sorted(t for t, hs in by_phys.items() if len(hs) > 1)
    single_hand = [t for t, hs in by_phys.items() if len(hs) == 1]
    w("    attributed faces collapse to PHYSICAL tablets: %d" % len(by_phys))
    w("      of which single-hand physical tablets      : %d   (r535 pool N: 77)" % len(single_hand))
    w("      multi-hand physical tablets (excluded by a single-hand rule): %d  %s"
      % (len(multi_hand), ("[" + ", ".join(multi_hand) + "]") if multi_hand else ""))
    w("")
    w("    R464/ZA-GATE NOTE: token census above is purely descriptive QA of")
    w("    already-published counts; the only ZA doc involved is ZA15b (KU-RO),")
    w("    which r529/r534's corrected gate classifies as a LEDGER tablet.")

# =============================================================================
# Report
# =============================================================================

def main():
    texts = scan_files()
    ext = extract(texts)
    cites = cite_sweep(texts)

    lines = []
    w = lines.append

    w("=" * 78)
    w("R550 -- CROSS-ROUND CONSISTENCY AUDIT  (program QA; no new corpus claims)")
    w("=" * 78)
    w("")
    rounds = sorted({round_of(f) for f in texts})
    w("Scope   : %d results files (analysis/r4*_results.txt + r5*_results.txt)" % len(texts))
    w("Rounds  : %s .. %s (all rounds with committed results at run time)" % (rounds[0], rounds[-1]))
    w("Method  : regex extraction of load-bearing claims with context -> claim x")
    w("          round table -> automated distinct-value flags -> corpus spot-")
    w("          verification of the disputed counts -> authored adjudication of")
    w("          every flagged mismatch with severity grades.")
    w("Grades  : OK / DEFINITIONAL / SUPERSEDED-FLAGGED / UNFLAGGED-DRIFT / ERROR")
    w("Firewall: program QA only.  Corpus JSON touched solely to re-verify")
    w("          published counts (R464 numeral guard; ZA gate respected).")
    w("")

    # ---- Section 1: extraction table ----
    w("=" * 78)
    w("SECTION 1 -- CLAIM x ROUND EXTRACTION TABLE  (raw hits, trimmed context)")
    w("=" * 78)
    for cid, title, _pats in CLAIMS:
        w("")
        w("-" * 78)
        w("%s  %s" % (cid, title))
        w("-" * 78)
        for label, rec in ext[cid].items():
            vals = sorted(rec["values"])
            flag = "  <<< MULTIPLE VALUES" if len(vals) > 1 else ""
            w("  [%s]  hits=%d%s%s" % (
                label, rec["n_total"],
                ("  distinct values: {%s}" % ", ".join(vals)) if vals else "",
                flag))
            for rnd, fb, ln, ctx in rec["hits"]:
                w("      %-5s %-46s L%-5d %s" % (rnd, fb, ln, ctx))
            if rec["n_total"] > len(rec["hits"]):
                w("      ... (%d further hits suppressed; cap=%d)"
                  % (rec["n_total"] - len(rec["hits"]), MAX_HITS_PER_PATTERN))

    # ---- Section 2: automated flags ----
    w("")
    w("=" * 78)
    w("SECTION 2 -- AUTOMATED MISMATCH FLAGS  (patterns with >1 distinct value)")
    w("=" * 78)
    n_flag = 0
    for cid, title, _pats in CLAIMS:
        for label, rec in ext[cid].items():
            if len(rec["values"]) > 1:
                n_flag += 1
                w("  FLAG %-4s [%s] values {%s} -> adjudicated in Section 4"
                  % (cid, label, ", ".join(sorted(rec["values"]))))
    if n_flag == 0:
        w("  (none)")
    w("")
    w("  NOTE: multiple distinct values are EXPECTED wherever rounds use")
    w("  different units/gates (tokens vs docs vs tablets; full corpus vs HT).")
    w("  Section 4 adjudicates which are definitional and which are drift.")

    # ---- Section 3: spot verification ----
    w("")
    w("=" * 78)
    w("SECTION 3 -- CORPUS SPOT-VERIFICATION OF THE DISPUTED COUNTS")
    w("=" * 78)
    spot_verify(w)

    # ---- Section 4: adjudications ----
    w("")
    w("=" * 78)
    w("SECTION 4 -- DISCREPANCY REGISTER  (authored adjudications)")
    w("=" * 78)
    for r in REGISTER:
        w("")
        w("%s  [%s]  %s" % (r["id"], r["severity"], r["claim"]))
        for chunk in re.findall(r".{1,74}(?:\s+|$)", r["note"]):
            w("      " + chunk.rstrip())

    # ---- Section 5: summary ----
    w("")
    w("=" * 78)
    w("SECTION 5 -- REGISTER SUMMARY")
    w("=" * 78)
    sev_count = defaultdict(int)
    for r in REGISTER:
        sev_count[r["severity"]] += 1
    w("")
    w("  severity            count   items")
    for sev in ("OK", "DEFINITIONAL", "SUPERSEDED-FLAGGED", "UNFLAGGED-DRIFT", "ERROR"):
        items = [r["id"] for r in REGISTER if r["severity"] == sev]
        w("  %-18s %6d   %s" % (sev, sev_count.get(sev, 0), ", ".join(items) if items else "-"))
    w("")
    w("  WORST FINDS (UNFLAGGED-DRIFT):")
    for r in REGISTER:
        if r["severity"] in ("UNFLAGGED-DRIFT", "ERROR"):
            w("   * %s -- %s" % (r["id"], r["claim"]))
    w("")
    w("  ALL-CLEAR DOMAINS: KU-RO closure rate & section definition; entry-")
    w("  template C reproductions; coverage scorecard (4 rounds, exact); OCP")
    w("  reproduction (exact); fraction values & inventory reconciliation")
    w("  (independently re-verified); Zipf/Heaps (method change stated);")
    w("  damage-stat arithmetic; corpus denominator family; ZA15b record;")
    w("  operator censuses (corpus-verified to the document list).")
    w("")
    w("  HEADLINE: across %d scanned files and 12+ claim families the ledger" % len(texts))
    w("  is in good order -- the audit finds NO load-bearing ERROR.  Two small")
    w("  UNFLAGGED-DRIFT items to carry forward: r533's HT KU-RO doc flag (33,")
    w("  should be 32; reconstructed as a PO-TO-KU-RO substring slip on HT131b)")
    w("  and r544's non-summing genre rows.  Plus one standing citation hazard:")
    w("  populations that coincidentally share a numeral (0.9878 three ways;")
    w("  0.375 vs 0.376) -- always cite the population with the number.")

    # ---- Section 6: cross-citation sweep (appendix) ----
    w("")
    w("=" * 78)
    w("APPENDIX -- CROSS-ROUND CITATION SWEEP (lines citing another round with")
    w("a number attached; raw material for future audits; capped per file)")
    w("=" * 78)
    for key in sorted(cites, key=lambda k: -len(cites[k]))[:18]:
        w("")
        w("  cited round %s  (%d citing lines; showing up to 10)" % (key, len(cites[key])))
        for rnd, fb, line in cites[key][:10]:
            w("      %-5s %-46s %s" % (rnd, fb, line))

    w("")
    w("=" * 78)
    w("END OF R550")
    w("=" * 78)

    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("R550 written: %s  (%d lines; %d files scanned; %d auto-flags; "
          "register: %d items)" % (OUT, len(lines), len(texts), n_flag, len(REGISTER)))
    sevs = defaultdict(int)
    for r in REGISTER:
        sevs[r["severity"]] += 1
    print("Severity counts:", dict(sevs))


if __name__ == "__main__":
    main()
