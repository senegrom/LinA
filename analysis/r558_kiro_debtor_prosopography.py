#!/usr/bin/env python3
"""R558 -- THE KI-RO DEBTOR LISTS: A PROSOPOGRAPHY OF THE ARREARS POPULATION
===============================================================================
Prior rounds mapped KI-RO ("owed"/deficit -- functional reading, no phonetic
claim) DOCUMENT-structurally (r459/r469: 6 sub-forms) and ARCHIVE-level
(r533: 11 dossiers, tier-coherent, no flow reconciliation).  NEW here: the
DEBTOR POPULATION itself has never been studied -- which name-forms owe, how
much, how often; whether the same name-forms recur across DIFFERENT arrears
documents (repeat debtors = the only place the corpus could show
cross-document accountability for INDIVIDUALS, given r520's flow-null found
only HUB recurrence); and whether debtor names are compositionally ordinary
admin names (r545 machinery).

Method anchors:
  * EXACT-TOKEN operator matching (r550 lesson: r533's doc flag substring-
    matched KU-RO inside PO-TO-KU-RO; we match whole tokens only and print
    the near-miss census).
  * R464 numeral guard (isdecimal, never isdigit; *NNN / subscripts never
    numerals).
  * r547/r538 damage protocol (lacuna U+1076B on token or parallel glyph;
    boundary-insecure neighbours flagged).
  * ZA gate (r529/r534): ZA<digit> records are ledger tablets despite the
    bulk support mistag -- applied to the corpus-absence statement.
  * r538 variant rules for repeat-debtor adjudication (one-edit families,
    stream classes, lexical-contamination caveat).
  * >=2000 permutations for every null (degree-preserving rewiring,
    type-draw, label permutation).

FIREWALL: function-level claims only.  "Name-form" = a sign sequence in a
personal-name SLOT; no identity, reading, or affiliation claim anywhere.

Stdlib only.  Run:
  D:/PyEnv/p14/Scripts/python.exe E:/OneDrive/Coding/LinA/analysis/r558_kiro_debtor_prosopography.py
Writes: E:/OneDrive/Coding/LinA/analysis/r558_kiro_debtor_prosopography_results.txt
"""
from __future__ import annotations

import json
import math
import random
import re
import sys
import time
from collections import Counter, defaultdict
from fractions import Fraction

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r558_kiro_debtor_prosopography_results.txt"

SEED = 5582026
B_PERM = 2000
rng = random.Random(SEED)
T0 = time.time()

_L: list[str] = []


def w(s=""):
    _L.append(s)


def wrap(text, width=78, indent="  "):
    out, cur = [], ""
    for word in text.split():
        if len(cur) + len(word) + 1 > width - len(indent):
            out.append(indent + cur)
            cur = word
        else:
            cur = (cur + " " + word).strip()
    if cur:
        out.append(indent + cur)
    return out


def wpar(text):
    for ln in wrap(text):
        w(ln)


def prog(msg):
    print("[%6.1fs] %s" % (time.time() - T0, msg), flush=True)


BAR = "=" * 78
SUB = "-" * 78

# ---------------------------------------------------------------------------
# token machinery (r469/r545 conventions)
# ---------------------------------------------------------------------------
KIRO, KURO, POTOKURO = "KI-RO", "KU-RO", "PO-TO-KU-RO"
LACUNA = "\U0001076b"
WORDDIV = "\U00010101"
WORDDIV2 = "\U00010100"
RULE = "—"  # em-dash section rule
PUNCT = {WORDDIV, WORDDIV2, "", "·", "|", ":", "–", "?"}
SUBMAP = {"₀": "0", "₁": "1", "₂": "2", "₃": "3",
          "₄": "4", "₅": "5", "₆": "6", "₇": "7",
          "₈": "8", "₉": "9"}
APPROX = "≈"

FRAC_VALUE = {
    "¹⁄₂": Fraction(1, 2), "¹⁄₄": Fraction(1, 4),
    "³⁄₄": Fraction(3, 4), "¹⁄₃": Fraction(1, 3),
    "¹⁄₅": Fraction(1, 5), "¹⁄₆": Fraction(1, 6),
    "¹⁄₈": Fraction(1, 8), "¹⁄₁₆": Fraction(1, 16),
    "³⁄₈": Fraction(3, 8), "⅝": Fraction(5, 8),
    "13/20": Fraction(13, 20), "1/2": Fraction(1, 2), ".3": Fraction(3, 10),
}


def norm(t):
    return "".join(SUBMAP.get(c, c) for c in t)


def is_punct(t):
    if not isinstance(t, str):
        return True
    if t in PUNCT:
        return True
    if t and all(c == LACUNA for c in t):
        return True
    return False


def safe_int(tok):
    """R464 guard: isdecimal + safe int; subscripts/star-ids never numerals."""
    if not isinstance(tok, str):
        return None
    t = tok.strip()
    if not t or not t.isdecimal():
        return None
    try:
        return int(t)
    except ValueError:
        return None


def is_glyph_fraction(tok):
    """Raw Aegean fraction glyph token (U+10740..1075F), unvalued unless in
    FRAC_VALUE (r507/r533: only a handful of codepoints are pinned)."""
    t = tok.strip()
    if not t:
        return False
    return all(0x10740 <= ord(c) <= 0x1075F for c in t)


def tok_damaged(tok, glyph):
    if isinstance(tok, str) and (LACUNA in tok or "[" in tok or "?" in tok):
        return True
    if isinstance(glyph, str) and LACUNA in glyph:
        return True
    return False


def parse_quantity(pairs):
    """pairs = [(tok, glyph), ...] -> dict(val, has, frac, approx, unval, vdmg).
    Integer + additive editorial fraction tokens; raw glyph fractions are
    UNVALUED markers (value floor 0)."""
    total = Fraction(0)
    has = frac = approx = unval = vdmg = False
    for tok, gly in pairs:
        if not isinstance(tok, str):
            continue
        t = tok.strip()
        if t in PUNCT or t == "\n" or t == RULE:
            continue
        iv = safe_int(t)
        if iv is not None:
            total += iv
            has = True
            if tok_damaged(tok, gly):
                vdmg = True
            continue
        base = t.replace(APPROX, "").strip()
        if base in FRAC_VALUE:
            total += FRAC_VALUE[base]
            has = frac = True
            approx = approx or (APPROX in t)
            if tok_damaged(tok, gly):
                vdmg = True
            continue
        if is_glyph_fraction(t):
            has = frac = unval = True
            continue
    return {"val": total if has else None, "has": has, "frac": frac,
            "approx": approx, "unval": unval, "vdmg": vdmg}


def fmt_q(q, unval=False):
    if q is None:
        return "--"
    if q.denominator == 1:
        s = str(q.numerator)
    else:
        whole = q.numerator // q.denominator
        rem = q - whole
        s = ("%d+%d/%d" % (whole, rem.numerator, rem.denominator)
             if whole else "%d/%d" % (q.numerator, q.denominator))
    return s + ("+?" if unval else "")


# --- sign scaffold (r545) ---------------------------------------------------
AB_SYLL = set(
    "A E I O U DA DE DI DO DU JA JE JU JO JI KA KE KI KO KU MA ME MI MO MU "
    "NA NE NI NO NU PA PE PI PO PU QA QE QI QO RA RE RI RO RU SA SE SI SO SU "
    "TA TE TI TO TU WA WE WI WO ZA ZE ZO ZU RA2 RA3 PA2 PA3 PI2 PU2 TA2 QA2 "
    "A2 AI AU RE2 DWE TWE NWA".split()
)

OPERATORS = {"KU-RO", "KI-RO", "PO-TO-KU-RO", "SA-RA2", "A-DU", "SA-RA",
             "I-RA2", "SI-KA", "KU-RO-TU", "TO-SO", "PO-TO"}
R461_FUNC = {"DA-KA", "DA-QE-RA", "JE-DI", "KA-U-DE-TA", "KU-PA",
             "MA-KA-RI-TE", "PI-TA-KA-SE"}
TOPONYMS = {"PA-I-TO", "KU-DO-NI", "SU-KI-RI-TA", "SE-TO-I-JA", "U-MI-NA-SI",
            "I-DA", "DI-KI-TE", "PA-I-TO-NA", "SU-KI-RI-TE-I-JA",
            "KU-TA-I-TO", "RU-KI-TO", "A-MI-NI-SO"}
CULT_READ = {"JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME",
             "I-DA-SA-SA-RA-ME", "I-DA-MA-TE", "DA-MA-TE"}
FORMULA = {
    "A-TA-I-*301-WA-JA", "TA-NA-I-*301-U-TI-NU", "TA-NA-I-*301-TI",
    "A-NA-TI-*301-WA-JA", "*301-WA-JA", "*301-WA", "A-TA-I-*301",
    "U-NA-KA-NA-SI", "U-NA-KA-NA", "I-PI-NA-MA", "I-PI-NA-MI-NA",
    "PI-PI-TU-NA", "JA-DI-KI-TU", "JA-DI-KI-TE", "A-DI-KI-TE", "DI-KI-TU",
    "SI-RU-TE", "TA-NA-RA-TE-U-TI-NU", "DU-PU2-RE", "DU-PU2-RE-JA",
    "TU-RU-SA", "DU-RA-RE", "A-JE-SA", "I-NA-JA-PA-QA", "JA-SA-MU",
    "*28B-NU-MA-RE", "A-JA", "NU-RO", "SA-SA-ME",
    "JA-SA", "NA-SI", "SI-RU", "I-PI", "U-NA-KA", "SA-RA-ME",
    "SE-KA-NA-SI", "A-SA-SA-RA", "I-DA-A", "A-DI-KI-TE-TE",
    "JA-SA-SA-RA-MA", "JA-SA-U-NA-KA-NA-SI", "U-NA-RU-KA-JA-SI",
    "U-NA-RU-KA-NA-SI", "U-NA-RU-KA-NA-TI", "JA-DI-KI-TE-TE-DU-PU2-RE",
}
FUNCTION_EXCLUDE = OPERATORS | R461_FUNC | TOPONYMS | CULT_READ | FORMULA

COMMODITY_HEADS = ("GRA", "OLE", "OLIV", "VIN", "FIC", "CYP", "VIR", "MUL",
                   "CAPm", "CAP", "BOS", "OVIS", "SUS", "TELA", "TEL", "HIDE",
                   "LANA", "AROM", "CROC", "FAR")
EXACT_COMMODITY = {"NI", "KU"}


def commodity_of(tok):
    if not isinstance(tok, str):
        return None
    t = tok.strip()
    if t in EXACT_COMMODITY:
        return t
    for h in COMMODITY_HEADS:
        if t.startswith(h):
            return h
    return None


