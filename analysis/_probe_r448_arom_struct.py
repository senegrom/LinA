"""Probe: structure of OLE+aromatic shared tablets (modifier vs parallel)."""
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
data = json.loads(DATA.read_text(encoding="utf-8"))
WORD_DIV = "\U00010101"
WORD_DIV2 = "\U00010100"
SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5", "₆": "6",
       "₇": "7", "₈": "8", "₉": "9"}
NUM_RE = re.compile(r"^\d+$")


def is_numeral(s):
    s = (s or "").strip()
    if not s:
        return False
    if NUM_RE.match(s) or s in ("¹⁄₂", "¹⁄₃", "¹⁄₄"):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):
        return True
    if "⁄" in s or s.startswith("≈"):
        return True
    return False


def is_aromatic(tok):
    t = "".join(SUB.get(c, c) for c in tok)
    if re.match(r"^(CYP|AROM|CROC)(\+|$)", t):
        return True
    if "KA-NA-KO" in t:
        return True
    if t.startswith("KU-PA3") or t.startswith("KU-PA-RI"):
        return True
    return False


shared = ['HT100', 'HT101', 'HT12', 'HT23a', 'HT23b', 'HT30', 'HT35',
          'KH103', 'KH61', 'KH85']
for tid in shared:
    rec = data[tid]
    tw = rec.get("transliteratedWords") or []
    seq = []
    for j, t in enumerate(tw):
        if not isinstance(t, str):
            continue
        ts = t.strip()
        if ("OLE" in ts and "OLIV" not in ts) or is_aromatic(ts):
            nxt = ""
            k = j + 1
            while k < len(tw) and isinstance(tw[k], str) and tw[k].strip() in (WORD_DIV, WORD_DIV2):
                k += 1
            if k < len(tw) and isinstance(tw[k], str):
                nxt = tw[k].strip()
            seq.append(f"{ts}->{nxt if is_numeral(nxt) else '(no#)'}")
    print(f"{tid:8} {rec.get('site',''):14} {seq}")
