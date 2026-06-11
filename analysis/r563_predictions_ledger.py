# -*- coding: utf-8 -*-
"""
R563 -- THE PRE-REGISTERED PREDICTIONS LEDGER
=============================================
Every falsifiable claim the program makes about FUTURE finds, compiled
into one numbered register.

Part (a) EXTRACTION: scan all analysis/r4*_results.txt and r5*_results.txt
         for discriminator / falsifier / prediction language (regex
         families with file+line evidence) -- the raw material the ledger
         was curated from, printed so the curation is auditable.
Part (b) LEDGER: the curated register itself, a structured constant:
         ID / FIND-CLASS / TRIGGER / PREDICTION / TESTS / SEVERITY /
         CURATED / STATUS / SOURCES.
Part (c) QUANTIFICATION: ledger size, severity distribution, and the
         expected-information ranking of future find classes (mechanical
         breadth-x-severity table + curated top-5 with rationale).
Part (d) DESIGN: the update protocol for scoring arriving finds against
         the ledger (R410 lesson: corrections are reported, never
         quietly absorbed; the ledger is append-only).

FIREWALL: the ledger predicts outcomes of TESTS. It asserts no reading,
no phonetic value, no affiliation. STDLIB ONLY. No new corpus claims:
every number cited in an entry is a published number from the cited round.

Run:  D:/PyEnv/p14/Scripts/python.exe E:/OneDrive/Coding/LinA/analysis/r563_predictions_ledger.py
Out:  E:/OneDrive/Coding/LinA/analysis/r563_predictions_ledger_results.txt
"""

import glob
import os
import re
import textwrap
from collections import OrderedDict

ANALYSIS_DIR = "E:/OneDrive/Coding/LinA/analysis"
OUT_PATH = os.path.join(ANALYSIS_DIR, "r563_predictions_ledger_results.txt")
SELF_RESULTS = "r563_predictions_ledger_results.txt"

W = 78  # wrap width


# =============================================================================
# PART (a) -- EXTRACTION SWEEP CONFIG
# =============================================================================
# Each family: (name, compiled regex, per-file print cap, family print cap)
# Families with per-file cap 0 are COUNTED ONLY (too frequent to print).
FAMILIES = [
    ("EXPLICIT-DISCRIMINATOR-BLOCKS",
     re.compile(r"WHAT WOULD OVERTURN|WOULD FALSIFY|What would discriminate"
                r"|Future discriminators", re.I), 6, 40),
    ("DISCRIMINAT*", re.compile(r"discriminat", re.I), 3, 36),
    ("FALSIF*", re.compile(r"falsif", re.I), 3, 36),
    ("WOULD-<verb> (overturn/settle/break/...)",
     re.compile(r"\bwould\s+(overturn|settle|break|collapse|defeat|reopen"
                r"|split|mean|require|force|harden|establish|vanish|confirm"
                r"|tie|flip|retire)", re.I), 3, 36),
    ("IF-A-NEW / A-NEW-<find>",
     re.compile(r"if a new|a new [\w\-*'+]{1,24} (attestation|tablet|document"
                r"|find|join|deposit|archive|corpus)", re.I), 3, 30),
    ("FUTURE-*", re.compile(r"\bfuture\b", re.I), 3, 30),
    ("OPEN-CELLS (stays OPEN / OPEN (n=1))",
     re.compile(r"stays OPEN|left OPEN|remains OPEN|OPEN \(n=1\)", re.I), 4, 24),
    ("UNDERPOWERED (counts only)", re.compile(r"UNDERPOWERED"), 0, 0),
    ("(n=1) SINGLE-WITNESS CELLS (counts only)", re.compile(r"\(n=1\)"), 0, 0),
]


def run_extraction():
    """Scan r4*/r5* results files; return per-family evidence + counts."""
    paths = sorted(
        glob.glob(os.path.join(ANALYSIS_DIR, "r4*_results.txt"))
        + glob.glob(os.path.join(ANALYSIS_DIR, "r5*_results.txt"))
    )
    paths = [p for p in paths if os.path.basename(p) != SELF_RESULTS]
    sweep = []
    for name, rx, file_cap, fam_cap in FAMILIES:
        total = 0
        nfiles = 0
        per_file_counts = []
        evidence = []  # (file, lineno, text)
        for p in paths:
            base = os.path.basename(p)
            try:
                with open(p, "r", encoding="utf-8", errors="replace") as fh:
                    lines = fh.readlines()
            except OSError:
                continue
            hits_here = 0
            printed_here = 0
            for i, ln in enumerate(lines, 1):
                if rx.search(ln):
                    hits_here += 1
                    if file_cap and printed_here < file_cap and len(evidence) < fam_cap:
                        txt = " ".join(ln.strip().split())
                        if len(txt) > 100:
                            txt = txt[:97] + "..."
                        evidence.append((base, i, txt))
                        printed_here += 1
            if hits_here:
                nfiles += 1
                total += hits_here
                per_file_counts.append((base, hits_here))
        per_file_counts.sort(key=lambda t: -t[1])
        sweep.append({"name": name, "total": total, "nfiles": nfiles,
                      "evidence": evidence, "top_files": per_file_counts[:12]})
    return len(paths), sweep


# =============================================================================
# PART (b) -- THE CURATED LEDGER (structured constant)
# =============================================================================
# FIND CLASSES (the kinds of new material the ledger is scored against)
FIND_CLASSES = OrderedDict([
    ("FC-A", "a new non-HT tablet archive (newly excavated site, or major "
             "expansion of the KH/ZA/PH/minor-site tablet series)"),
    ("FC-B", "new Haghia Triada tablets (more chancery sections, arrears "
             "documents, *188 / A-DU attestations)"),
    ("FC-C", "a new Khania deposit containing BOTH tablets and roundels"),
    ("FC-D", "a new sealing bench (>=15 instruments) at any site"),
    ("FC-E", "new libation / Z-series inscriptions (sanctuary sites)"),
    ("FC-F", "securely MM-dated material: stamped early tablets anywhere, "
             "or a re-dating / re-attribution of the Phaistos deposits"),
    ("FC-G", "off-island finds (Kea / Samothrace / Miletos-type)"),
    ("FC-H", "joins and re-editions of existing fragments (fragment-tier "
             "shrink, new computable KU-RO sections over breaks)"),
    ("FC-I", "a bilingual / digraphic document, or any reading proposal "
             "scored under the 7-gate within-corpus null protocol"),
    ("FC-J", "general corpus growth (any new written material at all)"),
])

