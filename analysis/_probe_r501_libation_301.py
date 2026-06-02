"""Probe: libation-formula membership, *301 co-occurrence, ligature partners,
   and word-internal position for the candidate signs.
"""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
raw = json.loads(DATA.read_text(encoding="utf-8"))

DAMAGE = "\U0001076b"
SEP = {"", "\n", DAMAGE, "\U00010101", "\U00010100", "\U00010102",
       "—", "–", "?", "𐄁", "[", "]", "・", "·", " ", "≈", "|", ":"}

LIB_MARKERS = (
    "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME", "U-NA-KA-NA-SI",
    "I-PI-NA-MA", "JA-DI-KI-TE", "A-DI-KI-TE", "A-TA-I-*301-WA-JA",
    "JA-TA-I-*301-U-JA", "TA-NA-I-*301", "DA-MA-TE", "I-DA-MA-TE",
    "PI-PI-TU", "TU-RU-SA", "*306-TA-JE", "A-SA-SA-RA",
)


def raw_tokens(rec):
    return [str(t).strip() for t in (rec.get("transliteratedWords") or [])]


def split_signs(tok):
    return [p.strip("[]()?'\" ") for p in re.split(r"[\-\+]", tok)
            if p.strip("[]()?'\" ")]


def stars_in(tok):
    return set(re.findall(r"\*\d+[A-Za-z]?", tok))


CANDS = ["*304", "*188", "*118", "*86", "*306", "*21F", "*305", "*307",
         "*308", "*311", "*34", "*323", "*401", "*164", "*22F", "*411",
         "*310", "*516", "*312"]

# Z-series / cult support check + libation co-occurrence
Z_RE = re.compile(r"Z[a-gA-G]")
for s in CANDS:
    cult_docs = []
    lib_docs = []
    with301 = []          # docs where this sign co-occurs with *301
    lig_partners = Counter()
    word_pos = Counter()   # prefix/medial/suffix in hyphen words
    for tid, rec in raw.items():
        if not isinstance(rec, dict):
            continue
        toks = raw_tokens(rec)
        present = any(s in stars_in(t) for t in toks if t not in SEP)
        if not present:
            continue
        sup = (rec.get("support") or "").lower()
        isz = bool(Z_RE.search(tid))
        if isz or any(k in sup for k in ("stone vessel", "stone vase", "libation",
                                         "stone object", "stone table", "ladle",
                                         "metal object", "inked", "votive")):
            cult_docs.append(tid)
        # libation marker present in any token?
        if any(m in t for t in toks for m in LIB_MARKERS):
            lib_docs.append(tid)
        # *301 co-occurrence
        if any("*301" in stars_in(t) for t in toks if t not in SEP):
            with301.append(tid)
        # ligature partners + word position
        for t in toks:
            if t in SEP or s not in stars_in(t):
                continue
            if "+" in t:
                for p in split_signs(t):
                    if p != s and p:
                        lig_partners[p] += 1
            elif "-" in t:
                parts = split_signs(t)
                if s in parts and len(parts) >= 2:
                    idx = parts.index(s)
                    if idx == 0:
                        word_pos["prefix"] += 1
                    elif idx == len(parts) - 1:
                        word_pos["suffix"] += 1
                    else:
                        word_pos["medial"] += 1
    print(f"{s:7s} cultD={len(cult_docs):2d} libD={len(lib_docs):2d} "
          f"co*301={len(set(with301)):2d}  "
          f"ligpart={dict(lig_partners.most_common(5))}  "
          f"wpos={dict(word_pos)}")
    if lib_docs:
        print(f"         lib docs: {sorted(set(lib_docs))[:8]}")
    if cult_docs:
        print(f"         cult docs: {sorted(set(cult_docs))[:8]}")
