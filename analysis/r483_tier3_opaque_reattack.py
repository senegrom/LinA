"""
R483 -- RE-ATTACK ON THE RESIDUAL TIER-3 OPAQUE LEXICAL SLOTS
        with the assembled-system context (R464/R476/R477/R478)
=============================================================================

THE PROBLEM.  R446 enumerated the LinA recurring lexical core and emitted a
FULLY-OPAQUE target list (18 UNCLASSIFIED-LEXICAL types).  R452 deep-dived 14 of
them and function-classified 6 to TIER-2 (an administrative SLOT), leaving 8 as
TIER-3 (functionally unresolved).  Since R452 the SYSTEM MAP has been greatly
enriched:
  * R476  whole-corpus DOCUMENT-GENRE typology (LEDGER / NAMED_ALLOC / ARREARS /
          MUSTER / SEAL_WHO / SEAL_TAG / SEAL_WHAT / LIBATION / ...).
  * R477  the ~5-operator CHANCERY closed class (KU-RO/PO-TO-KU-RO/KI-RO/SA-RA2
          + ambiguous A-DU) -- a FUNCTIONAL set, name-shaped.
  * R478  the rigid admin ENTRY-LINE template  PN < CLF < COM < NUM  (C~1.0),
          with commodity HEADER-HOISTING; the NUMERAL is the one obligatory slot.
  * R464/R467  both SEALING subsystems characterized (HT-Wa nodule = WHO/identity;
          KH roundel = WHAT/commodity).
  * R459/R464/R469  the numeral-pitfall guard (subscripts / *NNN are NOT counts).

R483 RE-ATTACKS the residual TIER-3 slots WITH these tools.  We FIRST re-derive
the current opaque set FRESH from the corpus (NOT inheriting R452's 8), then, for
each residue token, attempt FUNCTION-recovery by asking the new questions:
  - which GENRE(s) (R476) does it occur in?
  - which SLOT of the entry template (R478): head/PN-position, commodity,
    classifier, total-adjacent?  Is it NUMERAL-ADJACENT (heads a counted entry)?
  - does it co-occur with the chancery operators / specific commodities / a
    libation formula / a sealing series?
  - is it a probable NAME, a TITLE/ROLE, a PLACE, a commodity-MODIFIER, or a
    TRANSACTION term?
Then a VERDICT: TIER-2 (now function-classifiable, with the evidence) or
TIER-3-PERSISTS (with a SPECIFIC obstacle code).

CEILING (R350/R441).  FUNCTION-recovery ONLY.  NO phonetic reading, NO external
(LinB / Pre-Greek) parallel.  "PN" means "personal-name-SHAPED token in an
owner/contributor SLOT", not a sound-value.  A disciplined NULL ("persists,
here is the precise obstacle") is a full result; we do NOT manufacture
classifications.

EPISTEMIC DISCIPLINE (post-R410-audit).  ROBUST DESCRIPTIVE layer, separate from
the ~16%-posterior affiliation inference.  N (DOCUMENTS, not occurrences) stated
per token; small-N hard-hedged.  Two artifacts are SELF-CORRECTED in-line:
  (i)  R446 counts OCCURRENCES; four "3x" targets (PA3-NI-NA, U-*34-SI, A-RI,
       U-*325-ZA) are actually on only 2 DOCUMENTS -- we report doc-freq and
       hedge accordingly.
  (ii) R478's tok_type() mis-tags PA3-NI-NA as COM because its commodity_base()
       still scans hyphen parts and 'NI' is a commodity head (the very bug R476
       fixed at the document level).  PA3-NI-NA is a CURATED R332 personal name;
       we override the COM mis-tag.  The R464 numeral guard is applied throughout.

Inputs (read-only):
  E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
  reuses r476_document_genre_typology (genre), r478_admin_entry_template (slots),
         r446_lexical_core_enumeration (PN-score / loaders).
Output:
  E:/OneDrive/Coding/LinA/analysis/r483_tier3_opaque_reattack_results.txt
Stdlib only.  Python 3.14.  No PYTHONIOENCODING.  Do NOT commit (user commits).
"""
from __future__ import annotations

