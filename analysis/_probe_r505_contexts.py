#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dump every occurrence-context (inscription name, support, site, full token row,
left/right neighbours, whether followed by a numeral) for each R505 object-class sign,
plus the Unicode-ideogram (pictograph) glyph for each sign from ideograms.js."""
import sys, json, re, collections, unicodedata
from pathlib import Path
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
raw = json.load(open(DATA, encoding="utf-8"))

# ---- numeral guard (R464/R440) ----
DAMAGE = "\U0001076b"
SEP = {"", "\n", DAMAGE, "\U00010101", "\U00010100", "\U00010102", "—", "–",
       "?", "𐄁", "[", "]", "・", "·", " ", "≈", "[ ]"}
SUBMAP = {"₀":"0","₁":"1","₂":"2","₃":"3","₄":"4","₅":"5","₆":"6","₇":"7","₈":"8","₉":"9"}
FRAC = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
LATIN = re.compile(r"[A-Za-z]")
def norm(s): return "".join(SUBMAP.get(c, c) for c in s)
def is_numeral(s):
    s = (s or "").strip()
    if not s or s in SEP: return False
    if LATIN.search(s): return False
    if re.fullmatch(r"\d+", s): return True
    for c in s:
        if 0x10740 <= ord(c) <= 0x1077F and c != DAMAGE:
            try: unicodedata.numeric(c); return True
            except (ValueError, TypeError): pass
    if any(c in FRAC for c in s): return True
    if re.fullmatch(r"\.\d+", s): return True
    return False
def clean(rec):
    return [norm(t.strip()) for t in (rec.get("transliteratedWords") or [])
            if isinstance(t, str) and t.strip() and t.strip() not in SEP]
def segs(tok): return [p for p in re.split(r"[-+]", tok) if p]

# ---- object-class membership (same logic as R473) ----
COMMODITY = {"GRA","OLE","OLIV","OLIVb","OLEA","VIN","VINb","NI","FIC","CYP","AROM","CROC",
    "TELA","TEL","LANA","HORD","FAR","OVIS","OVISm","OVISf","CAP","CAPm","CAPf",
    "SUS","SUSm","SUSf","BOS","BOSm","BOSf","EQU","HIDE","AES","AUR","ARG","GRA-S"}
def logo_base(tok):
    m = re.match(r"^\*?([A-Z]+)", tok); return m.group(1) if m else None
def is_commodity(tok):
    if not tok: return False
    b = logo_base(tok)
    if b is None: return False
    if b in COMMODITY: return True
    head = segs(tok)[0] if segs(tok) else ""
    if "+" in tok and logo_base(head) in COMMODITY: return True
    return False
R440 = {"*301","*304","*305","*306","*307","*308","*309","*310","*311","*312",
        "*316","*317","*86","*118","*188","*21F","*22F","*131B","*337","*387","*23M"}
def vessel_base(tok):
    if "VS" in segs(tok):
        s = segs(tok); i = s.index("VS"); return s[i-1] if i > 0 else None
    m = re.match(r"^(\*\d+)VAS", tok)
    if m: return m.group(1)
    if tok == "VAS": return "VAS"
    return None
STAR4 = re.compile(r"\*4\d\d")
SINGLE = {"*164", "*322", "O", "GAL"}
def object_class_of(tok):
    if is_commodity(tok): return None
    if tok in R440: return None
    if vessel_base(tok) is not None: return "VESSEL-VS"
    if STAR4.search(tok): return "STAR4"
    if tok in SINGLE: return "SINGLE-LABEL"
    return None

# ---- load ideogram pictograph map ----
IDE = ROOT / "data" / "lineara.xyz" / "ideograms.js"
text = IDE.read_text(encoding="utf-8")
pairs = re.findall(r'\["([^"]*)","([^"]*)"\]', text)
ascii_to_glyph = {}
for glyph, ascii_ in pairs:
    ascii_to_glyph.setdefault(ascii_, glyph)

# ---- gather contexts ----
records = collections.defaultdict(list)  # tok -> list of context dicts
for rid, rec in raw.items():
    if not isinstance(rec, dict): continue
    toks = clean(rec)
    name = rec.get("name", rid)
    sup = rec.get("support"); site = rec.get("site")
    for j, t in enumerate(toks):
        cls = object_class_of(t)
        if cls is None: continue
        left = toks[j-1] if j > 0 else "^"
        right = toks[j+1] if j+1 < len(toks) else "$"
        records[t].append(dict(name=name, sup=sup, site=site, cls=cls,
                               row=toks, idx=j, left=left, right=right,
                               numfollow=is_numeral(right), sole=(len(toks)==1)))

# ---- print, grouped by class then frequency ----
order = sorted(records.items(), key=lambda kv: (-len(kv[1]), kv[0]))
print("="*90)
print("R505 PROBE: per-sign occurrence contexts (N, support, site, full row, neighbours)")
print("="*90)
for tok, ctxs in order:
    cls = ctxs[0]["cls"]
    glyph = ascii_to_glyph.get(tok, "")
    vb = vessel_base(tok)
    vbglyph = ascii_to_glyph.get(vb, "") if vb else ""
    print(f"\n### {tok}   [{cls}]   N={len(ctxs)}   ideogram-glyph={glyph!r}"
          + (f"  (base {vb} glyph={vbglyph!r})" if vb and vb != tok else ""))
    sups = collections.Counter(c["sup"] for c in ctxs)
    sites = collections.Counter(c["site"] for c in ctxs)
    print(f"    supports={dict(sups)}  sites={dict(sites)}")
    nfoll = sum(c["numfollow"] for c in ctxs); nsole = sum(c["sole"] for c in ctxs)
    print(f"    numeral-follows={nfoll}/{len(ctxs)}  sole-token={nsole}/{len(ctxs)}")
    for c in ctxs:
        rowstr = " ".join(c["row"])
        print(f"      - {c['name']:<10} {c['sup']:<14} {c['site']:<16} | "
              f"L={c['left']!r} R={c['right']!r} numR={int(c['numfollow'])} | row=[{rowstr}]")