SEV_WEIGHT = {"HEADLINE": 3, "DETAIL": 2, "CALIBRATION": 1, "NONE": 2}

# Each entry:
#   id, title, fc (list of find-class codes), trigger, prediction,
#   tests (claim under test + load-bearing published numbers),
#   severity (HEADLINE = failure overturns a program headline;
#             DETAIL    = failure overturns a dossier/sub-claim;
#             CALIBRATION = failure re-estimates a bound, structure intact;
#             NONE      = registered OPEN cell, no committed outcome),
#   curated (True = trigger/prediction sharpened here from vaguer inline
#            remarks; False = essentially verbatim in the source round),
#   sources (rounds), status (always "open" at registration).
LEDGER = [
    # ---------------- A. THE PAN-CRETAN SCRIPT LAYER ----------------
    dict(id="P01", title="Entry template PN < CLF < COM < NUM is universal "
         "(incl. off-island)",
         fc=["FC-A", "FC-G", "FC-F", "FC-J"],
         trigger="Any newly published multi-entry ledger tablet, at any site "
                 "including off-island findspots, contributing >=10 "
                 "slot-pairs of undamaged entries.",
         prediction="Entries follow PN < CLF < COM < NUM: order-consistency "
                    "C >= 0.92 (every archive measured to date sits in "
                    "0.92-0.999), and the HT-trained pairwise order predicts "
                    ">= 95% of >=2-slot entries (random baseline ~45%).",
         tests="The corpus's strongest structural law: C=0.9919 full corpus "
               "(r478/r489), non-HT C=0.9878-0.9774 (r529), ZA C=0.955 "
               "(r534), KH C=0.9878 (r543/r555), PH C=0.923 already in MM II "
               "(r548 F1), damage-robust per band (r547).",
         severity="HEADLINE", curated=True,
         sources="r478, r485, r489, r529, r534, r543, r547, r548, r555"),

    dict(id="P02", title="Pan-Cretan syllabary: new sites draw on the one "
         "shared sign inventory",
         fc=["FC-A", "FC-G", "FC-J"],
         trigger="A new site or document batch contributing >=20 clean "
                 "syllabogram tokens.",
         prediction="Every syllabogram is already in the shared admin "
                    "inventory (59 signs, r524); repertoire size sits inside "
                    "the rarefaction band for its sample depth; no "
                    "site-restricted syllabogram beats the sampling null. "
                    "Local residue, if any, lives in the opaque "
                    "star/classifier layer, not the syllabary (r548 F2).",
         tests="r524: 0/59 admin syllabograms site-restricted beyond "
               "sampling; r548: PH (MM II) has 0 PH-only syllabograms, "
               "rarefaction z=+1.0.",
         severity="HEADLINE", curated=True, sources="r524, r548"),

    dict(id="P03", title="Metrology spine present and operator-free at any "
         "new archive",
         fc=["FC-A", "FC-G"],
         trigger="A new admin archive contributing >=10 fraction tokens.",
         prediction="Fraction signs come from the known klasmatogram "
                    "inventory; the spine head {1/2, 1/4} is present; "
                    "fraction use is DECOUPLED from operators (r541: 98% of "
                    "non-HT fraction-using admin docs carry no operator). "
                    "New signs may appear only as rare-tail local accents "
                    "(PH's Y, KH's W), not as a different system.",
         tests="r541 verdict PAN-CRETAN (metrology sides with the script, "
               "not the chancery); value pins J=1/2, F=1/8 (r468/r507/r521); "
               "spine co-deployment beyond HT at KH/ZA/PE/GO/TY (r541).",
         severity="HEADLINE", curated=True,
         sources="r541, r468, r507, r521, r548"),

    dict(id="P04", title="Libation pericope slot order is rigid",
         fc=["FC-E"],
         trigger="Any new libation-formula inscription carrying >=2 core "
                 "slots.",
         prediction="Slot order respects HEAD < TOPONYM < DEITY < UNAKA < "
                    "IPINAMA < SIRUTE with zero inversions; abbreviations "
                    "remain contiguous substrings; fillers come from the "
                    "small closed sets (site-conditioned variants allowed). "
                    "A single secure inversion breaks the only C=1.0 result "
                    "in the program.",
         tests="r462: order-consistency C=1.000 (77 slot-pairs, 0 "
               "inversions, p=0.0000); 13/16 abbreviations gap-free; "
               "r529 claim 5: the formula never needed HT.",
         severity="HEADLINE", curated=True, sources="r462, r529"),

    dict(id="P05", title="Orthographic convention: shared words keep their "
         "spellings",
         fc=["FC-A", "FC-B", "FC-J"],
         trigger="New occurrences of the 42 anchored families (operators, "
                 "MA-DI, KU-PA3-NU, the stable name families).",
         prediction="~80% of new occurrences use the family-majority "
                    "spelling (published index 0.751 raw / 0.807 "
                    "firewalled; 82.9% majority-spelling share); the 20/42 "
                    "never-varying families stay single-spelling; variation "
                    "stays edge-concentrated, not medial-rich.",
         tests="r538 standardization index; r548 F5: the words PH shares "
               "with LM archives are spelled identically.",
         severity="DETAIL", curated=True, sources="r538, r548"),

    dict(id="P06", title="Naming stock: one onomasticon, site-local tokens",
         fc=["FC-A", "FC-B", "FC-E", "FC-J"],
         trigger="New tablets contributing >=20 PN-slot name tokens (admin "
                 "or cult register).",
         prediction="Name types are mostly population-hapax (80-100% "
                    "across measured archives) and site-exclusive (>=82%); "
                    "composition (length/unigram/bigram/OCP) sits inside "
                    "the same-stock split-half bands, with at most "
                    "regional-texture shifts of the certified HT-vs-ZA size; "
                    "cross-site name-form re-use stays at the r520 floor; "
                    "cult dedicant names remain same-stock.",
         tests="r534 2g, r548 2.5 (hapax structure); r545 (regional "
               "texture); r557 (cult SAME-STOCK-COMPATIBLE); r520, r531.",
         severity="DETAIL", curated=True,
         sources="r520, r531, r534, r545, r548, r557"),

    dict(id="P07", title="No grammatical-number agreement in new material",
         fc=["FC-J", "FC-A", "FC-B"],
         trigger="Corpus growth adding >=50 new head+numeral entry pairs, "
                 "or any paradigm reaching ~10 numeral-governed "
                 "attestations (the r532 power bar).",
         prediction="Entry words stay INVARIANT forms: no word-form family "
                    "shows numeral-class agreement after BH correction, no "
                    "marker sides with the same numeral class across "
                    "families. Discovery of a consistent number morpheme "
                    "would overturn the isolating-leaning typology (R463) "
                    "that r532 certified as a CLEAN NULL.",
         tests="r532: 0 per-family BH hits; omnibus NULL after controls; "
               "marker-consistency 0/24; R463 typology.",
         severity="HEADLINE", curated=True, sources="r532, r463"),

    dict(id="P08", title="No calendar / temporal apparatus in new material",
         fc=["FC-J", "FC-A", "FC-B"],
         trigger="Any new document corpus (admin or cult).",
         prediction="No month-list shape, no year/dating formula, no "
                    "date-like recurring header slot: concentrated openers "
                    "remain document-TYPE headers (libation formula, A-DU "
                    "account header). A recurring temporal slot would "
                    "overturn r522's NULL and revise the snapshot-"
                    "administration picture (r558).",
         tests="r522 verdict NULL (0 temporal tokens; only two p<0.001 "
               "openers, both non-temporal).",
         severity="HEADLINE", curated=True, sources="r522, r558"),

    dict(id="P09", title="Scope: new text mass decomposes to formula + "
         "names + numbers",
         fc=["FC-J"],
         trigger="Any newly excavated written material (>=100 lexical "
                 "tokens for a powered read).",
         prediction="~95% of written tokens are formula + names + numbers "
                    "(r559: 95.5%); register formulaicity ranks SEALING > "
                    "ADMIN ~ LIBATION > OTHER; the genuinely-open opaque "
                    "core stays in single digits (4.3% of everything "
                    "written). A continuous-prose / narrative document "
                    "would overturn the administrative-scope ceiling.",
         tests="r559 formulaicity index; r553 coverage bound.",
         severity="HEADLINE", curated=True, sources="r559, r553"),

    dict(id="P10", title="Coverage moves via FUNCTION, not READ",
         fc=["FC-J", "FC-I"],
         trigger="New documents adding context for currently-OPAQUE types "
                 "(joins, new attestations of opaque words).",
         prediction="Coverage gains arrive as OPAQUE -> FUNCTION (slot "
                    "class) moves, as in r537/r553; the READ share (6.5% of "
                    "types) does not move without bilingual-grade external "
                    "evidence; the opacity floor logic (208 types reachable "
                    "by no internal method) persists.",
         tests="r553 v2 scorecard: floor 208 types (16.8%), reachable "
               "coverage ~83% types / ~94% tokens, bounded by DATA; r490, "
               "r537.",
         severity="CALIBRATION", curated=True, sources="r490, r537, r553"),

    # ---------------- B. CHANCERY AND ARITHMETIC ----------------
    dict(id="P11", title="Operator chancery stays an HT house system",
         fc=["FC-A", "FC-G"],
         trigger="Any new non-HT tablet archive of >=15 tablets (incl. "
                 "newly excavated sites), or major expansion of KH/ZA/PH.",
         prediction="Zero KI-RO, SA-RA2, PO-TO-KU-RO; KU-RO at most at "
                    "trace rate (1-2 docs, the ZA15b / PH(?)31 pattern); "
                    "A-DU may appear as a heading. A non-HT archive running "
                    "the SA-RA2/KI-RO system would overturn the "
                    "chancery-as-HT-elaboration headline (and, if early, "
                    "P31 with it).",
         tests="r529 (KI-RO/SA-RA2/PTKR 0 non-HT docs), r533 E1 (53 "
               "operator-bearing quantity tablets, all HT), r534 3b "
               "(ZA absence powers: SA-RA2 P=0.017, KU-RO-rate P=0.019), "
               "r543, r548 G1 (PH SA-RA2 P<=0.023), r555 (KH: zero "
               "operators, no closing convention).",
         severity="HEADLINE", curated=True,
         sources="r529, r533, r534, r543, r548, r555"),

    dict(id="P12", title="KU-RO closure rate stays in [61.5%, 80%]",
         fc=["FC-B", "FC-H"],
         trigger="New undamaged, computable KU-RO sections raising the "
                 "testable N by >=10 (currently 26 sections, 25 of them HT).",
         prediction="The closure rate lands inside the published bound "
                    "[61.5%, 80%] (61.5% = no-attribution floor, 80% = "
                    "damage-corrected upper bound); failures stay "
                    "small-residual / format-explained (r527 typology), "
                    "not systematic arithmetic incompetence.",
         tests="r459/r489 16/26 = 61.5% (boot CI [40.7, 80.8]); r527 error "
               "typology; r547 bound [61.5, 80].",
         severity="CALIBRATION", curated=True,
         sources="r459, r489, r527, r547"),

    dict(id="P13", title="Zakros closure arithmetic -- REGISTERED OPEN CELL",
         fc=["FC-A"],
         trigger="Any new Zakros tablet with a computable total section "
                 "(KU-RO or a quantified KU-RA-type near-miss with summable "
                 "items).",
         prediction="NONE COMMITTED -- the program holds this OPEN (n=1: "
                    "ZA15b does not close on its surviving face; the "
                    "subset-sum probe is uninformative at a 30% base rate). "
                    "Either outcome is informative: closure extends "
                    "arithmetic verification beyond HT; repeated "
                    "non-closure localizes verified arithmetic to HT.",
         tests="r534 3c (ZA15b mismatch, probe nulled; 'closure-arithmetic "
               "question stays OPEN (n=1)'); r529 claim 2 (UNDERPOWERED "
               "outside HT).",
         severity="NONE", curated=True, sources="r529, r534"),

    dict(id="P14", title="PO-TO-KU-RO stays the nesting grand-total",
         fc=["FC-B"],
         trigger="Any new PO-TO-KU-RO attestation (currently n=2: HT122b, "
                 "HT131b).",
         prediction="It sits line-initial with a numeral ABOVE the KU-RO "
                    "tier (a grand total over section totals), never as an "
                    "entry-tier word; on computable documents it sums the "
                    "KU-RO tier.",
         tests="r459 total hierarchy; r477 operator profile.",
         severity="DETAIL", curated=True, sources="r459, r477"),

    dict(id="P15", title="No archive-level flow identity emerges",
         fc=["FC-B"],
         trigger="New HT-type documents carrying operator combinations "
                 "(KU-RO + valued KI-RO + entries).",
         prediction="The assessed = delivered + owed identity stays a "
                    "document GENRE (HT88-type, currently N=1 NEAR), not an "
                    "archive rule; deficit recording keeps following the "
                    "document, not the commodity (KI-RO presence flat "
                    "across commodities).",
         tests="r533: clean flat-balance N=0 (C1); flow identity once as "
               "genre (C2/C3); KI-RO doc-presence permutation p=0.982.",
         severity="DETAIL", curated=True, sources="r533"),

    dict(id="P16", title="No cross-document individual tracking",
         fc=["FC-B"],
         trigger="New arrears (KI-RO-type) documents bearing personal "
                 "names.",
         prediction="No carried-forward balances: repeat debtor name-forms "
                    "across arrears documents stay at the rewiring-null / "
                    "hub-recurrence level, with incommensurable amounts; "
                    "each list remains an independent snapshot summed by "
                    "its own KU-RO. A name recurring with an UPDATED, "
                    "commensurable balance would overturn r558.",
         tests="r558: strict repeat-debtor count (2) at null expectation; "
               "deliverer/debtor name sets disjoint (HT88); r520/r433 hub "
               "baseline.",
         severity="DETAIL", curated=True, sources="r558, r533, r520"),

    # ---------------- C. THE A-DU DOSSIER (r544, verbatim five) ----------------
    dict(id="P17", title="A-DU: a numeral total would make it an operator",
         fc=["FC-A", "FC-B"],
         trigger="A new A-DU attestation followed directly by a numeral "
                 "total (KU-RO-style).",
         prediction="Not expected (0/10 to date). If found -> OPERATOR "
                    "reading; continued absence as N grows keeps hardening "
                    "the heading/label (toponym-leaning) reading.",
         tests="r544 discriminator 1; right-is-numeral 0/10; R506 "
               "takes-no-total.",
         severity="DETAIL", curated=False, sources="r544 (#1), r506"),

    dict(id="P18", title="A-DU: a doc-medial quantified row would make it "
         "an accounting-unit toponym",
         fc=["FC-A", "FC-B"],
         trigger="A doc-MEDIAL quantified row 'A-DU <num>' (the 'PA-I-TO 6' "
                 "slot).",
         prediction="Not attested to date. If found -> "
                    "TOPONYM-as-accounting-unit reading (the R466 row-use "
                    "profile A-DU currently lacks).",
         tests="r544 discriminator 2; r466 row-use toponym anchors.",
         severity="DETAIL", curated=False, sources="r544 (#2), r466"),

    dict(id="P19", title="A-DU: a recurring A-DU-X form would certify the "
         "derivational family",
         fc=["FC-A", "FC-J"],
         trigger="Any A-DU-X prefix form reaching occ>=2, or alternating "
                 "with bare A-DU on one document.",
         prediction="Would defeat the R523 onset-coincidence null and "
                    "certify a real derivational family (the R506 "
                    "toponym-morphology reading); until then the four "
                    "prefix hapaxes stay CANDIDATES.",
         tests="r544 discriminator 3; R523 onset caution.",
         severity="DETAIL", curated=False, sources="r544 (#3), r523, r506"),

    dict(id="P20", title="A-DU: co-hosting a local total word would split "
         "heading from chancery",
         fc=["FC-A"],
         trigger="An A-DU document at KH/TY/ZA co-hosting a LOCAL total "
                 "word.",
         prediction="Would separate the heading function from the HT "
                    "chancery system (and interact with P13's KU-RA-type "
                    "near-misses at ZA).",
         tests="r544 discriminator 4; r534 3b near-miss inventory.",
         severity="DETAIL", curated=False, sources="r544 (#4), r534"),

    dict(id="P21", title="A-DU: a non-header Khania slot would reopen "
         "homography",
         fc=["FC-C", "FC-A"],
         trigger="New Khania tablets with A-DU in a non-header slot.",
         prediction="Would split the currently indistinguishable HT vs "
                    "KH/TY usage profiles (cross-site d=1.344, exact "
                    "p=0.842) and reopen the two-lexeme reading.",
         tests="r544 discriminator 5 + cross-site same-lexeme test.",
         severity="DETAIL", curated=False, sources="r544 (#5)"),

    # ---------------- D. THE *188 DOSSIER (r551, verbatim five) ----------------
    dict(id="P22", title="*188: a fraction attached to the BARE sign would "
         "settle divisibility",
         fc=["FC-B"],
         trigger="A fraction directly attached to bare *188 (currently "
                 "every attached fraction rides a +KU / *86 ligature "
                 "variant; bare attachments are integer-only, b+q=2).",
         prediction="Would settle the divisibility question on the sign "
                    "itself -> the r504 *308-class divisible-measure "
                    "reading.",
         tests="r551 discriminator 1; r504 measure/count classes.",
         severity="DETAIL", curated=False, sources="r551 (#1), r504"),

    dict(id="P23", title="*188: a SA-RA2 header or VIR muster context would "
         "break its operator profile",
         fc=["FC-B"],
         trigger="A *188 line under a SA-RA2 header or inside a VIR muster.",
         prediction="Would break the current operator profile (KI-RO/KU-RO "
                    "only; SA-RA2 contact 0/28 docs, VIR on 2/28).",
         tests="r551 discriminator 2.",
         severity="DETAIL", curated=False, sources="r551 (#2)"),

    dict(id="P24", title="*188: a quantified tag-roundel would collapse the "
         "register split",
         fc=["FC-C", "FC-D"],
         trigger="Any *86+*188 / *337+*188 ROUNDEL acquiring a numeral "
                 "(currently numeral-adjacent 0/17 on sealing supports).",
         prediction="Would collapse the tag-vs-column register split the "
                    "r551 SPLIT-PROFILE verdict rests on.",
         tests="r551 discriminator 3.",
         severity="DETAIL", curated=False, sources="r551 (#3)"),

    dict(id="P25", title="*188: a second large KI-RO line would make the "
         "deficit linkage sign-level",
         fc=["FC-B"],
         trigger="A second '*188 . KI-RO <large>' document.",
         prediction="Would make the deficit concentration a property of "
                    "the SIGN rather than of HT15 (which alone carries "
                    "83-88% of *188-attributed mass).",
         tests="r551 discriminator 4; r533 deficit concentration.",
         severity="DETAIL", curated=False, sources="r551 (#4), r533"),

    dict(id="P26", title="*188: co-occurrence with *301 would tie it into "
         "the pivot system",
         fc=["FC-B", "FC-C"],
         trigger="*188 co-occurring with *301 on one document (currently 0 "
                 "docs; under-enrichment p(<=0)=0.0042, support-confounded).",
         prediction="Would tie *188 into the *301 pivot system that r501 "
                    "keeps it out of.",
         tests="r551 discriminator 5; r501 sign-stratum placement.",
         severity="DETAIL", curated=False, sources="r551 (#5), r501"),

    # ---------------- E. SITE REGIMES AND SEALING ----------------
    dict(id="P27", title="Khania parallel systems: roundel labels never "
         "reach the ledger",
         fc=["FC-C"],
         trigger="New Khania tablets and/or roundels (any number; the "
                 "current zero-cells are powered at P(0)=1e-25..1e-14 "
                 "under the pipeline model).",
         prediction="Roundel WHAT-labels (*411-VS, *164, O, *86+*188, "
                    "*301+*311) keep 0 tablet tokens; CYP (the ledger "
                    "flagship) stays off roundels; shared base signs keep "
                    "DISJOINT per-medium forms. A roundel label in ledger "
                    "context would break the parallel-systems verdict and "
                    "revive receipt->ledger pipelines.",
         tests="r555 pipeline verdict (vocabulary J=0.0165, "
               "P(J<=obs)=0.0005; reverse CYP P(0)=1.4e-05).",
         severity="DETAIL", curated=True, sources="r555, r546"),

    dict(id="P28", title="Instrument forms travel; instrument grammars stay "
         "bench-local; Wa travels whole",
         fc=["FC-D", "FC-G"],
         trigger="A new sealing bench (>=15 instruments) at any site.",
         prediction="Instruments instantiate the known W-classes; the "
                    "bench's tag inventory is UNDER-shared with other sites "
                    "(below the draw null); Wc grammar is site-specific; "
                    "the Wa hanging nodule reproduces its traveling one-tag "
                    "WHO grammar (words/goods/quantities at or near zero).",
         tests="r556 verdict (site-beyond-type 7/7 features; cross-site "
               "sharing under null p=0.0005; Wa the exception); r549, "
               "r464/r467.",
         severity="DETAIL", curated=True, sources="r556, r549, r464, r467"),

    dict(id="P29", title="Zakros stays a third regime, not an HT outpost",
         fc=["FC-A"],
         trigger="New Zakros tablets (any number; current N=31 tablets).",
         prediction="ZA keeps writing the shared format (template, "
                    "quantity-led lines, dividers) over its OWN economy: "
                    "wine-led by quantity, caprid sideline, distinct VIN "
                    "ligature family, whole-unit-leaning numerals, no "
                    "KI-RO/SA-RA2/A-DU chancery, spelled-out (low-logogram) "
                    "writing. An HT-chancery-style ZA hoard would overturn "
                    "the three-regime reading (see also P11, P13, P20).",
         tests="r534 verdict THIRD ADMINISTRATIVE REGIME (wine 49% of "
               "attributed qty; vocabulary J far below within-HT null, "
               "P=0.0005).",
         severity="DETAIL", curated=True, sources="r534, r529"),

    dict(id="P30", title="New minor sites land in the known regime "
         "geometry",
         fc=["FC-A", "FC-G"],
         trigger="A new minor-site corpus reaching >=10 admin documents.",
         prediction="It lands as (i) a ZA-shaped unmarked ledger (the "
                    "island default), or (ii) a KH-leaning receipt "
                    "kit -- not as a fourth full regime unless it brings "
                    "document MASS (the PH/MA candidate configurations); "
                    "and never as an HT-chancery satellite (P11).",
         tests="r543: 3-REGIME + SATELLITES verdict; ARKH cleanly "
               "ZA-shaped; PH/MA own-profile candidates.",
         severity="DETAIL", curated=True, sources="r543, r534, r549"),

    # ---------------- F. CHRONOLOGY ----------------
    dict(id="P31", title="The pan-Cretan / site-local partition is ancient "
         "(conditional claim, both directions registered)",
         fc=["FC-F"],
         trigger="(i) Re-dating: evidence that the unstamped PH big "
                 "tablets are LM-period, or that PH(?)31 is not "
                 "Phaistian/MM. (ii) New early material: a securely "
                 "MM-stamped tablet carrying the chancery system (SA-RA2 / "
                 "KI-RO, or KU-RO at system rate) anywhere.",
         prediction="(i) is not expected; if it happens, the partition-"
                    "ancient verdict thins to the MMII-stamped scraps "
                    "(still concordant, no longer powered) and the early "
                    "KU-RO trace vanishes -- the pan-Cretan verdicts do "
                    "not depend on it. (ii) is predicted NOT to exist: the "
                    "chancery is an LM IB (or at least post-PH, HT-bound) "
                    "elaboration; an MM-stamped operator tablet would "
                    "overturn that headline.",
         tests="r548 Section 5 (WHAT WOULD OVERTURN, conditions i-iii; "
               "PARTITION-ANCIENT supported, LM-CONVERGENCE disfavoured); "
               "r554 (one apparatus from MM II onward).",
         severity="HEADLINE", curated=True, sources="r548, r554"),

    dict(id="P32", title="Diachronic continuity: new early material shows "
         "the same apparatus",
         fc=["FC-F", "FC-J"],
         trigger="New MM II / MM III-stamped documents at any site (the "
                 "current early stratum is one site + 43 records, so any "
                 "addition is high-leverage).",
         prediction="Same syllabary, same fraction signs (incl. rare "
                    "tail), same entry template, divider, sealing classes; "
                    "only the personnel layer (names) turns over. A "
                    "powered early-vs-late apparatus difference would be "
                    "the program's first real diachrony.",
         tests="r554: ZERO powered counterexample to continuity; the "
               "MMIII bridge (16 records, 6 sites incl. Kea) is "
               "instrument-and-vessel shaped.",
         severity="DETAIL", curated=True, sources="r554, r548"),

    # ---------------- G. SURVIVORSHIP / ECONOMY ----------------
    dict(id="P33", title="Loss-premise internal checks hold on new joins",
         fc=["FC-H"],
         trigger="New joins / re-editions adding computable KU-RO sections "
                 "over lacuna-bearing blocks (currently n=4).",
         prediction="Damaged-block residuals (KU-RO minus surviving "
                    "entries) stay POSITIVE (4/4 to date); kappa moves "
                    "TOWARD 1 as traced-line counts improve; the "
                    "intact-vs-damaged surviving-value MAR proxy stays "
                    "null (esp. at KH, where it is currently unpowered). "
                    "Residuals ~0/negative, or kappa far from 1 on a "
                    "larger sample, would falsify the survivorship "
                    "correction model.",
         tests="r552 Section 4 + Section 7.4 (the round's own registered "
               "falsifier list).",
         severity="CALIBRATION", curated=False, sources="r552, r547"),

    dict(id="P34", title="Corrected economy totals behave as lower bounds; "
         "archive order is stable",
         fc=["FC-H"],
         trigger="Re-excavation / new joins shrinking the fragment tier, "
                 "or substantially extending a damaged archive.",
         prediction="Corrected totals shrink/grow proportionally with the "
                    "fragment tier (r552 7.4); the archive-size order "
                    "HT > MA > REST > KH > ZA > PH is unchanged; HT stays "
                    "O(10^4) notational units (stress-upper < 10^5). "
                    "Fraction-system revisions move nothing material "
                    "(int-policy sensitivity).",
         tests="r552 Sections 5-7; r475 order-of-magnitude claim.",
         severity="CALIBRATION", curated=False, sources="r552, r475"),

    # ---------------- H. THE AFFILIATION NON-PREDICTION ----------------
    dict(id="P35", title="THE AFFILIATION NON-PREDICTION (explicit)",
         fc=["FC-I"],
         trigger="Any proposed reading of a Linear A word via an external "
                 "comparand (Greek/LinB, Semitic, Anatolian, ...), whether "
                 "from the existing corpus or from new finds of the same "
                 "kind.",
         prediction="The program makes NO directional affiliation claim: "
                    "the post-audit posterior is prior-dominated, bounded "
                    "[0.05, 0.30] (R415/R491). It PREDICTS that no such "
                    "reading will PASS the established within-corpus null "
                    "protocol -- the 7 gates of r508/r517: strict "
                    "correspondence-class match; proper-name plausibility "
                    "where claimed; SECURE sign values; length >= 3 "
                    "syllables; per-comparand strict null < 0.01; "
                    "pooled-lexicon strict null < 0.05; E[chance strict "
                    "hits among same-length words] < 1. To date 0/18 "
                    "operator etymologies (r519) and 0 transfer readings "
                    "(r508/r517) pass. WHAT A PASS WOULD REQUIRE: "
                    "realistically a bilingual/digraphic document or a "
                    "large new corpus; short skeleton matches can never "
                    "clear the gates (2-syllable tokens match at 26% "
                    "loose / 5% strict by chance). A passing reading is "
                    "itself a ledger event: it reopens affiliation beyond "
                    "the bound and triggers a full R410-grade review "
                    "before any interpretation.",
         tests="r508, r517, r518, r519 (all NULL under the gates); "
               "R410-R417 audit; R415/R491 bound.",
         severity="HEADLINE", curated=True,
         sources="r508, r517, r518, r519, r415, r491, r410"),
]

