"""Probe 2 for R513: headcount distribution bare-VIR vs VIR+KA, and the
document-context (heading position, gang-total role) for each adjunct.

STDLIB ONLY. Writes a results file.
"""
from __future__ import annotations

import collections
import io
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "_probe_r513_headcounts_out.txt"

with open(DATA, "r", encoding="utf-8") as f:
    INSCR = json.load(f)

SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
       "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
WS = {"", "\n", "𐄁", "—", "–", "\U00010101", "\U00010100", "\U00010102",
      "·", "・", "[", "]"}
DAMAGE = "\U0001076b"
NUM_RE = re.compile(r"^\d+$")
STAR_ID = re.compile(r"^\*\d+[a-z]?$")
SIGN_SPLIT = re.compile(r"[\-\+]")


def norm(t):
    return "".join(SUB.get(c, c) for c in t)


def signs_of(tok):
    return [p.strip("[]()") for p in SIGN_SPLIT.split(norm(tok))]


def is_vir(tok):
    return "VIR" in signs_of(tok) or norm(tok).startswith("VIR")


def is_int(s):
    s = (s or "").strip()
    if not s or s == DAMAGE or STAR_ID.match(s):
        return False
    if any(c in "-+[]()" for c in s):
        return False
    return bool(NUM_RE.match(s))


def raw_seq(rec):
    out = []
    for t in (rec.get("transliteratedWords") or []):
        s = str(t).strip()
        if s in ("", "\U00010101", "\U00010100", "\U00010102"):
            continue
        out.append(s)
    return out


def next_real(s, j):
    for k in range(j + 1, len(s)):
        if s[k] != "\n" and s[k] not in WS:
            return s[k]
    return ""


def adjunct_class(tok):
    """Classify a VIR token by its adjunct: KA / 313 / 307 / unread / other."""
    tn = norm(tok)
    if "VIR+KA" in tn:
        return "VIR+KA"
    if "*313" in tn:
        return "VIR+*313x"
    if "*307" in tn:
        return "VIR+*307"
    # unread-only or other
    if "VIR+[?]" in tn and "+" in tn.split("VIR+[?]")[1][:1] is False:
        return "VIR+[?]"
    return "VIR+[?]/other"


buf = io.StringIO()


def w(s=""):
    buf.write(s + "\n")


# Collect headcounts per adjunct class, plus heading-position info.
hc_by_class = collections.defaultdict(list)
occ_rows = []

for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    site = (rec.get("site") or "").strip()
    s = raw_seq(rec)
    for j, tok in enumerate(s):
        if tok == "\n" or not is_vir(tok):
            continue
        cls = adjunct_class(tok)
        nxt = next_real(s, j)
        hc = int(norm(nxt)) if is_int(norm(nxt)) else None
        # heading position: is VIR the first content token of the inscription?
        first_content = None
        for tk in s:
            if tk not in WS and tk != "\n":
                first_content = tk
                break
        is_head = (tok == first_content)
        # token before VIR
        prv = ""
        for k in range(j - 1, -1, -1):
            if s[k] != "\n" and s[k] not in WS:
                prv = s[k]
                break
        if hc is not None:
            hc_by_class[cls].append(hc)
        occ_rows.append((tid, site[:4], cls, tok, prv, nxt, hc, is_head))

w("=== HEADCOUNT distribution by VIR adjunct class ===")
for cls in ["VIR+KA", "VIR+*313x", "VIR+*307", "VIR+[?]/other"]:
    hs = sorted(hc_by_class.get(cls, []))
    n = len(hs)
    if hs:
        mean = sum(hs) / n
        med = hs[n // 2] if n % 2 else (hs[n // 2 - 1] + hs[n // 2]) / 2
        w(f"  {cls:16s}: n_counted={n:2d}  counts={hs}")
        w(f"  {'':16s}  min={min(hs)} median={med} mean={mean:.1f} max={max(hs)}")
    else:
        w(f"  {cls:16s}: n_counted=0  (no integer headcounts)")
w()

w("=== Per-occurrence rows (tid, site, class, token, prev, next, headcount, is_head) ===")
for r in sorted(occ_rows, key=lambda x: (x[2], x[0])):
    w(f"  {r[0]:10s} {r[1]:4s} {r[2]:16s} {r[3]:28s} prev={r[4]!r:14s} "
      f"next={r[5]!r:8s} hc={r[6]} head={r[7]}")
w()

# heading-position rate per class
w("=== HEADING-POSITION rate (VIR is the first content token of its tablet) ===")
head_by_class = collections.Counter()
tot_by_class = collections.Counter()
for r in occ_rows:
    tot_by_class[r[2]] += 1
    if r[7]:
        head_by_class[r[2]] += 1
for cls in ["VIR+KA", "VIR+*313x", "VIR+*307", "VIR+[?]/other"]:
    w(f"  {cls:16s}: {head_by_class[cls]}/{tot_by_class[cls]} occurrences head the tablet")
w()

OUT.write_text(buf.getvalue(), encoding="utf-8")
sys.stdout.write(buf.getvalue())
