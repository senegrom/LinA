"""
R709 -- READING THE PLATES: SEGMENTATION, ERASURE AND LABEL ERRATA IN THE DIGITAL BASELINE, COLLATED AGAINST GORILA
====================================================================================================================

Why. Asked whether the signs can be read from the images themselves, the programme
collated the digital baseline (data/lineara.xyz/inscriptions.json) against the
printed edition's photographs, drawings and transliterations (GORILA), against the
transcriptions from which the baseline was built (Younger's pages as mirrored by
lineara.xyz), and against the readings discussed in the 2026 conference volume
(Salgarella & Petrakis, eds., The Wor(l)ds of Linear A). R708 had found one spurious
word divider (HT 95b) and one erased face (HT 86b). This round measures how far those
two error types reach across the corpus, adds a third (sign labels that contradict
the stored glyph), and re-runs every recent round that reads the Linear A word list
on the corrected data.

Sources consulted (read for collation; NOT redistributed, NOT committed):
  GORILA I-IV (L. Godart and J.-P. Olivier, Recueil des inscriptions en lineaire A,
    Etudes cretoises 21.1-4, 1976-1982; (c) Ecole francaise d'Athenes), the PDFs
    served by lineara.xyz (sha256 below); pages cited in the tables.
  Younger's transcription pages as mirrored by lineara.xyz (commentary/*.html;
    (c) J. Younger): only counts and notation classes are recorded here.
  E. Salgarella and V. Petrakis (eds.), The Wor(l)ds of Linear A (ASASA(RAME) 1,
    AURA, 2026; CC BY-NC-ND 4.0): facts cited with page numbers.

Parts:
  A  ILLEGIBLE-SIGN SPLITS. The printed edition writes one illegible sign as a dot in
     square brackets; Younger writes '[•]', and '•' is also his word divider. The
     baseline carries such a sign as LACUNA + WORD DIVIDER + LACUNA in its raw sign
     string, and in transliteratedWords the lacunae vanish while the divider stays:
     one damaged word becomes two fragments separated by a divider (KH 11 .1
     'A-DU | ZA' for the printed A-DU-[.]-ZA). Detection (mechanical): every divider
     flanked by lacunae in parsedInscription. Corroboration: Younger's bracketed
     bullets, document by document. Verification: seven cases read on GORILA's
     pages, every notation class represented. Exposure: whether the fragments keep a
     lacuna mark in the parallel glyph field ('words'), which the programme's
     standard damage filter (R687 / R692 / R698) reads.
  B  ERASED TEXT KEPT LIVE: signs printed between erasure brackets that the baseline
     carries as ordinary text, each read on GORILA's page.
  B2 A MONOGRAM TRANSCRIBED AS SYLLABLES: HT 24a, where the baseline splits the MA+RU
     monogram (the wool sign, stored as A559 in the same tablet's last line) into the
     syllables MA-RU four times and so creates the 'words' KI-MA-RU and MA-RU-ME;
     read on GORILA's page, with HT 117a's syllabic MA-RU as the control.
  C  SIGN LABELS THAT CONTRADICT THE STORED GLYPH: every '*NNN' label whose glyph's
     Unicode name is a different Linear A sign number (mechanical).
  D  THE 2026 VOLUME: its reading divergences, each resolved against GORILA or the
     baseline's own glyph field, and its new-document facts (status only). Also the
     hidden-damage census: tokens whose damage is recorded only in the glyph field.
  E  RE-RUNS (pre-registered before any re-run was scored; a first launch was stopped
     after four rounds, all reproduced, to add part B2 -- disclosed). Overlay O1 =
     the errata: the part-B deletions, the part-B2 replacements (KI + MA+RU, MA+RU+ME),
     and for every part-A occurrence the spurious
     divider removed and its adjoining syllabic fragments marked damaged in
     transliteratedWords (they already are in the glyph field). Every round from R687
     to R707 that reads the Linear A word list and records a verdict is re-run on the
     baseline and on O1 with its own code, seeds, permutation counts and verdict rule
     (outputs redirected to a temporary directory; nothing committed is touched):
     R687 R689 R690 R692 R693 R694 R695 R696 R697 R698 R699 R701 R703 R704 R705 R706 R707.
     R705's lexicon reads transliteratedWords without the glyph-field damage check, so
     it is also run on O2 = O1 + every glyph-damaged token marked damaged (the
     programme's standard filter applied at the data level); O2 is descriptive, since
     it changes R705's design as well as its data.
     Step 1: each baseline re-run must reproduce the committed JSON (hash fields
     excepted); any mismatch -> REPRODUCTION_FAIL for the round.
     Harness: every run is a fresh interpreter under PYTHONHASHSEED=0, so a round's
     baseline and O1 runs share one string-hash order and differ only by the data;
     a round that reads another round's committed JSON (R704 reads R701's, R707
     reads R690's and R687's) reads that round's O1 result on O1. Disclosure: three
     earlier in-process launches were stopped (to add part B2; to add the result
     cache; and when R704's own assertion that its statistic reproduces R701's
     stopped the O1 run, which the dependency rule above resolves). Their partial
     rows showed R692, R693, R697 and R701 failing step 1 and no label changing;
     none of their numbers is used.
  E2 POST-HOC (written after R692 and R693 failed step 1; it does not alter the
     verdict): a hash-order audit. Each failing round is run again in fresh
     interpreters under PYTHONHASHSEED 0, 1, 2, on the baseline and on O1. If the
     baseline values move with the hash seed, the round iterates a Python set or a
     set-built dict in a random-number-consuming loop, its committed numbers are one
     draw among many, and the audit reports the spread of every mismatched value and
     whether each label holds on every draw.
Verdict rule (mechanical):
  REPRODUCTION_FAIL               any baseline re-run differs from its committed JSON;
  CORRECTED_VERDICTS_CHANGED      any round's verdict / outcome labels differ on O1;
  CORRECTED_VERDICTS_UNCHANGED    otherwise.
The baseline is not rebased: the errata are an overlay (ERASED_OVERLAY below and
reports/r709/*.tsv) for future loaders and the reading edition.

Claim ceiling. Collation facts, bookkeeping and re-runs of existing statistics. No
reading, no value, no name, no affiliation. The blind sign-reading exercise run
alongside this round calibrates a tool and is not evidence; it is not recorded here.
Standard library only; deterministic (the re-runs use their rounds' seeds).
"""
from __future__ import annotations

import collections
import contextlib
import copy
import hashlib
import html
import importlib.util
import io
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import time
import types
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod  # dataclass modules need registration before exec
    spec.loader.exec_module(mod)
    return mod


CORPUS = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
YOUNGER_DIR = ROOT / "data" / "intake" / "upstream" / "lineara_files" / "commentary"  # local mirror, gitignored
OUT_DIR = ROOT / "reports" / "r709"
OUT_JSON = OUT_DIR / "plate_collation_errata.json"
OUT_SPLITS = OUT_DIR / "illegible_sign_splits.tsv"
OUT_ERASED = OUT_DIR / "erased_text_overlay.tsv"
OUT_RERUNS = OUT_DIR / "reruns.tsv"
OUT_RESULTS = ROOT / "analysis" / "r709_plate_collation_errata_results.txt"
# Re-run outputs go to a temporary directory inside the repository (the rounds print paths relative to ROOT),
# under the gitignored data/intake/local/ tree; it is deleted when the run ends.
RERUN_TMP_PARENT = ROOT / "data" / "intake" / "local" / "r709_reruns"
DIVIDER = "\U00010101"
LACUNA = "\U0001076B"
COLLATED_ON = "2026-09-24"
SIGN_NAME_RE = re.compile(r"[A-Z]+[AEIOU][₂₃]?|[AEIOU][₂₃]?|\*\d+[A-Z]?")

RERUN_ROUNDS = [
    ("r687", "analysis/r687_grid_consistency_minimal_pairs.py"),
    ("r689", "analysis/r689_alternation_series_prediction.py"),
    ("r690", "analysis/r690_vowel_opposition_signature.py"),
    ("r692", "analysis/r692_language_typology_probes.py"),
    ("r693", "analysis/r693_onomastic_formant_transfer.py"),
    ("r694", "analysis/r694_final_restricted_marker_class.py"),
    ("r695", "analysis/r695_register_subinventory_collapsed.py"),
    ("r696", "analysis/r696_onomastic_stem_equations.py"),
    ("r697", "analysis/r697_bridge_masked_recovery.py"),
    ("r698", "analysis/r698_document_conditioned_variation.py"),
    ("r699", "analysis/r699_formant_geography.py"),
    ("r701", "analysis/r701_formant_transfer_crossfit.py"),
    ("r703", "analysis/r703_reading_leads_audit.py"),
    ("r704", "analysis/r704_onomastic_bridge_calibration.py"),
    ("r705", "analysis/r705_edge_addition_direction.py"),
    ("r706", "analysis/r706_genre_matched_typology.py"),
    ("r707", "analysis/r707_genre_matched_vowel_oppositions.py"),
]
# Rounds that read another round's committed JSON: on O1 they read that round's O1 result instead
# (R704 asserts that its observed statistic reproduces R701's and takes R701's F1/F2 p from it; R707 reproduces
# R690's strata and quotes R687's Linear A ratios).
DEPENDS = {"r704": [("R701_JSON", "r701")], "r707": [("R690_JSON", "r690"), ("R687_JSON", "r687")]}
DEPENDED_ON = {dep for deps in DEPENDS.values() for _, dep in deps}
HARNESS_VERSION = 2  # bump when the re-run semantics change, so cached rows are not reused
LABEL_KEYS = ("verdict", "outcomes", "labels", "status")
IGNORED_KEYS = ("input_hashes", "hashes")

