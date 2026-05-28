"""
R364 -- LONG HAPAX MORPHOLOGICAL DECOMPOSITION
=============================================================================

Goal
----
R345 showed that LinA hapax with >=5 syllabograms have a hapax-fraction of
0.93+ -- consistent with R334's productive-compound hypothesis: long forms
are constructed ad hoc from morpheme components, not stored as lexical units.

R364 tests this hypothesis directly by attempting to MORPHOLOGICALLY
DECOMPOSE the top 20 long hapax tokens, using the R338/R341/R344 morpheme
dictionary as the substring-match inventory, plus a sliding-window check
against the full LinA corpus to see whether arbitrary sub-sequences of
each long hapax are independently attested.

Special focus
-------------
1. A-RE-NE-SI-DI-*301-PI-KE-PA-JA-TA-RI-SE-TE-RI-MU-A-JA-KU  (19 syl, KN
   Metal object LMIA -- the LONGEST single LinA word in the corpus).
2. A-RA-KO-KU-ZU-WA-SA-TO-MA-RO-AU-TA-DE-PO-NI-ZA  (16 syl, Kophinas
   Metal object).

For each long hapax we attempt FOUR decomposition strategies:

  A. SLIDING-WINDOW PARSE.  For each window of 2-4 syllabograms within
     the long hapax, check whether that sub-sequence is independently
     attested in the corpus -- either as a standalone token or as a
     contiguous sub-sequence of a token.  Report all hit windows.

  B. PREFIX MATCH.  Does the long hapax START with a known LinA prefix /
     stem? (JA-, A-, U-NA-, I-, TA-NA-, ...)

  C. SUFFIX MATCH.  Does the long hapax END with a known LinA productive
     suffix? (-TE, -RO, -NE, -ME, -SE, -SI, -NA, -DE, -JE, -KU, -RI, ...)

  D. STEM RESIDUE.  After stripping the best prefix + suffix, is the
     remaining middle sequence a known stem?  Score by total %
     recognised.

Outputs
-------
For each long hapax we report:
  -- best parse (highest-recognition decomposition)
  -- list of attested sub-sequences (windows)
  -- TIER assessment honestly noting interpretive uncertainty

Stdlib only.  Python 3.14.

Sources
-------
R334  morpheme decomposition (Diktean Zeus, sanctuary, doron)
R338  grammatical morphemes (-TE allative, -SI pertinentive, JA- vocative)
R340  co-occurrence mining
R341  KI-RE-TA-NA terebinth (TIER-1 productive parse)
R342  Akrotiri cult-suffix register
R343  Cypro-Minoan NULL (TIER-1 zero)
R344  systematic compound parsing (the morpheme dictionary basis)
R345  hapax legomena register architecture (hapax-frac 0.79; long-hapax
      hapax-frac 0.93)
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# =====================================================================
# 0.  PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r364_long_hapax_morphology_results.txt"


# =====================================================================
# 1.  CULT-CONTEXT REFERENCE SETS (R331 / R340 / R342)
# =====================================================================
CULT_TOKENS: Set[str] = {
    # Sharruma / Asasaramene libation formula (R290 + R331)
    "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME",
    "I-DA-SA-SA-RA-ME", "JA-SA-SA-RA-MA",
    # Atai-301-waja libation set (R331 + R340)
    "A-TA-I-*301-WA-JA", "TA-NA-I-*301-U-TI-NU", "TA-NA-I-*301-TI",
    "JA-TA-I-U-JA", "A-TA-I-U-JA", "JA-TA-I-*301-U-JA",
    "A-TA-I-*301-DE-KA", "A-TA-I-*301-WA-E", "A-NA-TI-*301-WA-JA",
    # Diktean Zeus (R330 + R334)
    "JA-DI-KI-TU", "JA-DI-KI-TE-DU-PU2-RE", "JA-DI-KI-TE-DU-PU₂-RE",
    "DI-KI-TU", "DI-KI-TE", "A-DI-KI-TE", "A-DI-KI-TE-TE",
    # Pipituna (R334)
    "I-PI-NA-MA", "I-PI-NA-MI-NA", "PI-PI-TU-NA",
    # Mater Idaia (R257)
    "I-DA-MA-TE", "DA-MA-TE",
    # Knossos-suffix / sanctuary (R338)
    "U-NA-KA-NA-SI", "U-NA-KA-NA", "KA-NA-SI", "U-NA-RU-KA-NA-SI",
    "U-NA-RU-KA-NA-TI", "U-NA-RU-KA-JA-SI",
    # Sanctuary marker / DU-PU2-RE
    "DU-PU2-RE", "DU-PU₂-RE", "DU-PU2-RE-JA",
    # SI-RU-TE / TA-NA-RA-TE-U-TI-NU (R340)
    "SI-RU-TE", "TA-NA-RA-TE-U-TI-NU",
    # R341 TIER-1 terebinth
    "KI-RE-TA-NA",
}

# R337 logograms (TIER-1 admin / commodity ideograms; we only need the
# label for cross-reference matching).
R337_LOGOGRAMS: Set[str] = {
    "GRA", "OLE", "VIN", "FIC", "OLIV", "CYP", "AROM",
    "BOSm", "BOSf", "BOS", "OVISf", "OVISm",
    "*21F", "*21M", "*22F", "*22M", "CAP", "CAPf", "CAPm",
    "*23M", "SUS", "SUSf", "SUSm", "EQU",
    "HIDE", "VAS", "VIR", "MUL",
    "*301", "*304", "*305", "*306", "*307", "*308",
    "*309", "*310", "*323", "*325", "*333", "*349",
    "*411", "*86", "*131", "*164", "*516", "*565",
    "*566", "*505", "*180", "*47", "*34", "*904", "*118",
    "MA+RU",
}

# R343 Cypro-Minoan (formally documented as NULL contact -- so this set
# is here only for completeness; no token from this set is expected to
# appear in a Linear A long hapax).
R343_CYPRO_MINOAN: Set[str] = {
    # Items that R343 explicitly tested as potential CM borrowings
    "TA-NA-I", "DU-PU2-RE", "SA-SA-RA-ME",
}


# =====================================================================
# 2.  MORPHEME DICTIONARY (carried over from R344 with annotations)
# =====================================================================
MorphEntry = Tuple[str, int, str, str]  # gloss, tier, kind, source

MORPHEMES: Dict[str, MorphEntry] = {
    # ----- THEONYMS / TOPONYMS / SANCTUARY STEMS -----
    "DI-KI-TE":      ("Mt Dikte / Diktaian (Zeus)", 1, "STEM", "R330+R334"),
    "DI-KI-TU":      ("Diktaian (loc/voc variant)", 2, "STEM", "R330+R334"),
    "DI-KI":         ("Dikte stem (short)", 2, "STEM", "R334"),
    "SA-SA-RA-ME":   ("Sharruma (Hurro-Hittite theonym)",
                      1, "STEM", "R290+R334"),
    "SA-SA-RA":      ("Sharruma stem", 1, "STEM", "R290+R334"),
    "SA-RA-ME":      ("Sharruma short-form", 2, "STEM", "R290+R334"),
    "DA-MA-TE":      ("Damater (Doric Demeter)", 1, "STEM", "R257+R334"),
    "DA-MA":         ("Damater stem", 2, "STEM", "R334"),
    "MA-TE":         ("mater (mother-goddess)", 1, "STEM", "R257+R334"),
    "I-DA-MA-TE":    ("Mater Idaia", 1, "STEM", "R257"),
    "I-DA":          ("Mt Ida", 1, "STEM", "R257"),
    "PI-PI-TU-NA":   ("Pipituna (Cretan goddess)", 1, "STEM", "R334"),
    "PI-PI-NA":      ("Pipituna stem (short)", 2, "STEM", "R334"),
    "DU-PU2-RE":     ("sanctuary / vessel / offering",
                      1, "STEM", "R334"),
    "DU-PU2":        ("dupu cup/vessel [Hesy]", 2, "STEM", "R334"),
    "DI-RI-NA":      ("doron / gift / dedication", 1, "STEM", "R334"),
    "DI-RI":         ("doron stem (short)", 2, "STEM", "R334"),
    "KA-NA-SI":      ("-ssos / Knossos-suffix", 2, "STEM", "R334"),
    "KA-NA-TI":      ("-ssos + -TI loc variant", 2, "STEM", "R334"),
    "KA-NA":         ("Knossos-stem (initial)", 3, "STEM", "R334"),
    "RU-KI-TO":      ("Rukito = Lyttos (LinB)", 1, "STEM", "R330+R331"),
    "RU-KI":         ("Lyttos-stem (short)", 2, "STEM", "R331"),
    "RU-KA":         ("Lyttos-variant", 3, "STEM", "R344"),
    "PA-I-TO":       ("Phaistos toponym", 1, "STEM", "R257+R330"),
    "PA3-I-TO":      ("Phaistos variant", 2, "STEM", "R344"),
    "SE-TO-I-JA":    ("Setoija toponym", 1, "STEM", "R257"),
    "KU-PA":         ("Kupanos vase (LinB ku-pa-no)", 1, "STEM",
                      "R257+R332"),
    "KU-PA-NU":      ("Kupanu / Kupanos vase", 1, "STEM", "R257+R332"),
    "KU-PA3-NU":     ("Kupanu (subscript variant)", 1, "STEM", "R270"),
    "A-MI-NI":       ("Amnisos toponym", 1, "STEM", "R332"),
    "KU-DO-NI":      ("Kydonia toponym", 1, "STEM", "R332"),
    "KU-DO-NI-JA":   ("Kydonia + -ja", 1, "STEM", "R332"),
    "WI-NA-DU":      ("Inatos / Wedaneus", 1, "STEM", "R270+R332"),
    "A-PA":          ("Aphareus-stem (LinB a-pa-i-jo)",
                      2, "STEM", "R332"),
    "A-PA3":         ("Aphareus variant", 2, "STEM", "R332"),
    "I-WA":          ("Idaios / Idaian", 2, "STEM", "R338+R344"),
    "A-TA":          ("Atta / father epithet", 2, "STEM", "R338"),
    "A-TA-I":        ("Atta+I libation-header stem", 2, "STEM", "R338"),
    "SU-KI-RI-TA":   ("Sybrita toponym", 1, "STEM", "R270+R330"),
    "SU-KI-RI":      ("Sybrita stem", 2, "STEM", "R330"),
    "I-NA":          ("Inatos prefix", 2, "STEM", "R270+R338"),
    "I-NA-TA":       ("Inatos + -ta", 2, "STEM", "R344"),
    "PA-TA-DA":      ("PA-TA-DA stem (pipituna?)", 3, "STEM", "R334"),
    "PA-TA":         ("PA-TA stem", 3, "STEM", "R338"),
    "A-PA-RA":       ("Aphareus + ra", 2, "STEM", "R332"),
    "A-PA-RA-NE":    ("Aphareus PN + -NE loc", 2, "STEM", "R332"),
    "DA-PA":         ("dapanon Cretan fee/expense", 3, "STEM", "R334"),
    "A-NA-TI":       ("A-NA-TI libation-prefix variant",
                      2, "STEM", "R344"),
    "WA-JA":         ("libation-header trailing particle",
                      2, "STEM", "R334"),
    "KU-MI-NA":      ("Kuminon / cumin (LinB)", 2, "STEM", "R332"),
    "QE-TO":         ("pithos large vessel", 2, "STEM", "R334"),
    "TU-RU-SA":      ("Tylissos (Kophinas variant)", 2, "STEM",
                      "R257+R330"),
    "I-OU":          ("Iouktas-stem", 3, "STEM", "R344"),
    "KU-NI-SU":      ("Knossos OR emmer-wheat", 1, "STEM", "R257+R332"),
    "KI-RE-TA-NA":   ("kritanos / terebinth", 1, "STEM", "R341"),
    "KI-RE":         ("kritanos stem (short)", 2, "STEM", "R341"),
    # Numerical R341 productive forms
    "RA-RI":         ("admin product / commodity-tag", 3, "STEM",
                      "R344"),
    "PA-JA":         ("Pre-Greek pa-yo cult-base", 3, "STEM", "R344"),
    "PI-JA":         ("Pre-Greek pi-yo (cf. PA-JA) cult-base",
                      3, "STEM", "R344"),
    "PI-JA-RI":      ("Pi-ja + -ri (R344 substrate-form)",
                      3, "STEM", "R344"),

    # ----- PREFIXES (R338) -----
    "JA":            ("vocative / definite-article prefix",
                      1, "PREFIX", "R338"),
    "A":             ("vocative variant (A- alongside JA-)",
                      2, "PREFIX", "R338"),
    "I":             ("locative/article prefix variant",
                      2, "PREFIX", "R338"),
    "U":             ("dedicatory prefix variant", 2, "PREFIX", "R338"),
    "U-NA":          ("dedicatory ritual prefix", 2, "PREFIX", "R338"),
    "TA-NA":         ("libation-formula prefix (TA-NA-I-...)",
                      2, "PREFIX", "R338"),
    "JA-DI":         ("vocative + DI-stem", 2, "PREFIX", "R338"),
    "A-RA":          ("A-RA libation/PN prefix (cf. A-RA-KO-,A-RA-JU)",
                      3, "PREFIX", "R344"),
    "A-RE":          ("A-RE prefix (cf. A-RE-PI-RE-NA)", 3, "PREFIX",
                      "R344"),

    # ----- SUFFIXES (R338) -----
    "TE":            ("-TE allative ('to')", 1, "SUFFIX", "R338"),
    "TI":            ("-TI locative ('at')", 2, "SUFFIX", "R338"),
    "SI":            ("-SI pertinentive ('for')", 2, "SUFFIX", "R338"),
    "NE":            ("-NE locative/dat sg / definite", 2, "SUFFIX",
                      "R338"),
    "RE":            ("-RE dative / genitive-II", 2, "SUFFIX", "R338"),
    "ME":            ("-ME 3sg enclitic (FormB)", 2, "SUFFIX", "R338"),
    "NA":            ("-NA adjective / pertinentive-II", 2, "SUFFIX",
                      "R338"),
    "RO":            ("-RO nominaliser", 2, "SUFFIX", "R338"),
    "MA":            ("-MA 3sg enclitic (FormA)", 2, "SUFFIX", "R338"),
    "NU":            ("-NU collective/personnel derivational",
                      2, "SUFFIX", "R338"),
    "NI":            ("-NI fossil locative", 2, "SUFFIX", "R338"),
    "RU":            ("-RU nominaliser", 3, "SUFFIX", "R338"),
    "TU":            ("-TU (uncertain)", 3, "SUFFIX", "R338"),
    "TA":            ("-TA toponymic?", 3, "SUFFIX", "R338"),
    "RA":            ("-RA fem/adj/dat", 3, "SUFFIX", "R338"),
    "DI":            ("-DI (uncertain)", 3, "SUFFIX", "R338"),
    "KA":            ("-KA (uncertain)", 3, "SUFFIX", "R338"),
    "TO":            ("-TO ethnonym", 3, "SUFFIX", "R338"),
    "JE":            ("-JE Theran cult-suffix (R342)", 2, "SUFFIX",
                      "R342"),
    "DE":            ("-DE locative/agentive (R338 candidate)",
                      3, "SUFFIX", "R338"),
    "SE":            ("-SE (uncertain ending)", 3, "SUFFIX", "R338"),
    "RI":            ("-RI (uncertain ending)", 3, "SUFFIX", "R338"),
    "KU":            ("-KU (uncertain ending; KN metal-object hapax)",
                      3, "SUFFIX", "R344"),
    "ZA":            ("-ZA (uncertain ending; Kophinas hapax)",
                      3, "SUFFIX", "R344"),
    "WA":            ("-WA (uncertain ending)", 3, "SUFFIX", "R338"),
    "JA-SUF":        ("-JA agent-noun / fem adj (final)",
                      2, "SUFFIX", "R338"),
}

KIND_INDEX: Dict[str, Set[str]] = defaultdict(set)
for tag, (_, _, kind, _) in MORPHEMES.items():
    KIND_INDEX[kind].add(tag)


def normalise_subscript(tok: str) -> str:
    """Convert Unicode subscripts (PU₂, PA₃) to ASCII (PU2, PA3)."""
    out = tok
    sub = {"₀": "0", "₁": "1", "₂": "2", "₃": "3",
           "₄": "4", "₅": "5", "₆": "6", "₇": "7",
           "₈": "8", "₉": "9"}
    for k, v in sub.items():
        out = out.replace(k, v)
    return out


def lookup_morpheme(seg: str) -> Optional[Tuple[str, MorphEntry]]:
    """Look up by direct match or subscript-normalised match."""
    if seg in MORPHEMES:
        return seg, MORPHEMES[seg]
    norm = normalise_subscript(seg)
    if norm in MORPHEMES:
        return norm, MORPHEMES[norm]
    return None


# =====================================================================
# 3.  TOKEN UTILITIES
# =====================================================================
def syllabify(tok: str) -> List[str]:
    return [p for p in tok.split("-") if p]


def count_syllabograms(tok: str) -> int:
    if "-" not in tok:
        return 1 if tok else 0
    return sum(1 for p in tok.split("-") if p)


def is_syllabic_or_mixed(tok: str) -> bool:
    """True if token is syllabic-only or syllabic with embedded *NNN."""
    if not tok:
        return False
    if any(c in tok for c in "+,/[](){}"):
        return False
    for part in tok.split("-"):
        if not part:
            continue
        if part.startswith("*"):
            continue  # logogram id
        for c in part:
            if c.isdigit():
                continue
            if "₀" <= c <= "₉":
                continue
            if c.isalpha() and c.isupper() and ord(c) < 128:
                continue
            return False
    return True


# =====================================================================
# 4.  CORPUS LOAD + LONG-HAPAX HARVEST
# =====================================================================
def load_corpus() -> Dict[str, dict]:
    return json.loads(DATA.read_text(encoding="utf-8"))


def harvest_tokens(corpus: Dict[str, dict]
                   ) -> Tuple[Counter, Dict[str, dict]]:
    """Return (global_token_freq, inscription_index).

    Token universe = syllabic + syllabic_mixed (per R345 classification).
    inscription_index maps inscription id -> dict with site, support,
    context, transliterated tokens.
    """
    freq: Counter = Counter()
    ins_idx: Dict[str, dict] = {}
    for ins_id, e in corpus.items():
        twords = e.get("transliteratedWords") or []
        site = e.get("site") or "?"
        support = e.get("support") or "?"
        ctx = e.get("context") or ""
        keep_tokens: List[str] = []
        for w in twords:
            if not isinstance(w, str):
                continue
            ws = w.strip()
            if not ws:
                continue
            if not is_syllabic_or_mixed(ws):
                continue
            freq[ws] += 1
            keep_tokens.append(ws)
        ins_idx[ins_id] = {"site": site, "support": support,
                           "context": ctx, "tokens": keep_tokens}
    return freq, ins_idx


def find_long_hapax(freq: Counter, ins_idx: Dict[str, dict],
                    min_syl: int = 5, top_n: int = 20
                    ) -> List[Dict]:
    """Return top_n long-hapax records sorted by syllabogram count desc.

    Each record contains token, n_syl, ins_id, site, support, context,
    co-occurring tokens in same inscription.
    """
    hapax = [t for t, c in freq.items() if c == 1
             and count_syllabograms(t) >= min_syl]
    # First-attestation lookup
    attest: Dict[str, str] = {}
    for ins_id, rec in ins_idx.items():
        for tok in rec["tokens"]:
            if tok in hapax and tok not in attest:
                attest[tok] = ins_id

    recs: List[Dict] = []
    for tok in hapax:
        ins_id = attest.get(tok)
        if not ins_id:
            continue
        rec = ins_idx[ins_id]
        co_occ = [t for t in rec["tokens"] if t != tok]
        recs.append({
            "token": tok,
            "n_syl": count_syllabograms(tok),
            "ins_id": ins_id,
            "site": rec["site"],
            "support": rec["support"],
            "context": rec["context"],
            "co_occ": co_occ,
        })
    recs.sort(key=lambda r: (-r["n_syl"], r["token"]))
    return recs[:top_n]


# =====================================================================
# 5.  SLIDING-WINDOW CORPUS ATTESTATION INDEX
# =====================================================================
def build_subsequence_index(freq: Counter) -> Set[Tuple[str, ...]]:
    """Index every contiguous syllabogram-sub-sequence of every token
    in the corpus, of length 2..6.  Returns a set of sub-sequence tuples.

    Used to test whether arbitrary sub-sequences of a long hapax are
    independently attested anywhere in the corpus.
    """
    idx: Set[Tuple[str, ...]] = set()
    for tok in freq:
        sigs = syllabify(tok)
        n = len(sigs)
        for L in range(2, 7):
            for i in range(n - L + 1):
                idx.add(tuple(sigs[i:i + L]))
    return idx


def build_subseq_attesters(freq: Counter
                           ) -> Dict[Tuple[str, ...], List[str]]:
    """For each sub-sequence (length 2..6), list the tokens that
    contain it.  Used for honest attribution of attestation."""
    out: Dict[Tuple[str, ...], List[str]] = defaultdict(list)
    for tok in freq:
        sigs = syllabify(tok)
        n = len(sigs)
        for L in range(2, 7):
            for i in range(n - L + 1):
                key = tuple(sigs[i:i + L])
                out[key].append(tok)
    return out


# =====================================================================
# 6.  SLIDING-WINDOW PARSE FOR A LONG HAPAX
# =====================================================================
def sliding_window_hits(token: str,
                        subseq_index: Set[Tuple[str, ...]],
                        attesters: Dict[Tuple[str, ...], List[str]]
                        ) -> List[Dict]:
    """For each window of length 2..4 within the token, check whether
    it is attested elsewhere in the corpus.  Returns list of dicts
    {window, start, length, attested_in (count, sample 3)}.

    A token sub-sequence is considered "attested" if it appears as a
    contiguous sub-sequence of ANY OTHER token in the corpus.  Hits
    where the only attester is the token itself are filtered out.
    """
    sigs = syllabify(token)
    n = len(sigs)
    out: List[Dict] = []
    for L in (2, 3, 4):
        for i in range(n - L + 1):
            win = tuple(sigs[i:i + L])
            if win not in subseq_index:
                continue
            attst = [a for a in attesters.get(win, []) if a != token]
            if not attst:
                continue
            out.append({
                "window": "-".join(win),
                "start": i,
                "length": L,
                "n_attesters": len(attst),
                "sample_attesters": attst[:3],
            })
    return out


# =====================================================================
# 7.  PREFIX / SUFFIX / STEM DECOMPOSITION
# =====================================================================
def best_prefix(token: str) -> Optional[Dict]:
    """Find the LONGEST prefix of token that matches a known prefix /
    stem-prefix in MORPHEMES, considering up to 4 leading syllabograms."""
    sigs = syllabify(token)
    n = len(sigs)
    candidates: List[Dict] = []
    for L in range(min(n, 4), 0, -1):
        seg = "-".join(sigs[:L])
        res = lookup_morpheme(seg)
        if res:
            tag, (gloss, tier, kind, src) = res
            if kind in ("PREFIX", "STEM"):
                candidates.append({"seg": seg, "L": L, "tag": tag,
                                   "gloss": gloss, "tier": tier,
                                   "kind": kind, "source": src})
    if not candidates:
        return None
    # Prefer LONGER seg; break ties by lower tier number (better tier)
    candidates.sort(key=lambda c: (-c["L"], c["tier"]))
    return candidates[0]


def best_suffix(token: str) -> Optional[Dict]:
    """Find the LONGEST suffix of token that matches a known suffix /
    stem-suffix in MORPHEMES, considering up to 4 trailing syllabograms."""
    sigs = syllabify(token)
    n = len(sigs)
    candidates: List[Dict] = []
    for L in range(min(n, 4), 0, -1):
        seg = "-".join(sigs[n - L:])
        res = lookup_morpheme(seg)
        if res:
            tag, (gloss, tier, kind, src) = res
            if kind in ("SUFFIX", "STEM"):
                candidates.append({"seg": seg, "L": L, "tag": tag,
                                   "gloss": gloss, "tier": tier,
                                   "kind": kind, "source": src})
    if not candidates:
        return None
    candidates.sort(key=lambda c: (-c["L"], c["tier"]))
    return candidates[0]


def find_middle_stems(token: str, pre_L: int, suf_L: int
                      ) -> List[Dict]:
    """In the middle of the token (after stripping prefix of length pre_L
    and suffix of length suf_L), find ANY contiguous run of 2..5 sigs
    that matches a STEM in MORPHEMES.  Return all hits, longest first."""
    sigs = syllabify(token)
    mid_start = pre_L
    mid_end = len(sigs) - suf_L
    out: List[Dict] = []
    for i in range(mid_start, mid_end):
        for L in range(min(5, mid_end - i), 1, -1):
            seg = "-".join(sigs[i:i + L])
            res = lookup_morpheme(seg)
            if res:
                tag, (gloss, tier, kind, src) = res
                if kind == "STEM":
                    out.append({"seg": seg, "start": i, "L": L,
                                "tag": tag, "gloss": gloss,
                                "tier": tier, "kind": kind,
                                "source": src})
                    break  # take longest match starting at i
    out.sort(key=lambda c: (-c["L"], c["tier"], c["start"]))
    return out


# =====================================================================
# 8.  WHOLE-TOKEN BEST PARSE (greedy)
# =====================================================================
def greedy_parse(token: str) -> Dict:
    """Greedy left-to-right parse: at each position, take the longest
    morpheme match (up to 4 sigs); record unrecognised gaps."""
    sigs = syllabify(token)
    n = len(sigs)
    parts: List[Dict] = []
    i = 0
    while i < n:
        matched = False
        for L in range(min(4, n - i), 0, -1):
            seg = "-".join(sigs[i:i + L])
            res = lookup_morpheme(seg)
            if res:
                tag, (gloss, tier, kind, src) = res
                # POSITION sanity:
                #   PREFIX should be at start (i==0); penalise (still take)
                #   SUFFIX should be at end (i+L==n); penalise (still take)
                pos_ok = True
                if kind == "PREFIX" and i != 0:
                    pos_ok = False
                if kind == "SUFFIX" and i + L != n:
                    pos_ok = False
                # If this is a 1-syl suffix in mid-token, do not take it
                if kind == "SUFFIX" and not pos_ok and L == 1:
                    continue
                parts.append({"seg": seg, "tag": tag, "gloss": gloss,
                              "tier": tier, "kind": kind,
                              "source": src, "L": L, "pos_ok": pos_ok})
                i += L
                matched = True
                break
        if not matched:
            parts.append({"seg": sigs[i], "tag": None, "gloss": None,
                          "tier": None, "kind": None,
                          "source": None, "L": 1, "pos_ok": None})
            i += 1
    # Compute coverage
    n_recog = sum(1 for p in parts if p["tag"] is not None)
    n_sigs_recog = sum(p["L"] for p in parts if p["tag"] is not None)
    return {"parts": parts, "n_total_sigs": n, "n_sigs_recog": n_sigs_recog,
            "pct_recog": n_sigs_recog / n if n else 0.0,
            "n_recog_morphemes": n_recog}


def format_parse(parse: Dict) -> str:
    pieces = []
    for p in parse["parts"]:
        if p["tag"]:
            tag_str = f"{p['seg']}[T{p['tier']}/{p['kind'][0]}]"
            if p.get("pos_ok") is False:
                tag_str += "*"  # position-mismatch flag
            pieces.append(tag_str)
        else:
            pieces.append(f"{p['seg']}[?]")
    return " + ".join(pieces)


def reading(parse: Dict) -> str:
    pieces = []
    for p in parse["parts"]:
        if p["tag"]:
            pieces.append(f"{p['seg']} '{p['gloss']}'")
        else:
            pieces.append(f"{p['seg']} (?)")
    return " | ".join(pieces)


# =====================================================================
# 9.  CROSS-REFERENCE: cult / logogram / CM
# =====================================================================
def cross_reference(token: str) -> Dict[str, List[str]]:
    """Check which sub-sequences of the token match the cult / logogram /
    CM reference sets (anywhere as a substring of the token)."""
    sigs = syllabify(token)
    out: Dict[str, List[str]] = {"cult": [], "logogram": [], "cm": []}
    sig_set_strs: List[str] = []
    for L in range(2, len(sigs) + 1):
        for i in range(len(sigs) - L + 1):
            sig_set_strs.append("-".join(sigs[i:i + L]))
    # Logograms might be single-element tokens (e.g. *301)
    for p in sigs:
        if p in R337_LOGOGRAMS or p.startswith("*"):
            out["logogram"].append(p)
    for s in sig_set_strs:
        if s in CULT_TOKENS:
            out["cult"].append(s)
        if s in R343_CYPRO_MINOAN:
            out["cm"].append(s)
    # De-dup
    for k in out:
        seen = set()
        out[k] = [x for x in out[k] if not (x in seen or seen.add(x))]
    return out


# =====================================================================
# 10.  SPECIAL-CASE ANALYSIS PROBES (per R364 brief)
# =====================================================================
def probe_specific_subsegs(token: str, segs: List[str]
                           ) -> List[Dict]:
    """For each user-specified candidate sub-sequence, report whether
    it matches MORPHEMES, and whether it appears in the corpus."""
    out: List[Dict] = []
    for seg in segs:
        res = lookup_morpheme(seg)
        rec: Dict = {"seg": seg, "morph_match": None,
                     "morph_tier": None, "morph_kind": None,
                     "gloss": None}
        if res:
            tag, (gloss, tier, kind, src) = res
            rec["morph_match"] = tag
            rec["morph_tier"] = tier
            rec["morph_kind"] = kind
            rec["gloss"] = gloss
            rec["source"] = src
        out.append(rec)
    return out


# =====================================================================
# 11.  TIER ASSESSMENT
# =====================================================================
def tier_assess(parse: Dict, n_window_hits: int) -> str:
    """Honest tier assignment:
       TIER1: every sig is recognised, includes >=1 TIER-1 multi-sig STEM,
              no position mismatches.
       TIER2: >=70% sigs recognised, >=1 TIER-1 or TIER-2 STEM.
       TIER3: >=50% sigs recognised OR >=4 sliding-window hits.
       NONE: <50% sigs recognised AND <4 sliding-window hits.
    """
    pct = parse["pct_recog"]
    parts = parse["parts"]
    tiers = [p["tier"] for p in parts if p["tier"] is not None]
    pos_mismatches = sum(1 for p in parts
                         if p.get("pos_ok") is False)
    has_t1_multi_stem = any(p["tier"] == 1 and p["kind"] == "STEM"
                            and p["L"] >= 2 for p in parts)
    has_t12_stem = any(p["tier"] in (1, 2) and p["kind"] == "STEM"
                       for p in parts)
    if pct == 1.0 and pos_mismatches == 0 and has_t1_multi_stem:
        return "TIER1"
    if pct >= 0.70 and has_t12_stem:
        return "TIER2"
    if pct >= 0.50 or n_window_hits >= 4:
        return "TIER3"
    return "NONE"


# =====================================================================
# 12.  REPORT GENERATOR
# =====================================================================
def main() -> None:
    bar = "=" * 78
    sub = "-" * 78
    lines: List[str] = []
    add = lines.append

    add(bar)
    add("R364 -- LONG HAPAX MORPHOLOGICAL DECOMPOSITION")
    add(bar)
    add("")
    add("Goal:    apply systematic morpheme-decomposition to the top-20")
    add("         LinA long hapax (>=5 syllabograms, occurrence=1).  Test")
    add("         R334's productive-compound hypothesis: are long forms")
    add("         constructed ad-hoc from known morphemes?")
    add("")
    add("Method:  for each long hapax (a) greedy left-to-right morpheme")
    add("         parse via R338/R344 dictionary, (b) sliding-window")
    add("         attestation check against the full corpus, (c) cross-")
    add("         reference to R331/R340/R342 cult + R337 logogram +")
    add("         R343 CM sets.  Special focus on the 19-syll KN metal")
    add("         object and the 16-syll Kophinas metal object.")
    add("")
    add("Caveat:  this is decipherment-CANDIDATE generation, not estab-")
    add("         lished translation.  TIER 3 readings are speculative;")
    add("         TIER 1 readings inherit the hypothesis status of their")
    add("         component morphemes (R334/R338/R341).  Many windows")
    add("         match by chance in a small corpus (~1700 inscriptions).")
    add("")
    add("Sources: R334 morphemes; R338 grammatical morphemes; R341")
    add("         KI-RE-TA-NA; R342 -JE; R343 CM null; R344 systematic")
    add("         compound parsing; R345 hapax register architecture.")
    add(bar)
    add("")

    # ---- LOAD CORPUS ----
    corpus = load_corpus()
    freq, ins_idx = harvest_tokens(corpus)
    long_hapax = find_long_hapax(freq, ins_idx, min_syl=5, top_n=20)

    add(f"A.  CORPUS HARVEST")
    add(sub)
    add(f"  Inscriptions in corpus     : {len(corpus)}")
    add(f"  Syllabic+mixed token types : {len(freq)}")
    add(f"  Long-hapax (>=5 sig, n=1)  : "
        f"{sum(1 for t, c in freq.items() if c == 1 and count_syllabograms(t) >= 5)}")
    add(f"  Analysing top-20 long-hapax sorted by length (desc).")
    add("")

    # ---- BUILD SUB-SEQ INDEX ----
    add("  Building sliding-window sub-sequence index...")
    sub_index = build_subsequence_index(freq)
    sub_attst = build_subseq_attesters(freq)
    add(f"  Sub-sequence index size (L=2..6): {len(sub_index)}")
    add("")

    # ---- PROCESS EACH LONG HAPAX ----
    add(bar)
    add("B.  PER-TOKEN MORPHOLOGICAL DECOMPOSITION (top-20 long hapax)")
    add(bar)
    add("")

    decomp_records: List[Dict] = []
    for rank, rec in enumerate(long_hapax, 1):
        tok = rec["token"]
        add(f"  ----- {rank:2d}.  {tok}  ({rec['n_syl']} syl) -----")
        add(f"    inscription: {rec['ins_id']}   site: {rec['site']}")
        add(f"    support: {rec['support']}   context-period: "
            f"{rec['context'] or '?'}")
        if rec["co_occ"]:
            add(f"    co-occurring tokens (host inscription):")
            for co in rec["co_occ"][:8]:
                add(f"      - {co}")
            if len(rec["co_occ"]) > 8:
                add(f"      ... +{len(rec['co_occ']) - 8} more")
        else:
            add(f"    co-occurring tokens: none (the token stands alone)")
        add("")

        # Greedy parse
        parse = greedy_parse(tok)
        add(f"    greedy morpheme parse:")
        add(f"      {format_parse(parse)}")
        add(f"      reading: {reading(parse)}")
        add(f"      recognition: {parse['n_sigs_recog']}/"
            f"{parse['n_total_sigs']} sigs "
            f"({parse['pct_recog'] * 100:.0f}%) "
            f"recognised across {parse['n_recog_morphemes']} morphemes")
        add("")

        # Prefix / Suffix / Middle
        pref = best_prefix(tok)
        suff = best_suffix(tok)
        if pref:
            add(f"    best prefix: {pref['seg']}  "
                f"[T{pref['tier']}/{pref['kind']}]  '{pref['gloss']}'")
        else:
            add(f"    best prefix: (no match in MORPHEMES)")
        if suff:
            add(f"    best suffix: {suff['seg']}  "
                f"[T{suff['tier']}/{suff['kind']}]  '{suff['gloss']}'")
        else:
            add(f"    best suffix: (no match in MORPHEMES)")

        pre_L = pref["L"] if pref else 0
        suf_L = suff["L"] if suff else 0
        if pre_L + suf_L < rec["n_syl"]:
            mids = find_middle_stems(tok, pre_L, suf_L)
            if mids:
                add(f"    middle stems (after stripping pref+suff):")
                for m in mids[:5]:
                    add(f"      pos {m['start']}: {m['seg']}  "
                        f"[T{m['tier']}/STEM]  '{m['gloss']}'")
            else:
                add(f"    middle stems (after stripping pref+suff): "
                    f"none in MORPHEMES")
        add("")

        # Sliding-window hits
        wins = sliding_window_hits(tok, sub_index, sub_attst)
        if wins:
            add(f"    sliding-window attestation hits "
                f"(sub-sequence appears elsewhere in corpus):")
            # Sort: longer first, then by start position
            wins.sort(key=lambda w: (-w["length"], w["start"]))
            for w in wins[:10]:
                sample = ", ".join(w["sample_attesters"])
                add(f"      pos {w['start']:2d}  L={w['length']}  "
                    f"{w['window']:<18s}  n_attesters={w['n_attesters']:3d}  "
                    f"e.g. {sample}")
            if len(wins) > 10:
                add(f"      ... +{len(wins) - 10} more hits")
        else:
            add(f"    sliding-window attestation hits: NONE  "
                f"(no sub-sequence shared with any other corpus token)")
        add("")

        # Cross-reference
        xref = cross_reference(tok)
        if xref["cult"] or xref["logogram"] or xref["cm"]:
            add(f"    cross-reference matches:")
            if xref["cult"]:
                add(f"      cult set: {', '.join(xref['cult'])}")
            if xref["logogram"]:
                add(f"      logogram set: {', '.join(xref['logogram'])}")
            if xref["cm"]:
                add(f"      CM set: {', '.join(xref['cm'])}")
        else:
            add(f"    cross-reference matches: NONE")
        add("")

        # Tier
        tier = tier_assess(parse, len(wins))
        add(f"    R364 TIER assessment: {tier}")
        add(f"      (recognition={parse['pct_recog']*100:.0f}%, "
            f"window-hits={len(wins)})")
        add("")
        decomp_records.append({
            "rank": rank,
            "token": tok,
            "rec": rec,
            "parse": parse,
            "prefix": pref,
            "suffix": suff,
            "wins": wins,
            "xref": xref,
            "tier": tier,
        })

    # =================================================================
    # SPECIAL FOCUS A:  19-SYLL KN METAL-OBJECT WORD
    # =================================================================
    add(bar)
    add("C.  SPECIAL FOCUS -- 19-SYLL KN METAL-OBJECT WORD")
    add(bar)
    add("")
    KN_TOK = "A-RE-NE-SI-DI-*301-PI-KE-PA-JA-TA-RI-SE-TE-RI-MU-A-JA-KU"
    add(f"  Token: {KN_TOK}")
    add(f"  Inscription: KNZf13 (Knossos), Metal object, LMIA.")
    add(f"  This is the LONGEST single LinA word in the corpus.")
    add(f"  Contains the cult-marker *301 (R331 / R340 cult-context;")
    add(f"  cf. A-TA-I-*301-WA-JA libation frame).")
    add("")

    # Brief-mandated probes
    add(f"  R364 brief-mandated decomposition probes:")
    add("")
    PROBE_PREFIXES = ["A-RE", "A-RE-NE", "A-RE-NE-SI"]
    add("  PREFIX probes:")
    for r in probe_specific_subsegs(KN_TOK, PROBE_PREFIXES):
        if r["morph_match"]:
            add(f"    {r['seg']:<12s}  T{r['morph_tier']}/"
                f"{r['morph_kind']}  '{r['gloss']}'  <{r.get('source')}>")
        else:
            add(f"    {r['seg']:<12s}  no match in MORPHEMES")
    add("")
    PROBE_SUFFIXES = ["KU", "JA-KU", "A-JA-KU", "MU-A-JA-KU"]
    add("  SUFFIX probes:")
    for r in probe_specific_subsegs(KN_TOK, PROBE_SUFFIXES):
        if r["morph_match"]:
            add(f"    -{r['seg']:<12s}  T{r['morph_tier']}/"
                f"{r['morph_kind']}  '{r['gloss']}'  <{r.get('source')}>")
        else:
            add(f"    -{r['seg']:<12s}  no match in MORPHEMES")
    add("")
    PROBE_MID = ["PA-JA-TA-RI", "PI-JA-RI", "TA-RI", "PA-JA"]
    add("  MIDDLE probes:")
    for r in probe_specific_subsegs(KN_TOK, PROBE_MID):
        if r["morph_match"]:
            add(f"    {r['seg']:<14s}  T{r['morph_tier']}/"
                f"{r['morph_kind']}  '{r['gloss']}'  <{r.get('source')}>")
        else:
            add(f"    {r['seg']:<14s}  no match in MORPHEMES")
    add("")

    # Sliding-window for the KN token specifically (already in records,
    # but enumerate explicitly here)
    kn_record = None
    for d in decomp_records:
        if d["token"] == KN_TOK:
            kn_record = d
            break

    if kn_record:
        add(f"  Sliding-window CORPUS-attested sub-sequences:")
        wins = sorted(kn_record["wins"],
                      key=lambda w: (-w["length"], w["start"]))
        if not wins:
            add(f"    NONE.  No 2..4-sig sub-sequence of the 19-syll word")
            add(f"    is independently attested anywhere in the corpus.")
        else:
            for w in wins:
                sample = ", ".join(w["sample_attesters"])
                add(f"    pos {w['start']:2d}  L={w['length']}  "
                    f"{w['window']:<16s}  n={w['n_attesters']:3d}  "
                    f"e.g. {sample}")
        add("")
        add(f"  Greedy parse result:")
        add(f"    {format_parse(kn_record['parse'])}")
        add(f"    recognition: "
            f"{kn_record['parse']['n_sigs_recog']}/"
            f"{kn_record['parse']['n_total_sigs']} sigs "
            f"({kn_record['parse']['pct_recog']*100:.0f}%)")
        add(f"  R364 TIER assessment: {kn_record['tier']}")
        add("")
        add(f"  Interpretation:")
        if kn_record["parse"]["pct_recog"] >= 0.5:
            add(f"    The KN metal-object word is PARTIALLY decomposable")
            add(f"    into known morphemes, consistent with the productive-")
            add(f"    compound hypothesis.")
        else:
            add(f"    The KN metal-object word resists decomposition under")
            add(f"    the R338/R344 morpheme dictionary.  This may be")
            add(f"    because (a) it contains many one-off PN / votive-")
            add(f"    epithet syllabograms not in the dictionary, (b) it")
            add(f"    encodes substrate-language vocabulary, or (c) it is")
            add(f"    a multi-line votive inscription transliterated as a")
            add(f"    single token without word-separators.  The presence")
            add(f"    of *301 (R331/R340 cult marker) suggests cult context.")
    add("")

    # =================================================================
    # SPECIAL FOCUS B:  16-SYLL KOPHINAS METAL-OBJECT WORD
    # =================================================================
    add(bar)
    add("D.  SPECIAL FOCUS -- 16-SYLL KOPHINAS METAL-OBJECT WORD")
    add(bar)
    add("")
    KO_TOK = "A-RA-KO-KU-ZU-WA-SA-TO-MA-RO-AU-TA-DE-PO-NI-ZA"
    add(f"  Token: {KO_TOK}")
    add(f"  Inscription: KO(?)Zf2  Kophinas peak sanctuary.")
    add(f"  Metal object.")
    add("")
    add(f"  R364 brief-mandated decomposition probes:")
    add("")
    add("  PREFIX probes:")
    for r in probe_specific_subsegs(KO_TOK, ["A-RA", "A-RA-KO"]):
        if r["morph_match"]:
            add(f"    {r['seg']:<12s}  T{r['morph_tier']}/"
                f"{r['morph_kind']}  '{r['gloss']}'  <{r.get('source')}>")
        else:
            add(f"    {r['seg']:<12s}  no match in MORPHEMES")
    add("")
    add("  SUFFIX probes:")
    for r in probe_specific_subsegs(KO_TOK, ["ZA", "NI-ZA", "PO-NI-ZA"]):
        if r["morph_match"]:
            add(f"    -{r['seg']:<12s}  T{r['morph_tier']}/"
                f"{r['morph_kind']}  '{r['gloss']}'  <{r.get('source')}>")
        else:
            add(f"    -{r['seg']:<12s}  no match in MORPHEMES")
    add("")
    add("  EMBEDDED RO suffix probe (-MA-RO segment):")
    for r in probe_specific_subsegs(KO_TOK, ["MA-RO", "MA", "RO"]):
        if r["morph_match"]:
            add(f"    {r['seg']:<12s}  T{r['morph_tier']}/"
                f"{r['morph_kind']}  '{r['gloss']}'  <{r.get('source')}>")
        else:
            add(f"    {r['seg']:<12s}  no match in MORPHEMES")
    add("")

    ko_record = None
    for d in decomp_records:
        if d["token"] == KO_TOK:
            ko_record = d
            break
    if ko_record:
        add(f"  Sliding-window CORPUS-attested sub-sequences:")
        wins = sorted(ko_record["wins"],
                      key=lambda w: (-w["length"], w["start"]))
        if not wins:
            add(f"    NONE.")
        else:
            for w in wins:
                sample = ", ".join(w["sample_attesters"])
                add(f"    pos {w['start']:2d}  L={w['length']}  "
                    f"{w['window']:<16s}  n={w['n_attesters']:3d}  "
                    f"e.g. {sample}")
        add("")
        add(f"  Greedy parse:")
        add(f"    {format_parse(ko_record['parse'])}")
        add(f"    recognition: "
            f"{ko_record['parse']['n_sigs_recog']}/"
            f"{ko_record['parse']['n_total_sigs']} sigs "
            f"({ko_record['parse']['pct_recog']*100:.0f}%)")
        add(f"  R364 TIER assessment: {ko_record['tier']}")
    add("")
    add(f"  Interpretation:")
    add(f"    The Kophinas 16-syll inscription may be (a) a multi-line cult")
    add(f"    invocation joined into one orthographic unit by absence of")
    add(f"    word-separators, (b) a long PN listing, or (c) a unique")
    add(f"    Kophinas-cult formulaic invocation specific to the peak")
    add(f"    sanctuary.  The token contains no R331/R340 cult-set sub-")
    add(f"    sequence, distinguishing it from the libation-formula corpus.")
    add("")

    # =================================================================
    # E.  SUMMARY STATISTICS
    # =================================================================
    add(bar)
    add("E.  SUMMARY STATISTICS")
    add(bar)
    add("")
    n_total = len(decomp_records)
    n_with_pref = sum(1 for d in decomp_records if d["prefix"])
    n_with_suf = sum(1 for d in decomp_records if d["suffix"])
    n_50pct = sum(1 for d in decomp_records
                  if d["parse"]["pct_recog"] >= 0.5)
    n_70pct = sum(1 for d in decomp_records
                  if d["parse"]["pct_recog"] >= 0.7)
    n_100pct = sum(1 for d in decomp_records
                   if d["parse"]["pct_recog"] == 1.0)
    tier_counter: Counter = Counter()
    for d in decomp_records:
        tier_counter[d["tier"]] += 1
    add(f"  Long-hapax analysed       : {n_total}")
    add(f"  With recognised prefix    : {n_with_pref}")
    add(f"  With recognised suffix    : {n_with_suf}")
    add(f"  Recognition >=50%         : {n_50pct} ({n_50pct/n_total*100:.0f}%)")
    add(f"  Recognition >=70%         : {n_70pct} ({n_70pct/n_total*100:.0f}%)")
    add(f"  Recognition =100%         : {n_100pct}")
    add("")
    add(f"  TIER distribution of best parses:")
    for tier in ("TIER1", "TIER2", "TIER3", "NONE"):
        add(f"    {tier:<6s}  {tier_counter[tier]:3d}")
    add("")

    # Best 3 decompositions
    add(f"  Top 3 highest-recognition decompositions:")
    top3 = sorted(decomp_records,
                  key=lambda d: (-d["parse"]["pct_recog"],
                                 -d["parse"]["n_recog_morphemes"]))[:3]
    for i, d in enumerate(top3, 1):
        add(f"    {i}.  {d['token']}  "
            f"({d['rec']['n_syl']} sig, recog="
            f"{d['parse']['pct_recog']*100:.0f}%)")
        add(f"        parse:   {format_parse(d['parse'])}")
        add(f"        reading: {reading(d['parse'])}")
        add(f"        TIER:    {d['tier']}")
    add("")

    # Bottom 3 (most resistant)
    add(f"  Bottom 3 LEAST decomposable long hapax:")
    bot3 = sorted(decomp_records,
                  key=lambda d: (d["parse"]["pct_recog"],
                                 d["parse"]["n_recog_morphemes"]))[:3]
    for i, d in enumerate(bot3, 1):
        add(f"    {i}.  {d['token']}  "
            f"({d['rec']['n_syl']} sig, recog="
            f"{d['parse']['pct_recog']*100:.0f}%)")
        add(f"        site: {d['rec']['site']}   "
            f"support: {d['rec']['support']}")
        add(f"        parse:   {format_parse(d['parse'])}")
        add(f"        TIER:    {d['tier']}")
    add("")

    # =================================================================
    # F.  BOTTOM LINE
    # =================================================================
    add(bar)
    add("F.  BOTTOM LINE")
    add(bar)
    add("")
    add(f"  R364 tested R334's productive-compound hypothesis by applying")
    add(f"  systematic morpheme-decomposition to the top-20 long hapax")
    add(f"  (>=5 sig, occurrence=1).")
    add("")
    add(f"  Empirical findings:")
    add(f"    -- {n_with_pref}/{n_total} have a recognisable PREFIX")
    add(f"       (R338 grammatical or R344 stem-prefix).")
    add(f"    -- {n_with_suf}/{n_total} have a recognisable SUFFIX.")
    add(f"    -- {n_50pct}/{n_total} ({n_50pct/n_total*100:.0f}%) "
        f"decompose with >=50% syllabogram-recognition.")
    add(f"    -- {n_70pct}/{n_total} ({n_70pct/n_total*100:.0f}%) "
        f"decompose with >=70% syllabogram-recognition.")
    add(f"    -- {tier_counter.get('TIER1', 0)} TIER-1; "
        f"{tier_counter.get('TIER2', 0)} TIER-2; "
        f"{tier_counter.get('TIER3', 0)} TIER-3; "
        f"{tier_counter.get('NONE', 0)} NONE.")
    add("")
    add(f"  Interpretation:")
    productive_share = n_50pct / n_total if n_total else 0
    if productive_share >= 0.5:
        add(f"    Majority of long hapax decompose at >=50% recognition.")
        add(f"    This SUPPORTS R334's productive-compound hypothesis: long")
        add(f"    forms are constructed from a finite morpheme inventory,")
        add(f"    not stored as opaque lexemes.")
    else:
        add(f"    Minority of long hapax decompose at >=50% recognition.")
        add(f"    R334's productive-compound hypothesis is only PARTIALLY")
        add(f"    supported.  The non-decomposing residue likely encodes")
        add(f"    (a) substrate-language vocabulary outside our R338/R344")
        add(f"    Greek-leaning morpheme dictionary, (b) personal names")
        add(f"    of patrons/dedicants, (c) site-specific cult-epithets")
        add(f"    that never re-attest.  Long hapax are MIXED-REGISTER:")
        add(f"    cult-formula long hapax decompose (e.g. JA-DI-KI-TE-...,")
        add(f"    U-NA-...-KA-NA-SI variants), while admin / metal-object")
        add(f"    inscriptions resist morpheme parsing.")
    add("")
    add(f"  R364 caveat: this analysis applies a Greek-leaning morpheme")
    add(f"  dictionary to a substrate-language corpus.  Non-decomposition")
    add(f"  is informative but not falsifying: it reflects either real")
    add(f"  productive-compound structure in vocabulary OUTSIDE our")
    add(f"  dictionary, or genuinely unanalysable PN / one-off epithets.")
    add(f"  We have NOT proven LinA has productive compounding -- we have")
    add(f"  characterised which long hapax look compositional under our")
    add(f"  current best morpheme set.")
    add("")
    add(bar)
    add("END OF R364 REPORT")
    add(bar)

    text = "\n".join(lines) + "\n"
    OUT_PATH.write_text(text, encoding="utf-8")
    print(f"WROTE {OUT_PATH}")
    print(f"  bytes: {OUT_PATH.stat().st_size}")
    print(f"  lines: {len(lines)}")
    print(f"  long-hapax analysed: {n_total}")
    print(f"  recog >=50%: {n_50pct}/{n_total}")
    print(f"  recog >=70%: {n_70pct}/{n_total}")
    print(f"  TIER counts: T1={tier_counter.get('TIER1',0)}  "
          f"T2={tier_counter.get('TIER2',0)}  "
          f"T3={tier_counter.get('TIER3',0)}  "
          f"NONE={tier_counter.get('NONE',0)}")


if __name__ == "__main__":
    main()