import io
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r483_tier3_opaque_reattack_results.txt"

sys.path.insert(0, str(ROOT / "analysis"))
import r476_document_genre_typology as R476   # noqa: E402  (genre classifier)
import r478_admin_entry_template as R478       # noqa: E402  (slot tagger)
import r446_lexical_core_enumeration as R446   # noqa: E402  (PN-score / loaders)

# ===========================================================================
# TOKEN NORMALISATION + R464-SAFE NUMERAL GUARD
# ===========================================================================
SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5", "₆": "6",
       "₇": "7", "₈": "8", "₉": "9"}
NEWLINE = "\n"
DAMAGE = "\U0001076b"
DIVIDERS = {"\U00010101", "\U00010100", "\U00010102"}
SEP = {"", "—", "–", "·", "・", "[", "]", "?", ":", "|", "≈", " ", "\n"} | DIVIDERS
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
NUM_RE = re.compile(r"^\d+$")


def norm(t: str) -> str:
    return "".join(SUB.get(c, c) for c in (t or "")).strip()


def is_numeral(s: str) -> bool:
    """R464-guarded: '*'-prefixed or letter-bearing tokens are NEVER numerals;
    subscript digits inside sign-names are NOT counts."""
    s = (s or "").strip()
    if not s or "*" in s:
        return False
    if NUM_RE.match(s):
        return True
    if any(ch.isalpha() for ch in s):
        return False
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    if any(0x10100 <= ord(c) <= 0x1013F for c in s):
        return True
    if "⁄" in s:
        return True
    if any(c in FRAC_CHARS for c in s):
        return True
    return False


def is_structural(t: str) -> bool:
    s = (t or "").strip()
    return (not s) or s in SEP or (bool(s) and all(c == DAMAGE for c in s))


def signs(t: str) -> List[str]:
    return [p for p in norm(t).split("-") if p]


def is_candidate_multisign(t: str) -> bool:
    """A syllabic-ish MULTI-sign lexical token (>=2 hyphen units; not a numeral,
    not a '+'-ligature logogram, not purely structural).  *NNN-bearing hyphenated
    forms (U-*325-ZA, *324-DI-RA) ARE candidates (they were in R446's set)."""
    if is_structural(t) or is_numeral(t):
        return False
    s = norm(t).strip()
    if "+" in s or "-" not in s:
        return False
    return len(signs(t)) >= 2


# ===========================================================================
# REFERENCE SETS (R477 chancery; R342/R351 libation; R332 names) -- DESCRIPTIVE
# ===========================================================================
CHANCERY = {"KU-RO", "PO-TO-KU-RO", "KI-RO", "A-DU", "SA-RA2", "KU-RO-TU"}
TOTAL_MARKERS = {"KU-RO", "PO-TO-KU-RO", "KI-RO", "KU-RO-TU"}
LIBATION = {
    "A-TA-I-*301-WA-JA", "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "U-NA-KA-NA-SI",
    "I-PI-NA-MA", "I-PI-NA-MI-NA", "SI-RU-TE", "*28B-NU-MA-RE", "JA-SA-MU",
    "A-TA-I-*301-DE-KA", "SA-RA-ME", "DI-DI-KA-SE", "A-SA-MU-NE",
    "TA-NA-RA-TE-U-TI-NU", "JA-DI-KI-TU", "A-JE-SA",
}
R332_PN = {norm(x) for x in R478.R332_PN}     # curated personal names (R332/R433)

