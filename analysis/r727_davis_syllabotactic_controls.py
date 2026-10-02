"""
R727 -- DAVIS 2024's SYLLABOTACTIC TEST AGAINST KNOWN ANSWERS: A SHARED-SCRIPT, DIFFERENT-LANGUAGE CONTROL, A
DEGREE-PRESERVING NULL AND A CALIBRATION (two of the controls R651 listed as missing)
================================================================================================================

Why. Davis (2024; B. Davis, 'Investigations into the Language(s) Behind Cretan Hieroglyphic and Linear A', in M.
Civitillo, S. Ferrara and T. Meissner (eds), Cretan Hieroglyphic, CUP, ch. 8, pp. 165-190, DOI 10.1017/9781009490122.010,
open access CC BY-NC-ND 4.0) argues that Cretan Hieroglyphic (CH) and Linear A (LA) encode the same language. In a
target text and a benchmark text he takes the SET of unique word-internal adjacent pairs formed solely by 21 CH /
Linear B / Linear A homomorph trios (Table 8.2; ordered pairs, self-pairs allowed). The score is the number of target
pairs whose homomorph pair is in the benchmark set; the null rearranges the signs by uniformly random permutations;
z >= 2 is read as "same language" (which for him includes very closely related languages, dialects and chronological
stages of one language, pp. 180-181, 189-190), z < 2 as "different languages" (pp. 167-168). CH against LA (Younger's
corpus) scores 32 of 60 against 18.94 +- 4.49 (z 2.91). His control experiment treats Cypriot Syllabic as undeciphered
(p. 166 n. 7): Cypriot (Greek) against Linear B (Greek) gives z 2.27, against Linear A z -0.42. In his main experiment
CH against Linear B gives z 1.76. He points to an illustration involving Linear A and Linear B in Davis 2018: 374-6
(p. 165 n. 4); R727 measures his criterion on that pair at the size and against the benchmark of his CH test. R651
recomputed the printed numbers and listed the controls the argument lacks; R727 runs two of them.
  - Shared script, different language. Specificity has to be shown on the instrument the claim uses (21 signs, Table
    8.4, a 60-pair target). Cypriot against Linear A is one draw on a different, 10-sign instrument, and Cypriot descends
    from Linear A only through Cypro-Minoan. Linear B writes Greek in a script taken over from Linear A: it is the
    cleanest available case of Davis's own premise that homomorphs are homophones (p. 165 n. 5), and by his own
    conclusion (p. 183) its language is not Linear A's. That is the configuration CH and LA are in: related scripts,
    language unknown. If his criterion fires on Linear B texts against his Linear A benchmark, it cannot tell a shared
    language from a shared script lineage. If it fires because Linear B inherited Linear A's spelling, the criterion
    responds to a spelling tradition, which CH and LA may also share, so that reply does not rescue the CH->LA
    inference. Premise: Linear A does not write Greek (the scholarly consensus, and Davis p. 183); verdict A is
    conditional on it.
  - Degree. Frequent signs pair with frequent signs in any syllabary. The uniform null breaks that alignment, so two
    scripts whose homomorphs have correlated sign frequencies and positions beat it without sharing any pair preference.
Relation to the frozen plan. docs/CRETAN_HIEROGLYPHIC_NEXT_TESTS.md section 2 and R670 call for a degree-preserving
REMAPPING null with object/site/material holdouts (evidence queue item davis_ch_la_pairs). With 21 signs, bijections that
keep each sign's exact numbers of right and left partners are essentially the identity, so a remapping null needs bins
chosen in advance. R727 runs the exact conditional version instead: the benchmark's pair table is rewired with every
sign's partner counts kept and the scholarly mapping fixed (DEGREE_PRESERVING_BENCHMARK_NULL). It also reports a
degree-binned remapping null for Davis's own comparisons. The holdouts cannot be scored, because Davis's tables carry no
per-pair object, site or material metadata. The pair identities R670 lacked are now decoded locally; their freeze is
DAVIS_FINGERPRINT.

Licensing boundary (the chapter is open access under CC BY-NC-ND 4.0, as stated on its Cambridge Core page;
linearb.xyz has no licence). In the repository: the 21 + 10 sign correspondences of
Tables 8.2/8.1 (facts, attributed), Davis's published statistics, and counts and statistics computed here. Local only:
the PDF, the decoded pair tables (8.3-8.10, 8.18, 8.19) and every linearb.xyz word form.

Inputs (all pinned and checked before any parsing; the run stops on a mismatch).
  Davis's tables: decoded from the PDF (DAVIS_PDF_SHA256) by a local decoder (DAVIS_DECODER_SHA256, kept with the PDF
    as lina_r727_davis_decode.py; both checked when present), env LINA_DAVIS_TABLES. Validated before this design was fixed: the decoded Tables 8.3/8.4/8.5 and
    8.6-8.8 reproduce his Tables 8.18, 8.19, 8.9 and 8.10 exactly, and his four nulls reproduce (exact moments; all 10!
    permutations for the Cypriot tests; 1e6/1e7 Monte Carlo; the JSON's 'validation' and 'reproduction' blocks). The
    pair lists used are fingerprinted (DAVIS_FINGERPRINT).
  Linear B: linearb.xyz @ 84e0b00 LinearBInscriptions.js and lexicon.js (local research copy; env LINA_LINEARB_JS),
    read with tools/lineara_js_to_json.extract_map, duplicate_policy 'last'. Reading rule "preserved signs": only '\\n'
    breaks a line ('\\r' is ignored); square brackets are tracked per line, and a line whose first bracket token is ']'
    starts inside a restoration; tokens inside [ ] are restorations and are dropped; broken-word fragments keep their
    internal pairs; erased words (inside double brackets; the state carries across lines) and half-bracketed words (the
    state resets at each line) count as preserved; pairs never cross a bracket, a word boundary or an illegible sign;
    *79 = ZU, *85 = AU, *48 = NWA, *76 = RA2, *0NN = *NN. A word is complete if it is not a fragment, has no illegible
    sign, is not erased or half-bracketed and has no bracket token beside it. The site class (KN, PY, OTHER) comes from
    the label prefix. Scouted: 217 pairs among the 21 signs, all inside Davis's Table 8.3 (219).
  Linear A: data/corpus_current/linear_a_current.json (R710; must match its manifest). Reading rule "pair by pair"
    (Davis's evident rule): an adjacent pair of two of the 21 signs inside one transliterated word counts unless a lacuna
    (glyph U+1076B, '[?]', ']' or '[') lies between them; a sign read with '?' is dropped and breaks its pairs (Davis
    ignored uncertain readings, n. 17); tokens whose glyph lacunae cannot be aligned are dropped; a record whose token
    and glyph lists are out of step is skipped. Labels: RA2 = 'RA₂', *86 = '*86'; '*28B' is not I. Scouted: 144 pairs,
    136 shared with Davis's Table 8.4 (140).
  Linear B names: data/external/zolden/lb_name_slots.tsv and lb2_name_slots.tsv, plus lexicon.js entries whose
    translation matches \\bname (personal, place, divine and month names).
  Davis's published statistics are cross-checked against data/cross_script/davis_2024_syllabotactic_results.tsv.

Targets. A target follows Davis's Cypriot rule (n. 17: documents concatenated, words in order, pairs left to right,
  stopping at the 60th unique pair even inside a word), except that the documents come in a seeded random order instead
  of catalogue order, so that the criterion's rate over many such texts can be measured. Python random, string seeds
  'R727/<tag>/<draw>' with tags A_ALL (targets shared by A_LB_to_LA and A_LB_to_LA_repo), A_NONAME, A_COMPLETE, A_PY,
  A_KN, A10, REV (both REV arms), PC_KN, PC_PY, PC_LA, C1_LA_LA and C2_LB_LA. Every requested draw must reach 60 pairs,
  or the run stops. The draws of an arm are overlapping cuts of one corpus, not independent texts: every rate below
  describes that corpus under its reading rule, the spread of draws omits the variation between corpora, and no
  binomial interval over draws is quoted.

Davis's null, two extensions. On Davis's own comparisons every sign is present in the target. A 60-pair Linear B target
  typically uses fewer, and Davis dropped signs that form no pair in the target (p. 169 n. 10). Every draw is scored both
  ways: z_21 permutes all n signs; z_present permutes only the signs present in the target, with the benchmark
  restricted to them (Davis's practice; the stricter of the two here, because the signs a Linear B target lacks are rare
  in Linear A). Both use the
  EXACT mean and SD over all permutations: mean = D_t*D_b/(n(n-1)) + S_t*S_b/n, with D and S the distinct-sign and
  self pairs of target and benchmark; the variance comes from the equality pattern of every couple of target pairs.
  Davis's criterion fires if z >= 2.
Degree-preserving benchmark null. K random n x n 0/1 tables with the benchmark's row and column totals, in which every
  sign also keeps its own self-pair status. They are drawn from the real benchmark by STEPS_PER_EDGE x (number of
  off-diagonal pairs) attempts, half of them off-diagonal checkerboard swaps that never create or remove a self-pair,
  half directed 3-cycle reversals (needed for connectedness of tables with a fixed diagonal; Rao, Jana & Bandyopadhyay
  1996). The scholarly mapping is held fixed. The target's self-pairs meet the benchmark's fixed diagonal, so their
  hits are the same in every table and are held fixed: the degree null tests the distinct-sign pairs only. (Placing
  self-pairs uniformly, as Davis's null does, would bring back the frequency alignment this null removes, since every
  text's self-pairs sit on its most frequent signs.) z_deg = (obs_off - mean) / SD over the K tables and p_deg =
  (#{tables whose distinct-sign score >= obs_off} + 1) / (K + 1), where obs_off is the observed distinct-sign score.
  Self-pair hits are reported beside it with Davis's expectation S_t*S_b/n. Beyond degree means z_deg >= 2, Davis's own
  bar. STEPS_PER_EDGE = 100 is about three times the point at which the densest tables (8.3, linearb.xyz, 8.7) reach
  equilibrium; any residual start-table bias makes the test conservative.

Parameters. D_A = 1000 draws per Stage-A arm; D_PC = 500 per Linear B positive control; D_PC_LA = 200; S_SYN = 400
  synthetic target/benchmark pairs per Stage-C arm. K_DEG = 10000 tables per fixed benchmark, shared by every draw scored
  against it; K_SMALL = 2000 per PC_LA_halves draw; K_SYN = 1000 per synthetic benchmark; STEPS_PER_EDGE = 100. N_MC = 1,000,000
  Monte Carlo permutations for the p of Davis's four comparisons and for the binned remapping null. numpy seeds are
  SEED plus the fixed offsets in the code. Verdict A depends only on Python's random and exact arithmetic; every z_deg,
  p_deg and verdict B depends on numpy's Generator (version recorded).

Computed before registration: Stage 0 (Davis's four comparisons under his uniform null, exact moments); input counts and
  agreement with Davis's tables for the same script; the composition of unscored targets (signs present, share of name
  forms); engine checks on synthetic tables; target-free diagnostics of the degree null on the real benchmarks. NOT
  computed: any degree-preserving or binned result for a real target against a real benchmark (Davis's four comparisons
  included), and any score of a Linear A or Linear B target against any benchmark.

STAGE 0 -- fidelity. From his own tables, Davis's four comparisons reproduce 32/40/52/30, his means and SDs
  (|difference| < 0.05) and his z to two decimals (2.91, 1.76, 2.27, -0.42), and so do his subset Tables 8.18, 8.19,
  8.9 and 8.10 and the committed TSV. Otherwise the run stops.

STAGE A -- PRIMARY: Davis's criterion on a known different language in the same script family.
  A_LB_to_LA: D_A Linear B targets from all documents against Davis's own Linear A benchmark (Table 8.4).
  A_NONAME_to_LA: the same from complete words that are not listed names. Most Linear B names are at Knossos, and Davis
    flags them as Minoan (p. 182); unglossed Minoan words and loanwords may remain.
  Positive controls (same language, disjoint text): PC_KN_to_PY and PC_PY_to_KN, D_PC Knossos targets against the Pylos
    benchmark and the reverse; PC_LA_halves, D_PC_LA Linear A targets against the pairs of all other Linear A documents.
  A_COMPLETE_to_LA: the same from complete words, names kept (NONAME's matched comparator: it separates the names from
    the fragments).
  FPR_present and FPR_21 = share of draws with z_present >= 2 and with z_21 >= 2. PC_21 = the lower of the two Linear B
  controls' z_21 fire rates; 1 - PC_21 is reported as the rate at which Davis's other half ('z < 2 means different
  languages') misjudges same-language text.
  VERDICT A, in this order: FAILS_SHARED_SCRIPT_CONTROL if FPR_present >= 0.50 in both A_LB_to_LA and A_NONAME_to_LA;
    FAILS_ONLY_WITH_NAMES if FPR_present >= 0.50 in A_LB_to_LA and in A_COMPLETE_to_LA (but not in A_NONAME_to_LA);
    HOLDS_SHARED_SCRIPT_CONTROL if FPR_21 <= 0.05 in A_LB_to_LA and PC_21 >= 0.80; UNPOWERED if FPR_21 <= 0.05 but
    PC_21 < 0.80; UNRELIABLE otherwise.
  QUALIFIER A: q = share of draws with z_present >= Stage 0's exact CH->LA z, in A_LB_to_LA and in A_NONAME_to_LA.
    CH_LA_ABOVE_LINEAR_B_REFERENCE if q <= 0.01 in both (a within-corpus quantile, hence the strict cut);
    CH_LA_WITHIN_LINEAR_B_RANGE if q >= 0.25 in either; CH_LA_INTERMEDIATE otherwise. The z_21 version is printed too.
  Reported only, never changing a verdict (a disagreement among them is reported as such): A_PY_to_LA and A_KN_to_LA
    (site-restricted targets; they address the Knossos share of the corpus, not the share of names);
    A_LB_to_LA_repo (the A_LB_to_LA targets against the repository's Linear A benchmark); A10_LB_to_LA (Linear B targets
    on the ten Table 8.1 signs against Table 8.8, the benchmark of Davis's Cypriot->LA test: both texts are Greek, so a
    difference between them is script lineage); REV_LA_to_LB and REV_LA_to_LB_xyz (D_A Linear A targets against Table
    8.3 and against linearb.xyz's 217 pairs: the analogue of his CH->LB test). All as fire rates and z quantiles.

STAGE B -- the degree-preserving benchmark null.
  Applied to Davis's four comparisons and to every draw above. Power = the lowest share of draws with z_deg >= 2 among
  PC_KN_to_PY, PC_PY_to_KN and PC_LA_halves (measured within one script, it upper-bounds the power for CH->LA).
  q_deg = share of draws with z_deg >= z_deg(CH->LA), in A_LB_to_LA and in A_NONAME_to_LA. FPR_deg = share of A_LB_to_LA
  draws with z_deg >= 2.
  VERDICT B (for CH->LA, Davis's Tables 8.5 and 8.4), in this order: DEGREE_NULL_MISCALIBRATED if the rate of z_deg >= 2
    exceeds 0.10 in C1 or C2; DEGREE_NULL_UNPOWERED if power < 0.80; NOT_BEYOND_SIGN_DEGREE if z_deg(CH->LA) < 2;
    BEYOND_DEGREE_NOT_LANGUAGE_SPECIFIC if FPR_deg >= 0.50 or q_deg >= 0.25 in either arm;
    BEYOND_DEGREE_AND_BEYOND_LINEAR_B if q_deg <= 0.01 in both arms and FPR_deg <= 0.10 (q_deg is a within-corpus
    quantile; in synthetic checks a 0.05 cut called equal sharing 'beyond Linear B' in 9-15% of worlds);
    BEYOND_DEGREE_SPECIFICITY_UNRESOLVED otherwise.
  QUALIFIER B: if z_deg(CS->LB) < 2, 'the degree null also misses Davis's cross-script same-language control' (the label
    is unchanged).
  Reported: the same null with the TARGET's pair table rewired instead (diagonal fixed, real benchmark), and a
  degree-binned remapping null (permutations within tertiles of the benchmark's total degree), for Davis's four
  comparisons.

STAGE C -- calibration on texts with no pair structure.
  Unigram models: run lengths (maximal runs of two or more of the 21 signs inside a word) and the sign frequencies within
  those runs, from the Linear A reading (and from linearb.xyz's for C2); signs are drawn independently. C1_LA_LA: S_SYN
  pairs of independent texts from the Linear A model, the target cut at 60 unique pairs and the benchmark at 140 (the
  size of Table 8.4). C2_LB_LA: the target from the Linear B model, the benchmark from the Linear A model. Reported: the
  rates of z_present >= 2 and z_21 >= 2 (how often Davis's criterion fires on texts that share sign frequencies and
  nothing else) and of z_deg >= 2 (the degree null's size, which gates verdict B).
  QUALIFIER C (only when FPR_present(A_LB_to_LA) >= 0.50): FREQUENCY_ALIGNMENT_SUFFICES if C2's rate of z_present >= 2
  is at least FPR_present(A_LB_to_LA) - 0.10: sign frequencies alone then account for the Linear B result.

Reading, fixed now (printed with each verdict): see READING below.

Firewall. R727 tests an instrument against known answers. It names no value, no language and no affiliation.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import itertools
import json
import math
import os
import platform
import random
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
LA_CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
LA_MANIFEST = ROOT / "data" / "corpus_current" / "manifest.json"
NAME_INDEXES = (ROOT / "data" / "external" / "zolden" / "lb_name_slots.tsv",
                ROOT / "data" / "external" / "zolden" / "lb2_name_slots.tsv")
JS_TOOL = ROOT / "tools" / "lineara_js_to_json.py"
DAVIS_TSV = ROOT / "data" / "cross_script" / "davis_2024_syllabotactic_results.tsv"
LOCAL = ROOT / "data" / "intake" / "local"
DAVIS_TABLES = Path(os.environ.get("LINA_DAVIS_TABLES", LOCAL / "davis_2024" / "davis_2024_tables.json"))
DAVIS_PDF = DAVIS_TABLES.with_name("davis_2024_ch8_cretan_hieroglyphic.pdf")
DAVIS_DECODER = DAVIS_TABLES.with_name("lina_r727_davis_decode.py")
LB_JS = Path(os.environ.get("LINA_LINEARB_JS", LOCAL / "linearb_xyz" / "LinearBInscriptions.js"))
LB_LEXJS = LB_JS.with_name("lexicon.js")
OUT_DIR = ROOT / "reports" / "r727"
OUT_JSON = OUT_DIR / "davis_syllabotactic_controls.json"
OUT_DRAWS = OUT_DIR / "davis_syllabotactic_controls_draws.json"
OUT_RESULTS = ROOT / "analysis" / "r727_davis_syllabotactic_controls_results.txt"

PINS_LF = {"data/corpus_current/linear_a_current.json": "7ad438c9bd208758b3e146cad9652dffc8f7d306db6d71704691f364cdcb3fdc",
           "data/external/zolden/lb_name_slots.tsv": "7292aa9065bff433fa01660974f1c32bee10b4acbde92b61b42d1b67e6a44391",
           "data/external/zolden/lb2_name_slots.tsv": "047dffdb7c95a2907e71b24909c055fc3cb07773ea0029a33d573aefee528279",
           "tools/lineara_js_to_json.py": "45f783078b311895e945ccf8b2e56ef326c93bb5961f88daefb169301f7ed0ab",
           "data/cross_script/davis_2024_syllabotactic_results.tsv":
               "2e6ef324acfd40ccf90f1a68dfeeda25f77a96556fb1bac0f21b1df30eb68f08"}
LB_JS_SHA256 = "5c19300f81cffb3b83b5c79b6a7b8f565b8e895ae3365f293cccac58990a6119"
LB_LEXJS_SHA256 = "35f7f940c8f85de3ced3f10bff84c60767da829bd20b565cb860152ca5e262fd"
DAVIS_FINGERPRINT = "0fd3530363f323cf5696015fb51e9284523c70678e5dac07b0633ef102b4ec66"
DAVIS_PDF_SHA256 = "32f765a4f7b2efcbb2cc6e8a8cfc8913da0bd5dd03d5deb4ce70fec195a41f27"
DAVIS_DECODER_SHA256 = "790d976f2e596293934b279da1ea7bd70518ae9f093d28d3451b5809a6ef7042"

# Davis Table 8.2 (p. 169), in his order: CHIC number, AB number, conventional value. Table 8.1 (p. 168): AB and value.
TRIOS21 = (("042", "AB08", "A"), ("094", "AB38", "E"), ("008", "AB28", "I"), ("038", "AB57", "JA"),
           ("007", "AB73", "MI"), ("012", "AB23", "MU"), ("052", "AB24", "NE"), ("095", "AB60", "RA"),
           ("031", "AB27", "RE"), ("010", "AB53", "RI"), ("070", "AB02", "RO"), ("092", "AB26", "RU"),
           ("019", "AB31", "SA"), ("025", "AB04", "TE"), ("049", "AB37", "TI"), ("041", "AB54", "WA"),
           ("005", "AB79", "ZU"), ("017", "AB85", "AU"), ("006", "AB48", "NWA"), ("069", "AB76", "RA2"),
           ("040", "AB86", "*86"))
TRIOS10 = (("AB08", "A"), ("AB60", "RA"), ("AB06", "NA"), ("AB03", "PA"), ("AB11", "PO"), ("AB31", "SA"),
           ("AB09", "SE"), ("AB01", "DA"), ("AB37", "TI"), ("AB05", "TO"))
N = len(TRIOS21)
IDX21 = {t[2]: i for i, t in enumerate(TRIOS21)}
IDX10 = {t[1]: i for i, t in enumerate(TRIOS10)}
LB_ALIAS = {"*79": "ZU", "*85": "AU", "*48": "NWA", "*76": "RA2"}
LACUNA = "\U0001076B"
# key: (target table, benchmark table, n signs, score, mean, SD, z) as printed (Tables 8.14, 8.16, 8.21, 8.23)
DAVIS_PUBLISHED = {"CS_LB": ("8.6", "8.7", 10, 52, 47.422, 2.013, 2.27), "CS_LA": ("8.6", "8.8", 10, 30, 31.239, 2.967, -0.42),
                   "CH_LB": ("8.5", "8.3", 21, 40, 29.531, 5.941, 1.76), "CH_LA": ("8.5", "8.4", 21, 32, 18.944, 4.489, 2.91)}
TSV_ROWS = {"CS_LB": "Cypriot_Syllabic_vs_Linear_B", "CS_LA": "Cypriot_Syllabic_vs_Linear_A",
            "CH_LB": "Cretan_Hieroglyphic_vs_Linear_B", "CH_LA": "Cretan_Hieroglyphic_vs_Linear_A"}

TARGET_PAIRS = 60
SYN_BENCH_PAIRS = 140
D_A, D_PC, D_PC_LA, S_SYN = 1000, 500, 200, 400
K_DEG, K_SMALL, K_SYN = 10000, 2000, 1000
STEPS_PER_EDGE = 100
N_MC = 1_000_000
SEED = 727
FIRE_Z = 2.0

READING = {
    "FAILS_SHARED_SCRIPT_CONTROL": "Davis's z >= 2 criterion fires on a known different language in the same script "
        "family, with the names removed as well. His CH->LA result does not separate a shared language from a shared "
        "script lineage, and his Hypothesis 2 is unsupported by this statistic (not refuted).",
    "FAILS_ONLY_WITH_NAMES": "The criterion fires on Linear B text and on its complete words, but not once the names "
        "are removed: it responds to the names, the part Davis himself flags as Minoan. Names cross language "
        "boundaries (Minoan names stand in Greek Linear B texts), so a shared onomasticon does not show a shared "
        "language, and the CH->LA inference is unsupported in the same way.",
    "HOLDS_SHARED_SCRIPT_CONTROL": "The criterion passes this control. No language identity follows from it (R651's "
        "maximum claim; the Cretan Hieroglyphic programme's promotion ceiling).",
    "UNPOWERED": "The control does not decide: the same-language controls do not fire reliably.",
    "UNRELIABLE": "The control does not decide: the criterion's rate on the known different language is neither low "
        "enough under z_21 nor high enough under z_present (with and without the names).",
    "CH_LA_ABOVE_LINEAR_B_REFERENCE": "CH->LA exceeds 99% of 60-pair Greek-in-Linear-B samples against the same "
        "benchmark (a within-corpus comparison).",
    "CH_LA_WITHIN_LINEAR_B_RANGE": "CH->LA is within the range of Greek-in-Linear-B texts against the same benchmark.",
    "CH_LA_INTERMEDIATE": "CH->LA sits in the upper part of the Greek-in-Linear-B range.",
    "DEGREE_NULL_MISCALIBRATED": "No conclusion from Stage B: the degree null rejects too often on texts with no pair "
        "structure.",
    "DEGREE_NULL_UNPOWERED": "No conclusion from Stage B: the degree null misses same-language text.",
    "NOT_BEYOND_SIGN_DEGREE": "R651's 'non-random transfer' is downgraded to 'not distinguishable from sign degree'. "
        "With verdict A failing, this statistic gives no language evidence. With verdict A holding, the degree-level "
        "similarity separates Linear B from Linear A and may itself be language-specific, so verdict B alone does not "
        "weaken Hypothesis 2. With verdict A undecided, verdict B alone gives no language evidence.",
    "BEYOND_DEGREE_AND_BEYOND_LINEAR_B": "CH and LA share pair preferences beyond sign degree, above 99% of 60-pair "
        "Greek-in-Linear-B samples against the same benchmark (a within-corpus comparison): R651's maximum claim stands "
        "and Hypothesis 2 gains support from this statistic. In synthetic checks the degree null is 0.1-0.3 SD liberal "
        "for texts that share a sign-frequency profile, so a z_deg just above 2 is weak evidence.",
    "BEYOND_DEGREE_NOT_LANGUAGE_SPECIFIC": "CH and LA share pair preferences beyond sign degree, but of a kind Linear B "
        "also shares with Linear A.",
    "BEYOND_DEGREE_SPECIFICITY_UNRESOLVED": "CH and LA share pair preferences beyond sign degree; whether more than "
        "Linear B does is unresolved. The degree null is slightly liberal for frequency-aligned texts, so a z_deg just "
        "above 2 is weak evidence.",
    "FREQUENCY_ALIGNMENT_SUFFICES": "Sign frequencies alone, with no pair structure, account for the Linear B result.",
    "DEGREE_NULL_MISSES_DAVIS_CROSS_SCRIPT_CONTROL": "The degree null also misses Davis's cross-script same-language "
        "control (Cypriot against Linear B).",
}


# ------------------------------------------------------------------------------------------------------- inputs --
def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sha256_lf(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check_pins() -> dict:
    for rel, want in PINS_LF.items():
        if sha256_lf(ROOT / rel) != want:
            raise SystemExit(f"{rel}: sha256 (LF) differs from the registered pin")
    manifest = json.loads(LA_MANIFEST.read_text(encoding="utf-8"))
    if sha256(LA_CURRENT) != manifest["outputs"]["linear_a_current.json"]:
        raise SystemExit("linear_a_current.json does not match its R710 manifest")
    for path, want, env in ((LB_JS, LB_JS_SHA256, "LINA_LINEARB_JS"), (LB_LEXJS, LB_LEXJS_SHA256, "LINA_LINEARB_JS"),
                            (DAVIS_TABLES, None, "LINA_DAVIS_TABLES")):
        if not path.exists():
            raise SystemExit(f"local input not found: {path} (set {env})")
        if want is not None and sha256(path) != want:
            raise SystemExit(f"{path.name}: sha256 differs from the registered pin")
    present = {}
    for label, path, want in (("davis_pdf", DAVIS_PDF, DAVIS_PDF_SHA256), ("davis_decoder", DAVIS_DECODER, DAVIS_DECODER_SHA256)):
        if path.exists() and sha256(path) != want:
            raise SystemExit(f"{path.name}: sha256 differs from the registered pin")
        present[label] = want if path.exists() else "not present"
    return {"repository_lf": dict(PINS_LF), "LinearBInscriptions.js": LB_JS_SHA256, "lexicon.js": LB_LEXJS_SHA256,
            "davis_pairs_fingerprint": DAVIS_FINGERPRINT} | present


def davis_fingerprint(tables: dict) -> str:
    canon = {k: [list(p) for p in tables[k]["pairs_ab"]] for k in ("8.3", "8.4", "8.5", "8.6", "8.7", "8.8")}
    return hashlib.sha256(json.dumps(canon, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def load_davis() -> dict:
    d = json.loads(DAVIS_TABLES.read_text(encoding="utf-8"))
    if [(t["chic"], t["ab"]) for t in d["trios_21"]] != [(t[0], t[1]) for t in TRIOS21]:
        raise SystemExit("Davis tables: Table 8.2 trios differ from TRIOS21")
    if [t["ab"] for t in d["trios_10"]] != [t[0] for t in TRIOS10]:
        raise SystemExit("Davis tables: Table 8.1 trios differ from TRIOS10")
    fp = davis_fingerprint(d["tables"])
    if fp != DAVIS_FINGERPRINT:
        raise SystemExit(f"Davis tables: fingerprint {fp} differs from the registered pin")
    pairs = {}
    for k in ("8.3", "8.4", "8.5", "8.6", "8.7", "8.8", "8.9", "8.10", "8.18", "8.19"):
        signs = [t[1] for t in TRIOS21] if k in ("8.3", "8.4", "8.5", "8.18", "8.19") else [t[0] for t in TRIOS10]
        ix = {ab: i for i, ab in enumerate(signs)}
        pairs[k] = [(ix[a], ix[b]) for a, b in d["tables"][k]["pairs_ab"]]
    return pairs


def la_word(t: str, g: str):
    """Labels of one Linear A token (None for a sign read with '?' and inserted at every damaged gap), 'UNALIGNED' for
    a damaged token whose glyph lacunae cannot be aligned, None for a token without a hyphen."""
    if "-" not in t:
        return None
    units, unit_bad, gaps = [], [], set()
    for p in t.split("-"):
        if p == "[?]":
            gaps.add(len(units))
            continue
        pre, post = p.startswith("]"), p.endswith("[")
        lab = p[1:] if pre else p
        lab = lab[:-1] if post else lab
        if pre:
            gaps.add(len(units))
        units.append(lab)
        unit_bad.append("?" in lab or "[" in lab or "]" in lab)
        if post:
            gaps.add(len(units))
    glyphs = [c for c in g if c not in "\n "]
    if sum(1 for c in glyphs if c != LACUNA) == len(units):
        k = 0
        for c in glyphs:
            if c == LACUNA:
                gaps.add(k)
            else:
                k += 1
    elif LACUNA in g:
        return "UNALIGNED"
    for k, bad in enumerate(unit_bad):
        if bad:
            gaps |= {k, k + 1}
    seq = []
    for k, lab in enumerate(units):
        if k and k in gaps:
            seq.append(None)
        seq.append(None if unit_bad[k] else lab.replace("₂", "2").replace("₃", "3"))
    return seq


def la_documents() -> tuple[list, dict]:
    corpus = json.loads(LA_CURRENT.read_text(encoding="utf-8"))
    docs, census = [], Counter()
    for rid in sorted(corpus):
        rec = corpus[rid]
        tw, gw = rec.get("transliteratedWords") or [], rec.get("words") or []
        words = []
        if len(tw) != len(gw):
            census["records with token and glyph lists out of step (skipped)"] += 1
        else:
            for t, g in zip(tw, gw):
                seq = la_word(t, g)
                if seq is None:
                    continue
                if seq == "UNALIGNED":
                    census["damaged tokens whose lacunae cannot be aligned (dropped)"] += 1
                    continue
                census["words"] += 1
                words.append(seq)
        docs.append(words)
    census["records"] = len(docs)
    return docs, dict(census)


def lb_canon(piece: str):
    p = piece.strip().lower().replace("₂", "2").replace("₃", "3")
    m = re.fullmatch(r"\*0*(\d+)", p)
    if m:
        u = "*" + m.group(1)
    elif re.fullmatch(r"[a-z]{1,3}[0-9]?", p):
        u = p.upper()
    else:
        return None
    return LB_ALIAS.get(u, u)


def lb_site(key: str, rec: dict) -> str:
    m = re.match(r"^([A-Z]+)\b", rec.get("label", ""))
    prefix = m.group(1) if m else re.match(r"^[A-Za-z]+", key).group(0).upper()
    return prefix if prefix in ("KN", "PY") else "OTHER"


def lb_record_words(rec: dict) -> list:
    """(labels, complete, form) for every preserved hyphenated token of one linearb.xyz record."""
    toks = [t for t in (rec.get("transliteratedWords") or []) if isinstance(t, str)]
    lines, cur = [], []
    for t in toks:
        if t == "\n":
            lines.append(cur)
            cur = []
        elif t != "\r":
            cur.append(t)
    lines.append(cur)
    out, erased = [], False
    for line in lines:
        brs = [t for t in line if t in ("[", "]")]
        inside = bool(brs) and brs[0] == "]"
        half = False
        for i, t in enumerate(line):
            if t in ("[", "]"):
                inside = t == "["
                continue
            if t in ("⟦", "⟧"):
                erased = t == "⟦"
                continue
            if t in ("⌞", "⌟"):
                half = t == "⌞"
                continue
            if "-" not in t or inside:
                continue
            pieces = t.split("-")
            labels = [lb_canon(p) for p in pieces]
            prev_t = line[i - 1] if i > 0 else None
            next_t = line[i + 1] if i + 1 < len(line) else None
            complete = not (t.startswith("-") or t.endswith("-") or any(p and lb_canon(p) is None for p in pieces)
                            or prev_t in ("[", "]") or next_t in ("[", "]") or erased or half)
            out.append((labels, complete, t.lower()))
    return out


def lb_documents() -> tuple[list, dict]:
    tool = _load_module("r727_js_tool", JS_TOOL)
    ins = tool.extract_map(LB_JS.read_bytes().decode("utf-8"), "inscriptions", duplicate_policy="last")
    docs = [(lb_site(key, rec), lb_record_words(rec)) for key, rec in ins.items()]
    census = {"records": len(docs), "records by site class": dict(Counter(s for s, _ in docs)),
              "preserved hyphenated tokens": sum(len(w) for _, w in docs)}
    return docs, census


def lb_names() -> set:
    names = set()
    for path in NAME_INDEXES:
        with open(path, encoding="utf-8", newline="") as fh:
            col = fh.readline().rstrip("\r\n").split("\t").index("word")
            names |= {line.rstrip("\r\n").split("\t")[col].strip().lower() for line in fh if line.strip()}
    tool = _load_module("r727_js_tool_lex", JS_TOOL)
    lex = tool.extract_map(LB_LEXJS.read_bytes().decode("utf-8"), "lexicon", duplicate_policy="last")
    for v in lex.values():
        tr = (v.get("transcription") or "").strip().lower()
        if tr and re.search(r"\bname", v.get("translation") or "", re.I):
            names.add(tr)
    return names


def indexed(words, index: dict) -> list:
    return [[index.get(x) if x else None for x in w] for w in words]


# ------------------------------------------------------------------------------------------------------- engine --
def pairs_of(docs) -> set:
    out = set()
    for words in docs:
        for w in words:
            for a, b in zip(w, w[1:]):
                if a is not None and b is not None:
                    out.add((a, b))
    return out


def cut_target(doc_words, limit: int = TARGET_PAIRS):
    """(unique pairs in order of first appearance, documents used) at the limit-th unique pair, or (pairs, None)."""
    seen, order = set(), []
    for d, words in enumerate(doc_words, start=1):
        for w in words:
            for a, b in zip(w, w[1:]):
                if a is None or b is None or (a, b) in seen:
                    continue
                seen.add((a, b))
                order.append((a, b))
                if len(order) == limit:
                    return order, d
    return order, None


def _kdist_table() -> np.ndarray:
    out = np.zeros(64, np.int64)
    links = ((5, 0, 1), (4, 2, 3), (3, 0, 2), (2, 0, 3), (1, 1, 2), (0, 1, 3))
    for s in range(64):
        parent = list(range(4))

        def find(x):
            while parent[x] != x:
                x = parent[x]
            return x
        for bit, x, y in links:
            if s >> bit & 1:
                parent[find(x)] = find(y)
        out[s] = len({find(x) for x in range(4)})
    return out


KDIST = _kdist_table()


def _patterns(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """6-bit equality pattern of every ordered couple of pairs ((a_i, b_i), (a_j, b_j))."""
    return (((a == b)[:, None].astype(np.int64) << 5) | ((a == b)[None, :].astype(np.int64) << 4)
            | ((a[:, None] == a[None, :]).astype(np.int64) << 3) | ((a[:, None] == b[None, :]).astype(np.int64) << 2)
            | ((b[:, None] == a[None, :]).astype(np.int64) << 1) | (b[:, None] == b[None, :]).astype(np.int64))


class Benchmark:
    """A benchmark pair set with what the exact moments of Davis's null need."""

    def __init__(self, pairs, n: int):
        self.pairs = sorted(set(pairs))
        self.n = n
        self.B = np.zeros((n, n), bool)
        for a, b in self.pairs:
            self.B[a, b] = True
        e = np.array([p[0] for p in self.pairs], np.int64)
        f = np.array([p[1] for p in self.pairs], np.int64)
        self.s = int((e == f).sum())
        self.d = len(self.pairs) - self.s
        self.cnt = np.bincount(_patterns(e, f).ravel(), minlength=64).astype(float)
        self.falling = np.array([float(math.perm(n, k)) for k in range(5)])

    def moments(self, target) -> tuple[float, float]:
        a = np.array([p[0] for p in target], np.int64)
        b = np.array([p[1] for p in target], np.int64)
        s_t = int((a == b).sum())
        mean = (len(target) - s_t) * self.d / (self.n * (self.n - 1)) + s_t * self.s / self.n
        bits = _patterns(a, b)
        es2 = float((self.cnt[bits] / self.falling[KDIST[bits]]).sum())
        return mean, max(es2 - mean * mean, 0.0)

    def score(self, target) -> int:
        return int(sum(self.B[a, b] for a, b in target))


