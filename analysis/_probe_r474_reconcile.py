"""R474 reconcile: is R442's VIR sum (1538) the SAME quantity as R474's strict
guarded VIR headcount sum? Replicate R442's exact VIR summation and compare,
to decide whether the 'R474 corrects R442' narrative is true or false.
"""
from __future__ import annotations
import json, re, sys
from pathlib import Path
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
INSCR = json.loads(DATA.read_text(encoding="utf-8"))

SIGN_SPLIT = re.compile(r"[\-\+]")
SUB = {"₀":"0","₁":"1","₂":"2","₃":"3","₄":"4","₅":"5","₆":"6","₇":"7","₈":"8","₉":"9"}
def norm(t): return "".join(SUB.get(c,c) for c in t)
def signs(t): return [p.strip("[]()") for p in SIGN_SPLIT.split(norm(t))]
def is_vir(t): return "VIR" in signs(t) or norm(t).startswith("VIR")
NUM = re.compile(r"^\d+$")
def seq(rec):
    out=[]
    for t in (rec.get("transliteratedWords") or []):
        s=str(t).strip()
        if s in ("","\U00010101","\U00010100","\U00010102"): continue
        out.append(s)
    return out

# --- R442's EXACT VIR-quantity rule (from r442 source): for each token, if it
# is a VIR token, take the NEXT non-break token; if NUM_RE matches, add int().
r442_vir_sum = 0
r442_contribs = []
for tid,rec in INSCR.items():
    if not isinstance(rec,dict): continue
    s = seq(rec)
    for j,tok in enumerate(s):
        if tok=="\n": continue
        if is_vir(tok):
            nxt = s[j+1] if j+1 < len(s) else ""
            # R442 used seq WITHOUT collapsing \n in the qty step; replicate the
            # 'next index' behaviour (their loop used j+1 directly on raw_seq).
            if nxt and nxt!="\n" and NUM.match(nxt):
                r442_vir_sum += int(nxt)
                r442_contribs.append((tid,tok,nxt))

print("R442-style VIR-only sum (immediate next, NUM_RE):", r442_vir_sum)
print("n contributing entries:", len(r442_contribs))

# Compare contributing entries to confirm identical set
print()
print("contributions (id, form, count):")
for tid,tok,nx in sorted(r442_contribs):
    print(f"   {tid:10s} {tok:22s} {nx}")