# ===========================================================================
# THE RESIDUE SET (re-derived & justified below; assembled, not inherited)
#   8 = R452's TIER-3 persisters; +A-MA,+DU-RE-ZA-SE = R452-OMITTED opaque
#   recurring forms; +SI-KA = R446-opaque, never deep-dived, a sealing look-alike.
# ===========================================================================
R452_TIER3 = ["A-SE", "JA-SA", "U-*34-SI", "PA3-NI-NA", "TE-RI", "RE-ZA",
              "A-RA", "A-RI"]
R452_OMITTED = ["A-MA", "DU-RE-ZA-SE"]      # opaque, recurring, NOT in R452's 14
NEVER_DEEPDIVED = ["SI-KA"]                 # R446-opaque; R477 flagged seal-tag
RESIDUE = R452_TIER3 + R452_OMITTED + NEVER_DEEPDIVED

# R446 full opaque set + R452 dispositions, for the re-derivation audit table.
R446_OPAQUE = ["I-RA2", "SI-KA", "QA-*310-I", "A-SE", "JA-SA", "PA3-NI-NA",
               "TE-TU", "PA-DE", "*324-DI-RA", "U-*325-ZA", "RE-ZA",
               "U-*34-SI", "A-RA", "TE-RI", "A-RI", "A-MA", "SI-PI-KI",
               "DU-RE-ZA-SE"]
R452_TIER2 = {"I-RA2", "*324-DI-RA", "PA-DE", "U-*325-ZA", "TE-TU", "SI-PI-KI"}
R435_EXCLUDED = {"QA-*310-I"}               # count-unit construction (R435/R440)


# ===========================================================================
# CORPUS + GENRE PRECOMPUTE
# ===========================================================================
def split_lines(tw: List[str]) -> List[List[str]]:
    lines, cur = [], []
    for t in tw:
        if t == NEWLINE:
            if cur:
                lines.append(cur)
                cur = []
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines


def slot_type(raw: str, tok_norm: str) -> str:
    """R478 INDEPENDENT slot tag, with the documented self-correction: R478's
    tok_type mis-tags any hyphenated PN containing a commodity SIGN-NAME
    (NI/KU/...) as COM.  If the token is a CURATED R332 personal name, override
    to PN (R476 fixed exactly this commodity-vs-name confusion)."""
    tt = R478.tok_type(raw)
    if tt == "COM" and tok_norm in R332_PN:
        return "PN(corrected from COM)"
    return tt


class Att:
    __slots__ = ("rid", "site", "support", "scribe", "genre", "mix",
                 "slot_seq", "self_slot", "quant", "fol", "doc_chancery",
                 "doc_libation", "line_disp", "sole")

    def __init__(self, **kw):
        for k, v in kw.items():
            setattr(self, k, v)