def davis_z(target, bench: Benchmark) -> float:
    m, v = bench.moments(target)
    if v <= 1e-9:
        raise SystemExit("degenerate Davis null (zero variance)")
    return (bench.score(target) - m) / v ** 0.5


def present_z(target, bench: Benchmark) -> tuple[float, int]:
    present = sorted({s for p in target for s in p})
    ix = {s: k for k, s in enumerate(present)}
    sub = Benchmark([(ix[a], ix[b]) for a, b in bench.pairs if a in ix and b in ix], len(present))
    return davis_z([(ix[a], ix[b]) for a, b in target], sub), len(present)


def fixed_diag_tables(pairs, k: int, seed: int, n: int) -> np.ndarray:
    """k random n x n 0/1 tables with the row and column totals AND the diagonal of `pairs`: off-diagonal checkerboard
    swaps that never touch the diagonal, and directed 3-cycle reversals."""
    rng = np.random.default_rng(seed)
    base = np.array(sorted(set(pairs)), dtype=np.int64)
    off = base[base[:, 0] != base[:, 1]]
    m = len(off)
    A = np.zeros((k, n, n), bool)
    A[:, base[:, 0], base[:, 1]] = True
    E = np.repeat(off[None, :, :], k, axis=0)
    IDX = np.full((k, n, n), -1, np.int64)
    IDX[:, off[:, 0], off[:, 1]] = np.arange(m)[None, :]
    g = np.arange(k)
    for _ in range(STEPS_PER_EDGE * m):
        kind = rng.random(k) < 0.5
        i = rng.integers(0, m, k)
        p, q = E[g, i, 0], E[g, i, 1]
        j = rng.integers(0, m, k)
        r, s = E[g, j, 0], E[g, j, 1]
        ok = kind & (p != r) & (q != s) & (p != s) & (r != q) & ~A[g, p, s] & ~A[g, r, q]
        if ok.any():
            gg, pp, qq, rr, ss, ii, jj = g[ok], p[ok], q[ok], r[ok], s[ok], i[ok], j[ok]
            A[gg, pp, qq] = False
            A[gg, rr, ss] = False
            A[gg, pp, ss] = True
            A[gg, rr, qq] = True
            IDX[gg, pp, qq] = -1
            IDX[gg, rr, ss] = -1
            IDX[gg, pp, ss] = ii
            IDX[gg, rr, qq] = jj
            E[gg, ii, 1] = ss
            E[gg, jj, 1] = qq
        t = rng.integers(0, n, k)
        ok3 = (~kind) & (t != p) & (t != q) & A[g, q, t] & A[g, t, p] & ~A[g, q, p] & ~A[g, t, q] & ~A[g, p, t]
        if ok3.any():
            gg, pp, qq, tt = g[ok3], p[ok3], q[ok3], t[ok3]
            e1, e2, e3 = IDX[gg, pp, qq], IDX[gg, qq, tt], IDX[gg, tt, pp]
            A[gg, pp, qq] = False
            A[gg, qq, tt] = False
            A[gg, tt, pp] = False
            A[gg, qq, pp] = True
            A[gg, tt, qq] = True
            A[gg, pp, tt] = True
            IDX[gg, pp, qq] = -1
            IDX[gg, qq, tt] = -1
            IDX[gg, tt, pp] = -1
            IDX[gg, qq, pp] = e1
            IDX[gg, tt, qq] = e2
            IDX[gg, pp, tt] = e3
            E[gg, e1, 0], E[gg, e1, 1] = qq, pp
            E[gg, e2, 0], E[gg, e2, 1] = tt, qq
            E[gg, e3, 0], E[gg, e3, 1] = pp, tt
    return A