# Curated top-5 single most informative future finds (with rationale).
CURATED_TOP5 = [
    ("FC-A", "A new non-HT tablet archive is the broadest single "
             "adjudicator: it simultaneously tests the whole pan-Cretan "
             "layer (P01-P03, P05-P08), the HT-house chancery (P11), the "
             "regime geometry (P29/P30), and three dossier discriminators "
             "(P17-P21). Sixteen ledger entries fire at once."),
    ("FC-I", "A bilingual/digraphic document (or any protocol-passing "
             "reading) is the deepest single adjudicator: it is the only "
             "find class that can move READ coverage (P10) and the only "
             "one that can settle the affiliation non-prediction (P35) -- "
             "maximal per-document information, lowest prior probability."),
    ("FC-F", "A securely MM-stamped chancery tablet (or a re-dating of "
             "the Phaistos deposits) decides PARTITION-ANCIENT (P31, "
             "HEADLINE) in one stroke and re-anchors the continuity read "
             "(P32); small breadth, top severity."),
    ("FC-B", "New HT tablets feed the most entries per token elsewhere "
             "unobtainable: the closure bound (P12), flow/tracking nulls "
             "(P15/P16), and both sign dossiers (P22-P26, P17-P18) -- "
             "fourteen entries, mostly DETAIL grade."),
    ("FC-C", "A new mixed Khania deposit (tablets + roundels from one "
             "context) is the cleanest test of the parallel-systems "
             "verdict (P27) and carries three dossier discriminators "
             "(P21, P24, P26)."),
]

