"""R504 probe 4: WHY does the count floor come out 23.5% (8/34) not ~5%?

R499 reported the KNOWN-count pool (VIR/livestock/HIDE) at ~4-5% fraction
incidence over ~94 entries.  R504's self-contained harvest gives 8/34=23.5%.
Something is wrong: either (a) too FEW count entries are being found (N=34 vs 94),
or (b) fractions from OTHER columns on a multi-column line are being mis-attributed
to the count head.  Inspect every count-pool entry flagged as fractional, and the
attribution, to locate the bug.

Run: D:/PyEnv/p14/Scripts/python.exe E:/OneDrive/Coding/LinA/analysis/_probe_r504_nullpools.py
"""
from __future__ import annotations
import json, re, sys, unicodedata
from collections import Counter
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/_probe_r504_nullpools_out.txt"

AEGEAN_NUM = {0x10107:1,0x10108:2,0x10109:3,0x1010A:4,0x1010B:5,0x1010C:6,0x1010D:7,0x1010E:8,0x1010F:9,
 0x10110:10,0x10111:20,0x10112:30,0x10113:40,0x10114:50,0x10115:60,0x10116:70,0x10117:80,0x10118:90,
 0x10119:100,0x1011A:200,0x1011B:300,0x1011C:400,0x1011D:500,0x1011E:600,0x1011F:700,0x10120:800,0x10121:900,
 0x10122:1000,0x10123:2000,0x10124:3000,0x10125:4000,0x10126:5000,0x10127:6000,0x10128:7000,0x10129:8000,0x1012A:9000}
DAMAGE = "\U0001076b"; FRAC_LO, FRAC_HI = 0x10740, 0x1075F
ADMIN_PREFIXES = ("HT","KH","ZA","KN","PH","PE","SY","ARKH","MA","GO","PK","TY","PS","WY","KE")
TOTAL_WORDS = {"KU-RO", "KI-RO", "PO-TO-KU-RO"}
STAPLES = {"GRA","OLE","OLIV","VIN","CYP","NI","FIC","FIG","AROM","CROC","FAR","OLEA","HORD"}
# R499 count classes: VIR (incl MUL) + LIVESTOCK (*21/*22/*23 + BOS/OVIS/CAP/SUS/EQU) + HIDE
LIVESTOCK_PREFIX = ("*21","*22","*23","BOS","OVIS","CAP","SUS","EQU")
COMMODITY_LOGOS = {"GRA","VIN","VINb","OLE","CYP","OLIV","OLIVb","VIR","FIC","VAS",
 "VS","TEL","TELA","BOS","BOSm","BOSf","OVIS","OVISm","OVISf","SUS","CAP","CAPm",
 "CAPf","EQU","FAR","LANA","AROM","CROC","HIDE","AES","AUR","ARG","MUL","HORD",
 "OLEA","GAL","NI","FIG"}


def is_admin(tid, rec):
    sup = (rec.get("support") or "")
    if not ("Tablet" in sup or "Roundel" in sup or "bar" in sup.lower()
            or "Nodul" in sup or "Sealing" in sup or "label" in sup.lower()):
        return False
    return any(tid.upper().startswith(p) for p in ADMIN_PREFIXES)


def base_head(t):
    return (t or "").split("+")[0].split("-")[0]


def commodity_class(tok):
    """R499 mapping: staple / count-class / None."""
    if not isinstance(tok, str):
        return None
    t = tok.strip()
    base = base_head(t)
    if base in STAPLES or t == "NI":
        return ("MEASURE", base)
    if base in ("VIR", "MUL"):
        return ("COUNT", "VIR")
    if any(base.startswith(p) for p in LIVESTOCK_PREFIX):
        return ("COUNT", "LIVESTOCK")
    if base == "HIDE":
        return ("COUNT", "HIDE")
    return None


def tw_int(t):
    return int(t) if isinstance(t, str) and t.strip().isdecimal() else None


def glyph_int(g):
    b = (g or "").replace(DAMAGE, "")
    if b and all(ord(c) in AEGEAN_NUM for c in b):
        return sum(AEGEAN_NUM[ord(c)] for c in b)
    return None


def frac_cps(g):
    b = (g or "").replace(DAMAGE, "")
    return [ord(c) for c in b] if b and all(FRAC_LO <= ord(c) <= FRAC_HI for c in b) else []


def split_lines(tw, wd):
    lines = []; cur = []
    for t, g in zip(tw, wd):
        if t == "\n":
            if cur:
                lines.append(cur); cur = []
        else:
            cur.append((t, g))
    if cur:
        lines.append(cur)
    return lines


def main():
    data = json.loads(open(CORPUS, encoding="utf-8").read())
    L = []; w = L.append
    measure = []; count = []
    count_frac_cases = []
    for tid, rec in data.items():
        if not isinstance(rec, dict) or not is_admin(tid, rec):
            continue
        tw = [str(t).strip() for t in (rec.get("transliteratedWords") or [])]
        wd = list(rec.get("words") or [])
        if len(tw) != len(wd):
            continue
        carry = None
        for line in split_lines(tw, wd):
            head = line[0][0] if line else ""
            # commodity classes present, in order
            classes = []
            for t, g in line:
                cc = commodity_class(t)
                if cc and cc not in classes:
                    classes.append(cc)
            s = 0; has = False; fr = []
            for t, g in line:
                iv = tw_int(t)
                gi = glyph_int(g)
                if iv is not None or gi is not None:
                    has = True
                fr.extend(frac_cps(g))
            bare_header = (head not in TOTAL_WORDS and len(classes) == 1 and not has)
            if not has and not fr:
                if bare_header:
                    carry = classes[0]
                elif classes:
                    carry = classes[0]
                if head in TOTAL_WORDS:
                    carry = None
                continue
            comm = classes[0] if classes else carry
            if head in TOTAL_WORDS:
                carry = None
                continue
            if comm is None:
                continue
            # ATTRIBUTION GUARD: a fraction is only unambiguously the entry's if
            # the line bears a SINGLE commodity class (multi-column lines mix
            # fractions across goods -> mis-attribution; R499 had only 11 such).
            single_commodity_line = len(classes) <= 1
            hasf = 1 if (fr and single_commodity_line) else 0
            if not single_commodity_line:
                # skip ambiguous multi-column lines from the band estimate entirely
                continue
            if comm[0] == "MEASURE":
                measure.append(hasf)
            elif comm[0] == "COUNT":
                count.append(hasf)
                if hasf:
                    count_frac_cases.append((tid, comm[1], " ".join(t for t, g in line)[:70]))
    w("MEASURE pool: %d entries, %d fractional = %.1f%%"
      % (len(measure), sum(measure), 100 * sum(measure) / max(1, len(measure))))
    w("COUNT  pool: %d entries, %d fractional = %.1f%%"
      % (len(count), sum(count), 100 * sum(count) / max(1, len(count))))
    w("")
    w("COUNT-pool entries flagged FRACTIONAL (inspect for mis-attribution):")
    for tid, cls, line in count_frac_cases:
        w("  %-11s [%s] %s" % (tid, cls, line))
    open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))
    print("\nWROTE", OUT)


if __name__ == "__main__":
    main()