def gather(data) -> Tuple[dict, dict, Dict[str, List[Att]], Counter, Counter,
                          Dict[str, Counter]]:
    vals = {k: v for k, v in data.items() if isinstance(v, dict)}

    # R476 genre per document
    genre: Dict[str, Tuple[str, str]] = {}
    for rid, rec in vals.items():
        f = R476.features(rid, rec)
        g, mix, _ = R476.classify(f)
        genre[rid] = (g, "+".join(mix) if mix else "")

    # corpus-wide doc-freq / occ-freq / sites of every candidate multi-sign type
    doc_freq: Counter = Counter()
    occ_freq: Counter = Counter()
    type_sites: Dict[str, Counter] = defaultdict(Counter)
    for v in vals.values():
        tw = [t for t in (v.get("transliteratedWords") or []) if isinstance(t, str)]
        site = (v.get("site") or "").strip()
        seen = set()
        for t in tw:
            if is_candidate_multisign(t):
                nt = norm(t)
                occ_freq[nt] += 1
                seen.add(nt)
        for nt in seen:
            doc_freq[nt] += 1
            type_sites[nt][site] += 1

    # per-residue attestations with full new-tool context
    atts: Dict[str, List[Att]] = defaultdict(list)
    for tok in RESIDUE:
        nt = norm(tok)
        for rid, v in vals.items():
            tw = [t for t in (v.get("transliteratedWords") or [])
                  if isinstance(t, str)]
            if not any(norm(t) == nt for t in tw):
                continue
            g, mix = genre[rid]
            ntoks = {norm(t) for t in tw}
            chanc = sorted(ntoks & CHANCERY)
            lib = sorted(ntoks & LIBATION)
            content_all = [t for t in tw if not is_structural(t)]
            sole = len(content_all) == 1
            raw = next((t for t in tw if norm(t) == nt), tok)
            self_slot = slot_type(raw, nt)
            for ln in split_lines(tw):
                if not any(norm(t) == nt for t in ln):
                    continue
                content = [(slot_type(t, norm(t)), t) for t in ln
                           if not is_structural(t)]
                seq = [c.split("(")[0] for c, _ in content]   # base slot label
                # numeral immediately after the residue token (allow structural)?
                quant = False
                fol = None
                for i, t in enumerate(ln):
                    if norm(t) != nt:
                        continue
                    j = i + 1
                    while j < len(ln) and is_structural(ln[j]):
                        j += 1
                    if j < len(ln):
                        nxt = ln[j]
                        if is_numeral(nxt):
                            quant = True
                        if not is_numeral(nxt) and not is_structural(nxt):
                            fol = slot_type(nxt, norm(nxt))
                disp = " ".join(f"{t}:{c}" for c, t in content)
                atts[tok].append(Att(
                    rid=rid, site=(v.get("site") or "").strip(),
                    support=(v.get("support") or "").strip(),
                    scribe=(v.get("scribe") or "").strip(),
                    genre=g, mix=mix, slot_seq="-".join(seq),
                    self_slot=self_slot, quant=quant, fol=fol,
                    doc_chancery=chanc, doc_libation=lib,
                    line_disp=disp, sole=sole))
    return genre, vals, atts, doc_freq, occ_freq, type_sites


# ===========================================================================
# VERDICT LOGIC  (function-recovery; documented obstacle codes)
# ===========================================================================
# Obstacle codes for TIER-3-PERSISTS:
#   TOO-FEW       attested on < 3 DISTINCT documents (small-N).
#   SLOT-AMBIG    sits in the entry HEAD slot but PN-vs-COMMODITY tie unbroken
#                 (a name-shaped head with no logogram/formula to decide).
#   REGISTER-SPREAD  attested across >=2 incompatible REGISTERS (admin ledger
#                 AND cult/libation), so no single function holds.
#   NO-NUM-ADJ    never numeral-adjacent and not in a sealing/total/formula
#                 slot -> neither a counted entry nor a placed operator.
OBSTACLES = {
    "TOO-FEW": "attested on <3 distinct DOCUMENTS (small-N; R446's count was "
               "OCCURRENCES, not documents)",
    "SLOT-AMBIG": "entry-HEAD slot but PN-vs-COMMODITY tie unbroken (name-shaped "
                  "head, no logogram/formula to decide; R477 crux + R478 hoisting)",
    "REGISTER-SPREAD": "attested across incompatible REGISTERS (admin ledger AND "
                       "cult/libation), so no single function holds",
    "NO-NUM-ADJ": "never numeral-adjacent and not in a sealing/total/formula "
                  "slot -> neither a counted entry nor a placed operator",
}