CONSULTED = [
    {"source": "GORILA I (PDF served by lineara.xyz)", "url": "https://lineara.xyz/papers/GORILA-Vol1.pdf",
     "sha256": "89a38b7174893b47cf250d89f9b10bab556170d367653c44389dc6966c9b01e4",
     "pages": "23, 43, 59, 137, 189, 197, 281 (PDF 59, 79, 95, 173, 225, 233, 317)", "rights": "(c) Ecole francaise d'Athenes; not redistributed"},
    {"source": "GORILA II (PDF served by lineara.xyz)", "url": "https://lineara.xyz/papers/GORILA-Vol2.pdf",
     "sha256": "9df7234e5219a136ff8f4334f0efaab8371ea905435fc5fc3dafaeb4aec8443a",
     "pages": "98 (PDF 158)", "rights": "(c) Ecole francaise d'Athenes; not redistributed"},
    {"source": "GORILA III (PDF served by lineara.xyz)", "url": "https://lineara.xyz/papers/GORILA-Vol3.pdf",
     "sha256": "b64919651686168e38e0f86bb2c0db9535a8aad093d20e7adc0190d262757bae",
     "pages": "5, 9, 38-39, 104, 197 (PDF 30, 34, 63-64, 129, 222)", "rights": "(c) Ecole francaise d'Athenes; not redistributed"},
    {"source": "GORILA IV (PDF served by lineara.xyz)", "url": "https://lineara.xyz/papers/GORILA-Vol4.pdf",
     "sha256": "28f5e2fb42492e2b4fc043cb891470bf24e468c6c6df64bbe8e66115108b9ece",
     "pages": "37-38, 130-131, 168 (PDF 80-81, 173-174, 211)", "rights": "(c) Ecole francaise d'Athenes; not redistributed"},
    {"source": "Salgarella & Petrakis (eds.) 2026, The Wor(l)ds of Linear A (ASASA(RAME) 1)",
     "url": "https://epub.lib.uoa.gr/index.php/aura/article/view/2642",
     "sha256": "339a38a0d8d2b8939110b950aa773c2ce8f7ac17207afbed5417c95149efbf2b",
     "pages": "whole volume read; cited pages in the tables", "rights": "CC BY-NC-ND 4.0; facts cited, text and figures not redistributed"},
    {"source": "Younger's transcription pages (lineara.xyz mirror, commentary/*.html)",
     "url": "https://github.com/mwenge/lineara.xyz", "sha256": "",
     "pages": "every file with bracketed bullets", "rights": "(c) J. Younger; counts and notation classes only"},
]

# ----------------------------------------------------------------------------
# A. the seven illegible-sign cases read on GORILA's pages (printed page numbers)
# ----------------------------------------------------------------------------

GORILA_SPLITS = [
    {"record": "KH11", "class": "internal", "ref": "GORILA III 39 (.1; photograph and drawing 38)",
     "baseline": "A-DU | ZA",
     "printed": "one word with one illegible sign between DU and ZA (A-DU-[.]-ZA); the apparatus names a candidate "
                "for the illegible sign as possible (Davis 2026, appendix, and Younger read RE)",
     "corrected": "A-DU-[?]-ZA"},
    {"record": "PK1", "class": "internal", "ref": "GORILA I 281 (.1)", "baseline": "SI | NE-TI",
     "printed": "SI-[.]-NE-TI, one word followed by its quantity", "corrected": "SI-[?]-NE-TI"},
    {"record": "HT87", "class": "internal", "ref": "GORILA I 137 (.5)", "baseline": "A-RA | A-TU",
     "printed": "A-RA-[.]-A-TU; the apparatus allows A-RA-[.] and A-TU as two words and says the third sign is no "
                "longer identifiable",
     "corrected": "A-RA-[?]-A-TU (or A-RA-[?] | A-TU)"},
    {"record": "SIZg1", "class": "internal", "ref": "GORILA IV 168", "baseline": "A | DA-*118",
     "printed": "one four-sign word whose second sign is illegible (A-[.]-DA-*118)", "corrected": "A-[?]-DA-*118"},
    {"record": "HT31", "class": "initial", "ref": "GORILA I 59 (.1)", "baseline": "| TI-SA",
     "printed": "[.]-TI-SA, a word whose first sign is illegible", "corrected": "[?]-TI-SA"},
    {"record": "HT11a", "class": "final", "ref": "GORILA I 23 (.1)", "baseline": "A-RU-RA |",
     "printed": "A-RU-RA-[.], a word whose last sign is illegible; the apparatus offers candidates", "corrected": "A-RU-RA-[?]"},
    {"record": "HT95b", "class": "isolated", "ref": "GORILA I 155 (R708 C1)", "baseline": "lacuna | lacuna",
     "printed": "one hardly legible sign on a line of its own, without a quantity", "corrected": "[?]"},
]

# ----------------------------------------------------------------------------
# B. erased text kept live: (index, expected token) pairs to delete; read on GORILA's pages
# ----------------------------------------------------------------------------

ERASED_OVERLAY = {
    "HT115a": {"delete": [(9, "*301-U-RA"), (26, "RI-SU-MA"), (28, "SU"), (29, "2"), (30, "¹⁄₅")],
               "ref": "GORILA I 189 (.2, .6, .7; '.1-9 Palimpseste')",
               "printed": "*301-U-RA (.2), RI-SU-MA with vestiges (.6) and SU 2 with a fraction and vestiges (.7) are printed "
                          "between erasure brackets on a palimpsest face"},
    "ARKH1b": {"delete": [(11, "NA"), (12, "8")], "ref": "GORILA III 5 (.4)",
               "printed": "NA 8 is printed between erasure brackets"},
    "ARKH3a": {"delete": [(14, "*317"), (15, "2")], "ref": "GORILA III 9 (.3)",
               "printed": "the first *317 2 is printed between erasure brackets (the second, later on the face, is live)"},
    "ZA21b": {"delete": [(12, "ME")], "ref": "GORILA III 197 (.7)", "printed": "ME is printed between erasure brackets"},
    "HT86b": {"delete": [(0, "A-KA-RU"), (1, DIVIDER), (2, "\n"), (3, "KU-NI-SU"), (4, "GRA+K+L"), (5, "20"), (6, "\n"),
                         (7, "SA-RU"), (8, "20"), (9, "\n"), (10, "DI-DE")],
              "ref": "GORILA I 134-135 (R708 C2)",
              "printed": "the whole face is an erased first draft of HT 86a's opening ('texte actuel sur premier palimpseste')"},
    "ZAWc2": {"delete": [(0, "A-TI-KA-A-DU-KO-MI"), (1, "\n"), (2, "A-TI-KA-A-DU-KO-MI")],
              "ref": "GORILA II 98; Anastasiadou in Salgarella & Petrakis 2026, 37-41",
              "printed": "one inscription in two lines, printed once, with its last sign between erasure brackets ([[MI]]); "
                         "the baseline carries it twice and keeps MI as a live sign. Anastasiadou (autopsy, after Perna "
                         "1994) reads that sign as the numeral 2 and calls any word division arbitrary. Under either "
                         "reading MI is not a live syllabogram and the word boundaries are undecided, so the text leaves "
                         "the clean word lists"},
}

# ----------------------------------------------------------------------------
# B2. a monogram transcribed as syllables: (index, expected token, expected glyph, [(new token, new glyph), ...])
# ----------------------------------------------------------------------------