def off_stats(obs_off: int, off_scores: np.ndarray) -> dict:
    """Degree-null statistics of the distinct-sign score (self-pair hits are held fixed with the diagonal)."""
    k = len(off_scores)
    mean, sd = float(off_scores.mean()), float(off_scores.std(ddof=1))
    if sd <= 0:
        raise SystemExit("degenerate degree null (zero variance)")
    return {"z_deg": (obs_off - mean) / sd, "p_deg": (int((off_scores >= obs_off).sum()) + 1) / (k + 1),
            "deg_mean": mean, "deg_sd": sd}


def degree_stats(target, bench: Benchmark, tables: np.ndarray) -> dict:
    off = [(a, b) for a, b in target if a != b]
    xs = np.array([p[0] for p in off], np.int64)
    ys = np.array([p[1] for p in off], np.int64)
    obs_off = int(bench.B[xs, ys].sum())
    out = off_stats(obs_off, tables[:, xs, ys].sum(axis=1))
    out.update({"obs_off": obs_off, "self_hits": bench.score(target) - obs_off,
                "self_hits_davis_mean": (len(target) - len(off)) * bench.s / bench.n})
    return out


def score_draw(target, bench: Benchmark, tables: np.ndarray) -> dict:
    zp, n_present = present_z(target, bench)
    out = {"obs": bench.score(target), "z21": davis_z(target, bench), "zp": zp, "n_present": n_present,
           "n_self": sum(a == b for a, b in target)}
    out.update(degree_stats(target, bench, tables))
    return out