def clean_token_ok(t):
    """r538 guard (i): no lacuna/'?'/brackets/odd chars in transliteration."""
    if any(c in t for c in (LACUNA, "?", "[", "]")):
        return False
    for c in t:
        if not ((c.isascii() and (c.isalnum() or c in "-*")) or c in SUBMAP):
            return False
    return not any(c.islower() for c in t if c.isascii())


def pn_shape(nt):
    """>=2 signs, every segment an AB syllabogram, not operator/formula/
    toponym/cult-read (r497/r490/r545 convention).  nt must be norm()ed."""
    if nt in FUNCTION_EXCLUDE:
        return False
    segs = nt.split("-")
    if len(segs) < 2:
        return False
    return all(s in AB_SYLL for s in segs)


def head_kind(nt):
    """Classify a row-head token (norm()ed)."""
    if nt in OPERATORS:
        return "OPERATOR"
    if nt in TOPONYMS:
        return "TOPONYM-ANCHOR"
    if nt in R461_FUNC:
        return "FUNC-WORD(r461)"
    if nt in FORMULA or nt in CULT_READ:
        return "FORMULA-HOMOGRAPH"
    if commodity_of(nt):
        return "COMMODITY"
    if "+" in nt:
        return "LIGATURE"
    segs = nt.split("-")
    if len(segs) == 1:
        return "SIGLUM-1SIGN" if nt in AB_SYLL else "STAR/OBJECT"
    if any(s.startswith("*") for s in segs):
        return "STAR-BEARING"
    if all(s in AB_SYLL for s in segs):
        return "PN"
    return "LOGO-BEARING"


def eligible(nt):
    return pn_shape(nt)


def collapse(sign):
    return re.sub(r"\d+$", "", sign)


_CV_RE = re.compile(r"^([BCDFGHJKLMNPQRSTVWZ]+)?([AEIOU])$")
PLACE = {"p": "LAB", "m": "LAB", "w": "LAB", "t": "COR", "d": "COR",
         "n": "COR", "s": "COR", "z": "COR", "r": "COR", "k": "DOR",
         "q": "DOR", "j": "PAL", "tw": "CPX", "nw": "CPX", "dw": "CPX"}


def cv(sign):
    base = collapse(sign)
    if base in ("AI", "AU"):
        return ("", base.lower())
    m = _CV_RE.match(base)
    if m:
        return ((m.group(1) or "").lower(), m.group(2).lower())
    return (None, None)


def initial_class(signs):
    ons, _ = cv(signs[0])
    if ons is None:
        return "?"
    if ons == "":
        return "V"
    return PLACE.get(ons, "CPX")


def final_vowel(signs):
    _, v = cv(signs[-1])
    if v is None:
        return "?"
    return "diph" if v in ("ai", "au") else v


# ---------------------------------------------------------------------------
# corpus load + line model
# ---------------------------------------------------------------------------
prog("loading corpus")
with open(CORPUS, encoding="utf-8") as fh:
    RAW = json.load(fh)
records = {k: v for k, v in RAW.items() if isinstance(v, dict)}


def doc_lines(rec):
    """[(tok, glyph), ...] per line; parallel words[] array when aligned."""
    tw = rec.get("transliteratedWords") or []
    gw = rec.get("words") or []
    par = len(tw) == len(gw)
    lines, cur = [], []
    for i, t in enumerate(tw):
        g = gw[i] if par else ""
        if t == "\n":
            if cur:
                lines.append(cur)
                cur = []
        else:
            cur.append((t, g))
    if cur:
        lines.append(cur)
    return lines


def line_head(pairs):
    """(head_tok, head_glyph, rest_pairs) skipping leading dividers."""
    for i, (t, g) in enumerate(pairs):
        if is_punct(t) or t == RULE:
            continue
        return t, g, pairs[i + 1:]
    return None, None, []


def dossier_of(name):
    m = re.match(r"^(HT\d+(?:\+\d+)?)([ab])?$", name)
    return m.group(1) if m else name


# ===========================================================================
# SECTION 0 -- EXACT-TOKEN CENSUS
# ===========================================================================
prog("section 0: exact-token census")
occ_count = 0
kiro_docs = []
near_miss = Counter()
site_count = Counter()
support_count = Counter()
za_tablets = 0
for rid, rec in records.items():
    name = rec.get("name") or rid
    tw = rec.get("transliteratedWords") or []
    n_here = 0
    for t in tw:
        if not isinstance(t, str):
            continue
        ts = t.strip()
        if ts == KIRO:
            n_here += 1
        elif KIRO in ts:
            near_miss[ts] += 1
    if re.match(r"^ZA\d+[ab]?$", name):
        za_tablets += 1
    if n_here:
        occ_count += n_here
        kiro_docs.append(name)
        site_count[rec.get("site") or "?"] += n_here
        support_count[rec.get("support") or "?"] += n_here
kiro_docs.sort()
dossiers = sorted({dossier_of(d) for d in kiro_docs})
phys = sorted({re.sub(r"[ab]$", "", d) for d in kiro_docs})

w(BAR)
w("R558 -- THE KI-RO DEBTOR LISTS: A PROSOPOGRAPHY OF THE ARREARS POPULATION")
w(BAR)
w("")
w("Corpus: %s  (%d records)" % (CORPUS, len(records)))
w("Seed=%d   permutations per null >= %d" % (SEED, B_PERM))
w("")
wpar("WHAT IS NEW.  r469 mapped KI-RO document-structurally (6 sub-forms); "
     "r533 reconciled the archive flows (11 dossiers; operators are tiers, "
     "not a flow system); r526 priced the deficit numerals (ragged = exact "
     "arrears); r520 found NO cross-document transaction linkage beyond hub "
     "recurrence.  R558 is the first study of the DEBTOR POPULATION itself: "
     "the per-person (name-form, deficit) ledger rows, the census of who "
     "owes what, the repeat-debtor test against the r520 hub-recurrence "
     "baseline (degree-preserving rewiring), r538 variant adjudication of "
     "every candidate match, an r545-machinery composition comparison of "
     "debtor names vs the general admin onomasticon, and the people-vs-goods "
     "split of what is owed.")
w("")
wpar("FIREWALL.  Function-level claims only.  'Debtor name-form' = a sign "
     "sequence in a personal-name slot of an arrears context.  No identity, "
     "no phonetic reading, no affiliation claim.")
w("")
w(BAR)
w("0.  THE ARREARS CORPUS -- EXACT-TOKEN CENSUS  (r550 discipline)")
w(BAR)
w("")
w("  exact-token KI-RO occurrences : %d   (published r477/r493/r550: 16)" % occ_count)
w("  KI-RO face-documents          : %d   (published: 12)" % len(kiro_docs))
w("  docs: %s" % ", ".join(kiro_docs))
w("  physical tablets (a/b merged) : %d   (r550/r534/r535: 11)" % len(phys))
w("  dossiers (sides joined, r533) : %d   (r533: 11)" % len(dossiers))
w("  site distribution             : %s"
  % ", ".join("%s=%d" % kv for kv in site_count.most_common()))
w("  support distribution          : %s"
  % ", ".join("%s=%d" % kv for kv in support_count.most_common()))
w("  ZA gate (r529/r534): %d ZA<digit> ledger-tablet records in corpus;"
  % za_tablets)
w("     exact-token KI-RO on them: 0 -> the deficit operator is absent from")
w("     the (gated) Zakros tablet archive, as from KH (r533 E1).")
w("  NEAR-MISS tokens containing 'KI-RO' as a substring (NEVER counted --")
w("     the r550 lesson; a substring flag would silently inflate the census):")
if near_miss:
    for t, c in near_miss.most_common():
        w("       %-20s x%d" % (t, c))
else:
    w("       (none in corpus)")
ok_census = (occ_count == 16 and len(kiro_docs) == 12
             and len(phys) == 11 and len(dossiers) == 11)
w("  REPRODUCTION VERDICT: %s" % ("PASS -- 16 occ / 12 docs / 11 tablets / 11 dossiers"
                                  if ok_census else "MISMATCH -- see numbers above"))
w("")

# ===========================================================================
# SECTION 1 -- PER-DOCUMENT STRUCTURAL PARSE + REFERENCE DOSSIER
# ===========================================================================
prog("section 1: structural parse")
SECTION_STOP_HEADS = {KIRO, KURO, POTOKURO, "SA-RA2", "A-DU"}


def parse_kiro_doc(rid):
    """Full structural parse of one KI-RO document."""
    rec = records[rid]
    lines = doc_lines(rec)
    out = {"rid": rid, "lines": lines, "occs": [], "scribe": rec.get("scribe") or "",
           "site": rec.get("site"), "doc_damaged": any(
               tok_damaged(t, g) for ln in lines for (t, g) in ln)}
    # row-table head tracking (HT123+124a style)
    cur_head = None
    cur_head_comm = None
    for li, ln in enumerate(lines):
        h, hg, rest = line_head(ln)
        if h is None:
            continue
        hn = norm(h.strip())
        comms = [c for c in (commodity_of(norm(t.strip())) for (t, g) in ln) if c]
        q = parse_quantity(rest)
        if hn == KURO or hn == POTOKURO:
            cur_head = None
            continue
        if hn == KIRO or any(norm(t.strip()) == KIRO for (t, g) in ln):
            # locate KI-RO inside the line
            ki = next(i for i, (t, g) in enumerate(ln) if norm(t.strip()) == KIRO)
            left = ln[:ki]
            right = ln[ki + 1:]
            qr = parse_quantity(right)
            occ = {"line": li, "left": left, "right": right, "q": qr,
                   "attach": None, "attach_kind": None, "mode": None,
                   "rows": [], "closure": None, "header_names": [],
                   "comm_online": [c for c in (commodity_of(norm(t.strip()))
                                               for (t, g) in right) if c]}
            if qr["has"]:
                # valued KI-RO line: attach precedence
                lsubs = [(t, g) for (t, g) in left if not is_punct(t) and t != RULE]
                if lsubs:
                    at, ag = lsubs[-1]
                    occ["attach"] = norm(at.strip())
                    occ["attach_kind"] = head_kind(occ["attach"])
                    occ["mode"] = "VALUED-LEFT-ATTACH"
                elif cur_head is not None:
                    occ["attach"] = cur_head
                    occ["attach_kind"] = head_kind(cur_head)
                    occ["mode"] = "ROW-RESIDUAL"
                    occ["row_comm"] = cur_head_comm
                else:
                    # previous bare-name line?
                    prev = lines[li - 1] if li > 0 else None
                    attached = False
                    if prev:
                        ph, pg, prest = line_head(prev)
                        if ph is not None:
                            pq = parse_quantity(prest)
                            pk = head_kind(norm(ph.strip()))
                            if not pq["has"] and pk in ("PN", "LOGO-BEARING",
                                                        "STAR-BEARING"):
                                occ["attach"] = norm(ph.strip())
                                occ["attach_kind"] = pk
                                occ["mode"] = "VALUED-PREVLINE-NAME"
                                attached = True
                    if not attached:
                        if occ["comm_online"]:
                            occ["mode"] = "VALUED-COMMODITY"
                            occ["attach"] = occ["comm_online"][0]
                            occ["attach_kind"] = "COMMODITY"
                        else:
                            occ["mode"] = "VALUED-UNTAGGED"
            else:
                # unvalued KI-RO: header names on its line; section follows
                for (t, g) in left + right:
                    tn = norm(t.strip())
                    if is_punct(t) or t == RULE:
                        continue
                    occ["header_names"].append((tn, head_kind(tn),
                                                tok_damaged(t, g)))
                rows = []
                closure = None
                for lj in range(li + 1, len(lines)):
                    ln2 = lines[lj]
                    if any(t == RULE for (t, g) in ln2):
                        break
                    h2, hg2, rest2 = line_head(ln2)
                    if h2 is None:
                        continue
                    h2n = norm(h2.strip())
                    if h2n in SECTION_STOP_HEADS:
                        if h2n == KURO:
                            closure = parse_quantity(rest2)
                        break
                    q2 = parse_quantity(rest2)
                    rows.append({"line": lj, "head": h2n,
                                 "kind": head_kind(h2n),
                                 "name_dmg": tok_damaged(h2, hg2),
                                 "q": q2,
                                 "comms": [c for c in (
                                     commodity_of(norm(t.strip()))
                                     for (t, g) in ln2) if c]})
                occ["rows"] = rows
                occ["closure"] = closure
                occ["mode"] = ("SECTION-HEAD" if rows else "BARE")
                if left and rows:
                    occ["mode"] = "HEADER-INLINE-SECTION"
            out["occs"].append(occ)
            cur_head = None
            continue
        # row-table tracking: PN/LOGO head + commodity on line -> current head
        if head_kind(hn) in ("PN", "LOGO-BEARING") and comms and q["has"]:
            cur_head = hn
            cur_head_comm = comms[0]
    return out


