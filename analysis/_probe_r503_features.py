"""R503 probe 2: build per-type DISTRIBUTIONAL FEATURE VECTORS and inspect them
for (a) the 10 opaque targets and (b) ANCHOR types of KNOWN function, so I can
define falsifiable class-membership tests with a frequency-matched null.

Features per type (over the documents it appears on):
  ndoc                 distinct documents
  f_cult               fraction of docs that are LIBATION (or carry a libation token)
  f_admin              fraction of docs that are LEDGER/NAMED_ALLOC/ARREARS/MUSTER/MIXED
  f_seal               fraction of docs that are SEAL_WHO/SEAL_TAG/SEAL_WHAT
  f_numadj             fraction of OCCURRENCES immediately followed by a numeral
  f_head               fraction of occurrences that are the line-HEAD (first content tok)
  f_sole               fraction of docs where the token is the SOLE content token
  selfslot             Counter of R478 self-slot tag (PN/COM/CLF/OTH)
  nsites               distinct sites
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
sys.path.insert(0, str(ROOT / "analysis"))
import r476_document_genre_typology as R476  # noqa: E402
import r478_admin_entry_template as R478      # noqa: E402

SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5", "₆": "6",
       "₇": "7", "₈": "8", "₉": "9"}
NEWLINE = "\n"
DAMAGE = "\U0001076b"
DIVIDERS = {"\U00010101", "\U00010100", "\U00010102"}
SEP = {"", "—", "–", "·", "・", "[", "]", "?", ":", "|", "≈", " ", "\n"} | DIVIDERS


def norm(t):
    return "".join(SUB.get(c, c) for c in (t or "")).strip()


def is_structural(t):
    s = (t or "").strip()
    return (not s) or s in SEP or (bool(s) and all(c == DAMAGE for c in s))


def split_lines(tw):
    lines, cur = [], []
    for t in tw:
        if t == NEWLINE:
            if cur:
                lines.append(cur); cur = []
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines


CULT = {"LIBATION"}
ADMIN = {"LEDGER", "NAMED_ALLOC", "ARREARS", "MUSTER", "MIXED", "TOTAL_ONLY"}
SEALG = {"SEAL_WHO", "SEAL_TAG", "SEAL_WHAT", "SEAL_OTHER"}


def main():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    vals = {k: v for k, v in data.items() if isinstance(v, dict)}

    # genre per doc
    genre = {}
    for rid, rec in vals.items():
        f = R476.features(rid, rec)
        g, mix, _ = R476.classify(f)
        genre[rid] = g

    # gather per-type stats
    type_docs = defaultdict(set)
    type_occ = Counter()
    type_numadj = Counter()
    type_head = Counter()
    type_sole_docs = defaultdict(set)
    type_sites = defaultdict(set)
    type_selfslot = defaultdict(Counter)
    type_cult_docs = defaultdict(set)
    type_admin_docs = defaultdict(set)
    type_seal_docs = defaultdict(set)

    def is_num(t):
        return R478.is_numeral(norm(t))

    for rid, v in vals.items():
        tw = [t for t in (v.get("transliteratedWords") or []) if isinstance(t, str)]
        site = (v.get("site") or "").strip()
        g = genre[rid]
        content_all = [t for t in tw if not is_structural(t)]
        for ln in split_lines(tw):
            content = [t for t in ln if not is_structural(t)]
            for i, t in enumerate(content):
                nt = norm(t)
                if "-" not in nt or "*" in nt.split("-")[0] and False:
                    pass
                # restrict to multi-sign syllabic-ish; but also track anchors
                # we just record everything that has a hyphen OR is a known anchor
                type_occ[nt] += 1
                type_docs[nt].add(rid)
                type_sites[nt].add(site)
                type_selfslot[nt][R478.tok_type(t)] += 1
                if i == 0:
                    type_head[nt] += 1
                # numeral immediately after (skip structural already removed)
                if i + 1 < len(content) and is_num(content[i + 1]):
                    type_numadj[nt] += 1
                if len(content_all) == 1:
                    type_sole_docs[nt].add(rid)
                if g in CULT:
                    type_cult_docs[nt].add(rid)
                if g in ADMIN:
                    type_admin_docs[nt].add(rid)
                if g in SEALG:
                    type_seal_docs[nt].add(rid)

    def show(t):
        nt = norm(t)
        nd = len(type_docs[nt])
        no = type_occ[nt]
        if nd == 0:
            print(f"  {t:<16} NOT FOUND")
            return
        print(f"  {t:<16} nd={nd:>2} occ={no:>2} "
              f"cult={len(type_cult_docs[nt])}/{nd} "
              f"admin={len(type_admin_docs[nt])}/{nd} "
              f"seal={len(type_seal_docs[nt])}/{nd} "
              f"numadj={type_numadj[nt]}/{no} "
              f"head={type_head[nt]}/{no} "
              f"sole={len(type_sole_docs[nt])}/{nd} "
              f"sites={len(type_sites[nt])} "
              f"slot={dict(type_selfslot[nt])}")

    print("== OPAQUE TARGETS ==")
    for t in ["A-SE", "A-RA", "RE-ZA", "TE-RI", "DU-RE-ZA-SE", "PA3-NI-NA",
              "U-*34-SI", "A-RI", "A-MA", "JA-SA", "SI-KA"]:
        show(t)

    print("\n== ANCHOR: known CULT/libation formula words ==")
    for t in ["JA-SA-SA-RA-ME", "A-TA-I-*301-WA-JA", "U-NA-KA-NA-SI",
              "I-PI-NA-MA", "SI-RU-TE"]:
        show(t)

    print("\n== ANCHOR: known CHANCERY operators ==")
    for t in ["KU-RO", "KI-RO", "PO-TO-KU-RO", "SA-RA2", "A-DU"]:
        show(t)

    print("\n== ANCHOR: curated PERSONAL NAMES (R332) ==")
    for t in ["KU-PA3-NU", "DA-RE", "KA-PA", "DI-DE-RU", "QA-QA-RU",
              "A-KA-RU", "MI-NU-TE", "TA-NA-TI", "KI-RE-TA-NA", "PA-JA-RE",
              "DA-RI-DA", "MA-RU"]:
        show(t)

    print("\n== ANCHOR: known TOPONYMS ==")
    for t in ["PA-I-TO", "KU-NI-SU", "SU-KI-RI-TA", "SE-TO-I-JA", "I-DA"]:
        show(t)

    print("\n== ANCHOR: SEAL_WHO name-tags (R464) ==")
    for t in ["I-RA2", "DA-KA", "MA-DI", "DA-ME"]:
        show(t)


if __name__ == "__main__":
    main()
