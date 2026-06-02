"""Probe: OLIV<->OLE co-occurrence + quantities on shared tablets, line structure."""
import collections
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
DAMAGE = "\U0001076b"
NUM_RE = re.compile(r"^\d+$")
FRAC = {
    "¹⁄₂": 0.5, "¹⁄₃": 1.0 / 3, "¹⁄₄": 0.25, "¹⁄₅": 0.2, "¹⁄₆": 1.0 / 6,
    "¹⁄₇": 1.0 / 7, "¹⁄₈": 0.125, "¹⁄₁₆": 1.0 / 16,
    "²⁄₃": 2.0 / 3, "²⁄₅": 0.4, "³⁄₄": 0.75, "³⁄₈": 0.375, "³⁄₅": 0.6,
    "⁴⁄₅": 0.8, "⁵⁄₈": 0.625, "≈ ¹⁄₄": 0.25, "≈ ¹⁄₆": 1.0 / 6, ".3": 0.3,
}


def is_int_token(s):
    return bool(NUM_RE.match(s.strip()))


def read_run(tw, start):
    val = 0.0
    has = False
    raw = []
    i = start
    n = len(tw)
    while i < n and isinstance(tw[i], str) and tw[i].strip() in (WORD_DIV, WORD_DIV2):
        i += 1
    while i < n:
        t = tw[i].strip() if isinstance(tw[i], str) else ""
        if t in (WORD_DIV, WORD_DIV2):
            i += 1; continue
        if t == "\n" or DAMAGE in t:
            break
        if is_int_token(t):
            val += int(t); has = True; raw.append(t); i += 1; continue
        if t in FRAC:
            val += FRAC[t]; has = True; raw.append(t); i += 1; continue
        break
    return (val if has else None, raw)


both = ['HT101', 'HT116a', 'HT14', 'HT21', 'HT44a', 'HT50a', 'HT58', 'HT91',
        'SYZa2', 'TY3a', 'ZA18a']

for tid in both:
    rec = data[tid]
    print("=" * 70)
    print(tid, "  site=", rec.get("site"), "  support=", rec.get("support"))
    print("  findspot=", rec.get("findspot"), "  scribe=", rec.get("scribe"))
    tw = rec.get("transliteratedWords") or []
    # print line by line with commodity->qty
    line = []
    oliv_q = 0.0
    ole_q = 0.0
    for j, t in enumerate(tw):
        if not isinstance(t, str):
            continue
        ts = t.strip()
        if ts == "\n":
            if line:
                print("   |", " ".join(line))
            line = []
            continue
        if ts in (WORD_DIV, WORD_DIV2):
            continue
        if "OLIV" in ts or ("OLE" in ts and "OLIV" not in ts):
            q, raw = read_run(tw, j + 1)
            tag = f"{ts}=>{'+'.join(raw) if raw else '(no#)'}({q})"
            line.append(tag)
            if q is not None:
                if "OLIV" in ts:
                    oliv_q += q
                else:
                    ole_q += q
        else:
            line.append(ts)
    if line:
        print("   |", " ".join(line))
    print(f"   >>> tablet OLIV total={oliv_q}  OLE total={ole_q}  "
          f"ratio OLIV:OLE={oliv_q/ole_q if ole_q else float('nan'):.2f}")
