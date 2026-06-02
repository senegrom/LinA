"""Probe for R477: SLOT behaviour + context of each candidate operator.

For each candidate token, show per-attestation: site, support, the line it sits
on, its position within the line and within the document (initial/medial/final/
standalone), and the immediate left/right neighbours.  Also flag co-occurrence
with KU-RO and with numerals/commodities.  This is the evidence base for the
operator-vs-name/toponym decision; the census script will formalise it.

Stdlib only.  Python 3.14.
"""
from __future__ import annotations

import collections
import json
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
data = json.loads(open(CORPUS, encoding="utf-8").read())

DAMAGE = "\U0001076b"
DIVIDERS = {"𐄁", "\U00010101", "\U00010100", "\U00010102"}
NEWLINE = "\n"
SEP = {"", "—", "–", "·", "・", "[", "]", "?", ":", "|"} | DIVIDERS

SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")


def is_numeral(s: str) -> bool:
    s = (s or "").strip()
    if not s or "*" in s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    if any(0x10100 <= ord(c) <= 0x1013F for c in s):
        return True
    if "⁄" in s or s.startswith("≈"):
        return True
    if any(c in FRAC_CHARS for c in s) and not any(c.isalpha() for c in s):
        return True
    return False


def split_lines(tw):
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


def content(line):
    """tokens minus dividers/seps (keeps numerals, logograms, names)."""
    return [t for t in line if str(t).strip() not in SEP and str(t).strip() != ""]


CANDIDATES = ["KU-RO", "PO-TO-KU-RO", "KI-RO", "SA-RA₂", "A-DU",
              "JA-SA-SA-RA-ME", "I-RA₂", "DA-RE", "MA-DI", "SI-KA",
              "DA-ME", "PA₃-NI", "KU-RO-TU", "SA-RA"]


def doc_slot(lines_content, li):
    """Position of line li within the document's content lines."""
    n = len(lines_content)
    if n == 1:
        return "ONLY-LINE"
    if li == 0:
        return "DOC-INITIAL"
    if li == n - 1:
        return "DOC-FINAL"
    return "DOC-MEDIAL"


for cand in CANDIDATES:
    occ = []
    for tid, v in data.items():
        if not isinstance(v, dict):
            continue
        tw = v.get("transliteratedWords") or []
        if cand not in tw:
            continue
        lines = split_lines(tw)
        clines = [content(ln) for ln in lines if content(ln)]
        # locate the token in the content-line structure
        for li, cl in enumerate(clines):
            for ci, tok in enumerate(cl):
                if tok != cand:
                    continue
                left = cl[ci - 1] if ci > 0 else "^"
                right = cl[ci + 1] if ci + 1 < len(cl) else "$"
                line_pos = ("LINE-INIT" if ci == 0 else
                            ("LINE-FINAL" if ci + 1 == len(cl) else "LINE-MED"))
                slot = doc_slot(clines, li)
                has_num_line = any(is_numeral(t) for t in cl)
                kuro_doc = "KU-RO" in tw
                occ.append({
                    "tid": tid, "site": v.get("site"), "support": v.get("support"),
                    "slot": slot, "line_pos": line_pos,
                    "left": left, "right": right,
                    "line": " ".join(str(t) for t in cl),
                    "has_num_line": has_num_line, "kuro_doc": kuro_doc,
                    "nlines": len(clines),
                })
    if not occ:
        print("\n##### %s : NOT FOUND" % cand)
        continue
    print("\n##### %s  (N=%d occ on %d docs) #####"
          % (cand, len(occ), len({o['tid'] for o in occ})))
    slots = collections.Counter(o["slot"] for o in occ)
    lpos = collections.Counter(o["line_pos"] for o in occ)
    sites = collections.Counter(o["site"] for o in occ)
    sups = collections.Counter(o["support"] for o in occ)
    n_kuro = sum(1 for o in occ if o["kuro_doc"])
    n_numline = sum(1 for o in occ if o["has_num_line"])
    print("  doc-slot:", dict(slots))
    print("  line-pos:", dict(lpos))
    print("  sites   :", dict(sites))
    print("  supports:", dict(sups.most_common()))
    print("  on a doc that also has KU-RO: %d/%d ; on a line carrying a numeral: %d/%d"
          % (n_kuro, len(occ), n_numline, len(occ)))
    print("  per-occurrence (tid | slot | line-pos | left>TOK>right | line):")
    for o in occ[:40]:
        print("    %-12s %-11s %-10s  %-10s > %s > %-10s | %s"
              % (o["tid"], o["slot"], o["line_pos"],
                 str(o["left"])[:10], cand, str(o["right"])[:10], o["line"][:64]))