WHAT_IS_NEW = (
    "WHAT IS NEW. The program had one prior pre-registration document: "
    "FALSIFIERS.md (R219/R329 vintage, 16 claims). Its header now records "
    "that several of its criteria FIRED -- the R410-R417 self-audit "
    "overturned the headline affiliation claim (re-bounded to [0.05, 0.30], "
    "R415/R491) and retired the inflated statistics (chain p, AUC=1.0); the "
    "specific-reading claims later failed their within-corpus nulls "
    "(R508/R517/R518/R519). That document worked as designed and is kept as "
    "the pre-audit ancestor. THIS ledger is its post-audit successor, and "
    "differs in kind: (i) it registers only DESCRIPTIVE claims that "
    "survived the audit -- no substrate stack, no affiliation posterior, no "
    "composite p-values; (ii) every entry is tied to published, "
    "reproducible corpus-internal statistics from the cited rounds; (iii) "
    "triggers are classes of FUTURE FINDS (excavation/publication events), "
    "not re-analyses -- the program is at its descriptive ceiling (r553 "
    "coverage bound; r559 4.3% open-and-opaque residue; r550 consistency "
    "audit clean), so new material is the only remaining test; (iv) the "
    "affiliation slot is registered as an explicit NON-prediction with a "
    "stated pass bar (P35); (v) an update protocol is included (Section 5) "
    "so that firing entries are adjudicated and REPORTED, never quietly "
    "absorbed -- the R410 lesson, made procedural. Predictions scattered "
    "across ~160 results files (r544's five A-DU discriminators, r551's "
    "five *188 discriminators, r552's economy falsifiers, r548's "
    "overturn conditions, r534's open cell, and the standing structural "
    "claims) are here unified, numbered, and severity-graded for the first "
    "time."
)

