"""Probe: (1) actual PN sequences on the 4 roster-pair tablets; (2) how many
admin tablets have enough quantified entries (>=3) for a quantity-order test;
(3) how many have >=2 distinct commodities (for commodity-grouping test)."""
from __future__ import annotations
import json
import re
import sys
from pathlib import Path
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
data = json.loads(DATA.read_text(encoding="utf-8"))

SUB = {"₀":"0","₁":"1","₂":"2","₃":"3","₄":"4","₅":"5","₆":"6","₇":"7","₈":"8","₉":"9"}
def norm(t): return "".join(SUB.get(c, c) for c in t)
WORDDIV = "\U00010101"; WORDDIV2 = "\U00010100"; DAMAGE = "\U0001076b"; RULE = "—"

AB_SYLL = {"A","E","I","O","U","DA","DE","DI","DO","DU","JA","JE","JU","JO","JI",
    "KA","KE","KI","KO","KU","MA","ME","MI","MO","MU","NA","NE","NI","NO","NU",
    "PA","PE","PI","PO","PU","QA","QE","QI","QO","RA","RE","RI","RO","RU",
    "SA","SE","SI","SO","SU","TA","TE","TI","TO","TU","WA","WE","WI","WO",
    "ZA","ZE","ZO","ZU","RA2","RA3","PA3","PU2","TA2","QA2","A2","AI","AU"}
CHANCERY = {"KU-RO","KI-RO","SA-RA2","PO-TO-KU-RO","KU-RO-TU","TO-SO"}
KNOWN_NON_PN = {"PA-I-TO","KU-NI-SU","PA-I-TO-NA","DA-RE","SA-RU","A-DU","DA-ME",
    "PA-TA-NE","SI-KA","DA-KA","I-RA2","MA-DI","TA-I-AROM","PA-DE","TU-RU-NU-SE-ME","WA-JA-PI"}
COMMODITY_HEADS = {"GRA","OLE","OLIV","VIN","FIC","CYP","VIR","MUL","CAP","CAPm",
    "BOS","BOSm","OVIS","OVISm","SUS","SUSm","TELA","TEL","HIDE","LANA","AROM",
    "CROC","FAR","NI","FIG","EQU","VAS"}

def is_pn(tok):
    t = norm(tok).strip()
    if not t or t in CHANCERY or t in KNOWN_NON_PN: return False
    if "+" in t or "*" in t: return False
    if re.split(r"[\-+]", t)[0] in COMMODITY_HEADS: return False
    units = t.split("-")
    if len(units) < 2: return False
    return all(u in AB_SYLL for u in units)

def commodity_base(tok):
    t = norm(tok).strip()
    base = re.split(r"[\-+]", t)[0]
    if base in COMMODITY_HEADS: return base
    if t.startswith("*") and base.lstrip("*") in COMMODITY_HEADS: return base.lstrip("*")
    for p in re.split(r"[\-+]", t):
        if p in COMMODITY_HEADS: return p
    return None

NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
def is_numeral(s):
    s = (s or "").strip()
    if not s: return False
    if any(("A"<=c<="Z") or c=="*" for c in s): return False
    if NUM_RE.match(s): return True
    if any(0x10740<=ord(c)<=0x1077F and c!=DAMAGE for c in s): return True
    if any(0x10100<=ord(c)<=0x1013F for c in s): return True
    if "⁄" in s or s.startswith("≈"): return True
    if any(c in FRAC_CHARS for c in s): return True
    if re.match(r"^\.\d+$", s) or "/" in s: return True
    if "mina" in s: return True
    return False

def split_lines(tw):
    lines, cur = [], []
    for t in tw:
        if t == "\n":
            lines.append(cur); cur = []
        else:
            cur.append(t)
    if cur: lines.append(cur)
    return lines

ADMIN_PREFIXES = ("HT","KH","ZA","KN","PH","PE","SY","ARKH","MA","GO","PK","TY","PS","WY","KE")
def is_admin(tid, rec):
    sup = rec.get("support") or ""
    if not ("Tablet" in sup or "Roundel" in sup or "bar" in sup.lower()
            or "Nodul" in sup or "Sealing" in sup or "label" in sup.lower() or "Lames" in sup):
        return False
    return any(tid.upper().startswith(p) for p in ADMIN_PREFIXES)

# (1) PN sequences on the roster pairs
print("=== PN sequences on roster-pair tablets ===")
for tid in ("HT95a","HT95b","HT86a","HT9a","HT9b"):
    rec = data.get(tid)
    if not isinstance(rec, dict):
        print(f"{tid}: not found"); continue
    tw = rec.get("transliteratedWords") or []
    seen = []
    for t in tw:
        if isinstance(t, str) and is_pn(t):
            nt = norm(t).strip()
            if nt not in seen: seen.append(nt)
    print(f"  {tid}: {seen}")

# (2)/(3) per-tablet entry structure stats
n_admin = 0
n_with_3plus_quant_entries = 0  # entries that are PN+NUM or COM+NUM with comparable qty
n_multi_commodity = 0
commodity_block_examples = []
for tid, rec in data.items():
    if not isinstance(rec, dict) or not is_admin(tid, rec): continue
    n_admin += 1
    tw = rec.get("transliteratedWords") or []
    lines = split_lines(tw)
    # commodity classes present
    comms = set()
    quant_entries = 0
    for ln in lines:
        content = [t for t in ln if isinstance(t,str) and t not in (WORDDIV,WORDDIV2,"") and DAMAGE not in t and t != RULE]
        has_num = any(is_numeral(t) for t in content)
        cbs = [commodity_base(t) for t in content if commodity_base(t)]
        for c in cbs: comms.add(c)
        if has_num:
            quant_entries += 1
    if quant_entries >= 3:
        n_with_3plus_quant_entries += 1
    if len(comms) >= 2:
        n_multi_commodity += 1

print(f"\nadmin tablets total: {n_admin}")
print(f"  with >=3 quantified lines (quantity-order test pool): {n_with_3plus_quant_entries}")
print(f"  with >=2 distinct commodity classes (grouping test pool): {n_multi_commodity}")
