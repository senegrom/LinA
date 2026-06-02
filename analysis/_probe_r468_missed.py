"""R468 audit 2: inspect the KU-RO+fraction tablets NOT captured as equations:
HT100, HT27a, HT89, HT94a -- show line-by-line translit + glyph to see why."""
import json, sys
sys.stdout.reconfigure(encoding="utf-8")
raw=json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json",encoding="utf-8"))
DAMAGE="\U0001076b"
def is_frac_cp(cp): return 0x10740<=cp<=0x1075F
def norm(w): return w.replace(DAMAGE,"")
def fglyph(w):
    out=[]
    for ch in norm(w):
        if is_frac_cp(ord(ch)): out.append(f"U+{ord(ch):05X}")
    return ",".join(out)
for tid in ("HT100","HT27a","HT89","HT94a","HT9a"):
    if tid not in raw: continue
    rec=raw[tid]; words=rec.get("words") or []; tw=rec.get("transliteratedWords") or []
    print(f"=== {tid}  support={rec.get('support','')} ===")
    line=[]
    def flush(line):
        toks=[]
        for ww,tt in line:
            fg=fglyph(ww)
            toks.append(f"{tt}{'['+fg+']' if fg else ''}")
        print("   ", " ".join(toks))
    for w,t in zip(words,tw):
        if t=="\n":
            flush(line); line=[]
        else: line.append((w,t))
    if line: flush(line)
    print()