# -------------------------------------------------------------------------------------------------------- arms --
def run_arm(tag: str, pool: list, n_draws: int, benches: dict) -> tuple[dict, dict]:
    """Draw n_draws targets from pool (per-document word lists) and score each against every benchmark."""
    rows = {lab: [] for lab in benches}
    used = []
    for d in range(n_draws):
        order = list(range(len(pool)))
        random.Random(f"R727/{tag}/{d}").shuffle(order)
        target, n_used = cut_target([pool[i] for i in order])
        if n_used is None:
            raise SystemExit(f"{tag}: draw {d} did not reach {TARGET_PAIRS} pairs")
        used.append(n_used)
        for lab, (bench, tables) in benches.items():
            rows[lab].append(score_draw(target, bench, tables))
    return {"requested": n_draws, "documents_used": quantiles(used)}, rows


def quantiles(xs) -> dict | None:
    xs = sorted(xs)
    if not xs:
        return None
    q = lambda f: xs[min(len(xs) - 1, int(round(f * (len(xs) - 1))))]  # noqa: E731
    return {"min": xs[0], "p05": q(0.05), "p25": q(0.25), "median": q(0.5), "p75": q(0.75), "p95": q(0.95),
            "max": xs[-1], "mean": statistics.fmean(xs)}


def rate(rows: list, key: str, thr: float = FIRE_Z) -> float:
    return sum(r[key] >= thr for r in rows) / len(rows)


