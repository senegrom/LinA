"""R499 probe: confirm the integer + fraction encoding on a handful of quantified
records BEFORE writing the main script.  Guards the R464 pitfall by decoding the
Aegean/fraction codepoints from `words`, not the *NNN-ids or subscript digits.

Run: D:/PyEnv/p14/Scripts/python.exe E:/OneDrive/Coding/LinA/analysis/_probe_r499_encoding.py
"""
from __future__ import annotations
import json, sys
from collections import Counter
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/_probe_r499_encoding_out.txt"

AEGEAN_NUM = {
    0x10107:1,0x10108:2,0x10109:3,0x1010A:4,0x1010B:5,0x1010C:6,0x1010D:7,0x1010E:8,0x1010F:9,
    0x10110:10,0x10111:20,0x10112:30,0x10113:40,0x10114:50,0x10115:60,0x10116:70,0x10117:80,0x10118:90,
    0x10119:100,0x1011A:200,0x1011B:300,0x1011C:400,0x1011D:500,0x1011E:600,0x1011F:700,0x10120:800,0x10121:900,
    0x10122:1000,0x10123:2000,0x10124:3000,0x10125:4000,0x10126:5000,0x10127:6000,0x10128:7000,0x10129:8000,0x1012A:9000,
}
DAMAGE = "\U0001076b"
FRAC_LO, FRAC_HI = 0x10740, 0x1075F

def hexs(s):
    if not isinstance(s, str): return repr(s)
    return " ".join("U+%05X" % ord(c) for c in s)

def main():
    data = json.loads(open(CORPUS, encoding="utf-8").read())
    L = []
    def w(s=""): L.append(s)

    w("records: %d" % len(data))

    # Show 6 records that carry fraction-block codepoints in `words` and an
    # adjacent commodity logogram, to learn the layout.
    shown = 0
    for tid, rec in data.items():
        if not isinstance(rec, dict): continue
        tw = rec.get("transliteratedWords") or []
        wds = rec.get("words") or []
        if len(tw) != len(wds): continue
        has_frac = any(isinstance(g, str) and any(FRAC_LO <= ord(c) <= FRAC_HI for c in g) for g in wds)
        has_comm = any(isinstance(t, str) and (t.strip() in ("NI","KU") or t.strip().startswith(("GRA","OLE","OLIV","VIN","CYP","VIR"))) for t in tw)
        if not (has_frac and has_comm): continue
        w("")
        w("=== %s  site=%s  support=%s ===" % (tid, rec.get("site",""), rec.get("support","")))
        for i,(t,g) in enumerate(zip(tw, wds)):
            ts = t.strip() if isinstance(t,str) else repr(t)
            if ts == "\n":
                w("    --- newline ---")
                continue
            flag = ""
            if isinstance(g,str):
                cps = [ord(c) for c in g]
                if any(c in AEGEAN_NUM for c in cps): flag += " INT(%d)" % sum(AEGEAN_NUM.get(c,0) for c in cps if c in AEGEAN_NUM)
                if any(FRAC_LO <= c <= FRAC_HI for c in cps): flag += " FRAC"
                if DAMAGE in g: flag += " DMG"
            w("    [%2d] tw=%-10r words=%-18s%s" % (i, ts, hexs(g), flag))
        shown += 1
        if shown >= 6: break

    # Distinct fraction codepoints attested in `words` across the corpus, with freq
    w("")
    w("=== distinct fraction-block codepoints in `words` (whole corpus) ===")
    fc = Counter()
    for tid, rec in data.items():
        if not isinstance(rec, dict): continue
        for g in (rec.get("words") or []):
            if isinstance(g, str):
                for c in g:
                    if FRAC_LO <= ord(c) <= FRAC_HI:
                        fc[ord(c)] += 1
    for cp in sorted(fc, key=lambda c:-fc[c]):
        w("    U+%05X  x%d   char=%r" % (cp, fc[cp], chr(cp)))

    # sanity: does any *NNN token or subscript ever .isdecimal()? (R464 guard)
    w("")
    w("=== R464 guard: *NNN / subscript .isdecimal() check ===")
    bad = []
    for tid, rec in data.items():
        if not isinstance(rec, dict): continue
        for t in (rec.get("transliteratedWords") or []):
            if isinstance(t, str):
                ts = t.strip()
                if ts.startswith("*") and ts.isdecimal():
                    bad.append((tid, ts))
    w("    *NNN tokens that are .isdecimal(): %d (expect 0)" % len(bad))
    if bad: w("    examples: %r" % bad[:5])

    open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))
    print("\nWROTE", OUT)

if __name__ == "__main__":
    main()