PARSED = {rid: parse_kiro_doc(rid) for rid in kiro_docs}

STRUCT_LABEL = {}
for rid, P in PARSED.items():
    labels = []
    for o in P["occs"]:
        labels.append(o["mode"])
    STRUCT_LABEL[rid] = "+".join(labels)

w(BAR)
w("1.  REFERENCE DOSSIER -- EVERY KI-RO DOCUMENT, PARSED AND PRINTED")
w(BAR)
w("")
wpar("Per document: raw lines (lacuna marks kept; '[dmg]' = damage flag on "
     "token or parallel glyph, r547 protocol), the structural class, and "
     "the extracted (name-form, deficit) pairs.  Structure tags: NAME-LIST "
     "SECTION = KI-RO heads (or is inline-header of) a roster of name+number "
     "rows; VALUED = KI-RO carries its own amount; ROW-RESIDUAL = per-row "
     "owed figure in the HT123+124a table; CLOSING-RESID = closing figure "
     "after KU-RO; BARE = damaged tail.")
w("")
for rid in kiro_docs:
    P = PARSED[rid]
    w(SUB)
    w("%s   scribe=%s   %s%s" % (rid, P["scribe"] or "(unattributed)",
                                 STRUCT_LABEL[rid],
                                 "   [doc bears lacunae]" if P["doc_damaged"] else ""))
    w(SUB)
    for li, ln in enumerate(P["lines"]):
        toks = []
        for (t, g) in ln:
            s = t if t.strip() else t
            if tok_damaged(t, g):
                s = s + "[dmg]"
            toks.append(s)
        w("    L%-2d  %s" % (li, " ".join(toks)))
    for o in P["occs"]:
        w("  KI-RO @L%d  mode=%s" % (o["line"], o["mode"]))
        if o["q"]["has"]:
            w("      on-line value = %s%s%s%s" % (
                fmt_q(o["q"]["val"], o["q"]["unval"]),
                "  (fraction-bearing)" if o["q"]["frac"] else "",
                "  (approx)" if o["q"]["approx"] else "",
                "  [value dmg]" if o["q"]["vdmg"] else ""))
        if o["attach"]:
            w("      attached to: %-16s kind=%s%s" % (
                o["attach"], o["attach_kind"],
                ("  row-commodity=" + o.get("row_comm", "")) if o.get("row_comm") else ""))
        if o["header_names"]:
            w("      header-line co-tokens: %s" % ", ".join(
                "%s(%s%s)" % (n, k, ";dmg" if d else "")
                for (n, k, d) in o["header_names"]))
        for r in o["rows"]:
            w("      row L%-2d  %-16s %-14s val=%-8s%s%s%s" % (
                r["line"], r["head"], r["kind"],
                fmt_q(r["q"]["val"], r["q"]["unval"]) if r["q"]["has"] else "--",
                " frac" if r["q"]["frac"] else "",
                " [name dmg]" if r["name_dmg"] else "",
                " [val dmg]" if r["q"]["vdmg"] else ""))
        if o["closure"] is not None:
            w("      section closed by KU-RO = %s" % fmt_q(o["closure"]["val"]))
        elif o["rows"]:
            w("      section NOT closed (no KU-RO survives; damaged tail)")
w("")

# r533/r526 reproductions
valued_lines = sum(1 for P in PARSED.values() for o in P["occs"] if o["q"]["has"])
sect_rows_all = [r for P in PARSED.values() for o in P["occs"] for r in o["rows"]]
sect_rows_valued = [r for r in sect_rows_all if r["q"]["has"]]
sect_rows_clean = [r for r in sect_rows_valued if not r["q"]["vdmg"]]
kirosub_rows = []
for rid in ("HT88", "HT94b"):
    for o in PARSED[rid]["occs"]:
        kirosub_rows += [r for r in o["rows"] if r["q"]["has"]]
w(SUB)
w("1b. CROSS-ROUND REPRODUCTIONS (exact-token, this parse)")
w(SUB)
w("  valued KI-RO lines (on-line value)      : %d   (r533 KIRO lines: 10)" % valued_lines)
w("  KI-RO-headed section rows, valued       : %d" % len(sect_rows_valued))
w("    of which inside KU-RO-closed sections")
w("    on HT88/HT94b (r533's KIROSUB gate)   : %d   (r533 KIROSUB: 11)" % len(kirosub_rows))
w("  section rows, numeral-clean             : %d   (r526 KIRO-SECT undamaged: 26)"
  % len(sect_rows_clean))
vals_sorted = sorted((float(r["q"]["val"]) for r in sect_rows_clean))
w("    clean row values: %s" % " ".join(
    "%g" % v for v in vals_sorted))
w("    (r526: 23x1 + 11/15/17 -- %s)"
  % ("REPRODUCED" if vals_sorted == sorted([1.0] * 23 + [11.0, 15.0, 17.0])
     else "DIFFERS, see above"))
w("  r469 debtor-type count was 17 -- DEFINITIONAL: r469 harvested only the")
w("  HT1 whole-doc names, the HT117a header pair and the HT88/HT94b sub-")
w("  lists; R558 harvests every per-row (name, deficit) pair incl. HT37,")
w("  HT55a, the HT117a roster and the HT123+124a table rows (NEW).")
w("")

# ===========================================================================
# SECTION 2 -- THE DEBTOR CENSUS
# ===========================================================================
prog("section 2: debtor census")
TIER_A = []   # personally deficit-marked rows
NONPERSON = []  # commodity/object-booked arrears
for rid in kiro_docs:
    P = PARSED[rid]
    dos = dossier_of(rid)
    for o in P["occs"]:
        if o["mode"] in ("SECTION-HEAD", "HEADER-INLINE-SECTION"):
            for r in o["rows"]:
                row = {"doc": rid, "dossier": dos, "name": r["head"],
                       "kind": r["kind"], "val": r["q"]["val"],
                       "has": r["q"]["has"], "frac": r["q"]["frac"],
                       "unval": r["q"]["unval"], "vdmg": r["q"]["vdmg"],
                       "ndmg": r["name_dmg"],
                       "comm": (r["comms"][0] if r["comms"] else None),
                       "ctx": "KI-RO section row"}
                if r["kind"] in ("PN", "SIGLUM-1SIGN", "LOGO-BEARING",
                                 "FORMULA-HOMOGRAPH", "TOPONYM-ANCHOR",
                                 "FUNC-WORD(r461)"):
                    TIER_A.append(row)
                elif r["kind"] in ("STAR/OBJECT", "STAR-BEARING"):
                    row["ctx"] = "KI-RO section row (object-class head)"
                    TIER_A.append(row)   # printed with flag
                else:
                    NONPERSON.append(row)
        elif o["mode"] in ("VALUED-PREVLINE-NAME", "ROW-RESIDUAL"):
            TIER_A.append({"doc": rid, "dossier": dos, "name": o["attach"],
                           "kind": o["attach_kind"], "val": o["q"]["val"],
                           "has": True, "frac": o["q"]["frac"],
                           "unval": o["q"]["unval"], "vdmg": o["q"]["vdmg"],
                           "ndmg": False,
                           "comm": o.get("row_comm"),
                           "ctx": ("KI-RO over preceding name"
                                   if o["mode"] == "VALUED-PREVLINE-NAME"
                                   else "per-row residual (OLIV/*308 table)")})
        elif o["mode"] in ("VALUED-LEFT-ATTACH", "VALUED-COMMODITY",
                           "VALUED-UNTAGGED"):
            NONPERSON.append({"doc": rid, "dossier": dos,
                              "name": o["attach"] or "(untagged)",
                              "kind": o["attach_kind"] or "UNTAGGED",
                              "val": o["q"]["val"], "has": True,
                              "frac": o["q"]["frac"], "unval": o["q"]["unval"],
                              "vdmg": o["q"]["vdmg"], "ndmg": False,
                              "comm": (o["comm_online"][0] if o["comm_online"]
                                       else None),
                              "ctx": "valued KI-RO line"})

# unit-class
for row in TIER_A:
    if not row["has"]:
        row["unit"] = "NO-VALUE(dmg)"
    elif row["frac"]:
        row["unit"] = "FRACTIONAL"
    elif row["val"] == 1:
        row["unit"] = "UNIT-1"
    else:
        row["unit"] = "AMOUNT"

w(BAR)
w("2.  THE DEBTOR CENSUS  (research question b)")
w(BAR)
w("")
wpar("TIER-A = a name-form personally carrying a deficit in a KI-RO context "
     "(section row under a KI-RO head(er), the name over which a valued "
     "KI-RO line is booked, or a per-row residual in the HT123+124a table). "
     "Unit classes: UNIT-1 = the x1 head-count rows (r469/r526: deficits of "
     "people-leaning units); AMOUNT = integer >1 (untagged unit); FRACTIONAL "
     "= sub-unit exact arrears.  Eligibility flags mark forms the linkage "
     "machinery must exclude (single-sign sigla cannot individuate; star/"
     "object heads are not name-forms; formula/toponym/function homographs "
     "per r545 inventory).")