def summarise(rows: list) -> dict:
    return {"draws": len(rows), "fire_present": rate(rows, "zp"), "fire_21": rate(rows, "z21"),
            "deg_fire": rate(rows, "z_deg"), "deg_p05": sum(r["p_deg"] < 0.05 for r in rows) / len(rows),
            "zp": quantiles([r["zp"] for r in rows]), "z21": quantiles([r["z21"] for r in rows]),
            "z_deg": quantiles([r["z_deg"] for r in rows]), "obs": quantiles([r["obs"] for r in rows]),
            "n_present": quantiles([r["n_present"] for r in rows])}


def unigram_model(docs) -> tuple[list, list, list]:
    runs, freq = [], Counter()
    for words in docs:
        for w in words:
            run = []
            for x in list(w) + [None]:
                if x is None:
                    if len(run) >= 2:
                        runs.append(len(run))
                        freq.update(run)
                    run = []
                else:
                    run.append(x)
    signs = sorted(freq)
    return runs, signs, [freq[s] for s in signs]


def synthetic_pairs(model, limit: int, rng: random.Random) -> list:
    runs, signs, weights = model
    seen, order = set(), []
    while len(order) < limit:
        w = rng.choices(signs, weights, k=rng.choice(runs))
        for a, b in zip(w, w[1:]):
            if (a, b) not in seen:
                seen.add((a, b))
                order.append((a, b))
                if len(order) == limit:
                    break
    return order


