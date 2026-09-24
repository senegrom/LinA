"""Parse the linearb.xyz JS data files into JSON (cached) and print basic structure/statistics.

Outputs (cache): <WORK>/lb_cache/{imagemaps,inscriptions,annotations}.json
imagemaps.json keeps the site semantics: `coordinates.set(obj.img, obj.areas)` in a loop, i.e. for a duplicated
img the LAST entry wins.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path
from config import CORPUS, LB_CACHE, LINEARB_DIR, SIGLA_CSV, WORK, work  # noqa: E402,F401

sys.stdout.reconfigure(encoding="utf-8")
D = LINEARB_DIR
C = LB_CACHE
C.mkdir(parents=True, exist_ok=True)
DEC = json.JSONDecoder()


def strip_trailing_commas(s):
    """Drop commas that directly precede ] or } (outside double-quoted strings)."""
    out, i, n, in_str, esc = [], 0, len(s), False, False
    while i < n:
        ch = s[i]
        if in_str:
            out.append(ch)
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
            i += 1
            continue
        if ch == '"':
            in_str = True
        elif ch == ",":
            j = i + 1
            while j < n and s[j] in " \t\r\n":
                j += 1
            if j < n and s[j] in "]}":
                i += 1
                continue
        out.append(ch)
        i += 1
    return "".join(out)


def first_literal(text, start_pat):
    m = re.search(start_pat, text)
    assert m, start_pat
    rest = strip_trailing_commas(text[m.end():])
    obj, end = DEC.raw_decode(rest, 0)
    return obj, rest[end:end + 160]


t = (D / "imagemaps.js").read_text(encoding="utf-8")
imagemaps_list, trail = first_literal(t, r"var\s+inscriptionCoordinates\s*=\s*")
print("imagemaps entries:", len(imagemaps_list), "| trailing:", repr(trail))
print("area keys:", Counter(k for e in imagemaps_list for a in e["areas"] for k in a))
print("coords keys:", Counter(k for e in imagemaps_list for a in e["areas"] for k in a.get("coords", {})))
dup = Counter(e["img"] for e in imagemaps_list)
dups = [k for k, n in dup.items() if n > 1]
print("duplicated img entries:", len(dups))
for k in dups:
    lens = [len(e["areas"]) for e in imagemaps_list if e["img"] == k]
    print("   ", k, "area counts per entry:", lens)
imagemaps = {}
for e in imagemaps_list:  # last wins, as in the site's Map.set loop
    imagemaps[e["img"]] = e["areas"]
nz = {k: v for k, v in imagemaps.items() if v}
print("distinct images:", len(imagemaps), "with >=1 area:", len(nz), "areas:", sum(len(v) for v in nz.values()))
json.dump(imagemaps, open(C / "imagemaps.json", "w", encoding="utf-8"), ensure_ascii=False)

t = (D / "LinearBInscriptions.js").read_text(encoding="utf-8")
pairs, trail = first_literal(t, r"var\s+inscriptions\s*=\s*new\s+Map\(\s*")
ins = {}
for k, v in pairs:
    if k in ins:
        print("duplicate inscription key", k)
    ins[k] = v
print("\ninscriptions:", len(ins), "| trailing:", repr(trail[:80]))
print("fields:", Counter(f for v in ins.values() for f in v))
json.dump(ins, open(C / "inscriptions.json", "w", encoding="utf-8"), ensure_ascii=False)
for k0 in ("Kn1005", "Py641", "Kn877"):
    if k0 in ins:
        v = dict(ins[k0])
        print("sample", k0, json.dumps(v, ensure_ascii=False)[:2500])
# image references from inscriptions
refs = Counter()
for v in ins.values():
    for f in ("images", "facsimileImages"):
        for p in v.get(f, []):
            refs[p] += 1
print("image refs in inscriptions:", len(refs), "| imagemap images referenced by an inscription:",
      sum(1 for k in nz if k in refs), "of", len(nz))

t = (D / "annotations.js").read_text(encoding="utf-8")
ann, trail = first_literal(t, r"var\s+wordAnnotations\s*=\s*")
names = [a["name"] for a in ann]
print("\nannotations entries:", len(names), "first names:", names[:10])
pref = Counter((re.match(r"[A-Za-z]+", n).group(0) if re.match(r"[A-Za-z]+", n) else n) for n in names)
print("annotation name prefixes:", pref.most_common(30))
print("annotation names that are LB inscription keys:", sum(1 for n in names if n in ins))
chars = Counter(ch for a in ann for w in a["tagsForWords"] for ch in w.get("word", "") if ord(ch) > 0x10000)
blocks = Counter("LinearA" if 0x10600 <= ord(c) < 0x10780 else "LinearB" if 0x10000 <= ord(c) < 0x10100 else
                 "Aegean" if 0x10100 <= ord(c) < 0x10140 else hex(ord(c) >> 8) for c in chars.elements())
print("annotation word characters by Unicode block:", blocks)
print("annotation per-word keys:", Counter(k for a in ann for w in a["tagsForWords"] for k in w))