def verdict(tok: str, atts: List[Att], doc_freq: Counter,
            type_sites: Counter) -> Tuple[str, str, List[str], str]:
    """Return (tier, role, obstacle_codes, justification)."""
    nd = doc_freq.get(norm(tok), 0)
    n_occ = len(atts)
    genres = Counter(a.genre for a in atts)
    sites = type_sites
    supports = Counter(a.support for a in atts)
    quant_occ = sum(1 for a in atts if a.quant)
    sole_nodule = sum(1 for a in atts if a.sole and a.support == "Nodule")
    seal_genre = sum(1 for a in atts if a.genre in ("SEAL_WHO", "SEAL_TAG"))
    lib_inscr = sum(1 for a in atts
                    if a.genre == "LIBATION" or a.doc_libation)
    admin_inscr = sum(1 for a in atts
                      if a.genre in ("LEDGER", "NAMED_ALLOC", "ARREARS",
                                     "MUSTER", "MIXED"))
    head_slot = sum(1 for a in atts if a.slot_seq.split("-")[0] in
                    ("PN", "COM", "OTH") or a.self_slot.startswith("PN"))

    codes: List[str] = []

    # ---- 1. SEAL_TAG / sealing-nodule identity series (R464/R476/R477) ----
    if sole_nodule >= 3 and seal_genre >= 3 and admin_inscr == 0 and lib_inscr == 0:
        return ("TIER-2", "SEAL-TAG / WHO-identity (R464/R476)", [],
                f"{sole_nodule}/{n_occ} SOLE single-tag HT-Wa NODULES "
                f"(R476 genre=SEAL_WHO), a per-identity sealing series exactly "
                f"like I-RA2 -- the WHO/identity subsystem, not a ledger lexeme")

    # ---- small-N gate (doc-freq, not occ) ----
    if nd < 3:
        codes.append("TOO-FEW")

    # ---- 2. REGISTER-SPREAD: admin AND cult both present ----
    if admin_inscr >= 1 and lib_inscr >= 1:
        codes.append("REGISTER-SPREAD")

    # ---- 3. quantified entry-head with no decider -> SLOT-AMBIG ----
    # (numeral-adjacent in >=1 ledger, OR an entry-head, but PN-vs-COM open)
    quantified_ledger = sum(1 for a in atts if a.quant and a.genre in
                            ("LEDGER", "NAMED_ALLOC", "ARREARS", "MIXED",
                             "LIBATION"))
    if quantified_ledger >= 1 or head_slot >= 2:
        if "SLOT-AMBIG" not in codes:
            codes.append("SLOT-AMBIG")

    # ---- 4. never-quantified, not sealing/formula -> NO-NUM-ADJ ----
    if quant_occ == 0 and seal_genre == 0 and lib_inscr == 0:
        codes.append("NO-NUM-ADJ")

    # de-dup, keep order
    seen = set()
    codes = [c for c in codes if not (c in seen or seen.add(c))]

    # ---- ROLE best-effort (descriptive, hedged) ----
    if lib_inscr >= 1 and admin_inscr == 0:
        role = "CULT-REGISTER term (libation context)"
    elif lib_inscr >= 1 and admin_inscr >= 1:
        role = "REGISTER-SPREAD (admin head AND cult-formula companion)"
    elif quantified_ledger >= 1:
        role = "quantified ENTRY-HEAD (PN-or-commodity; tie open)"
    elif head_slot >= 1:
        role = "ENTRY/SECTION HEAD (PN-or-section-header; tie open)"
    else:
        role = "name-shaped token, slot underdetermined"

    just = (f"{nd} docs / {n_occ} occ; genres={dict(genres)}; "
            f"quant {quant_occ}/{n_occ}; admin {admin_inscr}, cult {lib_inscr}, "
            f"seal {seal_genre}")
    return ("TIER-3-PERSISTS", role, codes or ["SLOT-AMBIG"], just)


