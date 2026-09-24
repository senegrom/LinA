"""Derive the lineara.xyz label convention per Linear A sign code, by zipping the Unicode sign strings
(`words`) with their transliterations (`transliteratedWords`) in the lineara.xyz corpus JSON.
Output: <WORK>/la_code_labels.json  {unicode_sign_name_suffix: {label: count}}
and a printed table. Also dumps the Linear A Unicode block names."""
import json
import sys
import unicodedata
from collections import Counter, defaultdict
from config import CORPUS, LB_CACHE, LINEARB_DIR, SIGLA_CSV, WORK, work  # noqa: E402,F401

sys.stdout.reconfigure(encoding="utf-8")
OUT = open(work("la_unicode_map.txt"), "w", encoding="utf-8")


def p(*a):
    print(*a, file=OUT)


# 1. the Linear A block and the Aegean numbers block
p("== Linear A block names")
for cp in range(0x10600, 0x10780):
    try:
        p(hex(cp), chr(cp), unicodedata.name(chr(cp)))
    except ValueError:
        pass
corpus = json.loads(open(CORPUS, encoding="utf-8").read())
p("\n== n inscriptions:", len(corpus))
k0 = next(iter(corpus))
p("fields:", list(corpus[k0].keys()))

by_code = defaultdict(Counter)
mismatch = Counter()
for name, ins in corpus.items():
    ws, ts = ins.get("words", []), ins.get("transliteratedWords", [])
    if len(ws) != len(ts):
        mismatch["len"] += 1
        continue
    for w, t in zip(ws, ts):
        chars = [c for c in w if 0x10600 <= ord(c) < 0x10780]
        if not chars:
            continue
        parts = t.split("-") if len(chars) > 1 else [t]
        if len(parts) != len(chars):
            mismatch["parts"] += 1
            continue
        for c, lab in zip(chars, parts):
            by_code[unicodedata.name(c, "UNNAMED-" + hex(ord(c))).replace("LINEAR A SIGN ", "")][lab] += 1
p("\n== mismatches:", dict(mismatch))
p("\n== code -> labels")
for code in sorted(by_code):
    p(code, dict(by_code[code].most_common(6)))
json.dump({k: dict(v) for k, v in by_code.items()}, open(work("la_code_labels.json"), "w",
                                                          encoding="utf-8"), ensure_ascii=False, indent=0)
OUT.close()
print("ok", len(by_code))
