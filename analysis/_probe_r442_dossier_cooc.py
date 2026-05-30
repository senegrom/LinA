"""Probe: VIR co-occurrence with livestock/*301/KU-RO, the R433-L3 dossier
tablets (VIR + *301 + *21F, HT Scribe 9), and full token dumps of the
inscriptions that carry the recurring VIR forms.
"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"

with open(DATA, "r", encoding="utf-8") as f:
    INSCR = json.load(f)

WS = {"", "\n", "𐄁", "—", "\U00010101", "\U0001076b"}


def clean_toks(rec):
    return [str(t).strip() for t in (rec.get("transliteratedWords") or [])
            if str(t).strip() not in WS]


# 1. Inscriptions containing ANY VIR token: dump tokens + scribe + support +
#    findspot, and tally co-occurring logograms.
LIVESTOCK = {"*21F", "*21M", "*22F", "*22M", "*23M", "*23F", "BOS", "OVIS",
             "CAP", "SUS", "EQU"}
CHANCERY = {"KU-RO", "KI-RO", "SA-RA2", "PO-TO-KU-RO"}
COMMOD = {"GRA", "OLE", "OLIV", "VIN", "FIC", "NI", "CYP", "AROM", "HIDE",
          "TELA", "*164", "LANA"}
STARS = {"*301", "*304", "*305", "*306", "*307", "*308", "*309", "*311"}

vir_inscr = []
cooc = collections.Counter()
for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    ct = clean_toks(rec)
    if not any("VIR" in t for t in ct):
        continue
    site = (rec.get("site") or "").strip()
    sup = (rec.get("support") or "").strip()
    scribe = (rec.get("scribe") or "").strip() or "(none)"
    fs = (rec.get("findspot") or "").strip()
    vir_inscr.append((tid, site, sup, scribe, fs, ct))
    seen = set()
    for t in ct:
        base = t.split("+")[0].split("-")[-1]
        head = t.split("+")[0]
        for tag, S in (("LIVESTOCK", LIVESTOCK), ("CHANCERY", CHANCERY),
                       ("COMMOD", COMMOD), ("STAR", STARS)):
            if (head in S or base in S or t in S) and tag not in seen:
                # count each class once per inscription
                pass
        # token-level co-occurrence (other logograms in same inscr)
    for t in set(ct):
        if "VIR" in t:
            continue
        h = t.split("+")[0]
        if h in LIVESTOCK or h in CHANCERY or h in COMMOD or h in STARS or t in (
                LIVESTOCK | CHANCERY | COMMOD | STARS):
            cooc[h if (h in LIVESTOCK or h in CHANCERY or h in COMMOD or h in STARS) else t] += 1

print(f"=== {len(vir_inscr)} inscriptions carry a VIR token ===")
print()
print("Co-occurring logogram classes (per-inscription, across all VIR inscr):")
for t, n in cooc.most_common(30):
    print(f"   {t:14s} {n}")
print()

# 2. Full token dumps of the admin tablets carrying recurring VIR forms.
RECUR = {"VIR+[?]", "VIR+KA", "VIR+*313a", "VIR+*313b", "VIR+*313c",
         "VIR+*307", "*306-VIR+*307"}
print("=== FULL TOKEN DUMPS: inscriptions with recurring VIR forms ===")
shown = 0
for tid, site, sup, scribe, fs, ct in vir_inscr:
    if not any(t in RECUR for t in ct):
        continue
    shown += 1
    if shown > 22:
        break
    virtoks = [t for t in ct if "VIR" in t]
    print(f"\n  {tid} @{site} [{sup}] scribe={scribe} fs={fs!r}")
    print(f"     VIR forms here: {virtoks}")
    # compact token line
    line = " ".join(ct)
    if len(line) > 200:
        line = line[:200] + "..."
    print(f"     toks: {line}")

# 3. R433-L3 link: tablets with VIR AND *301 AND a livestock sign, or HT Scribe 9
print()
print("=== R433-L3 personnel/livestock dossier signature (VIR + *301/livestock) ===")
for tid, site, sup, scribe, fs, ct in vir_inscr:
    has_301 = any(t.split("+")[0] == "*301" or t == "*301" for t in ct)
    has_live = any(t.split("+")[0] in LIVESTOCK for t in ct)
    if has_301 or has_live or scribe == "HT Scribe 9":
        flags = []
        if has_301:
            flags.append("*301")
        if has_live:
            flags.append("LIVESTOCK")
        if scribe == "HT Scribe 9":
            flags.append("Scribe9")
        print(f"   {tid} @{site} scribe={scribe}: {'+'.join(flags)}  "
              f"VIR={[t for t in ct if 'VIR' in t]}")