def binned_null(target, bench: Benchmark, seed: int) -> dict:
    """Davis's statistic under permutations that stay within tertiles of the benchmark's total degree."""
    deg = bench.B.sum(axis=0) + bench.B.sum(axis=1)
    order = sorted(range(bench.n), key=lambda i: (-int(deg[i]), i))
    bins = np.array_split(np.array(order, np.int64), 3)
    rng = np.random.default_rng(seed)
    xs = np.array([p[0] for p in target], np.int64)
    ys = np.array([p[1] for p in target], np.int64)
    obs, done, s1, s2, ge = bench.score(target), 0, 0.0, 0.0, 0
    while done < N_MC:
        k = min(100000, N_MC - done)
        perm = np.tile(np.arange(bench.n, dtype=np.int64), (k, 1))
        for b in bins:
            perm[:, b] = rng.permuted(np.tile(b, (k, 1)), axis=1)
        sc = bench.B[perm[:, xs], perm[:, ys]].sum(axis=1).astype(float)
        s1, s2, ge, done = s1 + sc.sum(), s2 + (sc * sc).sum(), ge + int((sc >= obs).sum()), done + k
    mean = s1 / N_MC
    sd = ((s2 - N_MC * mean * mean) / (N_MC - 1)) ** 0.5
    return {"mean": mean, "sd": sd, "z": (obs - mean) / sd, "p": ge / N_MC, "bins": [b.tolist() for b in bins]}


def perm_p(target, bench: Benchmark, seed: int) -> float:
    rng = np.random.default_rng(seed)
    xs = np.array([p[0] for p in target], np.int64)
    ys = np.array([p[1] for p in target], np.int64)
    obs, ge, done = bench.score(target), 0, 0
    while done < N_MC:
        k = min(100000, N_MC - done)
        perms = rng.permuted(np.tile(np.arange(bench.n, dtype=np.int64), (k, 1)), axis=1)
        ge += int((bench.B[perms[:, xs], perms[:, ys]].sum(axis=1) >= obs).sum())
        done += k
    return ge / N_MC


# ------------------------------------------------------------------------------------------------------ verdicts --
def verdict_a(fpr_p_all: float, fpr_p_noname: float, fpr_p_complete: float, fpr_21_all: float, pc_21: float) -> str:
    if fpr_p_all >= 0.50 and fpr_p_noname >= 0.50:
        return "FAILS_SHARED_SCRIPT_CONTROL"
    if fpr_p_all >= 0.50 and fpr_p_complete >= 0.50:
        return "FAILS_ONLY_WITH_NAMES"
    if fpr_21_all <= 0.05:
        return "HOLDS_SHARED_SCRIPT_CONTROL" if pc_21 >= 0.80 else "UNPOWERED"
    return "UNRELIABLE"


def qualifier_a(q_all: float, q_noname: float) -> str:
    if q_all <= 0.01 and q_noname <= 0.01:
        return "CH_LA_ABOVE_LINEAR_B_REFERENCE"
    if q_all >= 0.25 or q_noname >= 0.25:
        return "CH_LA_WITHIN_LINEAR_B_RANGE"
    return "CH_LA_INTERMEDIATE"


def verdict_b(c_rates: list, power: float, zdeg_ch_la: float, qdeg_all: float, qdeg_noname: float,
              fpr_deg: float) -> str:
    if max(c_rates) > 0.10:
        return "DEGREE_NULL_MISCALIBRATED"
    if power < 0.80:
        return "DEGREE_NULL_UNPOWERED"
    if zdeg_ch_la < FIRE_Z:
        return "NOT_BEYOND_SIGN_DEGREE"
    if fpr_deg >= 0.50 or qdeg_all >= 0.25 or qdeg_noname >= 0.25:
        return "BEYOND_DEGREE_NOT_LANGUAGE_SPECIFIC"
    if qdeg_all <= 0.01 and qdeg_noname <= 0.01 and fpr_deg <= 0.10:
        return "BEYOND_DEGREE_AND_BEYOND_LINEAR_B"
    return "BEYOND_DEGREE_SPECIFICITY_UNRESOLVED"


# ---------------------------------------------------------------------------------------------------------- main --
def stage0(davis: dict) -> dict:
    out = {}
    with open(DAVIS_TSV, encoding="utf-8", newline="") as fh:
        header = fh.readline().rstrip("\r\n").split("\t")
        tsv = {r["comparison"]: r for r in (dict(zip(header, ln.rstrip("\r\n").split("\t"))) for ln in fh if ln.strip())}
    for key, (t, b, n, score, mean, sd, z) in DAVIS_PUBLISHED.items():
        bench = Benchmark(davis[b], n)
        m, v = bench.moments(davis[t])
        obs = bench.score(davis[t])
        zz = (obs - m) / v ** 0.5
        row = tsv[TSV_ROWS[key]]
        tsv_ok = (int(row["observed"]) == score and float(row["null_mean"]) == mean and float(row["null_sd"]) == sd
                  and float(row["published_z"]) == z)
        out[key] = {"score": obs, "exact_mean": m, "exact_sd": v ** 0.5, "z": zz, "benchmark_pairs": len(davis[b]),
                    "ok": bool(obs == score and abs(m - mean) < 0.05 and abs(v ** 0.5 - sd) < 0.05
                               and round(zz, 2) == z and tsv_ok)}
    for sub, (t, b) in {"8.18": ("8.5", "8.3"), "8.19": ("8.5", "8.4"), "8.9": ("8.6", "8.7"),
                        "8.10": ("8.6", "8.8")}.items():
        bs = set(davis[b])
        out[f"table_{sub}_recomputed"] = [p for p in davis[t] if p in bs] == davis[sub]
    out["all_ok"] = all(v["ok"] if isinstance(v, dict) else v for v in out.values())
    return out