_KI, _MA, _RU, _ME = "\U00010638", "\U00010641", "\U00010618", "\U0001060B"
LOGOGRAM_OVERLAY = {
    "HT24a": {"replace": [(1, "KI-MA-RU", _KI + _MA + _RU + LACUNA, [("KI", _KI), ("MA+RU", _MA + _RU + LACUNA)]),
                          (5, "MA-RU-ME", _MA + _RU + _ME, [("MA+RU+ME", _MA + _RU + _ME)]),
                          (11, "MA-RU-ME", _MA + _RU + _ME, [("MA+RU+ME", _MA + _RU + _ME)]),
                          (16, "MA-RU-ME", _MA + _RU + _ME + LACUNA, [("MA+RU+ME", _MA + _RU + _ME + LACUNA)])],
              "ref": "GORILA I 43 (.1-.5 and apparatus); control: HT 117a .3, GORILA I 197",
              "printed": "all five lines give the MA+RU monogram as one sign in the commodity column (the sign the "
                         "transcription itself stores as A559, labelled *560, in .5), with KI written after it in .1 "
                         "(apparatus: 'inscrit apres') and ME beside it in .2-.4; the transcription splits the same sign "
                         "into the syllables MA-RU four times (KI-MA-RU, MA-RU-ME x3). The textile chapter of the 2026 "
                         "volume (pp. 122, 131, after Del Freo 2020) reads HT 24a the same way. Control: HT 117a .3 prints "
                         "MA-RU as two separate syllabograms followed by 1 in a list of names, so that MA-RU stays a word"},
}

# ----------------------------------------------------------------------------
# D. the 2026 volume: divergences and new-document facts (pages of the volume)
# ----------------------------------------------------------------------------

VOLUME_DIVERGENCES = [
    {"record": "KH11", "claim": "Davis (appendix) reads A-DU-RE-ZA where the baseline has A-DU | ZA",
     "resolution": "part A: GORILA III 39 prints A-DU-[.]-ZA; the divider is the illegible-sign artefact", "status": "RESOLVED_ERRATUM"},
    {"record": "PKZa12", "claim": "Davis reads U-NA-RU-KA-NA-JA-SI (NA under dots); the baseline's transliteration has U-NA-RU-KA-JA-SI",
     "resolution": "GORILA IV 38 prints KA[ ]JA-SI with traces after KA 'not incompatible' with NA; the baseline's glyph field "
                   "keeps the lacunae, so the damage filter already excludes the word; transliteration-only readers see a clean "
                   "six-sign word", "status": "RESOLVED_HIDDEN_DAMAGE"},
    {"record": "TLZa1", "claim": "Davis cites U-NA-KA-NA-SI; the baseline has U-NA-KA-NA",
     "resolution": "the baseline's glyph field marks a lacuna after U-NA-KA-NA; -SI is a restoration, not a divergence of reading",
     "status": "RESOLVED_RESTORATION"},
    {"record": "HTZd155; HTZd157+156; HT132", "claim": "Davis writes *319 where the baseline writes *904",
     "resolution": "part C: the baseline's glyph for every '*904' is Unicode LINEAR A SIGN A319; the label, not the sign, differs",
     "status": "RESOLVED_LABEL_ERRATUM"},
    {"record": "HT12; HT24a; KH43; PH3a", "claim": "the textile chapter's wool monogram is A 559 (MA+RU); the baseline writes *560",
     "resolution": "part C: the baseline's glyph for every '*560' is Unicode LINEAR A SIGN A559", "status": "RESOLVED_LABEL_ERRATUM"},
    {"record": "ZAWc2", "claim": "Anastasiadou (pp. 37-41, after Perna 1994) reads the last sign as the numeral 2, not an erased MI",
     "resolution": "part B: GORILA II 98 prints [[MI]]; either way MI is not live; the baseline also duplicates the text",
     "status": "RESOLVED_ERRATUM"},
    {"record": "KHWa1002", "claim": "Davis reads A-KI-DA-RO; the baseline has the ligatures *316+KI and DA+RO",
     "resolution": "GORILA III 104 draws one composite sign on each inscribed face (alpha, gamma) and sets their components "
                   "out as four signs, the same for KH Wa 1001; the baseline keeps the two composites as ligature signs "
                   "(Unicode A640 and A501). Reading them as one four-syllable word is Davis's interpretation; the "
                   "identity of the first component (the A-shaped form, labelled *316 in the baseline) is not settled here",
     "status": "INTERPRETIVE_COMPOSITES"},
    {"record": "SYZa2", "claim": "Davis's rendering omits the numeral 1 after the olive sign",
     "resolution": "the baseline carries the numeral; it also fuses the logograms into words (JA-SU-MA-TU-OLIV, "
                   "U-NA-KA-NA-SI-OLE), which the sign-name filters already exclude", "status": "NO_BASELINE_CHANGE"},
    {"record": "MIZb3", "claim": "Donnelly (pp. 71-72) reads the Melos jug handle as Cypro-Minoan CM 023-082, not Linear A; "
                                 "RILA-S1 lists it as doubtful (D 9)",
     "resolution": "the baseline carries it as the clean Linear A word RE-TI; recorded as a sensitivity flag, not removed "
                   "(an attribution argument, not a collation)", "status": "FLAGGED"},
    {"record": "HT24a", "claim": "the textile chapter (pp. 122, 131, after Del Freo 2020) reads HT 24a .1-5 as the wool "
                                 "monogram A 559 (MA+RU) qualified by KI and ME; the baseline has the words KI-MA-RU and MA-RU-ME",
     "resolution": "part B2: GORILA I 43 prints the monogram as one sign in all five lines; the four syllabic 'words' are "
                   "that sign with its qualifiers (HT 117a's MA-RU, GORILA I 197, is printed as two syllables and stays a word)",
     "status": "RESOLVED_ERRATUM"},
    {"record": "HT16; HT20; HT38; HTWc3019", "claim": "the textile chapter (pp. 122, 126-131) treats AB 54 there as the cloth "
                                                      "logogram TELA; the baseline transcribes the sign by its syllabic value WA",
     "resolution": "an interpretive label, not a reading error; single-sign tokens are not in the syllabic word lists",
     "status": "NOTED"},
]

NEW_DOCUMENTS = [
    {"source": "KN Zg 57/58 (Knossos ivories, Anetaki plot)",
     "status": "NOT_ADDED",
     "note": "the only public images (the preliminary article's figures and press photographs) are too small and too "
             "damaged for a sign-by-sign reading; the published aggregates are already in data/intake/anetaki_constraints.json. "
             "The 2026 volume (pp. 126, 129, 176) corroborates them: face C carries five textile logograms of the AB 54 "
             "(TELA) family, one a composite AB 54+77 (TELA+KA) unattested in Linear B; the observations are called "
             "preliminary and the full edition is still awaited"},
    {"source": "RILA-S1 (Del Freo & Zurbach 2024)",
     "status": "NOT_ADDED",
     "note": "re-edits the 107 inscriptions published after 1985 (2026 volume, p. 30); no lawfully obtained copy is in "
             "data/intake/local/, so nothing from it enters the corpus"},
    {"source": "records without a transcription in the baseline",
     "status": "CHECKED_NO_TEXT",
     "note": "the images of KE 6 show no sign; HT W 231d-f and HT Wc 3023 carry seal or non-script marks; a candidate "
             "reading of ZO Za 1 from the excavation report's photograph stays below any reading threshold"},
]

# ----------------------------------------------------------------------------

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def is_sign_char(ch: str) -> bool:
    """A Linear A syllabogram, logogram or ligature character (fractions excluded)."""
    nm = unicodedata.name(ch, "")
    return nm.startswith("LINEAR A SIGN") and not re.match(r"LINEAR A SIGN A7\d\d\b", nm)


def is_syllabic_text(tok: str) -> bool:
    return bool(tok) and all(s and SIGN_NAME_RE.fullmatch(s) for s in tok.split("-"))


def load_corpus() -> dict:
    return json.loads(CORPUS.read_text(encoding="utf-8"))


def doc_stem(rid: str) -> str:
    return rid[:-1] if re.fullmatch(r".*\d[a-z]", rid) else rid


# ----------------------------------------------------------------------------
# A. detection, alignment and exposure
# ----------------------------------------------------------------------------

def glyph_owner(rec: dict) -> list | None:
    """For each character of parsedInscription, the index of the transliteratedWords token whose glyph string
    ('words') carries it; None for lacunae / newlines the token list dropped. None if the alignment fails.
    Newline tokens that have no counterpart in the raw string are skipped."""
    pi = rec.get("parsedInscription") or ""
    gw = rec.get("words") or []
    owner: list = [None] * len(pi)
    p = 0
    for ti, g in enumerate(gw):
        for ch in g:
            while p < len(pi) and pi[p] != ch and pi[p] in (LACUNA, "\n", " "):
                p += 1
            if p < len(pi) and pi[p] == ch:
                owner[p] = ti
                p += 1
            elif ch in ("\n", " "):
                continue
            else:
                return None
    return owner