w("")
w("  TIER-A rows (N=%d):" % len(TIER_A))
w("  %-12s %-10s %-17s %-13s %-9s %-6s %s"
  % ("doc", "dossier", "name-form", "kind", "value", "unit", "flags"))
for r in sorted(TIER_A, key=lambda x: (x["doc"], str(x["name"]))):
    flags = []
    if r["ndmg"]:
        flags.append("name-dmg")
    if r["vdmg"]:
        flags.append("val-dmg")
    if r["comm"]:
        flags.append("comm=" + r["comm"])
    if not eligible(r["name"]) and r["kind"] == "PN":
        flags.append("EXCL?")
    if r["kind"] == "PN" and r["name"] in FORMULA:
        flags.append("formula-homograph")
    w("  %-12s %-10s %-17s %-13s %-9s %-6s %s"
      % (r["doc"], r["dossier"], r["name"], r["kind"],
         fmt_q(r["val"], r["unval"]) if r["has"] else "--",
         r.get("unit", ""), " ".join(flags)))
w("")
distinct = sorted({r["name"] for r in TIER_A})
elig_forms = sorted({r["name"] for r in TIER_A if eligible(r["name"])})
flagged_forms = sorted({r["name"] for r in TIER_A if not eligible(r["name"])})
w("  distinct TIER-A name-forms        : %d" % len(distinct))
w("  linkage-ELIGIBLE forms (pn-shape) : %d" % len(elig_forms))
for ln in wrap(", ".join(elig_forms), indent="      "):
    w(ln)
w("  flagged/excluded forms            : %d" % len(flagged_forms))
for f in flagged_forms:
    kinds = {r["kind"] for r in TIER_A if r["name"] == f}
    note = ""
    if f in FORMULA:
        note = " (formula-homograph: admin row here, cult word elsewhere -- r462/r538)"
    w("      %-14s %s%s" % (f, "/".join(sorted(kinds)), note))
w("")
ucount = Counter(r["unit"] for r in TIER_A)
w("  unit-class distribution of TIER-A rows: %s"
  % ", ".join("%s=%d" % kv for kv in ucount.most_common()))
vals = [r["val"] for r in TIER_A if r["has"]]
fracshare = sum(1 for r in TIER_A if r["has"] and r["frac"]) / max(1, len(vals))
w("  valued rows=%d  fraction-bearing=%.0f%%  (r526: KI-RO leans ragged/exact;"
  % (len(vals), 100 * fracshare))
w("     the UNIT-1 mode (x1 head-counts) carries no roundness information)")
amounts = sorted((float(r["val"]) for r in TIER_A
                  if r["has"] and r["unit"] == "AMOUNT"), reverse=True)
w("  AMOUNT-class deficits (untagged units): %s" % ", ".join("%g" % v for v in amounts))
w("  FRACTIONAL deficits: %s" % ", ".join(
    fmt_q(r["val"]) for r in TIER_A if r["has"] and r["unit"] == "FRACTIONAL"))
w("  commodity attached on the person's row : %d/%d rows (HT123+124a OLIV rows)"
  % (sum(1 for r in TIER_A if r["comm"]), len(TIER_A)))
w("")
w("  NON-PERSONAL arrears bookings (commodity/object/untagged KI-RO values):")
for r in NONPERSON:
    w("    %-12s %-14s %-12s val=%-8s %s"
      % (r["doc"], r["name"], r["kind"],
         fmt_q(r["val"], r["unval"]) if r["has"] else "--", r["ctx"]))
w("    + HT30 trailing commodity rows after 'KI-RO . CYP 8' (NI ?frac, VIN")
w("      1/2, MU 1, 1/5, OLE 1/5): AMBIG owed-list continuation -- the doc")
w("      tail is damaged; flagged, not counted in headline masses (r533's")
w("      valued-KIRO-line gate counts only CYP 8 here).")
w("")

# TIER-B: other name-forms on arrears docs
TIER_B = []
for rid in kiro_docs:
    P = PARSED[rid]
    dos = dossier_of(rid)
    inA = {r["name"] for r in TIER_A if r["doc"] == rid}
    for li, ln in enumerate(P["lines"]):
        h, hg, rest = line_head(ln)
        prev_sub = None
        for (t, g) in ln:
            tn = norm(t.strip())
            if is_punct(t) or t == RULE or safe_int(tn) is not None:
                continue
            if head_kind(tn) in ("PN", "LOGO-BEARING") and tn not in inA:
                q = parse_quantity(rest) if t == h else {"val": None, "has": False}
                TIER_B.append({"doc": rid, "dossier": dos, "name": tn,
                               "kind": head_kind(tn),
                               "dmg": tok_damaged(t, g),
                               "head": (t == h),
                               "val": q["val"] if q["has"] else None,
                               "line": li})
seenB = set()
TIER_B2 = []
for r in TIER_B:
    key = (r["doc"], r["name"])
    if key in seenB:
        continue
    seenB.add(key)
    TIER_B2.append(r)
TIER_B = TIER_B2
w("  TIER-B (name-forms elsewhere on the SAME arrears documents -- plain")
w("  rows, headers, second sections; not personally KI-RO-marked):")
for r in sorted(TIER_B, key=lambda x: (x["doc"], x["name"])):
    note = []
    if r["name"] in TOPONYMS:
        note.append("TOPONYM-anchor")
    if r["name"] in R461_FUNC:
        note.append("FUNC-word(r461)")
    if r["dmg"]:
        note.append("dmg")
    if r["val"] is not None:
        note.append("val=" + fmt_q(r["val"]))
    w("    %-12s %-16s %-13s %s"
      % (r["doc"], r["name"], r["kind"], " ".join(note)))
w("")
w("  HT1 SCOPE AMBIGUITY (stated): r469 read 'KI-RO 197' as the owed amount")
w("  of the name above it (the TIER-A row); whether KI-RO also scopes the")
w("  four following name+amount rows (70/52/109/105) is AMBIG -- they are")
w("  kept TIER-B-with-amounts, and the repeat test is run dossier-level, so")
w("  the verdicts below do not depend on this choice.")
w("")

# ===========================================================================
# SECTION 3 -- UNIVERSE SCAN, PROSOPOGRAPHY, REPEAT DEBTORS + NULLS
# ===========================================================================
prog("section 3: universe scan")
HT_DOCS = []
for rid, rec in records.items():
    name = rec.get("name") or rid
    if (rec.get("site") or "").strip().lower().startswith("haghia triada") and \
            "tablet" in (rec.get("support") or "").lower():
        HT_DOCS.append(name)
HT_DOCS = sorted(set(HT_DOCS))
ARREARS_SET = set(kiro_docs)

edges = set()
type_ctx = defaultdict(list)   # type -> [(doc, headflag, val, comms, arrears?)]
excl_univ = Counter()
for rid in HT_DOCS:
    rec = records[rid]
    lines = doc_lines(rec)
    for ln in lines:
        h, hg, rest = line_head(ln)
        comms = [c for c in (commodity_of(norm(t.strip())) for (t, g) in ln) if c]
        for (t, g) in ln:
            if is_punct(t) or t == RULE:
                continue
            tn = norm(t.strip())
            if safe_int(tn) is not None or tn.replace(APPROX, "").strip() in FRAC_VALUE \
                    or is_glyph_fraction(tn):
                continue
            if "+" in tn:
                excl_univ["ligature"] += 1
                continue
            if not clean_token_ok(t.strip()):
                excl_univ["damaged/nonclean token (guard i)"] += 1
                continue
            if isinstance(g, str) and LACUNA in g:
                excl_univ["glyph lacuna (guard ii)"] += 1
                continue
            if not pn_shape(tn):
                if tn in FUNCTION_EXCLUDE:
                    excl_univ["function/operator/toponym/formula"] += 1
                else:
                    excl_univ["not PN-shape"] += 1
                continue
            edges.add((tn, rid))
            isq = parse_quantity(rest) if t == h else {"val": None, "has": False}
            type_ctx[tn].append((rid, t == h,
                                 fmt_q(isq["val"]) if isq["has"] else None,
                                 ",".join(comms) if comms else "",
                                 rid in ARREARS_SET))
edges = sorted(edges)
deg = Counter(t for (t, d) in edges)
types_all = sorted(deg)
arrears_types = sorted({t for (t, d) in edges if d in ARREARS_SET})

w(BAR)
w("3.  REPEAT DEBTORS -- PROSOPOGRAPHY AND THE HUB-RECURRENCE BASELINE")
w(BAR)
w("")
w("  LINKAGE UNIVERSE (the co-deposited archive, r520 sec.3 discipline):")
w("    HT tablet face-documents scanned        : %d" % len(HT_DOCS))
w("    clean PN-shape (doc,type) edges         : %d" % len(edges))
w("    distinct name-form types                : %d" % len(types_all))
w("    multi-document types (df>=2)            : %d  (%.1f%% -- the r520-style"
  % (sum(1 for t in types_all if deg[t] >= 2),
     100 * sum(1 for t in types_all if deg[t] >= 2) / len(types_all)))
w("       hapax-dominated linkable population)")
w("    token exclusions: %s" % ", ".join("%s=%d" % kv for kv in excl_univ.most_common()))
w("    name-form types touching arrears docs   : %d" % len(arrears_types))
miss = [t for t in elig_forms if t not in set(types_all)]
w("    TIER-A eligible forms missing from the clean universe scan: %s"
  % (", ".join(miss) if miss else "(none -- full coverage)"))
w("")

# --- per-debtor prosopography dossiers -------------------------------------
w(SUB)
w("3a. PER-DEBTOR PROSOPOGRAPHY (every eligible TIER-A form; all clean HT-")
w("    tablet attestations; r520 caveat: names are SITE-FAITHFUL, non-HT")
w("    same-shaped tokens are NOT the same party and are not listed)")
w(SUB)
wpar("UNIT NOTE (r550 vigilance): df here = clean HT-tablet FACE-document "
     "frequency under the r538 damage guards (i)+(ii); it can sit below "
     "r520's corpus-wide doc frequency (all sites, looser gates) -- e.g. "
     "KU-PA3-NU df=5 here vs 7 in r520.  Definitional, not a discrepancy.")
arrears_rows_by_name = defaultdict(list)
for r in TIER_A:
    arrears_rows_by_name[r["name"]].append(r)