def self_test() -> dict:
    """Engine checks on synthetic input only: exact moments against full enumeration; the fixed-diagonal tables keep
    row and column totals and the diagonal, and move."""
    rng = random.Random(1)
    worst = 0.0
    for case in range(10):
        n = 6
        bench = Benchmark({(rng.randrange(n), rng.randrange(n)) for _ in range(14)}, n)
        target = list({(rng.randrange(n), rng.randrange(n)) for _ in range(9)})
        m, v = bench.moments(target)
        sc = [int(sum(bool(bench.B[pm[a], pm[b]]) for a, b in target)) for pm in itertools.permutations(range(n))]
        worst = float(max(worst, abs(m - statistics.fmean(sc)), abs(v - statistics.pvariance(sc))))
    bench = Benchmark({(rng.randrange(N), rng.randrange(N)) for _ in range(150)}, N)
    g = fixed_diag_tables(bench.pairs, 50, 6, N)
    return {"moments_vs_enumeration_max_abs_error": worst, "moments_ok": bool(worst < 1e-9),
            "tables_keep_totals": bool((g.sum(axis=2) == bench.B.sum(axis=1)).all()
                                       and (g.sum(axis=1) == bench.B.sum(axis=0)).all()),
            "tables_keep_diagonal": bool((g[:, np.arange(N), np.arange(N)] == np.diag(bench.B)).all()),
            "tables_move": float((g != bench.B[None]).any(axis=(1, 2)).mean())}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true", help="pins, fidelity, input counts and engine self-test only")
    args = ap.parse_args()
    pins = check_pins()
    davis = load_davis()
    la_docs, la_census = la_documents()
    lb_docs, lb_census = lb_documents()
    names = lb_names()

    la21 = [indexed(words, IDX21) for words in la_docs]
    lb21 = {"ALL": [indexed([w for w, _, _ in words], IDX21) for _, words in lb_docs],
            "COMPLETE": [indexed([w for w, c, _ in words if c], IDX21) for _, words in lb_docs],
            "NONAME": [indexed([w for w, c, f in words if c and f not in names], IDX21) for _, words in lb_docs],
            "PY": [indexed([w for w, _, _ in words], IDX21) for s, words in lb_docs if s == "PY"],
            "KN": [indexed([w for w, _, _ in words], IDX21) for s, words in lb_docs if s == "KN"]}
    lb10 = [indexed([w for w, _, _ in words], IDX10) for _, words in lb_docs]
    la_repo, lb_xyz = pairs_of(la21), pairs_of(lb21["ALL"])
    py, kn = pairs_of(lb21["PY"]), pairs_of(lb21["KN"])
    d84, d83 = set(davis["8.4"]), set(davis["8.3"])
    sizes = {"benchmarks": {"davis_8.4": len(d84), "davis_8.3": len(d83), "davis_8.8": len(davis["8.8"]),
                            "davis_8.7": len(davis["8.7"]), "repo_LA": len(la_repo), "xyz_LB": len(lb_xyz),
                            "PY": len(py), "KN": len(kn)},
             "targets": {"davis_8.5": len(davis["8.5"]), "davis_8.6": len(davis["8.6"])},
             "repo_LA_vs_8.4": {"shared": len(la_repo & d84), "only_repo": len(la_repo - d84),
                                "only_davis": len(d84 - la_repo)},
             "xyz_LB_vs_8.3": {"shared": len(lb_xyz & d83), "only_xyz": len(lb_xyz - d83), "only_davis": len(d83 - lb_xyz)},
             "name_forms": len(names),
             "pairs_available": {k: len(pairs_of(v)) for k, v in lb21.items()} | {"LB_10_signs": len(pairs_of(lb10))}}
    s0 = stage0(davis)
    report = {"round": "R727", "local_inputs": pins, "census": {"linear_a": la_census, "linear_b": lb_census},
              "sizes": sizes, "stage0": s0,
              "parameters": {"TARGET_PAIRS": TARGET_PAIRS, "SYN_BENCH_PAIRS": SYN_BENCH_PAIRS, "D_A": D_A, "D_PC": D_PC,
                             "D_PC_LA": D_PC_LA, "S_SYN": S_SYN, "K_DEG": K_DEG, "K_SMALL": K_SMALL, "K_SYN": K_SYN,
                             "STEPS_PER_EDGE": STEPS_PER_EDGE, "N_MC": N_MC, "SEED": SEED, "FIRE_Z": FIRE_Z,
                             "python": platform.python_version(), "numpy": np.__version__}}
    if args.smoke:
        report["self_test"] = self_test()
        reach = {}
        for k, pool in list(lb21.items()) + [("LB_10_signs", lb10), ("LA", la21)]:
            hit = 0
            for d in range(50):
                order = list(range(len(pool)))
                random.Random(f"smoke/{k}/{d}").shuffle(order)
                hit += cut_target([pool[i] for i in order])[1] is not None
            reach[k] = hit
        report["smoke_unscored_targets_reaching_60_of_50"] = reach
        print(json.dumps(report, indent=1, ensure_ascii=False))
        return
    if not s0["all_ok"]:
        raise SystemExit(f"Stage 0 failed: {s0}")

    bm = {"8.4": Benchmark(davis["8.4"], N), "8.3": Benchmark(davis["8.3"], N), "repo": Benchmark(la_repo, N),
          "xyz": Benchmark(lb_xyz, N), "PY": Benchmark(py, N), "KN": Benchmark(kn, N),
          "8.8": Benchmark(davis["8.8"], 10), "8.7": Benchmark(davis["8.7"], 10)}
    tables = {k: fixed_diag_tables(b.pairs, K_DEG, SEED + off, b.n) for off, (k, b) in enumerate(bm.items(), start=1)}
    retained = {k: float((t & bm[k].B[None]).sum(axis=(1, 2)).mean() / len(bm[k].pairs)) for k, t in tables.items()}
    b84, b83, b88, b87 = bm["8.4"], bm["8.3"], bm["8.8"], bm["8.7"]
    b_repo, b_xyz, b_py, b_kn = bm["repo"], bm["xyz"], bm["PY"], bm["KN"]

    arms, rows = {}, {}
    plan = (("A_ALL", lb21["ALL"], D_A, {"A_LB_to_LA": (b84, tables["8.4"]), "A_LB_to_LA_repo": (b_repo, tables["repo"])}),
            ("A_NONAME", lb21["NONAME"], D_A, {"A_NONAME_to_LA": (b84, tables["8.4"])}),
            ("A_COMPLETE", lb21["COMPLETE"], D_A, {"A_COMPLETE_to_LA": (b84, tables["8.4"])}),
            ("A_PY", lb21["PY"], D_A, {"A_PY_to_LA": (b84, tables["8.4"])}),
            ("A_KN", lb21["KN"], D_A, {"A_KN_to_LA": (b84, tables["8.4"])}),
            ("A10", lb10, D_A, {"A10_LB_to_LA": (b88, tables["8.8"])}),
            ("REV", la21, D_A, {"REV_LA_to_LB": (b83, tables["8.3"]), "REV_LA_to_LB_xyz": (b_xyz, tables["xyz"])}),
            ("PC_KN", lb21["KN"], D_PC, {"PC_KN_to_PY": (b_py, tables["PY"])}),
            ("PC_PY", lb21["PY"], D_PC, {"PC_PY_to_KN": (b_kn, tables["KN"])}))
    for tag, pool, n_draws, benches in plan:
        meta, r = run_arm(tag, pool, n_draws, benches)
        for lab in benches:
            arms[lab] = meta
        rows.update(r)
    pc_la, used = [], []
    for d in range(D_PC_LA):
        order = list(range(len(la21)))
        random.Random(f"R727/PC_LA/{d}").shuffle(order)
        target, n_used = cut_target([la21[i] for i in order])
        if n_used is None:
            raise SystemExit(f"PC_LA: draw {d} did not reach {TARGET_PAIRS} pairs")
        bench = Benchmark(pairs_of(la21[i] for i in order[n_used:]), N)
        pc_la.append(score_draw(target, bench, fixed_diag_tables(bench.pairs, K_SMALL, SEED + 1000 + d, N)))
        used.append(n_used)
    arms["PC_LA_halves"] = {"requested": D_PC_LA, "documents_used": quantiles(used)}
    rows["PC_LA_halves"] = pc_la

    davis_rows = {}
    for off, (key, (t, b, n, *_)) in enumerate(DAVIS_PUBLISHED.items()):
        bench = {"8.4": b84, "8.3": b83, "8.8": b88, "8.7": b87}[b]
        target = davis[t]
        ev = {"obs": bench.score(target), "z": davis_z(target, bench), "p": perm_p(target, bench, SEED + 20 + off)}
        ev.update(degree_stats(target, bench, tables[b]))
        tt = fixed_diag_tables(target, K_DEG, SEED + 30 + off, n)
        sc = (tt & (bench.B & ~np.eye(n, dtype=bool))[None]).sum(axis=(1, 2))
        tr = off_stats(ev["obs_off"], sc)
        ev.update({f"target_rewired_{k}": v for k, v in tr.items()})
        ev["binned"] = binned_null(target, bench, SEED + 40 + off)
        davis_rows[key] = ev

    syn = {}
    la_model, lb_model = unigram_model(la21), unigram_model(lb21["ALL"])
    for ti, (tag, tmodel) in enumerate((("C1_LA_LA", la_model), ("C2_LB_LA", lb_model))):
        out = []
        for s in range(S_SYN):
            rng = random.Random(f"R727/{tag}/{s}")
            target = synthetic_pairs(tmodel, TARGET_PAIRS, rng)
            bench = Benchmark(synthetic_pairs(la_model, SYN_BENCH_PAIRS, rng), N)
            out.append(score_draw(target, bench, fixed_diag_tables(bench.pairs, K_SYN, SEED + 5000 + 1000 * ti + s, N)))
        syn[tag] = out

    report.update(derive(rows, syn, davis_rows, s0))
    report.update({"arms": arms, "degree_null_retained_share": retained, "davis_comparisons": davis_rows})
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    columns = {k: {c: [r[c] for r in v] for c in v[0]} for k, v in list(rows.items()) + list(syn.items())}
    OUT_DRAWS.write_text(json.dumps(columns, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text(render(report), encoding="utf-8", newline="\n")
    print(render(report))


def derive(rows: dict, syn: dict, davis_rows: dict, s0: dict) -> dict:
    """Summaries, rates, verdicts and qualifiers, from the per-draw rows alone."""
    summ = {k: summarise(v) for k, v in rows.items()}
    stage_c = {k: summarise(v) for k, v in syn.items()}
    ch_z, ch_zdeg = s0["CH_LA"]["z"], davis_rows["CH_LA"]["z_deg"]
    q = {k: {"q_present": rate(rows[k], "zp", ch_z), "q_21": rate(rows[k], "z21", ch_z),
             "q_deg": rate(rows[k], "z_deg", ch_zdeg)} for k in ("A_LB_to_LA", "A_NONAME_to_LA")}
    pc_21 = min(summ["PC_KN_to_PY"]["fire_21"], summ["PC_PY_to_KN"]["fire_21"])
    power = min(summ[k]["deg_fire"] for k in ("PC_KN_to_PY", "PC_PY_to_KN", "PC_LA_halves"))
    rates = {"FPR_present_all": summ["A_LB_to_LA"]["fire_present"], "FPR_present_noname": summ["A_NONAME_to_LA"]["fire_present"],
             "FPR_present_complete": summ["A_COMPLETE_to_LA"]["fire_present"], "FPR_21_all": summ["A_LB_to_LA"]["fire_21"],
             "PC_21": pc_21, "PC_misjudged_as_different_21": 1 - pc_21, "power_deg": power,
             "FPR_deg": summ["A_LB_to_LA"]["deg_fire"], "C1_deg_fire": stage_c["C1_LA_LA"]["deg_fire"],
             "C2_deg_fire": stage_c["C2_LB_LA"]["deg_fire"], "C2_fire_present": stage_c["C2_LB_LA"]["fire_present"]}
    va = verdict_a(rates["FPR_present_all"], rates["FPR_present_noname"], rates["FPR_present_complete"],
                   rates["FPR_21_all"], pc_21)
    qa = qualifier_a(q["A_LB_to_LA"]["q_present"], q["A_NONAME_to_LA"]["q_present"])
    vb = verdict_b([rates["C1_deg_fire"], rates["C2_deg_fire"]], power, ch_zdeg, q["A_LB_to_LA"]["q_deg"],
                   q["A_NONAME_to_LA"]["q_deg"], rates["FPR_deg"])
    quals = [qa]
    if davis_rows["CS_LB"]["z_deg"] < FIRE_Z:
        quals.append("DEGREE_NULL_MISSES_DAVIS_CROSS_SCRIPT_CONTROL")
    if rates["FPR_present_all"] >= 0.50 and rates["C2_fire_present"] >= rates["FPR_present_all"] - 0.10 - 1e-9:
        quals.append("FREQUENCY_ALIGNMENT_SUFFICES")
    return {"summary": summ, "stage_c": stage_c, "q": q, "rates": rates, "verdict_A": va, "verdict_B": vb,
            "qualifiers": quals}


def render(rep: dict) -> str:
    s, d, rt, sz = rep["summary"], rep["davis_comparisons"], rep["rates"], rep["sizes"]
    f = lambda qq: f"{qq['median']:+.2f} [{qq['p05']:+.2f}, {qq['p95']:+.2f}]"  # noqa: E731
    li = rep["local_inputs"]
    lines = ["R727 -- DAVIS 2024's SYLLABOTACTIC TEST AGAINST KNOWN ANSWERS", "=" * 100,
             "FIREWALL: an instrument tested against known answers; no value, language or affiliation is named.", "",
             "0. INPUTS AND FIDELITY",
             f"  linearb.xyz @ 84e0b00 (local research copy, not committed) sha256 {li['LinearBInscriptions.js'][:16]}...;"
             f" Davis 2024 tables (local, CC BY-NC-ND) fingerprint {li['davis_pairs_fingerprint'][:16]}..., PDF "
             f"{li['davis_pdf'][:16]}...",
             "  Stage 0: " + ("Davis's four results reproduce from his own tables" if rep["stage0"]["all_ok"] else "FAILED")
             + " -- " + "; ".join(f"{k} {v['score']} vs {v['exact_mean']:.3f} +- {v['exact_sd']:.3f}, z {v['z']:+.3f}"
                                  for k, v in rep["stage0"].items() if isinstance(v, dict)),
             "  Benchmarks (unique pairs): " + ", ".join(f"{k} {v}" for k, v in sz["benchmarks"].items())
             + f"; repository LA vs 8.4 {sz['repo_LA_vs_8.4']}; linearb.xyz vs 8.3 {sz['xyz_LB_vs_8.3']}",
             "  Degree-null tables keep, on average, this share of the real benchmark's pairs: "
             + ", ".join(f"{k} {v:.2f}" for k, v in rep["degree_null_retained_share"].items()), "",
             "1. ARMS: draws; Davis fire rate (z_present >= 2 / z_21 >= 2); z_present median [5%, 95%]; degree null "
             "(z_deg >= 2 rate; z_deg median [5%, 95%])"]
    for k, v in s.items():
        lines.append(f"  {k:<18} {v['draws']:5d}  fire {v['fire_present']:.3f} / {v['fire_21']:.3f}  zp {f(v['zp'])}  "
                     f"deg {v['deg_fire']:.3f}  z_deg {f(v['z_deg'])}")
    lines += ["", "2. DAVIS's OWN COMPARISONS (his tables): observed; z and Monte Carlo p (uniform null); z_deg, p_deg "
              "(benchmark rewired); target rewired; degree-binned remapping"]
    for k, v in d.items():
        lines.append(f"  {k}: {v['obs']}  z {v['z']:+.3f} (p {v['p']:.4f})  z_deg {v['z_deg']:+.3f} (p_deg "
                     f"{v['p_deg']:.4f})  target-rewired z {v['target_rewired_z_deg']:+.3f} (p {v['target_rewired_p_deg']:.4f})"
                     f"  binned z {v['binned']['z']:+.3f} (p {v['binned']['p']:.4f})")
    lines += ["", "3. STAGE C (no pair structure): " + "; ".join(
        f"{k}: Davis fire {v['fire_present']:.3f} / {v['fire_21']:.3f}, degree-null z_deg >= 2 {v['deg_fire']:.3f}"
        for k, v in rep["stage_c"].items()), "",
        "4. COMPARISON WITH CH->LA: share of draws at or above CH->LA (z_present / z_21 / z_deg): " + "; ".join(
            f"{k} {v['q_present']:.3f} / {v['q_21']:.3f} / {v['q_deg']:.3f}" for k, v in rep["q"].items()), "",
        "5. RATES: " + ", ".join(f"{k} {v:.3f}" for k, v in rt.items()), "",
        f"VERDICT A: {rep['verdict_A']}", f"  {READING[rep['verdict_A']]}",
        f"VERDICT B: {rep['verdict_B']}", f"  {READING[rep['verdict_B']]}"]
    for qq in rep["qualifiers"]:
        lines.append(f"QUALIFIER: {qq} -- {READING[qq]}")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    main()
