"""Probe R507: reproduce R468's fraction-bearing KU-RO equation harvest and
report, per fraction sign, how many KU-RO equations it appears in (and their
damage state). Also list each equation's net coefficients. This confirms the
closure-equation supply per sign before the value search."""
from __future__ import annotations
import json, sys
from collections import Counter, defaultdict
from fractions import Fraction

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
DAMAGE = "\U0001076b"
NEWLINE = "\n"
AEGEAN_NUM = {
    0x10107:1,0x10108:2,0x10109:3,0x1010A:4,0x1010B:5,0x1010C:6,0x1010D:7,0x1010E:8,0x1010F:9,
    0x10110:10,0x10111:20,0x10112:30,0x10113:40,0x10114:50,0x10115:60,0x10116:70,0x10117:80,0x10118:90,
    0x10119:100,0x1011A:200,0x1011B:300,0x1011C:400,0x1011D:500,0x1011E:600,0x1011F:700,0x10120:800,0x10121:900,
    0x10122:1000,0x10123:2000,0x10124:3000,0x10125:4000,0x10126:5000,0x10127:6000,0x10128:7000,0x10129:8000,0x1012A:9000,
}
FRAC_LO, FRAC_HI = 0x10740, 0x1075F
def is_frac_cp(cp): return FRAC_LO <= cp <= FRAC_HI
KURO="KU-RO"; POTOKURO="PO-TO-KU-RO"; KIRO="KI-RO"
TOTAL_WORDS={KURO,POTOKURO,KIRO}
ADMIN_PREFIXES=("HT","KH","ZA","KN","PH","PE","SY","ARKH","MA","GO","PK","TY","PS","WY","KE")
COMMODITY_HEADS=("GRA","OLE","OLIV","VIN","FIC","CYP","VIR","MUL","CAPm","CAP","BOS",
                 "OVIS","SUS","TELA","TEL","HIDE","LANA","AROM","CROC","FAR")

def is_admin(tid, rec):
    sup = (rec.get("support") or "")
    if not ("Tablet" in sup or "Roundel" in sup or "bar" in sup.lower()
            or "Nodul" in sup or "Sealing" in sup or "label" in sup.lower()):
        return False
    return any(tid.upper().startswith(p) for p in ADMIN_PREFIXES)

def commodity_of(tok):
    if not isinstance(tok, str): return None
    t = tok.strip()
    if t in ("NI","KU"): return t
    for h in COMMODITY_HEADS:
        if t.startswith(h): return h
    if t.startswith("*"): return t.split("-")[0]
    return None

def first_commodity(line):
    for w,t in line:
        c = commodity_of(t)
        if c: return c
    return None

def strip_damage(w): return w.replace(DAMAGE, "") if isinstance(w,str) else w

def classify(w):
    if not isinstance(w, str): return ("other", None)
    bare = strip_damage(w)
    if bare == "": return ("other", None)
    iv = 0; fr = []; other = False
    for ch in bare:
        cp = ord(ch)
        if cp in AEGEAN_NUM: iv += AEGEAN_NUM[cp]
        elif is_frac_cp(cp): fr.append(ch)
        else: other = True
    if fr and iv == 0 and not other: return ("frac", tuple(fr))
    if iv and not fr and not other: return ("int", iv)
    if fr or iv: return ("mixed", (iv, tuple(fr)))
    return ("other", None)

def split_lines(words, tw):
    lines=[]; cur=[]
    for w,t in zip(words, tw):
        if t == NEWLINE:
            if cur: lines.append(cur); cur=[]
        else: cur.append((w,t))
    if cur: lines.append(cur)
    return lines

def line_quantity(line):
    iv = 0; signs = Counter()
    for w,t in line:
        k,p = classify(w)
        if k == "int": iv += p
        elif k == "frac":
            for ch in p: signs[ch] += 1
        elif k == "mixed":
            iv += p[0]
            for ch in p[1]: signs[ch] += 1
    return iv, signs

def line_has_damage(line):
    return any(isinstance(w, str) and DAMAGE in w for w,t in line)

def names(t):
    return "+".join("U+%05X" % ord(c) for c in t)

def harvest(data):
    eqs = []
    for tid, rec in data.items():
        if not isinstance(rec, dict) or not is_admin(tid, rec): continue
        words = rec.get("words") or []; tw = rec.get("transliteratedWords") or []
        if len(words) != len(tw) or KURO not in tw: continue
        lines = split_lines(words, tw)
        boundary = [bi for bi,ln in enumerate(lines)
                    if (ln and ln[0][1] in TOTAL_WORDS) or any(t=="—" for w,t in ln)]
        prev = -1
        for bi in boundary:
            line = lines[bi]
            head = line[0][1] if line else None
            if head == KURO:
                kint, ksigns = line_quantity(line[1:])
                kcomm = first_commodity(line[1:])
                block = lines[prev+1:bi]
                lint=0; lsigns=Counter(); ldmg=False; n_ent=0
                for el in block:
                    iv,sg = line_quantity(el)
                    if iv or sg:
                        lint+=iv; lsigns+=sg; n_ent+=1
                    if line_has_damage(el): ldmg=True
                cint=0; csigns=Counter(); cdmg=False; cn=0; used_col=False
                if kcomm:
                    for el in lines[:bi]:
                        if not el or el[0][1] in TOTAL_WORDS: continue
                        if first_commodity(el)==kcomm:
                            iv,sg = line_quantity(el)
                            if iv or sg:
                                cint+=iv; csigns+=sg; cn+=1; used_col=True
                            if line_has_damage(el): cdmg=True
                candidates = []
                if (lsigns or ksigns) and n_ent>0 and bi>0:
                    candidates.append(("local", lint, lsigns, ldmg or line_has_damage(line)))
                if used_col and (csigns or ksigns) and bi>0:
                    candidates.append(("column", cint, csigns, cdmg or line_has_damage(line)))
                if not candidates:
                    prev = bi; continue
                if kcomm and any(c[0]=="column" for c in candidates):
                    chosen = next(c for c in candidates if c[0]=="column")
                else:
                    chosen = next(c for c in candidates if c[0]=="local")
                mode, eint, esigns, dmg = chosen
                net = Counter(esigns); net.subtract(ksigns)
                net = Counter({g:c for g,c in net.items() if c != 0})
                if not net:
                    prev = bi; continue
                R = kint - eint
                eqs.append((tid, mode, R, dmg, net))
            prev = bi
    return eqs

def main():
    data = json.loads(open(CORPUS, encoding="utf-8").read())
    eqs = harvest(data)
    print("Fraction-bearing KU-RO equations:", len(eqs))
    print()
    sign_eqs = defaultdict(lambda: [0,0])  # sign -> [n_eq, n_undamaged]
    for tid, mode, R, dmg, net in eqs:
        print("  %-12s %-7s R=%-4s %-4s {%s}"
              % (tid, mode, R, "DMG" if dmg else "ok",
                 ", ".join("%s:%+d" % (names(g), c) for g,c in net.items())))
        for g in net:
            sign_eqs[g][0] += 1
            if not dmg: sign_eqs[g][1] += 1
    print()
    print("Per-sign KU-RO equation supply:")
    for g in sorted(sign_eqs, key=lambda g: -sign_eqs[g][0]):
        n, nu = sign_eqs[g]
        print("  %-10s  n_eq=%d  undamaged=%d" % (names(g), n, nu))

if __name__ == "__main__":
    main()