DESIGN_NOTE = [
    ("1. SCORE ON ARRIVAL",
     "When a new find or publication arrives, classify it into the find "
     "classes FC-A..FC-J (a single find may belong to several) and list "
     "every ledger entry whose TRIGGER fires. Entries whose trigger does "
     "not fire are NOT adjudicated by the find -- no opportunistic "
     "re-grading."),
    ("2. PRE-REGISTERED INSTRUMENTS",
     "Re-run the cited round's pipeline VERBATIM on the extended corpus "
     "(same gates: R464 numeral guard, ZA ID-series gate r529/r534, r547 "
     "damage protocol, cluster-level resampling units). The thresholds "
     "written in each entry are binding; moving a threshold after seeing "
     "the data voids the adjudication."),
    ("3. ADJUDICATE",
     "Each fired entry resolves to CONFIRMED (prediction held), OVERTURNED "
     "(prediction failed at the stated bar), or UNRESOLVED (trigger fired "
     "but the new cell is below the entry's power bar -- UNDERPOWERED "
     "remains a first-class verdict). P13-type OPEN cells resolve to a "
     "finding, not to confirmed/overturned."),
    ("4. REPORT, NEVER ABSORB (the R410 lesson)",
     "An OVERTURNED entry is recorded in the ledger with the adjudicating "
     "round id and the named claim it retires; every downstream round that "
     "cited the claim is re-flagged in an r550-style consistency sweep "
     "within two rounds. No silent rewording. The ledger is APPEND-ONLY: "
     "entries are never edited in place, only superseded by new numbered "
     "entries that cite the old id."),
    ("5. SEVERITY PROPAGATION",
     "HEADLINE failure triggers an audit-grade review (the R410-R417 "
     "protocol: re-bound the claim, retire its statistics, update the "
     "STATE file). DETAIL failure updates the dossier verdict it names. "
     "CALIBRATION failure re-estimates the bound and propagates the new "
     "number. A registered OPEN cell (severity NONE) simply becomes a "
     "result."),
    ("6. NON-PREDICTION DISCIPLINE",
     "Any reading proposal -- including ones prompted by new material -- "
     "is scored against the P35 7-gate protocol BEFORE interpretation. A "
     "pass is a ledger event that starts a full review, not a headline; "
     "a fail is recorded as another NULL, not retried with loosened "
     "gates."),
]