def detect_splits(corpus: dict) -> list[dict]:
    """Every word divider flanked by lacunae in parsedInscription, with the divider's token and its fragments."""
    rows = []
    pat = LACUNA + DIVIDER + LACUNA
    for rid in sorted(corpus):
        rec = corpus[rid]
        pi = rec.get("parsedInscription") or ""
        if pat not in pi:
            continue
        tw = rec.get("transliteratedWords") or []
        gw = rec.get("words") or []
        owner = glyph_owner(rec)
        start = 0
        while True:
            a = pi.find(pat, start)
            if a < 0:
                break
            start = a + 1
            left_ch = pi[a - 1] if a > 0 else ""
            right_ch = pi[a + 3] if a + 3 < len(pi) else ""
            left_sign, right_sign = bool(left_ch) and is_sign_char(left_ch), bool(right_ch) and is_sign_char(right_ch)
            cls = {(True, True): "sign_both_sides", (True, False): "sign_left", (False, True): "sign_right"}.get(
                (left_sign, right_sign), "no_sign")
            div = owner[a + 1] if owner else None
            frag = []
            for side, ti in (("left", owner[a - 1] if (owner and left_sign) else None),
                             ("right", owner[a + 3] if (owner and right_sign) else None)):
                if ti is None or not is_syllabic_text(tw[ti]) or ("-" not in tw[ti] and tw[ti].startswith("*")):
                    continue  # a logogram (also a numbered one, e.g. *22F) or numeral beside the sign is no word fragment
                frag.append({"side": side, "index": ti, "token": tw[ti], "glyph_has_lacuna": LACUNA in gw[ti]})
            rows.append({"record": rid, "pi_offset": a, "context": cls, "aligned": owner is not None,
                         "divider_index": div, "fragments": frag})
    return rows


def younger_bullets() -> dict | None:
    """Per Younger document stem: bracketed-bullet groups (one or more illegible signs) and their notation class.
    None when the local mirror is absent."""
    if not YOUNGER_DIR.is_dir():
        return None
    out = {}
    tok_re = re.compile(r"(?<![A-Z0-9*₂₃+\-])((?:[A-Z0-9*₂₃+]+-)*\[[ •]*•[ •]*\](?:-[A-Z0-9*₂₃+\[\]•]+)*)")
    for p in sorted(YOUNGER_DIR.glob("*.html")):
        if not re.match(r"^[A-Z]{2,5}[A-Za-z]*\(?[_0-9a-z]*\)?\d", p.stem):
            continue  # topical pages, not document pages
        t = html.unescape(re.sub(r"<[^>]+>", " ", p.read_text(encoding="utf-8", errors="replace")))
        groups = re.findall(r"\[[^\[\]]*•[^\[\]]*\]", t)
        if not groups:
            continue
        classes = collections.Counter()
        for m in tok_re.finditer(t):
            parts = re.split(r"-?\[[ •]*•[ •]*\]-?", m.group(1))
            left, right = bool(parts[0]), len(parts) > 1 and bool(parts[-1])
            classes[{(True, True): "internal", (True, False): "final", (False, True): "initial"}.get((left, right), "isolated")] += 1
        out[p.stem.replace("[+]", "+")] = {"groups": len(groups), "classes": dict(sorted(classes.items()))}
    return out


# ----------------------------------------------------------------------------
# B / C / D census
# ----------------------------------------------------------------------------

def apply_erased_overlay(corpus: dict) -> tuple[dict, list[dict]]:
    """Delete the erased tokens (both transliteratedWords and the glyph field), asserting each expected token."""
    new = copy.deepcopy(corpus)
    log = []
    for rid, spec in ERASED_OVERLAY.items():
        rec = new[rid]
        tw, gw = rec["transliteratedWords"], rec["words"]
        if len(tw) != len(gw):
            raise AssertionError(f"{rid}: token and glyph lists differ in length")
        for i, tok in spec["delete"]:
            if tw[i] != tok:
                raise AssertionError(f"overlay 'before' mismatch for {rid}[{i}]: baseline {tw[i]!r} != {tok!r}")
        drop = {i for i, _ in spec["delete"]}
        removed = [tw[i] for i in sorted(drop) if tw[i] != "\n"]
        rec["transliteratedWords"] = [t for i, t in enumerate(tw) if i not in drop]
        rec["words"] = [g for i, g in enumerate(gw) if i not in drop]
        log.append({"record": rid, "removed": removed, "ref": spec["ref"], "printed": spec["printed"]})
    return new, log


def apply_logogram_overlay(corpus: dict) -> tuple[dict, list[dict]]:
    """Replace syllabic 'words' that are a monogram with its qualifiers, asserting each expected token and glyph."""
    new = copy.deepcopy(corpus)
    log = []
    for rid, spec in LOGOGRAM_OVERLAY.items():
        rec = new[rid]
        tw, gw = list(rec["transliteratedWords"]), list(rec["words"])
        for i, tok, glyph, _ in spec["replace"]:
            if tw[i] != tok or gw[i] != glyph:
                raise AssertionError(f"logogram overlay 'before' mismatch for {rid}[{i}]: {tw[i]!r}/{gw[i]!r}")
        for i, tok, glyph, repl in sorted(spec["replace"], key=lambda r: -r[0]):
            if "".join(g for _, g in repl) != glyph:
                raise AssertionError(f"{rid}[{i}]: replacement glyphs do not partition the original glyph")
            tw[i:i + 1] = [t for t, _ in repl]
            gw[i:i + 1] = [g for _, g in repl]
        rec["transliteratedWords"], rec["words"] = tw, gw
        log.append({"record": rid, "replaced": [[tok, " ".join(t for t, _ in repl)] for _, tok, _, repl in spec["replace"]],
                    "ref": spec["ref"], "printed": spec["printed"]})
    return new, log


def label_glyph_errata(corpus: dict) -> list[dict]:
    mism = collections.defaultdict(lambda: {"tokens": 0, "records": set()})
    for rid, rec in corpus.items():
        for t, g in zip(rec.get("transliteratedWords") or [], rec.get("words") or []):
            parts = t.split("-")
            glyphs = [c for c in g if c != LACUNA]
            if len(parts) != len(glyphs):
                continue
            for part, c in zip(parts, glyphs):
                m = re.fullmatch(r"\*(\d+)", part)
                m2 = re.fullmatch(r"LINEAR A SIGN A(\d+)", unicodedata.name(c, ""))
                if m and m2 and m.group(1) != m2.group(1):
                    key = (part, "A" + m2.group(1))
                    mism[key]["tokens"] += 1
                    mism[key]["records"].add(rid)
    return [{"label": k[0], "glyph": k[1], "tokens": v["tokens"], "records": sorted(v["records"])}
            for k, v in sorted(mism.items())]


def hidden_damage_census(corpus: dict) -> dict:
    """Tokens whose damage is recorded only in the glyph field (a lacuna in 'words', none in transliteratedWords)."""
    n_tok = n_hidden = n_words = 0
    pos = collections.Counter()
    for rec in corpus.values():
        tw, gw = rec.get("transliteratedWords") or [], rec.get("words") or []
        if len(tw) != len(gw):
            continue
        for t, g in zip(tw, gw):
            if not t or t in ("\n", DIVIDER):
                continue
            n_tok += 1
            if LACUNA in g and LACUNA not in t and not any(c in t for c in "[]?"):
                n_hidden += 1
                if "-" in t and is_syllabic_text(t):
                    n_words += 1
                    inner = LACUNA in g.strip(LACUNA)
                    pos[("start" if g.startswith(LACUNA) else "") + ("end" if g.endswith(LACUNA) else "")
                        + ("inner" if inner else "") or "?"] += 1
    return {"tokens": n_tok, "hidden_damage_tokens": n_hidden, "hidden_damage_syllabic_words": n_words,
            "lacuna_position": dict(sorted(pos.items()))}


# ----------------------------------------------------------------------------
# E. overlays and re-runs
# ----------------------------------------------------------------------------

def build_o1(corpus: dict, splits: list[dict]) -> dict:
    """O1: the part-B deletions; for each part-A occurrence the spurious divider removed and the adjoining
    syllabic fragments marked damaged in transliteratedWords."""
    split_recs = {s["record"] for s in splits}
    if (split_recs & set(ERASED_OVERLAY)) or (split_recs & set(LOGOGRAM_OVERLAY)) or (set(ERASED_OVERLAY) & set(LOGOGRAM_OVERLAY)):
        raise AssertionError("overlay parts overlap on a record; index bookkeeping would need composition")
    new, _ = apply_erased_overlay(corpus)
    new, _ = apply_logogram_overlay(new)
    by_rec = collections.defaultdict(list)
    for s in splits:
        by_rec[s["record"]].append(s)
    for rid, occ in by_rec.items():
        rec = new[rid]
        tw, gw = list(rec["transliteratedWords"]), list(rec["words"])
        drop = set()
        for s in occ:
            if s["divider_index"] is None or tw[s["divider_index"]] != DIVIDER:
                raise AssertionError(f"{rid}: divider of the occurrence at {s['pi_offset']} not located")
            drop.add(s["divider_index"])
            for f in s["fragments"]:
                i = f["index"]
                if f["side"] == "left" and not tw[i].endswith("-[?]"):
                    tw[i] = tw[i] + "-[?]"
                elif f["side"] == "right" and not tw[i].startswith("[?]-"):
                    tw[i] = "[?]-" + tw[i]
        rec["transliteratedWords"] = [t for i, t in enumerate(tw) if i not in drop]
        rec["words"] = [g for i, g in enumerate(gw) if i not in drop]
    return new


