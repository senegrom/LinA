"""Probe R507: inspect the CONTEXT of the ligatures that carry a PRECOMPOSED
editor decimal value (the additive-relation candidates):
  U+10743+U+10744 -> 3/8     (1/4 + 1/8)
  U+10746+U+10744 -> 5/8     (1/2 + 1/8)   [the precomposed glyph U+215D]
  U+10746+U+10749 -> 13/20   (1/2 + ?)
  U+10742+U+10742 -> 'double mina'  (weight label, not a fraction)
Show tablet id, support, damage, and the surrounding tokens so we can judge
whether each is a clean internal additive constraint or a damaged/weight case."""
from __future__ import annotations
import json, sys
from collections import Counter

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
DAMAGE = "\U0001076b"
TARGETS = {
    "\U00010743\U00010744": "1/4+1/8 -> editor 3/8",
    "\U00010746\U00010744": "1/2+1/8 -> editor 5/8",
    "\U00010746\U00010749": "1/2+? -> editor 13/20",
    "\U00010742\U00010742": "1/5+1/5? -> editor 'double mina'",
    "\U00010742\U00010742\U00010742\U00010742": "1/5 x4 -> echo",
}

def names(t):
    return "+".join("U+%05X" % ord(c) for c in t)

def strip_damage(t):
    return t.replace(DAMAGE, "") if isinstance(t, str) else t

def disp(t):
    if not isinstance(t, str):
        return repr(t)
    if t == "\n":
        return "<NL>"
    out = []
    for c in t:
        cp = ord(c)
        if cp >= 0x10000 or cp == 0x1076b:
            out.append("[U+%05X]" % cp)
        else:
            out.append(c)
    return "".join(out)

def main():
    data = json.loads(open(CORPUS, encoding="utf-8").read())
    for tgt, desc in TARGETS.items():
        print("=" * 70)
        print("LIGATURE", names(tgt), "==", desc)
        print("=" * 70)
        found = 0
        for tid, rec in data.items():
            if not isinstance(rec, dict):
                continue
            tw = rec.get("transliteratedWords") or []
            wds = rec.get("words") or []
            if len(tw) != len(wds):
                continue
            for i, raw in enumerate(wds):
                if not isinstance(raw, str):
                    continue
                if strip_damage(raw) == tgt:
                    found += 1
                    lo = max(0, i - 4)
                    hi = min(len(wds), i + 4)
                    ctx_raw = " ".join(disp(wds[k]) for k in range(lo, hi))
                    ctx_dec = " ".join(
                        (tw[k] if isinstance(tw[k], str) else repr(tw[k])).replace("\n", "<NL>")
                        for k in range(lo, hi))
                    dmg = "DMG" if DAMAGE in raw else "ok"
                    print("  tablet=%-12s support=%s [%s]"
                          % (tid, rec.get("support", "")[:40], dmg))
                    print("     decimal: dec[i]=%r" % (tw[i],))
                    print("     raw ctx: %s" % ctx_raw)
                    print("     dec ctx: %s" % ctx_dec)
        if not found:
            print("  (none found)")
        print()

if __name__ == "__main__":
    main()