R433_HUBS = {"KU-PA3-NU", "KI-RE-TA-NA", "TA-NA-TI", "QA-*310-I", "JE-DI",
             "DI-NA-U", "SA-RO", "*306-TU", "DA-RI-DA", "DA-SI-*118",
             "MI-NU-TE", "QE-RA2-U", "A-KA-RU", "DA-QE-RA", "SA-MA", "TE-TU",
             "*21F-TU-NE", "PA-JA-RE", "PA-DE", "*324-DI-RA", "A-SE",
             "DI-DE-RU", "QA-QA-RU", "MU-RU", "PA3-NI-NA"}
for nm in elig_forms:
    rows = arrears_rows_by_name[nm]
    ds = sorted({dossier_of(d) for (t, d) in edges if t == nm})
    hub = "  [r433 HUB]" if nm in R433_HUBS else ""
    w("  %-16s df=%d doc(s)%s" % (nm, deg.get(nm, 0), hub))
    for r in rows:
        w("      ARREARS  %-12s  owes %-8s unit=%-10s %s"
          % (r["doc"], fmt_q(r["val"], r["unval"]) if r["has"] else "--",
             r.get("unit", ""), ("comm=" + r["comm"]) if r["comm"] else ""))
    for (d, headf, v, cm, arr) in sorted(type_ctx.get(nm, []),
                                         key=lambda x: (x[0], not x[1],
                                                        x[2] or "", x[3])):
        if arr and any(r["doc"] == d for r in rows):
            continue
        w("      %-8s %-12s  %s%s%s"
          % ("ARREARS" if arr else "elsewhere", d,
             "row-head" if headf else "non-head",
             (" val=" + v) if v else "", (" comm=" + cm) if cm else ""))
w("")

# --- exact cross-dossier repeats -------------------------------------------
name_arrears_dossiers = defaultdict(set)
for (t, d) in edges:
    if d in ARREARS_SET:
        name_arrears_dossiers[t].add(dossier_of(d))
# ensure TIER-A names present even if a guard dropped an arrears edge
for r in TIER_A:
    if eligible(r["name"]):
        name_arrears_dossiers[r["name"]].add(r["dossier"])

repeats_any = sorted([(t, sorted(ds)) for t, ds in name_arrears_dossiers.items()
                      if len(ds) >= 2])
tierA_doss = defaultdict(set)
for r in TIER_A:
    if eligible(r["name"]):
        tierA_doss[r["name"]].add(r["dossier"])
repeats_strict = sorted([(t, sorted(ds)) for t, ds in tierA_doss.items()
                         if len(ds) >= 2])
w(SUB)
w("3b. EXACT CROSS-DOSSIER REPEATS inside the arrears corpus")
w(SUB)
w("  STRICT (personally deficit-marked, TIER-A, on >=2 dossiers): %d"
  % len(repeats_strict))
for t, ds in repeats_strict:
    w("    %-14s on %s" % (t, ", ".join(ds)))
    for r in arrears_rows_by_name[t]:
        w("        %-12s owes %-8s unit=%-10s %s"
          % (r["doc"], fmt_q(r["val"], r["unval"]) if r["has"] else "--",
             r.get("unit", ""), ("comm=" + r["comm"]) if r["comm"] else ""))
w("  WIDE (any position on >=2 arrears dossiers, TIER-A or TIER-B): %d"
  % len(repeats_any))
for t, ds in repeats_any:
    w("    %-14s dossiers: %s" % (t, ", ".join(ds)))
w("")

# --- r538 variant adjudication: d<=1 cross-dossier scan ---------------------
prog("section 3c: variant scan")


def signs_of(nt):
    return tuple(collapse(s) for s in nt.split("-"))


def signs_raw(nt):
    return tuple(nt.split("-"))


def edit1(a, b):
    """sign-level edit distance <=1? returns (bool, stream) on raw signs."""
    A, B = signs_raw(a), signs_raw(b)
    la, lb = len(A), len(B)
    if abs(la - lb) > 1:
        return (False, "")
    if la == lb:
        diffs = [i for i in range(la) if A[i] != B[i]]
        if len(diffs) == 0:
            return (False, "identical")
        if len(diffs) == 1:
            i = diffs[0]
            pos = ("FINAL" if i == la - 1 else ("INITIAL" if i == 0 else "MEDIAL"))
            # r538 subscript alternation?
            if collapse(A[i]) == collapse(B[i]):
                return (True, "SUBSCRIPT-" + pos)
            return (True, pos + "-sub")
        return (False, "")
    # insertion/deletion
    S, Lg = (A, B) if la < lb else (B, A)
    for cut in range(len(Lg)):
        if Lg[:cut] + Lg[cut + 1:] == S:
            pos = ("FINAL" if cut == len(Lg) - 1 else
                   ("INITIAL" if cut == 0 else "MEDIAL"))
            return (True, pos + "-indel")
    return (False, "")


# observed pairs over TIER-A eligible (cross-dossier only)
tierA_list = sorted(tierA_doss)
obs_d0 = obs_d1 = 0
d1_pairs = []
for i in range(len(tierA_list)):
    for j in range(i + 1, len(tierA_list)):
        a, b = tierA_list[i], tierA_list[j]
        # cross-dossier iff some attestation of a and some of b sit on
        # DIFFERENT dossiers (same-list neighbours alone do not qualify)
        cross = any(x != y for x in tierA_doss[a] for y in tierA_doss[b])
        if not cross:
            continue
        ok, stream = edit1(a, b)
        if ok:
            obs_d1 += 1
            d1_pairs.append((a, b, stream))
obs_d0 = len(repeats_strict)

w(SUB)
w("3c. VARIANT-FAMILY ADJUDICATION (r538 rules) -- could variant spellings")
w("    hide further repeat debtors?")
w(SUB)
w("  One-edit (sign-level) cross-dossier pairs among TIER-A eligible forms:")
w("  %d pairs:" % obs_d1)
SAMEFAM_538 = {frozenset(("PA-JA-RE", "TE-JA-RE")),
               frozenset(("DA-RE", "DA-TA-RE")), frozenset(("DA-RE", "NA-DA-RE")),
               frozenset(("KU-PA3-NU", "KU-PA3-PA3")),
               frozenset(("PA-TA-NE", "PA-RA-NE")), frozenset(("MA-RE",)),
               frozenset(("TA-NA-TI", "TA-TI"))}
for (a, b, stream) in d1_pairs:
    fam = " [r538 SAME-FAMILY members]" if frozenset((a, b)) in SAMEFAM_538 else ""
    co = ""
    shared_doc = {r["doc"] for r in arrears_rows_by_name[a]} & \
                 {r["doc"] for r in arrears_rows_by_name[b]}
    if shared_doc:
        co = "  CO-LISTED on %s -> identity FALSIFIED (two parties on one list)" \
             % ",".join(sorted(shared_doc))
    w("    %-14s ~ %-14s  %-14s%s%s" % (a, b, stream, fam, co))
wpar("Adjudication per r538: FINAL-only pairs are inflection-ambiguous, "
     "INITIAL-only prefix-ambiguous, MEDIAL pairs spelling-or-lexicon; "
     "family membership is an UPPER BOUND on identity (lexical neighbours "
     "cannot be excluded without readings).  The ONE r538-certified family "
     "pair across arrears dossiers (PA-JA-RE HT88 ~ TE-JA-RE HT117a, "
     "INITIAL-only, CHAIN-RISK family) is POSSIBLE but not certifiable.  "
     "Counter-case inside the corpus: KU-PA3-NU and KU-PA3-PA3 are an r538 "
     "family pair CO-LISTED on the same HT88 arrears list -- proof that "
     "one-edit neighbours can be two distinct parties, so no variant pair "
     "is promoted to a repeat.  Note also KI-DA-RO (HT117a roster) is one "
     "edit from the operator KI-RO itself (r538 flagged it) -- pure lexical "
     "contamination illustration.")
w("")

# type-draw null for d0/d1
prog("section 3c: type-draw null")
doss_sizes = Counter()
for t, ds in tierA_doss.items():
    for d in ds:
        doss_sizes[d] += 1
pool_types = types_all
sign_cache = {}
d0_null = []
d1_null = []
doss_list = sorted(doss_sizes)
for b in range(B_PERM):
    samp = {}
    for d in doss_list:
        samp[d] = rng.sample(pool_types, doss_sizes[d])
    c0 = c1 = 0
    seen_pairs = set()
    for i in range(len(doss_list)):
        for j in range(i + 1, len(doss_list)):
            for a in samp[doss_list[i]]:
                for bb in samp[doss_list[j]]:
                    if a == bb:
                        c0 += 1
                        continue
                    key = (a, bb) if a < bb else (bb, a)
                    r = sign_cache.get(key)
                    if r is None:
                        r = edit1(a, bb)[0]
                        sign_cache[key] = r
                    if r:
                        c1 += 1
    d0_null.append(c0)
    d1_null.append(c1)
# observed counted the same way (type-level pairs across dossier pairs)
obs_c0 = 0
obs_c1 = 0
for i in range(len(doss_list)):
    for j in range(i + 1, len(doss_list)):
        A = [t for t in tierA_list if doss_list[i] in tierA_doss[t]]
        B = [t for t in tierA_list if doss_list[j] in tierA_doss[t]]
        for a in A:
            for bb in B:
                if a == bb:
                    obs_c0 += 1
                elif edit1(a, bb)[0]:
                    obs_c1 += 1
mu0 = sum(d0_null) / len(d0_null)
mu1 = sum(d1_null) / len(d1_null)
p0 = (1 + sum(1 for v in d0_null if v >= obs_c0)) / (B_PERM + 1)
p1 = (1 + sum(1 for v in d1_null if v >= obs_c1)) / (B_PERM + 1)
w("  TYPE-DRAW NULL (%d draws; each arrears dossier's eligible-name slots" % B_PERM)
w("  refilled by uniform draws from the %d-type HT name pool):" % len(pool_types))
w("    exact-match cross-dossier incidences: obs=%d  null mean=%.2f  p=%.4f"
  % (obs_c0, mu0, p0))
w("    one-edit   cross-dossier incidences: obs=%d  null mean=%.2f  p=%.4f"
  % (obs_c1, mu1, p1))
w("    (incidences count dossier-pair collisions; a type-pair spanning 3")
w("     dossiers contributes more than once, hence %d incidences from %d"
  % (obs_c1, len(d1_pairs)))
w("     type-pairs)")
# LENGTH-MATCHED variant (the #1 confound: short names have more one-edit
# neighbours, and the debtor stock is short)
prog("section 3c: length-matched null")


def lbucket(t):
    L = len(t.split("-"))
    return 2 if L <= 2 else (3 if L == 3 else 4)


pool_by_len = defaultdict(list)
for t in pool_types:
    pool_by_len[lbucket(t)].append(t)
doss_lenneed = {}
for t, ds in tierA_doss.items():
    for d in ds:
        doss_lenneed.setdefault(d, Counter())[lbucket(t)] += 1