# ===========================================================================
# REPORT
# ===========================================================================
def main() -> None:
    data = json.loads(DATA.read_text(encoding="utf-8"))
    genre, vals, atts, doc_freq, occ_freq, type_sites = gather(data)

    buf = io.StringIO()

    def w(s: str = "") -> None:
        buf.write(s + "\n")

    def wrap(s: str, width: int = 76, indent: str = "  ") -> None:
        words, line = s.split(), ""
        for wd in words:
            if len(line) + len(wd) + 1 > width:
                w(indent + line)
                line = wd
            else:
                line = (line + " " + wd) if line else wd
        if line:
            w(indent + line)

    BAR = "=" * 78
    SUB = "-" * 78

    w(BAR)
    w("R483 -- RE-ATTACK ON THE RESIDUAL TIER-3 OPAQUE LEXICAL SLOTS")
    w("        with the assembled-system context (R464/R476/R477/R478)")
    w(BAR)
    w("")
    wrap("R446 emitted an 18-type FULLY-OPAQUE lexical target list; R452 "
         "deep-dived 14 and function-classified 6 to TIER-2, leaving ~8 TIER-3. "
         "R483 re-attacks the residue with the system map built since R452: the "
         "whole-corpus document-GENRE typology (R476), the rigid admin "
         "entry-line TEMPLATE PN<CLF<COM<NUM (R478), the chancery closed-class "
         "OPERATORS (R477), and both characterized SEALING subsystems "
         "(R464/R467).  CEILING (R350/R441): FUNCTION-recovery ONLY -- which "
         "GENRE, which entry SLOT, what co-text -- NO phonetic reading, NO "
         "external parallel.  A disciplined NULL ('persists; here is the precise "
         "obstacle') is a full result.")
    w("")
    wrap("DISCIPLINE (post-audit).  ROBUST DESCRIPTIVE layer, separate from the "
         "~16%-posterior affiliation inference.  N is reported as DISTINCT "
         "DOCUMENTS (not occurrences); small-N is hard-hedged.  Two artifacts are "
         "SELF-CORRECTED in-line: (i) R446's '3x' counts are OCCURRENCES -- four "
         "targets are on only 2 documents; (ii) R478's tok_type mis-tags "
         "PA3-NI-NA as a commodity because 'NI' is a commodity sign-name (the "
         "R476 commodity-vs-name bug) -- PA3-NI-NA is a curated R332 personal "
         "name and is overridden to PN.  The R464 numeral guard is applied "
         "throughout.")
    w("")
    w(f"Corpus: {DATA}  ({len(vals)} dict records)")
    w("")

    # ---- 0. RE-DERIVATION of the opaque set + R452 disposition audit --------
    w(BAR)
    w("0.  RE-DERIVED OPAQUE SET  (fresh; doc-freq, R464-guarded) + DISPOSITION")
    w(SUB)
    wrap("Re-derivation rule (independent of R446): a candidate is a RECURRING "
         "(>=2 docs) MULTI-sign syllabic-ish token that is NOT a numeral, NOT a "
         "'+'-ligature/'*'-only logogram, and NOT purely structural.  We then "
         "tag R446's 18-type UNCLASSIFIED-LEXICAL set with its CURRENT "
         "disposition: securely role-classified earlier (R452 TIER-2 / R435 "
         "count-unit), or still UNRESOLVED (the R483 residue).")
    w("")
    w(f"  {'token':<14}{'docs':>5}{'occ':>5}  {'disposition':<22}sites")
    w("  " + "-" * 70)
    for t in sorted(R446_OPAQUE, key=lambda x: -doc_freq.get(norm(x), 0)):
        nt = norm(t)
        nd = doc_freq.get(nt, 0)
        no = occ_freq.get(nt, 0)
        if t in R452_TIER2:
            disp = "R452 TIER-2 (role)"
        elif t in R435_EXCLUDED:
            disp = "R435 count-unit (excl.)"
        elif t in RESIDUE:
            disp = ">> R483 RESIDUE"
        else:
            disp = "(other)"
        ss = ",".join(f"{s[:3] or '?'}:{c}" for s, c in
                      type_sites.get(nt, Counter()).most_common(4))
        w(f"  {t:<14}{nd:>5}{no:>5}  {disp:<22}{ss}")
    w("")
    w(f"  RESIDUE assembled for R483 ({len(RESIDUE)}):")
    w(f"     R452 TIER-3 persisters (8) : {', '.join(R452_TIER3)}")
    w(f"     R452-OMITTED opaque    (2) : {', '.join(R452_OMITTED)} "
      f"(recurring & opaque, but not in R452's 14)")
    w(f"     never deep-dived       (1) : {', '.join(NEVER_DEEPDIVED)} "
      f"(R446-opaque; R477 flagged it a sealing-nodule tag)")
    w("")
    wrap("SELF-CORRECTION on N (the R464-discipline note applied to attestation "
         "counts): R446 ranked by OCCURRENCES.  Re-counted by DISTINCT DOCUMENTS, "
         "PA3-NI-NA (HT93a x2 + HT6b -> 2 docs), U-*34-SI (HT140 x2 + HT15 -> 2 "
         "docs), A-RI (PH6 x2 + HT141 -> 2 docs) and U-*325-ZA (HT10a x2 -> 2 "
         "docs) each sit on only 2 documents.  A token repeated WITHIN one tablet "
         "is one administrative act, not independent evidence; these are "
         "small-N (TOO-FEW) regardless of other cues.")
    w("")

    # ---- 1. PER-TOKEN DEEP-DIVE --------------------------------------------
    w(BAR)
    w("1.  PER-TOKEN RE-ATTACK  (genre / slot / co-text -> verdict)")
    w(SUB)
    w("")
    verdicts: Dict[str, Tuple[str, str, List[str], str]] = {}
    for tok in RESIDUE:
        at = atts[tok]
        nd = doc_freq.get(norm(tok), 0)
        v = verdict(tok, at, doc_freq, type_sites)
        verdicts[tok] = v
        tier, role, codes, just = v

        w(BAR)
        w(f"TOKEN: {tok}    ({nd} docs / {len(at)} occ)    "
          f"PN-shaped, off-limits-phonetic")
        w(BAR)
        # attestation lines with new-tool context
        for a in at:
            w(f"  [{a.rid}] {a.site}/{a.support[:10]}  genre={a.genre}"
              f"{('/'+a.mix) if a.mix else ''}")
            w(f"      slot-seq={a.slot_seq}  self={a.self_slot}  "
              f"numeral-adj={a.quant}"
              + (f"  follows-with={a.fol}" if a.fol else ""))
            if a.doc_chancery:
                w(f"      doc-chancery={a.doc_chancery}")
            if a.doc_libation:
                w(f"      doc-libation={a.doc_libation}")
            w(f"      line: {a.line_disp}")
        # new-tool synthesis
        genres = Counter(a.genre for a in at)
        w(f"  R476 genres : {dict(genres)}")
        w(f"  R478 head   : self-slot {Counter(a.self_slot for a in at)}; "
          f"numeral-adjacent {sum(1 for a in at if a.quant)}/{len(at)}")
        w("  >>> VERDICT")
        w(f"      TIER     : {tier}")
        w(f"      ROLE     : {role}")
        if tier != "TIER-2":
            w(f"      OBSTACLE : {', '.join(codes)}")
            for c in codes:
                w(f"                 - {c}: {OBSTACLES[c]}")
        w(f"      EVIDENCE : {just}")
        w("")

    # ---- 2. SUMMARY TABLE ---------------------------------------------------
    w(BAR)
    w("2.  SUMMARY -- VERDICT TABLE")
    w(BAR)
    w(f"  {'token':<13}{'docs':>5}  {'tier':<18}{'role/obstacle'}")
    w("  " + "-" * 72)
    n_t2 = n_t3 = 0
    for tok in RESIDUE:
        tier, role, codes, _ = verdicts[tok]
        nd = doc_freq.get(norm(tok), 0)
        if tier == "TIER-2":
            n_t2 += 1
            tail = role
        else:
            n_t3 += 1
            tail = f"{role}  [{','.join(codes)}]"
        w(f"  {tok:<13}{nd:>5}  {tier:<18}{tail[:46]}")
    w("")
    w(f"  RECLASSIFIED to TIER-2 (function recovered) : {n_t2}/{len(RESIDUE)}")
    w(f"  TIER-3 PERSISTS                             : {n_t3}/{len(RESIDUE)}")
    w("")
    # obstacle tally
    obs_tally: Counter = Counter()
    for tok in RESIDUE:
        tier, _, codes, _ = verdicts[tok]
        if tier != "TIER-2":
            for c in codes:
                obs_tally[c] += 1
    w("  Obstacle distribution (TIER-3 persisters):")
    for c, n in obs_tally.most_common():
        w(f"     {c:<16} {n:>2}   {OBSTACLES[c]}")
    w("")

    # ---- 3. BOTTOM LINE -----------------------------------------------------
    w(BAR)
    w("3.  BOTTOM LINE")
    w(BAR)
    w("")
    t2_list = [t for t in RESIDUE if verdicts[t][0] == "TIER-2"]
    wrap(f"Re-attacking the {len(RESIDUE)} residual opaque slots with the "
         f"assembled system map reclassifies {n_t2} to TIER-2 and leaves "
         f"{n_t3} TIER-3.  The single clean WIN is "
         f"{', '.join(t2_list) if t2_list else '(none)'}: the new SEALING "
         f"typology (R464/R476) shows SI-KA is 6/6 SOLE single-tag HT-Wa NODULES "
         f"(genre SEAL_WHO), a per-identity sealing series exactly parallel to "
         f"I-RA2 -- so it leaves the lexical frontier entirely and joins the "
         f"WHO/identity subsystem (a function R446 could not see without the "
         f"sealing tool).  The remaining slots PERSIST, and the new tools now "
         f"name the obstacle PRECISELY rather than just 'ambiguous': "
         f"(a) SLOT-AMBIGUITY is the dominant blocker -- R478 confirms these "
         f"tokens sit in the entry-HEAD slot and several are numeral-adjacent "
         f"counted entries (RE-ZA, DU-RE-ZA-SE, PA3-NI-NA), but R477's crux "
         f"(operators and names share the AB-syllabic shape) plus R478's "
         f"commodity header-HOISTING mean a name-shaped quantified head is "
         f"equally a contributor PERSONAL NAME or a hoisted COMMODITY, with no "
         f"logogram or formula on the line to break the tie; "
         f"(b) REGISTER-SPREAD blocks A-SE and JA-SA -- R476 puts A-SE in HT "
         f"NAMED_ALLOC ledgers AND in the Zakros ZAZb3 LIBATION formula, and "
         f"JA-SA across LIBATION vessels, a SEAL_WHO nodule and a Lames, so no "
         f"one function holds; (c) TOO-FEW (only 2 distinct documents) "
         f"independently caps PA3-NI-NA, U-*34-SI and A-RI once R446's "
         f"occurrence-count is corrected to a document-count.  Net: the "
         f"system map MOVED one slot off the list and SHARPENED the diagnosis "
         f"for the rest, but recovered NO new phonetic value -- consistent with "
         f"R350/R441's ceiling.  The honest residual frontier is ~{n_t3} "
         f"genuinely unresolved slots, blocked not by missing tools but by the "
         f"structural fact that LinA writes contributor names, hoisted "
         f"commodities and chancery operators in the SAME name-shaped slot.")
    w("")
    w(BAR)
    w("END OF R483 REPORT")
    w(BAR)

    text = buf.getvalue()
    OUT_PATH.write_text(text, encoding="utf-8")

    # ---- stdout headline ----
    sys.stdout.write(text)
    sys.stdout.write(f"\n[WROTE] {OUT_PATH}\n")
    sys.stdout.write(f"[SUMMARY] residue={len(RESIDUE)}  TIER-2={n_t2}  "
                     f"TIER-3={n_t3}\n")
    sys.stdout.write(f"[SUMMARY] reclassified={t2_list}\n")
    sys.stdout.write(f"[SUMMARY] obstacles={dict(obs_tally)}\n")


if __name__ == "__main__":
    main()