# =============================================================================
# OUTPUT
# =============================================================================
def wrap(s, indent=0, width=W):
    pad = " " * indent
    return textwrap.fill(" ".join(s.split()), width=width,
                         initial_indent=pad, subsequent_indent=pad)


def main():
    nfiles, sweep = run_extraction()
    out = []
    A = out.append
    bar = "=" * W

    A(bar)
    A("R563 -- THE PRE-REGISTERED PREDICTIONS LEDGER")
    A("        every falsifiable claim the program makes about FUTURE finds,")
    A("        compiled into one numbered register (the post-audit successor")
    A("        to FALSIFIERS.md, whose criteria fired in R410-R417)")
    A(bar)
    A("")
    A(wrap("Scope: %d results files scanned (analysis/r4*_results.txt + "
           "r5*_results.txt). The ledger itself is a curated structured "
           "constant in the script; the extraction sweep below is the audit "
           "trail showing where its raw material lives. FIREWALL: the "
           "ledger predicts outcomes of TESTS; it asserts no reading, no "
           "phonetic value, no affiliation. No new corpus claims are made; "
           "every number cited is a published number from the cited round."
           % nfiles))
    A("")
    A(wrap(WHAT_IS_NEW))
    A("")

    # ---------------- Section 1: extraction evidence ----------------
    A(bar)
    A("SECTION 1 -- EXTRACTION SWEEP (the implicit pre-registration, located)")
    A(bar)
    A("")
    A("  family                                              hits   files")
    A("  " + "-" * 66)
    for fam in sweep:
        A("  %-50s %6d  %6d" % (fam["name"][:50], fam["total"], fam["nfiles"]))
    A("")
    for fam in sweep:
        if not fam["evidence"]:
            # counts-only families: show top files
            A("  [%s]  counts only; top files:" % fam["name"])
            for base, c in fam["top_files"][:8]:
                A("      %-52s %5d" % (base, c))
            A("")
            continue
        A("  [%s]  %d hits in %d files; evidence (capped):"
          % (fam["name"], fam["total"], fam["nfiles"]))
        for base, lineno, txt in fam["evidence"]:
            A("      %-44s L%-5d %s" % (base[:44], lineno, txt))
        A("")

    # ---------------- Section 2: the ledger ----------------
    A(bar)
    A("SECTION 2 -- THE LEDGER (%d entries; all STATUS=OPEN at registration)"
      % len(LEDGER))
    A(bar)
    A("")
    A(wrap("Find classes (what kind of new material scores an entry):"))
    for code, desc in FIND_CLASSES.items():
        A(wrap("%s  %s" % (code, desc), indent=2))
    A("")
    A(wrap("Severity key: HEADLINE = failure overturns a program headline; "
           "DETAIL = failure overturns a dossier/sub-claim; CALIBRATION = "
           "failure re-estimates a bound (structure intact); NONE = "
           "registered open cell, no committed outcome. CURATED = the "
           "trigger/prediction pair was sharpened in this round from vaguer "
           "inline remarks; entries marked verbatim are numbered, not "
           "reworded."))
    A("")
    for e in LEDGER:
        A("-" * W)
        A("%s  %s" % (e["id"], e["title"]))
        A("-" * W)
        A(wrap("FIND-CLASS : %s" % ", ".join(e["fc"]), indent=2))
        A(wrap("TRIGGER    : %s" % e["trigger"], indent=2))
        A(wrap("PREDICTION : %s" % e["prediction"], indent=2))
        A(wrap("TESTS      : %s" % e["tests"], indent=2))
        A(wrap("SEVERITY   : %s%s" % (
            e["severity"],
            "  (open cell)" if e["severity"] == "NONE" else ""), indent=2))
        A(wrap("CURATED    : %s" % ("YES (sharpened here)" if e["curated"]
                                    else "no (verbatim in source round)"),
               indent=2))
        A(wrap("SOURCES    : %s" % e["sources"], indent=2))
        A(wrap("STATUS     : open", indent=2))
        A("")

    # ---------------- Section 3: quantification ----------------
    A(bar)
    A("SECTION 3 -- QUANTIFICATION")
    A(bar)
    A("")
    sev_counts = {}
    cur_counts = {"curated": 0, "verbatim": 0}
    for e in LEDGER:
        sev_counts[e["severity"]] = sev_counts.get(e["severity"], 0) + 1
        cur_counts["curated" if e["curated"] else "verbatim"] += 1
    A("  Ledger size: %d entries" % len(LEDGER))
    A("  Severity distribution:")
    for sev in ("HEADLINE", "DETAIL", "CALIBRATION", "NONE"):
        n = sev_counts.get(sev, 0)
        A("    %-12s %3d  (%4.1f%%)" % (sev, n, 100.0 * n / len(LEDGER)))
    A("  Curation: %d sharpened here (CURATED), %d verbatim from source "
      "rounds" % (cur_counts["curated"], cur_counts["verbatim"]))
    A("")
    A("  Expected-information table per find class")
    A("  (mechanical: breadth x severity; weights HEADLINE=3, DETAIL=2,")
    A("   CALIBRATION=1, NONE(open cell)=2):")
    A("")
    fc_score = {}
    fc_entries = {}
    for e in LEDGER:
        for fc in e["fc"]:
            fc_score[fc] = fc_score.get(fc, 0) + SEV_WEIGHT[e["severity"]]
            fc_entries.setdefault(fc, []).append(e["id"])
    A("  rank  class   weighted  n-entries  entries adjudicated")
    A("  " + "-" * 72)
    ranked = sorted(fc_score.items(), key=lambda kv: (-kv[1], kv[0]))
    for i, (fc, sc) in enumerate(ranked, 1):
        ids = fc_entries[fc]
        chunks = [",".join(ids[j:j + 8]) for j in range(0, len(ids), 8)]
        A("  %2d.   %-6s  %6d     %5d     %s" % (i, fc, sc, len(ids), chunks[0]))
        for ch in chunks[1:]:
            A(" " * 37 + ch)
    A("")
    A(wrap("CURATED TOP-5 SINGLE MOST INFORMATIVE FUTURE FINDS. The "
           "mechanical table scores breadth; a single find's value also "
           "depends on the severity ceiling it can resolve and on whether "
           "any other find class could substitute. Re-weighting for depth "
           "(stated rationale per pick):"))
    A("")
    for i, (fc, why) in enumerate(CURATED_TOP5, 1):
        A(wrap("%d. %s -- %s" % (i, fc, FIND_CLASSES[fc]), indent=2))
        A(wrap(why, indent=5))
        A("")

    # ---------------- Section 4: the affiliation non-prediction ----------------
    A(bar)
    A("SECTION 4 -- THE AFFILIATION NON-PREDICTION, STATED PLAINLY (P35)")
    A(bar)
    A("")
    A(wrap("The program predicts NOTHING about what language Linear A "
           "writes. After the R410-R417 audit the affiliation posterior is "
           "prior-dominated and bounded [0.05, 0.30] (R415/R491); nothing "
           "in the descriptive program moves it. The one forward commitment "
           "is negative and procedural: NO new reading proposed via "
           "external comparanda will pass the established within-corpus "
           "null protocol (r508/r517 7-gate bar: strict correspondence "
           "match + secure signs + length >= 3 + per-comparand strict null "
           "< 0.01 + pooled strict null < 0.05 + E[chance strict hits] < 1) "
           "-- because the corpus is name-dominated, short-token matches "
           "are at chance (26% loose / 5% strict for 2-syllable forms, "
           "r519), and the readable residue is exhausted (r553/r559). A "
           "pass would require evidence of a different KIND -- "
           "realistically a bilingual or digraphic find. If one arrives "
           "and a reading passes, that is the single most consequential "
           "event the ledger can record: it reopens affiliation beyond the "
           "bound and triggers a full audit-grade review BEFORE any "
           "interpretation is built on it."))
    A("")

    # ---------------- Section 5: design note ----------------
    A(bar)
    A("SECTION 5 -- DESIGN NOTE: THE UPDATE PROTOCOL FOR FUTURE CURATORS")
    A(bar)
    A("")
    for head, body in DESIGN_NOTE:
        A("  " + head)
        A(wrap(body, indent=4))
        A("")

    # ---------------- bottom line ----------------
    A(bar)
    A("BOTTOM LINE")
    A(bar)
    A("")
    nH = sev_counts.get("HEADLINE", 0)
    nD = sev_counts.get("DETAIL", 0)
    nC = sev_counts.get("CALIBRATION", 0)
    nN = sev_counts.get("NONE", 0)
    A(wrap("The program's implicit pre-registration is now explicit: %d "
           "numbered predictions about future finds (%d HEADLINE-grade, %d "
           "DETAIL, %d CALIBRATION, %d registered open cell), each with a "
           "trigger, a committed outcome, the claim it tests, its source "
           "rounds, and a severity grade; %d entries were sharpened here "
           "(CURATED), %d are verbatim source-round discriminators. The "
           "most informative single futures: a new non-HT tablet archive "
           "(16 entries fire), a bilingual/protocol-passing reading (the "
           "only key to READ coverage and the affiliation bound), a "
           "securely MM-stamped chancery tablet (decides partition-ancient), "
           "new HT tablets (14 entries), and a mixed Khania deposit "
           "(parallel-systems). The affiliation slot is a non-prediction "
           "with a stated pass bar. The ledger is append-only and ships "
           "with its update protocol: when entries fire, they are "
           "adjudicated with the pre-registered instruments and REPORTED "
           "-- the R410 lesson, made procedural. FIREWALL intact: outcomes "
           "of tests only; no reading, no affiliation, asserted nowhere."
           % (len(LEDGER), nH, nD, nC, nN,
              cur_counts["curated"], cur_counts["verbatim"])))
    A("")
    A(bar)
    A("END OF R563 RESULTS")
    A(bar)

    with open(OUT_PATH, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    print("written:", OUT_PATH)
    print("entries:", len(LEDGER), "| severity:", sev_counts)


if __name__ == "__main__":
    main()