d0_nullL = []
d1_nullL = []
for b in range(B_PERM):
    samp = {}
    for d in doss_list:
        picks = []
        for lb, k in doss_lenneed[d].items():
            bucket = pool_by_len[lb]
            picks += rng.sample(bucket, min(k, len(bucket)))
        samp[d] = picks
    c0 = c1 = 0
    for i in range(len(doss_list)):
        for j in range(i + 1, len(doss_list)):
            for a in samp[doss_list[i]]:
                for bb in samp[doss_list[j]]:
                    if a == bb:
                        c0 += 1
                        continue
                    key = (a, bb) if a < bb else (bb, a)
                    r = sign_cache.get(key)
                    if r is None:
                        r = edit1(a, bb)[0]
                        sign_cache[key] = r
                    if r:
                        c1 += 1
    d0_nullL.append(c0)
    d1_nullL.append(c1)
mu0L = sum(d0_nullL) / len(d0_nullL)
mu1L = sum(d1_nullL) / len(d1_nullL)
p0L = (1 + sum(1 for v in d0_nullL if v >= obs_c0)) / (B_PERM + 1)
p1L = (1 + sum(1 for v in d1_nullL if v >= obs_c1)) / (B_PERM + 1)
w("  LENGTH-MATCHED TYPE-DRAW NULL (same draws, but each dossier's slots are")
w("  refilled within the sign-length profile of its observed debtor names --")
w("  short names have more one-edit neighbours, the #1 confound):")
w("    exact-match incidences: obs=%d  null mean=%.2f  p=%.4f" % (obs_c0, mu0L, p0L))
w("    one-edit   incidences: obs=%d  null mean=%.2f  p=%.4f" % (obs_c1, mu1L, p1L))
wpar("(Type-frequency-blind nulls: they ask how likely random distinct "
     "name-forms would collide exactly or near-exactly across the arrears "
     "dossiers.  The frequency-AWARE null is the rewiring below.  Whatever "
     "one-edit excess survives the length control is read per r538 as an "
     "UPPER-BOUND mix of (i) onomastic family clustering in the roster "
     "genre and (ii) possible variant spellings -- not certifiable as "
     "repeat individuals, see the CO-LISTED counter-case above.)")
w("")

# --- degree-preserving rewiring null ---------------------------------------
prog("section 3d: rewiring null")
arrears_face = ARREARS_SET


def stats_from_edges(eds):
    nad = defaultdict(set)
    touch = set()
    for (t, d) in eds:
        if d in arrears_face:
            nad[t].add(dossier_of(d))
            touch.add(t)
    s1 = sum(1 for t, ds in nad.items() if len(ds) >= 2)
    s2 = sum(len(ds) - 1 for ds in nad.values() if len(ds) >= 2)
    s3 = sum(1 for t in touch if deg[t] >= 2)
    return s1, s2, s3, len(touch)


obs_S1, obs_S2, obs_S3, obs_T = stats_from_edges(edges)
m = len(edges)
NSWAP = 5 * m
null_S1 = []
null_S2 = []
null_S3 = []
base_edges = list(edges)
for b in range(B_PERM):
    el = list(base_edges)
    es = set(el)
    for _ in range(NSWAP):
        i = rng.randrange(m)
        j = rng.randrange(m)
        (t1, d1) = el[i]
        (t2, d2) = el[j]
        if t1 == t2 or d1 == d2:
            continue
        e1 = (t1, d2)
        e2 = (t2, d1)
        if e1 in es or e2 in es:
            continue
        es.discard(el[i])
        es.discard(el[j])
        es.add(e1)
        es.add(e2)
        el[i] = e1
        el[j] = e2
    s1, s2, s3, _ = stats_from_edges(el)
    null_S1.append(s1)
    null_S2.append(s2)
    null_S3.append(s3)
    if (b + 1) % 500 == 0:
        prog("  rewiring %d/%d" % (b + 1, B_PERM))


def pstats(obs, null):
    mu = sum(null) / len(null)
    sd = math.sqrt(max(0.0, sum(v * v for v in null) / len(null) - mu * mu))
    phi = (1 + sum(1 for v in null if v >= obs)) / (len(null) + 1)
    plo = (1 + sum(1 for v in null if v <= obs)) / (len(null) + 1)
    return mu, sd, phi, plo


w(SUB)
w("3d. DEGREE-PRESERVING REWIRING NULL (the r520 hub-recurrence baseline)")
w(SUB)
wpar("Null: the HT name<->document incidence is rewired by double edge "
     "swaps (%d swaps per replicate, %d replicates); every name-form keeps "
     "its document count (hubs stay hubs) and every document keeps its "
     "name-slot count.  The only thing destroyed is WHICH documents a name "
     "sits on.  So a positive result would mean debtors recur across "
     "arrears documents MORE than their general (hub) recurrence predicts "
     "-- i.e., the arrears office disproportionately tracks individuals."
     % (NSWAP, B_PERM))
w("")
for lab, obs, null in (("S1 #name-forms on >=2 arrears dossiers", obs_S1, null_S1),
                       ("S2 excess arrears-dossier incidences", obs_S2, null_S2),
                       ("S3 #multi-doc (df>=2) forms touching arrears", obs_S3, null_S3)):
    mu, sd, phi, plo = pstats(obs, null)
    w("  %-45s obs=%2d  null=%.2f+-%.2f  p(>=obs)=%.4f  p(<=obs)=%.4f"
      % (lab, obs, mu, sd, phi, plo))
w("  (arrears-touching name-forms observed: %d)" % obs_T)
w("")
share_obs = obs_S3 / max(1, obs_T)
base_share = sum(1 for t in types_all if deg[t] >= 2) / len(types_all)
w("  multi-doc share among arrears names: %.1f%%  vs  %.1f%% across all HT"
  % (100 * share_obs, 100 * base_share))
w("  name-form types (descriptive; token-sampling favours frequent types,")
w("  which is exactly what the rewiring null prices).")
w("")
mu3x, sd3x, _, plo3x = pstats(obs_S3, null_S3)
wpar("DIRECTION READING.  S1/S2 (the repeat-debtor counts) sit AT the "
     "rewiring null: the two observed repeats are exactly what the hub "
     "recurrence of KU-PA3-NU/SA-RU-class names predicts by chance.  S3 is "
     "significantly BELOW the null (obs %d vs %.1f+-%.1f, z=%.1f, "
     "p(<=obs)=%.4f): the arrears rosters are disproportionately ONE-OFF "
     "name-forms -- multi-document (hub-class) names are UNDER-represented "
     "among debtors relative to degree-preserving chance.  Direction "
     "parallel to r520's site-faithfulness finding: not only is there no "
     "extra individual tracking, the debtor population leans into the "
     "hapax tail of the onomasticon (roster-genre effect; damage-filtered "
     "universe, hedged)."
     % (obs_S3, mu3x, sd3x, (obs_S3 - mu3x) / sd3x if sd3x else float('nan'),
        plo3x))
w("")
# hub overlap
hub_obs = sum(1 for t in elig_forms if t in R433_HUBS)
hub_null = []
nelig = len(elig_forms)
for b in range(B_PERM):
    samp = rng.sample(pool_types, min(nelig, len(pool_types)))
    hub_null.append(sum(1 for t in samp if t in R433_HUBS))
mu, sd, phi, plo = pstats(hub_obs, hub_null)
w("  r433-HUB members among the %d eligible TIER-A debtor forms: %d (%s)"
  % (nelig, hub_obs, ", ".join(t for t in elig_forms if t in R433_HUBS)))
w("    uniform type-draw null: %.2f+-%.2f   p(>=obs)=%.4f" % (mu, sd, phi))
w("")

# ===========================================================================
# SECTION 4 -- DEBTOR vs GENERAL ONOMASTICON (r545 machinery)
# ===========================================================================
prog("section 4: composition")
w(BAR)
w("4.  DEBTOR NAMES vs THE GENERAL ADMIN ONOMASTICON  (r545 machinery)")
w(BAR)
w("")
debtor_types = [t for t in elig_forms if t in set(types_all)]
pool_nd = [t for t in types_all if t not in set(debtor_types)]


def feats(nt):
    segs = nt.split("-")
    return {"len": len(segs), "uni": [collapse(s) for s in segs],
            "icl": initial_class(segs), "fvw": final_vowel(segs)}


F = {t: feats(t) for t in set(types_all) | set(debtor_types)}


def counts_of(ts, key):
    d = {}
    for t in ts:
        for c in F[t][key]:
            d[c] = d.get(c, 0) + 1
    return d


LN2 = math.log(2.0)


def jsd(d1, d2, lam=0.5):
    sup = set(d1) | set(d2)
    k = len(sup)
    N1 = sum(d1.values()) + lam * k
    N2 = sum(d2.values()) + lam * k
    s = 0.0
    for c in sup:
        p = (d1.get(c, 0) + lam) / N1
        q = (d2.get(c, 0) + lam) / N2
        mmid = 0.5 * (p + q)
        s += p * math.log(p / mmid) + q * math.log(q / mmid)
    return 0.5 * s / LN2


def jsd_test(A, B, key, K_OBS=500, K_IN=20):
    A, B = list(A), list(B)
    if len(A) < len(B):
        A, B = B, A
    nA, nB = len(A), len(B)
    dB = counts_of(B, key)
    tot = 0.0
    for _ in range(K_OBS):
        tot += jsd(counts_of(rng.sample(A, nB), key), dB)
    obs = tot / K_OBS
    pool = A + B
    nhi = 0
    s = ss = 0.0
    for _ in range(B_PERM):
        rng.shuffle(pool)
        pa, pb = pool[:nA], pool[nA:]
        db = counts_of(pb, key)
        t = 0.0
        for _ in range(K_IN):
            t += jsd(counts_of(rng.sample(pa, nB), key), db)
        stat = t / K_IN
        if stat >= obs - 1e-12:
            nhi += 1
        s += stat
        ss += stat * stat
    mu = s / B_PERM
    sd = math.sqrt(max(0.0, ss / B_PERM - mu * mu))
    return obs, mu, sd, (1 + nhi) / (B_PERM + 1)


def ks_perm(la, lb):
    def ks(la, lb):
        xs = sorted(set(la) | set(lb))
        ca, cb = Counter(la), Counter(lb)
        fa = fb = d = 0.0
        for x in xs:
            fa += ca.get(x, 0) / len(la)
            fb += cb.get(x, 0) / len(lb)
            d = max(d, abs(fa - fb))
        return d
    obs = ks(la, lb)
    pool = list(la) + list(lb)
    na = len(la)
    nhi = 0
    for _ in range(B_PERM):
        rng.shuffle(pool)
        if ks(pool[:na], pool[na:]) >= obs - 1e-12:
            nhi += 1
    return obs, (1 + nhi) / (B_PERM + 1)