def build_o2(o1: dict) -> dict:
    """O2: O1 plus every glyph-damaged syllabic token marked damaged in transliteratedWords."""
    new = copy.deepcopy(o1)
    for rec in new.values():
        tw, gw = rec.get("transliteratedWords") or [], rec.get("words") or []
        if len(tw) != len(gw):
            continue
        rec["transliteratedWords"] = [t + "-[?]" if (LACUNA in g and is_syllabic_text(t)) else t for t, g in zip(tw, gw)]
    return new


def _patch_corpus(mod, path: Path, seen: set | None = None) -> int:
    """Point every loaded analysis module's CORPUS (if it is the baseline) at `path`; returns the number patched."""
    seen = seen if seen is not None else set()
    if id(mod) in seen:
        return 0
    seen.add(id(mod))
    n = 0
    if getattr(mod, "CORPUS", None) == CORPUS:
        mod.CORPUS = path
        n += 1
    for v in list(vars(mod).values()):
        if isinstance(v, types.ModuleType) and "analysis" in (getattr(v, "__file__", "") or ""):
            n += _patch_corpus(v, path, seen)
    return n


def rerun_fingerprint(o1: dict, o2: dict) -> str:
    """Hash of everything the re-runs depend on: the baseline, both overlays, every re-run round's source and
    committed JSON, and the shared loaders and Linear B inputs. Unchanged fingerprint -> the committed re-run
    rows are carried forward instead of recomputed (they are deterministic)."""
    r692_src = ROOT / "analysis" / "r692_language_typology_probes.py"
    parts = [sha256(CORPUS),
             hashlib.sha256(json.dumps(o1, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest(),
             hashlib.sha256(json.dumps(o2, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest(),
             sha256(r692_src), sha256(ROOT / "analysis" / "r687_grid_consistency_minimal_pairs.py")]
    for rnd, rel in RERUN_ROUNDS:
        src = (ROOT / rel).read_text(encoding="utf-8")
        m = re.search(r'^OUT_JSON = OUT_DIR / "([^"]+)"', src, re.M)
        parts += [rnd, sha256(ROOT / rel), sha256(ROOT / "reports" / rnd / m.group(1)) if m else "?"]
    for p in sorted((ROOT / "data" / "external" / "zolden").glob("*.tsv")):
        parts.append(sha256(p))
    parts += [f"harness={HARNESS_VERSION}", json.dumps(DEPENDS, sort_keys=True)]
    return hashlib.sha256("|".join(parts).encode("utf-8")).hexdigest()


def execute_reruns(o1: dict, o2: dict, fingerprint: str) -> list[dict]:
    """Every round on the baseline (must reproduce its committed JSON) and on O1; R705 also on O2 (descriptive).
    A round that reads another round's committed JSON reads, on O1, that round's O1 result (DEPENDS). Completed rows
    are cached under the gitignored RERUN_TMP_PARENT, keyed by the fingerprint, so an interrupted run resumes."""
    rows = []
    RERUN_TMP_PARENT.mkdir(parents=True, exist_ok=True)
    cache_path = RERUN_TMP_PARENT / "rows_cache.json"
    try:
        cache = json.loads(cache_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        cache = {}
    if cache.get("fingerprint") != fingerprint:
        cache = {"fingerprint": fingerprint, "rows": {}, "o1_results": {}}
    todo = [rnd for rnd, _ in RERUN_ROUNDS if rnd not in cache["rows"]]
    with tempfile.TemporaryDirectory(dir=RERUN_TMP_PARENT) as td:
        tmp = Path(td)
        paths = {"o1": tmp / "inscriptions_o1.json", "o2": tmp / "inscriptions_o2.json"}
        paths["o1"].write_text(json.dumps(o1, ensure_ascii=False), encoding="utf-8")
        paths["o2"].write_text(json.dumps(o2, ensure_ascii=False), encoding="utf-8")
        seed = MAIN_HASH_SEED
        jobs = [(rnd, "raw", seed, {}) for rnd in todo] + [(rnd, "o1", seed, {}) for rnd in todo if rnd not in DEPENDS]
        if "r705" in todo:
            jobs.append(("r705", "o2", seed, {}))
        done = _run_jobs(jobs, tmp, paths, MAIN_PARALLEL)
        jobs_b = []
        for rnd in todo:
            if rnd not in DEPENDS:
                continue
            patches = {}
            for attr, dep in DEPENDS[rnd]:
                res = done[(dep, "o1", seed)]["result"] if (dep, "o1", seed) in done else cache["o1_results"][dep]
                p = tmp / f"{dep}_o1_for_{rnd}.json"
                p.write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")
                patches[attr] = p
            jobs_b.append((rnd, "o1", seed, patches))
        done.update(_run_jobs(jobs_b, tmp, paths, MAIN_PARALLEL))
        for rnd in todo:
            raw, cor = done[(rnd, "raw", seed)], done[(rnd, "o1", seed)]
            pub = json.loads(committed_json_path(rnd).read_text(encoding="utf-8"))
            diff = deep_diff(raw["result"], pub)
            la, lc = raw["labels"], cor["labels"]
            moved = numeric_changes(raw["result"], cor["result"])
            row = {"round": rnd, "reproduced": not diff, "mismatches": diff[:10], "labels_raw": la, "labels_o1": lc,
                   "labels_changed": la != lc, "moved_p_or_power": [[p, a, b] for p, a, b in moved[:40]],
                   "n_moved": len(moved), "seconds": round(raw["seconds"] + cor["seconds"], 1)}
            if rnd == "r705":
                o2res = done[(rnd, "o2", seed)]["result"]
                row["o2_descriptive"] = {"labels": labels_of(o2res), "lexicons": o2res.get("lexicons"),
                                         "la_primary": o2res["results"]["LA"]["primary"], "power": o2res["power"]["power"]}
                row["o1_detail"] = {"lexicons": cor["result"].get("lexicons"),
                                    "la_primary": cor["result"]["results"]["LA"]["primary"],
                                    "power": cor["result"]["power"]["power"]}
                row["raw_detail"] = {"lexicons": raw["result"].get("lexicons"),
                                     "la_primary": raw["result"]["results"]["LA"]["primary"],
                                     "power": raw["result"]["power"]["power"]}
            if rnd in DEPENDED_ON:
                cache["o1_results"][rnd] = cor["result"]
            cache["rows"][rnd] = row
            print(f"    [re-run] {rnd}: reproduced={not diff}; labels_changed={la != lc}; {row['seconds']} s", flush=True)
        cache_path.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
    return [cache["rows"][rnd] for rnd, _ in RERUN_ROUNDS]


AUDIT_HASH_SEEDS = (0, 1, 2)
AUDIT_PARALLEL = 8
MAIN_HASH_SEED = 0   # baseline and O1 of a round run under the same string-hash seed, so their difference is the data
MAIN_PARALLEL = 8


def _single_round_cli(argv: list[str]) -> None:
    """Subprocess entry point for the hash-order audit: run one round on one corpus and dump its result.
    argv: round, tag, corpus path or '-', output path, then optional ATTR=path patches."""
    rnd, tag, corpus_arg, out_path = argv[:4]
    patches = {a: Path(p) for a, p in (x.split("=", 1) for x in argv[4:])}
    rel = dict(RERUN_ROUNDS)[rnd]
    with tempfile.TemporaryDirectory(dir=RERUN_TMP_PARENT) as td:
        res, _, secs = run_round(tag, rel, None if corpus_arg == "-" else Path(corpus_arg), Path(td), patches)
    Path(out_path).write_text(json.dumps({"labels": labels_of(res), "result": res, "seconds": secs}, ensure_ascii=False),
                              encoding="utf-8")


def committed_json_path(rnd: str) -> Path:
    src = (ROOT / dict(RERUN_ROUNDS)[rnd]).read_text(encoding="utf-8")
    return ROOT / "reports" / rnd / re.search(r'^OUT_JSON = OUT_DIR / "([^"]+)"', src, re.M).group(1)


def _run_jobs(jobs: list[tuple], tmp: Path, paths: dict, parallel: int) -> dict:
    """Run (round, tag, seed, patches) jobs in fresh interpreters under PYTHONHASHSEED=seed, `parallel` at a time
    (children inherit this process's priority class). Finished jobs are cached in a gitignored file so an interrupted
    run resumes; the cache is keyed by the job, the corpus files' hashes and the patch files' hashes."""
    job_cache_path = RERUN_TMP_PARENT / "jobs_cache.json"
    try:
        job_cache = json.loads(job_cache_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        job_cache = {}
    corpus_hash = {tag: sha256(p) for tag, p in paths.items()}

    def key_of(rnd, tag, seed, patches):
        return "|".join([rnd, tag, str(seed), corpus_hash.get(tag, "baseline"), sha256(CORPUS),
                         sha256(ROOT / dict(RERUN_ROUNDS)[rnd]), f"harness={HARNESS_VERSION}"]
                        + [f"{a}={sha256(p)}" for a, p in sorted(patches.items())])

    running, done = [], {}
    pending = []
    for job in jobs:
        k = key_of(*job)
        if k in job_cache:
            done[job[:3]] = job_cache[k]
        else:
            pending.append(job)
    while pending or running:
        while pending and len(running) < parallel:
            rnd, tag, seed, patches = pending.pop(0)
            dest = tmp / f"{rnd}_{tag}_{seed}.json"
            env = dict(os.environ, PYTHONHASHSEED=str(seed))
            cmd = [sys.executable, "-X", "utf8", str(Path(__file__).resolve()), "--single", rnd, f"{tag}{seed}",
                   "-" if tag == "raw" else str(paths[tag]), str(dest)] + [f"{a}={p}" for a, p in patches.items()]
            proc = subprocess.Popen(cmd, cwd=str(ROOT), env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
            running.append((proc, (rnd, tag, seed, patches), dest))
        time.sleep(2)
        for item in list(running):
            proc, job, dest = item
            if proc.poll() is not None:
                err = proc.stderr.read().decode("utf-8", "replace")
                if proc.returncode != 0:
                    raise RuntimeError(f"run {job[:3]} failed: {err[-3000:]}")
                running.remove(item)
                res = json.loads(dest.read_text(encoding="utf-8"))
                done[job[:3]] = res
                job_cache[key_of(*job)] = res
                job_cache_path.write_text(json.dumps(job_cache, ensure_ascii=False), encoding="utf-8")
                print(f"    [job] {job[0]} {job[1]} seed {job[2]}: {res['seconds']:.0f} s", flush=True)
    return done


def _get_path(obj, path: str):
    """Value at a deep_diff-style path ('.a.b[3].c'); None if absent."""
    for part in re.findall(r"\.([^.\[]+)|\[(\d+)\]", path):
        key, idx = part
        try:
            obj = obj[int(idx)] if idx else obj[key]
        except (KeyError, IndexError, TypeError):
            return None
    return obj


def hash_order_audit(rows: list[dict], o1: dict) -> dict:
    """POST-HOC (written after R692 and R693 failed step 1). Rounds whose baseline re-run did not reproduce are run
    again in fresh interpreters under fixed string-hash seeds (PYTHONHASHSEED), on the baseline and on O1. If the
    baseline values move with the hash seed, the round's output depends on Python's per-process set / dict order and
    its committed numbers are one draw among many; the audit reports the spread of every mismatched value and whether
    each label holds on every draw, baseline and O1 alike."""
    failing = [r for r in rows if not r["reproduced"]]
    if not failing:
        return {}
    RERUN_TMP_PARENT.mkdir(parents=True, exist_ok=True)
    out = {}
    failing_ids = [r["round"] for r in failing]
    dependents = [rnd for rnd in failing_ids if rnd in DEPENDS]
    phase1 = [rnd for rnd, _ in RERUN_ROUNDS
              if (rnd in failing_ids and rnd not in DEPENDS)
              or any(rnd == dep for d in dependents for _, dep in DEPENDS[d])]
    with tempfile.TemporaryDirectory(dir=RERUN_TMP_PARENT) as td:
        tmp = Path(td)
        o1_path = tmp / "inscriptions_o1.json"
        o1_path.write_text(json.dumps(o1, ensure_ascii=False), encoding="utf-8")
        done = _run_jobs([(rnd, tag, seed, {}) for rnd in phase1 for seed in AUDIT_HASH_SEEDS for tag in ("raw", "o1")],
                         tmp, {"o1": o1_path}, AUDIT_PARALLEL)
        jobs2 = []
        for rnd in dependents:
            for seed in AUDIT_HASH_SEEDS:
                jobs2.append((rnd, "raw", seed, {}))
                patches = {}
                for attr, dep in DEPENDS[rnd]:
                    p = tmp / f"{dep}_o1_{seed}_result.json"
                    p.write_text(json.dumps(done[(dep, "o1", seed)]["result"], ensure_ascii=False), encoding="utf-8")
                    patches[attr] = p
                jobs2.append((rnd, "o1", seed, patches))
        done.update(_run_jobs(jobs2, tmp, {"o1": o1_path}, AUDIT_PARALLEL))
        for r in failing:
            rnd = r["round"]
            pub = json.loads(committed_json_path(rnd).read_text(encoding="utf-8"))
            draws = {(tag, seed): v for (rr, tag, seed), v in done.items() if rr == rnd}
            paths = sorted({m.split(":", 1)[0] for s in AUDIT_HASH_SEEDS
                            for m in deep_diff(draws[("raw", s)]["result"], pub)}
                           | {m.split(":", 1)[0] for m in r["mismatches"]})
            spread = {}
            for pth in paths:
                vals = {tag: [_get_path(draws[(tag, s)]["result"], pth) for s in AUDIT_HASH_SEEDS] for tag in ("raw", "o1")}
                spread[pth] = {"committed": _get_path(pub, pth), "baseline_draws": vals["raw"], "o1_draws": vals["o1"]}
            raw_labels = [draws[("raw", s)]["labels"] for s in AUDIT_HASH_SEEDS]
            o1_labels = [draws[("o1", s)]["labels"] for s in AUDIT_HASH_SEEDS]
            committed_labels = labels_of(pub)
            varies = any(len({json.dumps(v["baseline_draws"][i]) for i in range(len(AUDIT_HASH_SEEDS))}) > 1
                         for v in spread.values())
            out[rnd] = {"hash_seeds": list(AUDIT_HASH_SEEDS), "mismatched_fields": spread,
                        "baseline_varies_with_hash_seed": varies,
                        "committed_labels": committed_labels,
                        "baseline_labels_equal_committed_on_every_draw": all(l == committed_labels for l in raw_labels),
                        "o1_labels_equal_baseline_on_every_draw": all(a == b for a, b in zip(raw_labels, o1_labels)),
                        "o1_labels": o1_labels}
    return out


def run_round(tag: str, rel: str, corpus_path: Path | None, tmp: Path,
              patches: dict | None = None) -> tuple[dict, Path, float]:
    """Run a round's main() with its outputs redirected under tmp; returns (result, committed JSON path, seconds).
    `patches` points module attributes (another round's committed JSON) at substitute files."""
    mod = _load(f"{Path(rel).stem}__r709_{tag}", rel)
    committed = mod.OUT_JSON
    dest = tmp / f"{Path(rel).stem}_{tag}"
    dest.mkdir(parents=True, exist_ok=True)
    for name, val in list(vars(mod).items()):
        if name.startswith("OUT_") and isinstance(val, Path):
            setattr(mod, name, dest if name == "OUT_DIR" else dest / val.name)
    if corpus_path is not None and _patch_corpus(mod, corpus_path) == 0:
        raise AssertionError(f"{rel}: no CORPUS handle found to patch")
    for attr, path in (patches or {}).items():
        if not hasattr(mod, attr):
            raise AssertionError(f"{rel}: no attribute {attr} to patch")
        setattr(mod, attr, path)
    if hasattr(mod, "_out"):
        mod._out.clear()
    t0 = time.time()
    with contextlib.redirect_stdout(io.StringIO()):
        res = mod.main()
    if not isinstance(res, dict):
        res = json.loads(mod.OUT_JSON.read_text(encoding="utf-8"))
    return json.loads(json.dumps(res, ensure_ascii=False)), committed, time.time() - t0


def deep_diff(a, b, path: str = "") -> list[str]:
    """Differences of a re-run result (JSON round-tripped) from the committed JSON; floats to 1e-12."""
    if isinstance(b, dict):
        if not isinstance(a, dict):
            return [f"{path}: type {type(a).__name__} != dict"]
        bad = []
        for k in b:
            if k in IGNORED_KEYS:
                continue
            if k not in a:
                bad.append(f"{path}.{k}: missing")
            else:
                bad.extend(deep_diff(a[k], b[k], f"{path}.{k}"))
        return bad
    if isinstance(b, list):
        if not isinstance(a, list) or len(a) != len(b):
            return [f"{path}: list mismatch"]
        out = []
        for i, (x, y) in enumerate(zip(a, b)):
            out.extend(deep_diff(x, y, f"{path}[{i}]"))
        return out
    if isinstance(b, float) or isinstance(a, float):
        ok = isinstance(a, (int, float)) and math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-15)
        return [] if ok else [f"{path}: {a!r} != {b!r}"]
    return [] if a == b else [f"{path}: {a!r} != {b!r}"]


def labels_of(res: dict) -> dict:
    return {k: res[k] for k in LABEL_KEYS if k in res}


def numeric_changes(a, b, path: str = "", out: list | None = None) -> list:
    """Scalar p-values / powers that moved between two results (for the transcript)."""
    out = out if out is not None else []
    if isinstance(a, dict) and isinstance(b, dict):
        for k in a:
            if k in b and k not in IGNORED_KEYS:
                numeric_changes(a[k], b[k], f"{path}.{k}", out)
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        leaf = path.rsplit(".", 1)[-1].lower()
        if (leaf.startswith("p") or "power" in leaf) and not math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-15):
            out.append((path, a, b))
    return out


# ----------------------------------------------------------------------------
# edition notes (consumed by analysis/r700_reading_edition.py)
# ----------------------------------------------------------------------------

def edition_notes(splits: list[dict], erased_log: list[dict], logogram_log: list[dict], labels: list[dict],
                  younger_docs: set) -> dict:
    notes = collections.defaultdict(list)
    verified = {g["record"]: g for g in GORILA_SPLITS}
    by_rec = collections.Counter(s["record"] for s in splits)
    for rid, n in sorted(by_rec.items()):
        if rid == "HT95b":
            continue  # R708's note already covers it
        if rid in verified:
            g = verified[rid]
            notes[rid].append(f"Collation (R709; {g['ref']}): the printed edition has {g['printed']}. The word divider in "
                              f"this transcription ({g['baseline']}) is an artefact of the one-illegible-sign notation; "
                              f"read {g['corrected']}.")
        else:
            src = "Younger's transcription" if doc_stem(rid) in younger_docs else "the source transcription"
            what = "a word divider stands" if n == 1 else f"{n} word dividers stand"
            notes[rid].append(f"Collation (R709): {what} where {src} has one or more illegible signs in square brackets. "
                              f"The divider is an artefact of that notation; the words on either side may be one damaged word.")
    for e in erased_log:
        if e["record"] == "HT86b":
            continue  # R708's note already covers it
        shown = ", ".join(t for t in e["removed"] if t != DIVIDER)
        notes[e["record"]].append(f"Collation (R709; {e['ref']}): {e['printed']}. Not live text: {shown}.")
    for e in logogram_log:
        shown = "; ".join(f"{a} = {b}" for a, b in e["replaced"])
        notes[e["record"]].append(f"Collation (R709; {e['ref']}): {e['printed']}. Not syllabic words: {shown}.")
    for lab in labels:
        for rid in lab["records"]:
            notes[rid].append(f"Sign label (R709): the sign transcribed {lab['label']} is stored as Unicode "
                              f"{lab['glyph']} (*{lab['glyph'][1:]}); the label, not the sign, differs from the literature.")
    return {k: v for k, v in sorted(notes.items())}


# ----------------------------------------------------------------------------
# main
# ----------------------------------------------------------------------------

def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    w("=" * 78)
    w("R709 -- READING THE PLATES: SEGMENTATION, ERASURE AND LABEL ERRATA, COLLATED AGAINST GORILA")
    w("=" * 78)
    w()
    w("CLAIM CEILING: collation facts, bookkeeping and re-runs of existing statistics; no reading, value,")
    w("name or affiliation. GORILA and the 2026 volume are cited by page, not redistributed.")
    w()
    corpus = load_corpus()
    prev = json.loads(OUT_JSON.read_text(encoding="utf-8")) if OUT_JSON.exists() else {}

    # ---------------- A
    splits = detect_splits(corpus)
    recs = sorted({s["record"] for s in splits})
    ctx = collections.Counter(s["context"] for s in splits)
    frags = [f for s in splits for f in s["fragments"]]
    unflagged = [(s["record"], f["token"]) for s in splits for f in s["fragments"] if not f["glyph_has_lacuna"]]
    frag_types = collections.Counter(f["token"] for f in frags if "-" in f["token"])
    w("A  ILLEGIBLE-SIGN SPLITS (a word divider flanked by lacunae in the raw sign string)")
    w(f"  occurrences {len(splits)} in {len(recs)} records; sign context: "
      + ", ".join(f"{k} {v}" for k, v in sorted(ctx.items())))
    w(f"  glyph/text alignment succeeded for {sum(1 for s in splits if s['aligned'])} of {len(splits)}")
    w(f"  syllabic fragments adjoining the artefact: {len(frags)} tokens ({sum(frag_types.values())} of >= 2 signs, "
      f"{len(frag_types)} types, reading as words in transliteratedWords); carrying a lacuna mark in the glyph field: "
      f"{len(frags) - len(unflagged)}; unflagged: {len(unflagged)}"
      + (f" ({', '.join(f'{r}:{t}' for r, t in unflagged)})" if unflagged else ""))

    younger = younger_bullets()
    if younger is None:
        younger_block = prev.get("younger_crosscheck")
        w("  Younger mirror absent: " + ("the committed cross-check is carried forward" if younger_block else "no cross-check"))
    else:
        doc_hits = collections.Counter(doc_stem(s["record"]) for s in splits)
        cls = collections.Counter()
        for d in younger.values():
            cls.update(d["classes"])
        younger_block = {"files_with_bracketed_bullets": len(younger),
                         "bracketed_bullet_groups": sum(d["groups"] for d in younger.values()),
                         "notation_classes": dict(sorted(cls.items())),
                         "documents_with_artefact": len(doc_hits),
                         "corroborated_documents": sorted(d for d in doc_hits if d in younger),
                         "artefact_without_bracketed_bullet": sorted(d for d in doc_hits if d not in younger),
                         "bracketed_bullet_without_artefact": sorted(d for d in younger if d not in doc_hits)}
    younger_docs = set(younger_block["corroborated_documents"]) if younger_block else set()
    if younger_block:
        w(f"  Younger: {younger_block['bracketed_bullet_groups']} bracketed-bullet groups in "
          f"{younger_block['files_with_bracketed_bullets']} document pages (token classes "
          + ", ".join(f"{k} {v}" for k, v in younger_block["notation_classes"].items()) + ")")
        w(f"    documents with the artefact: {younger_block['documents_with_artefact']}; with a bracketed bullet in "
          f"Younger: {len(younger_block['corroborated_documents'])}; without: "
          f"{', '.join(younger_block['artefact_without_bracketed_bullet']) or 'none'}")
        w(f"    bracketed bullets the baseline renders some other way: "
          f"{len(younger_block['bracketed_bullet_without_artefact'])} documents")
    split_recs = set(recs)
    w("  GORILA page readings (every notation class represented):")
    for g in GORILA_SPLITS:
        w(f"    {g['record']:<7} {g['class']:<9} {g['ref']:<42} '{g['baseline']}' -> {g['corrected']}"
          + ("" if g["record"] in split_recs else "   [NOT DETECTED BY THE SCAN]"))
    verified_ok = all(g["record"] in split_recs for g in GORILA_SPLITS)
    with OUT_SPLITS.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("record\tpi_offset\tsign_context\tsyllabic_fragments\tfragments_flagged_in_glyph_field\t"
                 "younger_bracketed_bullet\tgorila_verified\n")
        vrec = {g["record"]: g["ref"] for g in GORILA_SPLITS}
        for s in splits:
            fr = " | ".join(f"{f['side']}:{f['token']}" for f in s["fragments"]) or "-"
            fl = "yes" if all(f["glyph_has_lacuna"] for f in s["fragments"]) else "NO"
            yb = ("yes" if doc_stem(s["record"]) in younger_docs else "no") if younger_block else "n/a"
            fh.write(f"{s['record']}\t{s['pi_offset']}\t{s['context']}\t{fr}\t{fl}\t{yb}\t{vrec.get(s['record'], '')}\n")
    w()

    # ---------------- B
    _, erased_log = apply_erased_overlay(corpus)
    w("B  ERASED TEXT KEPT LIVE (read on GORILA's pages)")
    for e in erased_log:
        w(f"    {e['record']:<7} {e['ref']:<46} not live: {' '.join(t for t in e['removed'] if t != DIVIDER)}")
    _, logogram_log = apply_logogram_overlay(corpus)
    w("B2 A MONOGRAM TRANSCRIBED AS SYLLABLES (read on GORILA's pages)")
    for e in logogram_log:
        w(f"    {e['record']:<7} {e['ref']:<46} " + "; ".join(f"{a} -> {b}" for a, b in e["replaced"]))
    with OUT_ERASED.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("record\ttoken_index\tbaseline_token\taction\treplacement\tref\n")
        for rid, spec in ERASED_OVERLAY.items():
            for i, tok in spec["delete"]:
                shown = {"\n": "\\n", DIVIDER: "DIVIDER"}.get(tok, tok)
                fh.write(f"{rid}\t{i}\t{shown}\terased\t\t{spec['ref']}\n")
        for rid, spec in LOGOGRAM_OVERLAY.items():
            for i, tok, _, repl in spec["replace"]:
                fh.write(f"{rid}\t{i}\t{tok}\tmonogram\t{' '.join(t for t, _ in repl)}\t{spec['ref']}\n")
    w()

    # ---------------- C
    labels = label_glyph_errata(corpus)
    w("C  SIGN LABELS THAT CONTRADICT THE STORED GLYPH")
    for lab in labels:
        w(f"    label {lab['label']:<6} glyph {lab['glyph']:<6} {lab['tokens']} tokens in {', '.join(lab['records'])}")
    w()

    # ---------------- D
    hidden = hidden_damage_census(corpus)
    w("D  THE 2026 VOLUME, NEW DOCUMENTS, HIDDEN DAMAGE")
    for d in VOLUME_DIVERGENCES:
        w(f"    {d['record']:<28} {d['status']}")
    for n in NEW_DOCUMENTS:
        w(f"    {n['source']:<44} {n['status']}")
    w(f"  hidden damage: {hidden['hidden_damage_tokens']} of {hidden['tokens']} tokens carry a lacuna only in the glyph field; "
      f"{hidden['hidden_damage_syllabic_words']} of them read as clean syllabic words of >= 2 signs in transliteratedWords "
      f"(lacuna at " + ", ".join(f"{k} {v}" for k, v in hidden["lacuna_position"].items()) + ")")
    w()

    # ---------------- E
    o1 = build_o1(corpus, splits)
    o2 = build_o2(o1)
    fingerprint = rerun_fingerprint(o1, o2)
    w("E  RE-RUNS ON OVERLAY O1 (errata) -- own code, seeds, permutation counts and verdict rules")
    rows, repro_bad, changed = [], [], []
    carried = (prev.get("rerun_fingerprint") == fingerprint and isinstance(prev.get("reruns"), list)
               and [r["round"] for r in prev["reruns"]] == [r for r, _ in RERUN_ROUNDS])
    if carried:
        w(f"  inputs unchanged (fingerprint {fingerprint[:16]}...): the committed re-run rows are carried forward")
        rows = prev["reruns"]
    else:
        rows = execute_reruns(o1, o2, fingerprint)
    for row in rows:
        if not row["reproduced"]:
            repro_bad.append(row["round"])
        if row["labels_changed"]:
            changed.append(row["round"])
        short = {k: (v if not isinstance(v, dict) else f"{sum(1 for x in v.values() if x == 'DETECTED')} DETECTED")
                 for k, v in row["labels_o1"].items()}
        w(f"  {row['round']}: reproduced={'yes' if row['reproduced'] else 'NO'}; labels "
          f"{'CHANGED' if row['labels_changed'] else 'unchanged'} {short}; p/power values moved: {row['n_moved']}")
        for p, a, b in row["moved_p_or_power"][:6]:
            w(f"      {p}: {a:.4g} -> {b:.4g}")
    r705 = next(r for r in rows if r["round"] == "r705")
    for tag, det in (("baseline", r705["raw_detail"]), ("O1 errata", r705["o1_detail"]), ("O2 damage filter", r705["o2_descriptive"])):
        la = det["la_primary"]
        w(f"  R705 {tag:<17} LA {det['lexicons']['LA_types']} types / {det['lexicons']['LA_tokens']} tokens; right {la['right']} "
          f"left {la['left']} rho {la['rho']:+.3f} (null {la['null_rho_mean']:+.3f}) p_right {la['p_right']:.4f} "
          f"p_left {la['p_left']:.4f}; power {det['power']:.3f}")
    w(f"  R705 O2 labels (descriptive): {r705['o2_descriptive']['labels']}")
    audit_key = f"{fingerprint}|{AUDIT_HASH_SEEDS}"
    if carried and prev.get("hash_order_audit_key") == audit_key:
        audit = prev.get("hash_order_audit", {})
        if audit:
            w("  hash-order audit carried forward (inputs unchanged)")
    else:
        audit = hash_order_audit(rows, o1)
    if audit:
        w("E2 POST-HOC HASH-ORDER AUDIT (rounds that failed step 1; fresh interpreters, PYTHONHASHSEED "
          + ", ".join(str(s) for s in AUDIT_HASH_SEEDS) + ")")
        for rnd, a in audit.items():
            w(f"  {rnd}: baseline varies with the hash seed: {a['baseline_varies_with_hash_seed']}; labels equal the "
              f"committed labels on every draw: {a['baseline_labels_equal_committed_on_every_draw']}; O1 labels equal the "
              f"baseline's on every draw: {a['o1_labels_equal_baseline_on_every_draw']}")
            for pth, v in list(a["mismatched_fields"].items())[:8]:
                bd = [x for x in v["baseline_draws"] if isinstance(x, (int, float))]
                od = [x for x in v["o1_draws"] if isinstance(x, (int, float))]
                if bd and od and isinstance(v["committed"], (int, float)):
                    w(f"      {pth}: committed {v['committed']:.4g}; baseline draws {min(bd):.4g}-{max(bd):.4g}; "
                      f"O1 draws {min(od):.4g}-{max(od):.4g}")
    with OUT_RERUNS.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("round\treproduced\tlabels_changed\tlabels_raw\tlabels_o1\tp_or_power_values_moved\n")
        for r in rows:
            fh.write(f"{r['round']}\t{'yes' if r['reproduced'] else 'NO'}\t{'yes' if r['labels_changed'] else 'no'}\t"
                     f"{json.dumps(r['labels_raw'], ensure_ascii=False)}\t{json.dumps(r['labels_o1'], ensure_ascii=False)}\t"
                     f"{r['n_moved']}\n")
    w()
    verdict = ("REPRODUCTION_FAIL" if repro_bad else
               ("CORRECTED_VERDICTS_CHANGED" if changed else "CORRECTED_VERDICTS_UNCHANGED"))
    w("VERDICT")
    w(f"  {verdict}" + (f": {', '.join(repro_bad or changed)}" if (repro_bad or changed) else ""))
    w("  rule: REPRODUCTION_FAIL if any baseline re-run differs from its committed JSON; CHANGED iff any round's")
    w("        verdict / outcome labels differ on O1; UNCHANGED otherwise. The errata stand as an overlay either way.")
    w()
    notes = edition_notes(splits, erased_log, logogram_log, labels, younger_docs)
    hashes = {"corpus": sha256(CORPUS)}
    w("INPUT HASHES")
    for k, v in hashes.items():
        w(f"  {k}: {v}")
    w("CONSULTED (not committed)")
    for s in CONSULTED:
        w(f"  {s['source']}: {s['url']}" + (f" sha256 {s['sha256']}" if s["sha256"] else "") + f" pp. {s['pages']}")
    w()
    w("Outputs:")
    for p in (OUT_JSON, OUT_SPLITS, OUT_ERASED, OUT_RERUNS):
        w(f"  {p.relative_to(ROOT).as_posix()}")

    result = {"round": "r709", "collated_on": COLLATED_ON, "consulted": CONSULTED,
              "illegible_sign_splits": {"occurrences": len(splits), "records": len(recs), "sign_context": dict(sorted(ctx.items())),
                                        "aligned": sum(1 for s in splits if s["aligned"]),
                                        "syllabic_fragment_tokens": len(frags),
                                        "fragments_flagged_in_glyph_field": len(frags) - len(unflagged),
                                        "unflagged_fragments": [list(x) for x in unflagged],
                                        "multi_sign_fragment_tokens": sum(frag_types.values()),
                                        "multi_sign_fragment_types": len(frag_types),
                                        "gorila_verified": GORILA_SPLITS, "gorila_verified_all_detected": verified_ok},
              "younger_crosscheck": younger_block,
              "erased_text": {k: {"delete": [[i, t] for i, t in v["delete"]], "ref": v["ref"], "printed": v["printed"]}
                              for k, v in ERASED_OVERLAY.items()},
              "monogram_as_syllables": {k: {"replace": [[i, tok, [t for t, _ in repl]] for i, tok, _, repl in v["replace"]],
                                            "ref": v["ref"], "printed": v["printed"]}
                                        for k, v in LOGOGRAM_OVERLAY.items()},
              "label_errata": labels, "volume_divergences": VOLUME_DIVERGENCES, "new_documents": NEW_DOCUMENTS,
              "hidden_damage": hidden,
              "rerun_fingerprint": fingerprint, "reruns_carried_forward": carried,
              "hash_order_audit_key": audit_key, "hash_order_audit": audit,
              "reruns": rows, "reproduction_failures": repro_bad, "changed": changed, "verdict": verdict,
              "edition_notes": notes, "input_hashes": hashes}
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) > 1 and sys.argv[1] == "--single":
        _single_round_cli(sys.argv[2:])
    else:
        main()