def tvd_perm(catsA, catsB):
    dom = sorted(set(catsA) | set(catsB))

    def tvd(a, b):
        ca, cb = Counter(a), Counter(b)
        return 0.5 * sum(abs(ca.get(c, 0) / len(a) - cb.get(c, 0) / len(b))
                         for c in dom)
    obs = tvd(catsA, catsB)
    pool = list(catsA) + list(catsB)
    na = len(catsA)
    nhi = 0
    for _ in range(B_PERM):
        rng.shuffle(pool)
        if tvd(pool[:na], pool[na:]) >= obs - 1e-12:
            nhi += 1
    return obs, (1 + nhi) / (B_PERM + 1)


la = [F[t]["len"] for t in debtor_types]
lb = [F[t]["len"] for t in pool_nd]
w("  debtor set: %d eligible forms in universe; pool: %d non-debtor HT forms"
  % (len(debtor_types), len(pool_nd)))
w("  name length (signs): debtors mean=%.2f  pool mean=%.2f"
  % (sum(la) / len(la), sum(lb) / len(lb)))
ks_d, ks_p = ks_perm(la, lb)
w("    KS distance=%.4f  label-perm p=%.4f  (%d perms)" % (ks_d, ks_p, B_PERM))
obs, mu, sd, p = jsd_test(pool_nd, debtor_types, "uni")
w("  sign-unigram composition (collapsed, size-matched JSD):")
w("    obs=%.4f  null=%.4f+-%.4f  p=%.4f" % (obs, mu, sd, p))
ti, pi = tvd_perm([F[t]["icl"] for t in debtor_types],
                  [F[t]["icl"] for t in pool_nd])
tf, pf = tvd_perm([F[t]["fvw"] for t in debtor_types],
                  [F[t]["fvw"] for t in pool_nd])
w("  word-initial onset-class TVD=%.4f p=%.4f ; final-vowel TVD=%.4f p=%.4f"
  % (ti, pi, tf, pf))
w("  (4 tests; Bonferroni-style strong-claim bar ~0.0125)")
w("")
fv_d = Counter(F[t]["fvw"] for t in debtor_types)
fv_p = Counter(F[t]["fvw"] for t in pool_nd)
w("  final-vowel distributions (the one test crossing the bar):")
w("    %-8s %s" % ("", "  ".join("%4s" % v for v in "a e i o u".split())))
w("    %-8s %s" % ("debtors", "  ".join(
    "%3.0f%%" % (100 * fv_d.get(v, 0) / len(debtor_types))
    for v in "a e i o u".split())))
w("    %-8s %s" % ("pool", "  ".join(
    "%3.0f%%" % (100 * fv_p.get(v, 0) / len(pool_nd))
    for v in "a e i o u".split())))
fin_e = sorted(t for t in debtor_types if F[t]["fvw"] == "e")
fin_u = sorted(t for t in debtor_types if F[t]["fvw"] == "u")
w("    debtor -e forms: %s" % ", ".join(fin_e))
w("    debtor -u forms: %s" % ", ".join(fin_u))
wpar("CLUSTER CAVEAT (why the final-vowel cell is FLAGGED, not hardened): "
     "16 of the 25 debtor forms come from just TWO rosters (HT88+HT117a, "
     "one scribe each), and the -E excess is carried by the -RE/-NE tail "
     "cluster on those lists (TE-JA-RE, NA-DA-RE, DA-TA-RE, PA-JA-RE...). "
     "The label permutation treats name TYPES as exchangeable, but types "
     "co-listed on one tablet are not independent draws (same office, "
     "same moment, possibly morphologically related forms -- final-sign "
     "variation is the inflection-ambiguous stream per r538/r510).  A "
     "same-list clustering effect can manufacture exactly this kind of "
     "edge-of-word signal, so it is recorded as a LEAD, not a finding.")
w("")

# magnitude vs position / length
w(SUB)
w("4b. DEFICIT MAGNITUDE vs LIST POSITION AND NAME LENGTH (r525 tie-in)")
w(SUB)


def spearman(xs, ys):
    def rank(v):
        idx = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(idx):
            j = i
            while j + 1 < len(idx) and v[idx[j + 1]] == v[idx[i]]:
                j += 1
            avg = (i + j) / 2 + 1
            for k in range(i, j + 1):
                r[idx[k]] = avg
            i = j + 1
        return r
    rx, ry = rank(xs), rank(ys)
    n = len(xs)
    mx = sum(rx) / n
    my = sum(ry) / n
    num = sum((rx[i] - mx) * (ry[i] - my) for i in range(n))
    dx = math.sqrt(sum((v - mx) ** 2 for v in rx))
    dy = math.sqrt(sum((v - my) ** 2 for v in ry))
    return num / (dx * dy) if dx > 0 and dy > 0 else float("nan")


def spearman_perm(xs, ys):
    obs = spearman(xs, ys)
    if math.isnan(obs):
        return obs, float("nan")
    yy = list(ys)
    nhi = 0
    for _ in range(B_PERM):
        rng.shuffle(yy)
        r = spearman(xs, yy)
        if not math.isnan(r) and abs(r) >= abs(obs) - 1e-12:
            nhi += 1
    return obs, (1 + nhi) / (B_PERM + 1)


mag_lists = []
# HT1 (KI-RO 197 row at position 0 + four name rows)
ht1_vals = [197.0, 70.0, 52.0, 109.0, 105.0]
ht1_names = ["QE-RA2-U", "ZU-SU", "DI-DI-ZA-KE", "KU-PA3-NU", "A-RA-NA-RE"]
mag_lists.append(("HT1 (KI-RO row + name rows; scope AMBIG, see 2)",
                  ht1_names, ht1_vals))
ht37_rows = [(r["name"], float(r["val"])) for r in TIER_A
             if r["doc"] == "HT37" and r["has"]]
mag_lists.append(("HT37 (KI-RO section)", [n for n, v in ht37_rows],
                  [v for n, v in ht37_rows]))
t124 = [(r["name"], float(r["val"])) for r in TIER_A
        if r["doc"] == "HT123+124a" and r["has"]]
mag_lists.append(("HT123+124a (per-row residuals)", [n for n, v in t124],
                  [v for n, v in t124]))
for lab, names, vals2 in mag_lists:
    if len(vals2) < 3:
        w("  %s: <3 valued rows -- skipped" % lab)
        continue
    pos = list(range(len(vals2)))
    r1, p1b = spearman_perm(pos, vals2)
    lens = [len(n.split("-")) for n in names]
    r2, p2b = spearman_perm(lens, vals2)
    w("  %s" % lab)
    w("    rows: %s" % ", ".join("%s=%g" % (n, v) for n, v in zip(names, vals2)))
    w("    position~magnitude Spearman=%.3f p=%.3f ; head-is-max: %s"
      % (r1, p1b, "YES" if vals2[0] == max(vals2) else "no"))
    w("    name-length~magnitude Spearman=%.3f p=%.3f" % (r2, p2b))
w("  UNIT-1 lists (HT55a/HT88/HT94b/HT117a) carry constant x1 values -- no")
w("  magnitude ordering exists to test.  VERDICT: no sort discipline in the")
w("  arrears lists either (r525's archive-wide no-sort finding extends to")
w("  the deficit genre; N tiny, descriptive).")
w("")

# ===========================================================================
# SECTION 5 -- THE ACCOUNTABILITY QUESTION
# ===========================================================================
prog("section 5: accountability")
w(BAR)
w("5.  THE ACCOUNTABILITY QUESTION  (research question e)")
w(BAR)
w("")
w("  WITHIN-DOCUMENT lifecycle checks (deliverers vs debtors on one tablet):")
# HT88
ht88_deliv = {"RE-ZA", "KI-KI-NA"}
ht88_debt = {r["name"] for r in TIER_A if r["doc"] == "HT88"}
w("    HT88   deliverers {RE-ZA 6, KI-KI-NA 7} vs 6 debtors x1:")
w("           overlap = %s -> deliverers and debtors are DISJOINT name sets"
  % (sorted(ht88_deliv & ht88_debt) or "NONE"))
w("           (the r533 flow doc: A-DU VIR+KA 20 = 13 delivered + 6 owed +1;")
w("           the lifecycle closes at DOCUMENT level, not per person)")
# HT117a
kirolist = {r["name"] for r in TIER_A if r["doc"] == "HT117a"}
sata = {r["name"] for r in TIER_B if r["doc"] == "HT117a" and r["kind"] == "PN"
        and r["name"] != "SA-TA"}
w("    HT117a KI-RO list (10 forms) vs SA-TA section (%d forms):" % len(sata))
w("           overlap = %s -> parallel rosters, no shared individual"
  % (sorted(kirolist & sata) or "NONE"))
# HT37
w("    HT37   KA-KI appears in the damaged upper section AND owes 11 in the")
w("           KI-RO section -- the ONE within-document repeated name-form in")
w("           an arrears context; upper amount lost (lacuna), so even here")
w("           no delivered-vs-owed pair of numbers survives.  [dmg-limited]")
w("")
w("  CROSS-DOCUMENT repeat adjudication (the headline):")
for t, ds in repeats_strict:
    rows = arrears_rows_by_name[t]
    units = {r.get("unit") for r in rows}
    comms = {r["comm"] for r in rows}
    w("    %-12s %s" % (t, " vs ".join(
        "%s@%s%s" % (r["doc"], fmt_q(r["val"]) if r["has"] else "--",
                     ("(" + (r["comm"] or "") + ")") if r["comm"] else "")
        for r in rows)))
    if t == "KU-PA3-NU":
        w("        both arrears bookings are x1 roster units (every member of")
        w("        those lists owes 1) -- 'same value' is the list format, not")
        w("        a tracked balance; plus an unmarked 109 row on HT1 (AMBIG")
        w("        scope) and roster rows elsewhere (HT49a, HT122a).  A hub")
        w("        name-form recurring, NOT an account being carried forward.")
    if t == "SA-RU":
        w("        units are INCOMMENSURABLE: 1 roster unit (HT94b) vs 3/4")
        w("        OLIV-row residual fraction (HT123+124a); also a GRA")
        w("        contributor elsewhere (r469: HT86a/b, HT95a/b).  No")
        w("        assessed->delivered->owed pair of figures links the two.")
w("")
wpar("VERDICT (e): NO cross-document individual tracking.  The strict "
     "repeat-debtor count (%d name-forms on >=2 arrears dossiers) sits at "
     "its rewiring-null expectation (sec. 3d) -- i.e., exactly the level "
     "the archive-wide HUB recurrence (r520/r433) predicts -- and neither "
     "repeat carries commensurable amounts, never mind an updated balance. "
     "Each KI-RO list is an INDEPENDENT SNAPSHOT: deficits are booked "
     "per person within one document, summed by the document's own KU-RO "
     "(HT88/HT94b/HT117a EXACT), and never reconciled across documents. "
     "This completes the r533 flow story from the person side: the one "
     "assessed=delivered+owed document (HT88) closes at document level "
     "with DISJOINT deliverer and debtor name sets."
     % len(repeats_strict))
w("")

# ===========================================================================
# SECTION 6 -- PEOPLE vs GOODS (research question f)
# ===========================================================================
prog("section 6: people vs goods")
w(BAR)
w("6.  WHAT IS OWED -- PEOPLE-UNITS vs GOODS  (research question f)")
w(BAR)
w("")
unit1_rows = [r for r in TIER_A if r.get("unit") == "UNIT-1"]
unit1_mass = sum(1 for r in unit1_rows)
amt_mass = sum(float(r["val"]) for r in TIER_A if r["has"] and r["unit"] == "AMOUNT")
frac_mass = sum(float(r["val"]) for r in TIER_A if r["has"] and r["unit"] == "FRACTIONAL")
w("  TIER-A per-person deficits by unit class:")
w("    UNIT-1 head-count rows : %d rows = %d units  (HT55a/HT88/HT94b/HT117a)"
  % (len(unit1_rows), unit1_mass))
w("    AMOUNT rows (int>1)    : %d rows, mass %.0f  (HT1 197; HT37 11/15/17)"
  % (sum(1 for r in TIER_A if r.get("unit") == "AMOUNT"), amt_mass))
w("    FRACTIONAL rows        : %d rows, mass %.2f  (HT123+124a OLIV table)"
  % (sum(1 for r in TIER_A if r.get("unit") == "FRACTIONAL"), frac_mass))
w("  NON-PERSONAL arrears values: *188 400 (HT15), CYP 8 (HT30), untagged 37")
w("  (HT34), closing residuals 6/5 (HT123+124a/b), damaged tail (HT93b).")
w("")
vir_docs = []
star307 = []
for rid in kiro_docs:
    tw = records[rid].get("transliteratedWords") or []
    if any(isinstance(t, str) and t.strip().startswith("VIR") for t in tw):
        vir_docs.append(rid)
    if any(isinstance(t, str) and t.strip().split("+")[0] == "*307" for t in tw):
        star307.append(rid)
doss_vir = []
for dos in dossiers:
    sides = [d for d in HT_DOCS if dossier_of(d) == dos]
    for d in sides:
        tw = records[d].get("transliteratedWords") or []
        if any(isinstance(t, str) and t.strip().startswith("VIR") for t in tw):
            doss_vir.append((dos, d))
            break
w("  VIR on KI-RO face-docs      : %s" % (", ".join(vir_docs) or "NONE"))
w("  VIR on arrears DOSSIERS     : %s"
  % (", ".join("%s(via %s)" % x for x in doss_vir) or "NONE"))
w("  *307 (r504 people-classifier) on KI-RO docs: %s"
  % (", ".join(star307) or "NONE -- the personnel classifier never enters"))
w("    the deficit subsystem; people-arrears ride on VIR+KA (HT88) and the")
w("    bare x1 roster format.")
w("")
np_mass = sum(float(r["val"]) for r in NONPERSON if r["has"])
nonpeople_mass = amt_mass + frac_mass + np_mass
w("  mass arithmetic: non-person-unit arrears (AMOUNT %d + FRACTIONAL %.1f"
  % (amt_mass, frac_mass))
w("  + non-personal bookings %.0f) = %.1f notational units, vs %d person-"
  % (np_mass, nonpeople_mass, unit1_mass))
w("  unit rows (= %.0fx) -- unit sizes unknown (r475 caveat), so this is a"
  % (nonpeople_mass / max(1, unit1_mass)))
w("  bookkeeping-mass ratio, not an economic-value ratio.")
w("")
wpar("READING (f): labor IS owed as well as goods, but through ONE explicit "
     "document only -- HT88 books a VIR+KA head-count quota (A-DU VIR+KA "
     "20) whose deficit side is 6 named persons x1 (people owed).  The "
     "HT94b/HT117a/HT55a x1 lists share the format (and HT94's other face "
     "is a VIR personnel summary) but are commodity-untagged, so their "
     "'people-unit' reading is FORMAT-LEANING, not certified: only HT88's "
     "6 are VIR-certified people.  Goods/untagged arrears (*188 400, CYP "
     "8, OLIV residual fractions, untagged 197/37/11/15/17 and closing "
     "6/5) dominate the booked mass ~28:1 over the person-unit rows.  No "
     "KI-RO ever attaches to *307.")
w("")

# ===========================================================================
# BOTTOM LINE
# ===========================================================================
mu1_, sd1_, phi1_, plo1_ = pstats(obs_S1, null_S1)
mu3_, sd3_, phi3_, plo3_ = pstats(obs_S3, null_S3)
w(BAR)
w("BOTTOM LINE")
w(BAR)
w("")
wpar("1. CORPUS (a).  Exact-token census REPRODUCES the published numbers "
     "with no substring leakage: 16 KI-RO occurrences / 12 face-documents / "
     "11 physical tablets / 11 dossiers, all HT (ZA gated absent; KH "
     "absent).  Structures: 6 name-list documents (HT1, HT37, HT55a, HT88, "
     "HT94b, HT117a), 1 per-name residual table (HT123+124a), plus "
     "commodity-booked (HT15 *188 400; HT30 CYP 8), untagged (HT34 37), "
     "closing-residual (HT123+124b) and damaged-bare (HT93b) forms.  r533's "
     "valued-line (10) and KIROSUB (11) counts and r526's 23x1 + 11/15/17 "
     "row inventory all re-derive.")
w("")
wpar("2. DEBTOR CENSUS (b).  %d per-person deficit rows; %d distinct "
     "name-forms, %d linkage-eligible (excluded: single-sign sigla A/QE/TU/"
     "NE, object-heads *301/PU-VIN, formula-homograph SI-RU).  The deficit "
     "ledger is overwhelmingly the UNIT-1 roster mode (%d rows of x1), "
     "with one large untagged personal debt (197), three mid-size untagged "
     "(11/15/17, ragged -- r526), and four exact sub-unit OLIV residuals.  "
     "Debtors' deficits are exact/ragged, never round quotas."
     % (len(TIER_A), len(distinct), len(elig_forms), len(unit1_rows)))
w("")
wpar("3. REPEAT DEBTORS (c).  STRICT repeats (personally deficit-marked on "
     ">=2 dossiers): %d -- KU-PA3-NU (HT88, HT117a, both x1 roster units; "
     "plus an AMBIG 109 row on HT1) and SA-RU (HT94b x1 vs HT123+124a 3/4 "
     "OLIV).  Against the degree-preserving rewiring null (B=%d) the "
     "repeat counts sit AT the hub-recurrence baseline: S1 obs=%d vs "
     "%.2f+-%.2f (p=%.3f), S2 p=%.3f.  The one significant deviation runs "
     "the OTHER way: multi-document (hub-class) name-forms are UNDER-"
     "represented among arrears names (S3 obs=%d vs %.2f+-%.2f, "
     "p(<=obs)=%.4f) -- debtor lists draw disproportionately from the "
     "hapax tail.  Variant channel (r538): one-edit cross-dossier "
     "collisions exceed a uniform type-draw (obs=%d vs %.2f, p=%.4f) but "
     "the excess is read as roster-genre/onomastic-family clustering at "
     "upper bound (length-matched p=%.4f); the one r538 family pair "
     "(PA-JA-RE~TE-JA-RE) is uncertifiable, and KU-PA3-NU~KU-PA3-PA3 "
     "CO-LISTED on HT88 proves one-edit neighbours can be two parties.  "
     "Debtors are NOT disproportionately tracked: arrears recurrence IS "
     "hub recurrence (and slightly less), nothing more."
     % (len(repeats_strict), B_PERM, obs_S1, mu1_, sd1_, phi1_,
        pstats(obs_S2, null_S2)[2], obs_S3, mu3_, sd3_, plo3_,
        obs_c1, mu1, p1, p1L))
w("")
wpar("4. COMPOSITION (d).  Debtor name-forms are compositionally ORDINARY "
     "admin names on 3 of 4 grains: length KS p=%.3f, unigram JSD p=%.3f, "
     "initial onset-class TVD p=%.3f -- all null.  The final-vowel TVD "
     "(p=%.4f) crosses the bar but is FLAGGED as a lead, not hardened: "
     "16/25 debtor forms come from two rosters and the -E excess rides on "
     "their -RE/-NE tail cluster (same-list non-independence; final-sign "
     "stream is inflection-ambiguous per r538/r510).  No magnitude sort: "
     "biggest-debt-first holds in 2 of 3 testable lists with tiny N and "
     "p>0.3 (r525's no-sort discipline extends to arrears)."
     % (ks_p, p, pi, pf))
w("")
wpar("5. ACCOUNTABILITY (e) -- the headline.  The arrears subsystem shows "
     "NO cross-document individual tracking: no name-form carries "
     "commensurable amounts on two tablets, no balance is updated, "
     "deliverer and debtor name sets are disjoint even inside HT88 (the "
     "one assessed=delivered+owed document), and the only within-document "
     "repeated form (HT37 KA-KI) has its second amount lost to damage.  "
     "Each KI-RO list is an independent snapshot whose only arithmetic "
     "closure is its own KU-RO (x1 rosters summed EXACTLY).  This is the "
     "person-level completion of r520/r533: the archive tracks DOCUMENTS, "
     "not individuals.")
w("")
wpar("6. PEOPLE vs GOODS (f).  Labor is owed once, explicitly: HT88's "
     "VIR+KA quota with 6 persons x1 outstanding.  The other x1 rosters "
     "share the format (people-LEANING, uncertified); goods/untagged "
     "arrears dominate the booked mass ~%.0f:1 over the %d person-unit "
     "rows (unit sizes unknown -- r475 caveat); *307 never meets KI-RO."
     % (nonpeople_mass / max(1, unit1_mass), unit1_mass))
w("")
w("All claims functional/administrative.  Small N hard-hedged throughout;")
w("nulls reported as nulls.  No identity, reading, or affiliation claims.")
w("")
w(BAR)
w("END OF R558 RESULTS")
w(BAR)

with open(OUT, "w", encoding="utf-8") as fh:
    fh.write("\n".join(_L) + "\n")
prog("wrote " + OUT)
print("census ok:", ok_census, "| TIER-A rows:", len(TIER_A),
      "| eligible forms:", len(elig_forms),
      "| strict repeats:", len(repeats_strict),
      "| S1 obs/null:", obs_S1, "%.2f" % (sum(null_S1) / len(null_S1)))
